"""Gestion de la base de données SQLite du club sportif (fichier club_sportif.db).

Aucune installation de serveur n'est nécessaire : SQLite est inclus dans Python.
"""

import os
import sqlite3
from contextlib import contextmanager
from datetime import date

from werkzeug.security import generate_password_hash

from stockage import dossier_base

NOM_DB = "club_sportif.db"
_initialisee = False


def chemin_db():
    """Renvoie le chemin complet vers le fichier SQLite."""
    return os.path.join(dossier_base(), NOM_DB)


@contextmanager
def obtenir_connexion():
    """Ouvre une connexion SQLite (clés étrangères activées).

    Utilisée avec `with` : validation (commit) automatique à la sortie, puis fermeture.
    """
    conn = sqlite3.connect(chemin_db())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def un(sql, params=()):
    """Exécute un SELECT et renvoie la première ligne (dict) ou None."""
    with obtenir_connexion() as conn:
        ligne = conn.execute(sql, params).fetchone()
    return dict(ligne) if ligne else None


def inserer(sql, params=()):
    """Exécute un INSERT et renvoie l'identifiant créé."""
    with obtenir_connexion() as conn:
        return conn.execute(sql, params).lastrowid


def initialiser_db():
    """Crée les tables si besoin, importe une fois les anciens .txt, crée l'admin."""
    global _initialisee
    if _initialisee:
        return

    with obtenir_connexion() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS membres (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                prenom TEXT NOT NULL,
                age INTEGER NOT NULL CHECK (age BETWEEN 5 AND 100),
                telephone TEXT NOT NULL
            );
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS activites (
                code_act TEXT PRIMARY KEY,
                nom_act TEXT NOT NULL,
                tarif_mensuel REAL NOT NULL CHECK (tarif_mensuel >= 0),
                capacite INTEGER NOT NULL CHECK (capacite >= 1)
            );
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS inscriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_membre INTEGER NOT NULL,
                code_act TEXT NOT NULL,
                date_inscription TEXT NOT NULL,
                FOREIGN KEY (id_membre) REFERENCES membres(id) ON DELETE CASCADE,
                FOREIGN KEY (code_act) REFERENCES activites(code_act) ON DELETE CASCADE,
                UNIQUE (id_membre, code_act)
            );
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS utilisateurs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                mot_de_passe_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'membre' CHECK (role IN ('admin', 'membre')),
                id_membre INTEGER,
                FOREIGN KEY (id_membre) REFERENCES membres(id) ON DELETE SET NULL
            );
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS seances (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code_act TEXT NOT NULL,
                jour INTEGER NOT NULL CHECK (jour BETWEEN 0 AND 6),
                heure_debut TEXT NOT NULL,
                heure_fin TEXT NOT NULL,
                coach TEXT NOT NULL DEFAULT '',
                salle TEXT NOT NULL DEFAULT '',
                FOREIGN KEY (code_act) REFERENCES activites(code_act) ON DELETE CASCADE
            );
        """)
        conn.execute("CREATE TABLE IF NOT EXISTS meta (cle TEXT PRIMARY KEY, valeur TEXT);")

    _importer_txt_une_fois()
    _creer_admin_par_defaut()
    _semer_seances()
    _initialisee = True


def _creer_admin_par_defaut():
    """Crée un compte administrateur initial si aucun admin n'existe."""
    if un("SELECT id FROM utilisateurs WHERE role = 'admin' LIMIT 1"):
        return
    with obtenir_connexion() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO utilisateurs (nom, email, mot_de_passe_hash, role) "
            "VALUES (?, ?, ?, 'admin')",
            ("Administrateur", "admin@club.tn", generate_password_hash("Admin1234!")),
        )


def _importer_txt_une_fois():
    """Reprend UNE SEULE FOIS les données des anciens fichiers data/*.txt.

    Les .txt contenaient les dernières données de l'ancienne version : ils remplacent
    le contenu des tables (qui pouvait être une copie périmée). Un marqueur dans la
    table meta empêche de refaire l'import aux lancements suivants.
    """
    if un("SELECT valeur FROM meta WHERE cle = 'import_txt'"):
        return

    dossier_data = os.path.join(dossier_base(), "data")
    f_membres = os.path.join(dossier_data, "membres.txt")
    f_activites = os.path.join(dossier_data, "activites.txt")
    f_inscriptions = os.path.join(dossier_data, "inscriptions.txt")

    with obtenir_connexion() as conn:
        if any(os.path.exists(f) for f in (f_membres, f_activites, f_inscriptions)):
            conn.execute("DELETE FROM inscriptions")
            conn.execute("DELETE FROM membres")
            conn.execute("DELETE FROM activites")

            if os.path.exists(f_membres):
                with open(f_membres, encoding="utf-8") as f:
                    for ligne in f:
                        p = [x.strip() for x in ligne.strip().split(";")]
                        if len(p) >= 5:
                            conn.execute(
                                "INSERT OR IGNORE INTO membres (id, nom, prenom, age, telephone) "
                                "VALUES (?, ?, ?, ?, ?)",
                                (int(p[0]), p[1], p[2], int(p[3]), p[4]),
                            )
            if os.path.exists(f_activites):
                with open(f_activites, encoding="utf-8") as f:
                    for ligne in f:
                        p = [x.strip() for x in ligne.strip().split(";")]
                        if len(p) >= 4:
                            conn.execute(
                                "INSERT OR IGNORE INTO activites (code_act, nom_act, tarif_mensuel, capacite) "
                                "VALUES (?, ?, ?, ?)",
                                (p[0].upper(), p[1], float(p[2]), int(p[3])),
                            )
            if os.path.exists(f_inscriptions):
                with open(f_inscriptions, encoding="utf-8") as f:
                    for ligne in f:
                        p = [x.strip() for x in ligne.strip().split(";")]
                        if len(p) >= 2:
                            d = p[2] if len(p) >= 3 else date.today().strftime("%d/%m/%Y")
                            conn.execute(
                                "INSERT OR IGNORE INTO inscriptions (id_membre, code_act, date_inscription) "
                                "VALUES (?, ?, ?)",
                                (int(p[0]), p[1].upper(), d),
                            )
        conn.execute("INSERT OR REPLACE INTO meta (cle, valeur) VALUES ('import_txt', '1')")

def tous(sql, params=()):
    """Exécute un SELECT et renvoie toutes les lignes (liste de dict)."""
    with obtenir_connexion() as conn:
        return [dict(l) for l in conn.execute(sql, params).fetchall()]


def executer(sql, params=()):
    """Exécute un UPDATE/DELETE et renvoie le nombre de lignes touchées."""
    with obtenir_connexion() as conn:
        return conn.execute(sql, params).rowcount


def _semer_seances():
    """Crée des séances d'exemple UNE SEULE FOIS si le planning est vide (modifiables ensuite)."""
    if un("SELECT valeur FROM meta WHERE cle = 'seed_seances'"):
        return
    with obtenir_connexion() as conn:
        if not conn.execute("SELECT 1 FROM seances").fetchone():
            codes = [r["code_act"] for r in conn.execute("SELECT code_act FROM activites ORDER BY code_act")]
            for n, code in enumerate(codes):
                for jour in ((n * 2) % 6, (n * 2 + 3) % 6):
                    conn.execute(
                        "INSERT INTO seances (code_act, jour, heure_debut, heure_fin, coach, salle) "
                        "VALUES (?, ?, '18:00', '19:30', 'À définir', 'Salle principale')",
                        (code, jour),
                    )
        conn.execute("INSERT OR REPLACE INTO meta (cle, valeur) VALUES ('seed_seances', '1')")
