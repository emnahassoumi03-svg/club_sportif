"""Diagnostic et réparation du compte administrateur.

Utilisation (dans le dossier qui contient app.py) :
    py reset_admin.py
"""

import os

import database as db
from werkzeug.security import generate_password_hash

EMAIL = "admin@club.tn"
MOT_DE_PASSE = "Admin1234!"

print("Dossier :", os.getcwd())
print("Base utilisee :", db.chemin_db())
db.initialiser_db()

print("\nComptes existants :")
for u in db.tous("SELECT id, nom, email, role FROM utilisateurs"):
    print("  ", u)

if db.un("SELECT id FROM utilisateurs WHERE email = ?", (EMAIL,)):
    db.executer(
        "UPDATE utilisateurs SET mot_de_passe_hash = ?, role = 'admin' WHERE email = ?",
        (generate_password_hash(MOT_DE_PASSE), EMAIL),
    )
    print(f"\nMot de passe de {EMAIL} reinitialise.")
else:
    db.inserer(
        "INSERT INTO utilisateurs (nom, email, mot_de_passe_hash, role) VALUES (?, ?, ?, 'admin')",
        ("Administrateur", EMAIL, generate_password_hash(MOT_DE_PASSE)),
    )
    print(f"\nCompte {EMAIL} cree.")

print("\nConnectez-vous avec :")
print("  E-mail       :", EMAIL)
print("  Mot de passe :", MOT_DE_PASSE)
