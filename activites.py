"""Gestion des activités.

Les activités sont stockées dans un dictionnaire :
    {code_act: {"nom_act": ..., "tarif_mensuel": ..., "capacite": ...}}
"""

from inscriptions import nombre_inscrits


def ajouter_activite(activites, code_act, nom_act, tarif_mensuel, capacite):
    """Ajoute une activité. Renvoie False si le code existe déjà."""
    if code_act in activites:
        return False
    activites[code_act] = {
        "nom_act": nom_act,
        "tarif_mensuel": tarif_mensuel,
        "capacite": capacite,
    }
    return True


def modifier_activite(activites, inscriptions, code_act, nom_act, tarif_mensuel, capacite):
    """Modifie une activité. Renvoie un tuple (succès, message).

    La capacité ne peut pas être inférieure au nombre d'inscrits actuel.
    """
    if code_act not in activites:
        return False, "Cette activité n'existe pas."
    inscrits = nombre_inscrits(inscriptions, code_act)
    if capacite < inscrits:
        return False, f"Capacité trop faible : {inscrits} membres sont déjà inscrits."
    activites[code_act] = {
        "nom_act": nom_act,
        "tarif_mensuel": tarif_mensuel,
        "capacite": capacite,
    }
    return True, "Activité modifiée."


def supprimer_activite(activites, inscriptions, code_act):
    """Supprime une activité ET ses inscriptions. Renvoie False si elle n'existe pas."""
    if code_act not in activites:
        return False
    del activites[code_act]
    inscriptions[:] = [i for i in inscriptions if i["code_act"] != code_act]
    return True


def lister_activites(activites, inscriptions):
    """Renvoie une liste de tuples (code, nom, tarif, capacité, places restantes)."""
    lignes = []
    for code in sorted(activites):
        a = activites[code]
        places_restantes = a["capacite"] - nombre_inscrits(inscriptions, code)
        lignes.append((code, a["nom_act"], a["tarif_mensuel"], a["capacite"], places_restantes))
    return lignes
