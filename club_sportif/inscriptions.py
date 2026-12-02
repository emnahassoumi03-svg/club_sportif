"""Gestion des inscriptions.

Les inscriptions sont stockées dans une liste de dictionnaires :
    [{"id_membre": ..., "code_act": ..., "date_inscription": "jj/mm/aaaa"}, ...]
"""

from datetime import date


def nombre_inscrits(inscriptions, code_act):
    """Compte le nombre de membres inscrits à une activité."""
    compteur = 0
    for inscription in inscriptions:
        if inscription["code_act"] == code_act:
            compteur += 1
    return compteur


def est_inscrit(inscriptions, id_membre, code_act):
    """Renvoie True si le membre est déjà inscrit à l'activité."""
    for inscription in inscriptions:
        if inscription["id_membre"] == id_membre and inscription["code_act"] == code_act:
            return True
    return False


def inscrire_membre(membres, activites, inscriptions, id_membre, code_act):
    """Inscrit un membre à une activité après vérification des règles.

    Renvoie un tuple (succès, message).
    """
    if id_membre not in membres:
        return False, "Ce membre n'existe pas."
    if code_act not in activites:
        return False, "Cette activité n'existe pas."
    if est_inscrit(inscriptions, id_membre, code_act):
        return False, "Ce membre est déjà inscrit à cette activité."
    if nombre_inscrits(inscriptions, code_act) >= activites[code_act]["capacite"]:
        return False, "Plus de places disponibles dans cette activité."

    inscriptions.append({
        "id_membre": id_membre,
        "code_act": code_act,
        "date_inscription": date.today().strftime("%d/%m/%Y"),
    })
    return True, "Inscription enregistrée."


def annuler_inscription(inscriptions, id_membre, code_act):
    """Supprime une inscription. Renvoie False si elle n'existe pas."""
    for inscription in inscriptions:
        if inscription["id_membre"] == id_membre and inscription["code_act"] == code_act:
            inscriptions.remove(inscription)
            return True
    return False


def inscrits_activite(membres, inscriptions, code_act):
    """Renvoie la liste des inscrits d'une activité : (id, nom, prénom, date d'inscription)."""
    resultat = []
    for inscription in inscriptions:
        if inscription["code_act"] == code_act:
            id_membre = inscription["id_membre"]
            m = membres[id_membre]
            resultat.append((id_membre, m["nom"], m["prenom"], inscription["date_inscription"]))
    return resultat


def activites_du_membre(activites, inscriptions, id_membre):
    """Renvoie les activités d'un membre : (code, nom de l'activité, date d'inscription)."""
    resultat = []
    for inscription in inscriptions:
        if inscription["id_membre"] == id_membre:
            code = inscription["code_act"]
            resultat.append((code, activites[code]["nom_act"], inscription["date_inscription"]))
    return resultat
