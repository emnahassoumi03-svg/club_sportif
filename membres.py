import re
import sqlite3
from werkzeug.security import check_password_hash, generate_password_hash
from stockage import get_connection

VALID_ROLES = {"membre", "admin"}
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def normaliser_role(role: str | None) -> str:
    val = (role or "membre").strip().lower()
    if val in {"coach", "administrateur", "admin"}:
        return "admin"
    return "membre"


def authentifier_membre(
    email: str, password: str, role_attendu: str | None = None
) -> tuple[bool, str, dict | None]:
    email_clean = (email or "").strip().lower()
    password_raw = password or ""

    if not email_clean or not password_raw:
        return False, "Veuillez saisir votre adresse e-mail et votre mot de passe.", None

    with get_connection() as conn:
        user = conn.execute(
            "SELECT id, nom, email, password_hash, role, statut FROM membres WHERE LOWER(email) = ?",
            (email_clean,),
        ).fetchone()

    if not user or not check_password_hash(user["password_hash"], password_raw):
        return False, "E-mail ou mot de passe incorrect.", None

    if (user["statut"] or "Actif").lower() != "actif":
        return False, "Ce compte est actuellement inactif.", None

    role_db = normaliser_role(user["role"])
    if role_attendu and normaliser_role(role_attendu) != role_db:
        return False, f"Ce compte est enregistré sous le rôle '{role_db}'. Changez le profil d'accès.", None

    return True, f"Bienvenue {user['nom']} !", {
        "id": user["id"],
        "nom": user["nom"],
        "email": user["email"],
        "role": role_db,
        "statut": user["statut"],
    }


def creer_compte(
    nom: str, email: str, password: str, role: str = "membre"
) -> tuple[bool, str, dict | None]:
    nom_clean = (nom or "").strip()
    email_clean = (email or "").strip().lower()
    password_raw = password or ""
    role_final = normaliser_role(role)

    if len(nom_clean) < 2:
        return False, "Veuillez saisir un nom complet valide.", None

    if not EMAIL_RE.match(email_clean):
        return False, "Veuillez saisir une adresse e-mail valide.", None

    if not password_raw:
        return False, "Veuillez saisir un mot de passe.", None

    pw_hash = generate_password_hash(password_raw)
    try:
        with get_connection() as conn:
            cur = conn.execute(
                "INSERT INTO membres (nom, email, password_hash, role, statut) VALUES (?, ?, ?, ?, 'Actif')",
                (nom_clean, email_clean, pw_hash, role_final),
            )
            user_id = cur.lastrowid
    except sqlite3.IntegrityError:
        return False, "Un compte existe déjà avec cet e-mail.", None

    return True, f"Compte créé avec succès ({role_final}).", {
        "id": user_id,
        "nom": nom_clean,
        "email": email_clean,
        "role": role_final,
        "statut": "Actif",
    }


def ajouter_membre_admin(nom: str, email: str, role: str = "membre") -> tuple[bool, str]:
    nom_clean = (nom or "").strip()
    email_clean = (email or "").strip().lower()
    role_final = normaliser_role(role)

    if not nom_clean or not email_clean:
        return False, "Nom et adresse e-mail obligatoires."

    if not EMAIL_RE.match(email_clean):
        return False, "Adresse e-mail invalide."

    default_hash = generate_password_hash("SportClub2026!")
    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO membres (nom, email, password_hash, role, statut) VALUES (?, ?, ?, ?, 'Actif')",
                (nom_clean, email_clean, default_hash, role_final),
            )
    except sqlite3.IntegrityError:
        return False, "Cet e-mail est déjà utilisé."

    return True, f"Membre ajouté avec le rôle '{role_final}'."


def lister_membres() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, nom, email, role, statut FROM membres ORDER BY id DESC"
        ).fetchall()
    return [dict(r) for r in rows]


def compter_membres_actifs() -> int:
    with get_connection() as conn:
        count = conn.execute(
            "SELECT COUNT(*) FROM membres WHERE role = 'membre' AND statut = 'Actif'"
        ).fetchone()[0]
    return int(count)