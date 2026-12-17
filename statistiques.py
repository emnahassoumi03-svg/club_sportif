"""Calculs statistiques."""


def nombre_membres(membres):
    """Renvoie le nombre total de membres."""
    return len(membres)


def inscrits_par_activite(activites, inscriptions):
    """Renvoie un dictionnaire {code_act: nombre d'inscrits}."""
    compteurs = {code: 0 for code in activites}
    for inscription in inscriptions:
        if inscription["code_act"] in compteurs:
            compteurs[inscription["code_act"]] += 1
    return compteurs


def activites_les_plus_populaires(activites, inscriptions):
    """Renvoie (liste des codes, nombre d'inscrits) de l'activité la plus populaire.

    En cas d'égalité, toutes les activités à égalité sont renvoyées.
    S'il n'y a aucune inscription, la liste est vide.
    """
    compteurs = inscrits_par_activite(activites, inscriptions)
    if not compteurs:
        return [], 0
    maximum = max(compteurs.values())
    if maximum == 0:
        return [], 0
    gagnantes = [code for code, nombre in compteurs.items() if nombre == maximum]
    return gagnantes, maximum
