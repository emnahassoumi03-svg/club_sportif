"""Lecture et écriture des données dans la base SQLite (club_sportif.db).

Les noms de fonctions sont inchangés (charger_* / sauvegarder_tout) : la version
console (main.py) et la version web (app.py) fonctionnent donc sans modification.
Les données sont manipulées en mémoire (dictionnaires/listes) ; la base est lue au
démarrage et mise à jour après chaque modification.
"""

import os
import sys


def dossier_base():
    """Dossier où se trouvent le programme (ou l'exécutable PyInstaller)."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def _db():
    """Renvoie le module database, après avoir initialisé la base (une seule fois)."""
    import database
    database.initialiser_db()
    return database


# ---------------------------------------------------------------- chargement

def charger_membres():
    """Renvoie un dictionnaire {id: {nom, prenom, age, telephone}}."""
    with _db().obtenir_connexion() as conn:
        lignes = conn.execute("SELECT id, nom, prenom, age, telephone FROM membres ORDER BY id").fetchall()
    return {
        l["id"]: {"nom": l["nom"], "prenom": l["prenom"], "age": l["age"], "telephone": l["telephone"]}
        for l in lignes
    }


def charger_activites():
    """Renvoie un dictionnaire {code: {nom_act, tarif_mensuel, capacite}}."""
    with _db().obtenir_connexion() as conn:
        lignes = conn.execute(
            "SELECT code_act, nom_act, tarif_mensuel, capacite FROM activites ORDER BY code_act"
        ).fetchall()
    return {
        l["code_act"]: {
            "nom_act": l["nom_act"],
            "tarif_mensuel": float(l["tarif_mensuel"]),
            "capacite": l["capacite"],
        }
        for l in lignes
    }


def charger_inscriptions():
    """Renvoie une liste de dictionnaires {id_membre, code_act, date_inscription}."""
    with _db().obtenir_connexion() as conn:
        lignes = conn.execute(
            "SELECT id_membre, code_act, date_inscription FROM inscriptions ORDER BY id"
        ).fetchall()
    return [dict(l) for l in lignes]


# --------------------------------------------------------------- sauvegarde

def _supprimer_absents(conn, table, colonne, valeurs):
    """Supprime de la table les lignes dont la clé n'est plus dans `valeurs`."""
    if valeurs:
        marques = ",".join("?" * len(valeurs))
        conn.execute(f"DELETE FROM {table} WHERE {colonne} NOT IN ({marques})", list(valeurs))
    else:
        conn.execute(f"DELETE FROM {table}")


def sauvegarder_tout(membres, activites, inscriptions):
    """Synchronise la base avec les données en mémoire, en une seule transaction."""
    with _db().obtenir_connexion() as conn:
        for id_membre, m in membres.items():
            conn.execute(
                """
                INSERT INTO membres (id, nom, prenom, age, telephone)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    nom = excluded.nom, prenom = excluded.prenom,
                    age = excluded.age, telephone = excluded.telephone
                """,
                (id_membre, m["nom"], m["prenom"], m["age"], m["telephone"]),
            )
        _supprimer_absents(conn, "membres", "id", membres)

        for code, a in activites.items():
            conn.execute(
                """
                INSERT INTO activites (code_act, nom_act, tarif_mensuel, capacite)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(code_act) DO UPDATE SET
                    nom_act = excluded.nom_act, tarif_mensuel = excluded.tarif_mensuel,
                    capacite = excluded.capacite
                """,
                (code, a["nom_act"], a["tarif_mensuel"], a["capacite"]),
            )
        _supprimer_absents(conn, "activites", "code_act", activites)

        # Inscriptions : on remplace tout (aucune autre table n'en dépend)
        conn.execute("DELETE FROM inscriptions")
        conn.executemany(
            "INSERT INTO inscriptions (id_membre, code_act, date_inscription) VALUES (?, ?, ?)",
            [(i["id_membre"], i["code_act"], i["date_inscription"]) for i in inscriptions],
        )