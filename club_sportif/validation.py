"""Fonctions de saisie sécurisée.

Chaque fonction redemande la valeur tant qu'elle n'est pas valide,
ce qui évite que le programme plante sur une erreur de saisie.
"""


def saisir_texte(message):
    """Demande un texte non vide, sans point-virgule (réservé au format des fichiers)."""
    while True:
        valeur = input(message).strip()
        if valeur == "":
            print("Erreur : ce champ ne peut pas être vide.")
        elif ";" in valeur:
            print("Erreur : le caractère ';' est interdit.")
        else:
            return valeur


def saisir_entier(message, minimum=None, maximum=None):
    """Demande un nombre entier, éventuellement compris entre minimum et maximum."""
    while True:
        texte = input(message).strip()
        try:
            valeur = int(texte)
        except ValueError:
            print("Erreur : veuillez saisir un nombre entier.")
            continue
        if minimum is not None and valeur < minimum:
            print(f"Erreur : la valeur doit être supérieure ou égale à {minimum}.")
        elif maximum is not None and valeur > maximum:
            print(f"Erreur : la valeur doit être inférieure ou égale à {maximum}.")
        else:
            return valeur


def saisir_nombre_positif(message):
    """Demande un nombre décimal strictement positif (la virgule est acceptée)."""
    while True:
        texte = input(message).strip().replace(",", ".")
        try:
            valeur = float(texte)
        except ValueError:
            print("Erreur : veuillez saisir un nombre (exemple : 45.5).")
            continue
        if valeur <= 0:
            print("Erreur : le nombre doit être strictement positif.")
        else:
            return valeur


def saisir_telephone(message):
    """Demande un numéro de téléphone de 8 chiffres."""
    while True:
        valeur = input(message).strip().replace(" ", "")
        if valeur.isdigit() and len(valeur) == 8:
            return valeur
        print("Erreur : le téléphone doit contenir exactement 8 chiffres.")


def saisir_code_activite(message):
    """Demande un code d'activité de 2 à 6 caractères (lettres ou chiffres), mis en majuscules."""
    while True:
        valeur = input(message).strip().upper()
        if valeur.isalnum() and 2 <= len(valeur) <= 6:
            return valeur
        print("Erreur : le code doit contenir de 2 à 6 lettres ou chiffres (exemple : NAT).")


def confirmer(message):
    """Pose une question oui/non et renvoie True pour oui, False pour non."""
    while True:
        reponse = input(message + " (o/n) : ").strip().lower()
        if reponse in ("o", "oui"):
            return True
        if reponse in ("n", "non"):
            return False
        print("Erreur : répondez par 'o' ou 'n'.")
