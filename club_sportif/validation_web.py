"""Validation des données reçues par le backend web.

Même règles de gestion que validation.py (version console), mais ici
les fonctions ne font pas input() : elles reçoivent un dictionnaire
(JSON envoyé par le frontend) et renvoient (succès, résultat ou message d'erreur).
"""


def _texte_valide(valeur):
    """Un texte est valide s'il n'est pas vide et ne contient pas de point-virgule."""
    return valeur != "" and ";" not in valeur


def valider_membre(donnees):
    """Vérifie les champs d'un membre. Renvoie (True, (nom, prenom, age, telephone)) ou (False, message)."""
    nom = str(donnees.get("nom", "")).strip()
    prenom = str(donnees.get("prenom", "")).strip()
    telephone = str(donnees.get("telephone", "")).replace(" ", "")

    if not _texte_valide(nom):
        return False, "Le nom est obligatoire (le caractère ';' est interdit)."
    if not _texte_valide(prenom):
        return False, "Le prénom est obligatoire (le caractère ';' est interdit)."
    try:
        age = int(donnees.get("age"))
    except (TypeError, ValueError):
        return False, "L'âge doit être un nombre entier."
    if age < 5 or age > 100:
        return False, "L'âge doit être compris entre 5 et 100."
    if not (telephone.isascii() and telephone.isdigit() and len(telephone) == 8):
        return False, "Le téléphone doit contenir exactement 8 chiffres."
    return True, (nom, prenom, age, telephone)


def valider_activite(donnees, avec_code=True):
    """Vérifie les champs d'une activité.

    Renvoie (True, (code, nom, tarif, capacite)) ou (False, message).
    Si avec_code est False (modification), le code renvoyé est None.
    """
    code = None
    if avec_code:
        code = str(donnees.get("code_act", "")).strip().upper()
        if not (code.isascii() and code.isalnum() and 2 <= len(code) <= 6):
            return False, "Le code doit contenir de 2 à 6 lettres ou chiffres (exemple : NAT)."

    nom = str(donnees.get("nom_act", "")).strip()
    if not _texte_valide(nom):
        return False, "Le nom de l'activité est obligatoire (le caractère ';' est interdit)."
    try:
        tarif = float(str(donnees.get("tarif_mensuel")).replace(",", "."))
    except (TypeError, ValueError):
        return False, "Le tarif doit être un nombre (exemple : 45.5)."
    if tarif <= 0:
        return False, "Le tarif doit être strictement positif."
    try:
        capacite = int(donnees.get("capacite"))
    except (TypeError, ValueError):
        return False, "La capacité doit être un nombre entier."
    if capacite < 1:
        return False, "La capacité doit être au moins 1."
    return True, (code, nom, tarif, capacite)
