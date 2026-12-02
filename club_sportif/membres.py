"""Gestion des membres.

Les membres sont stockés dans un dictionnaire :
    {id_membre: {"nom": ..., "prenom": ..., "age": ..., "telephone": ...}}
"""


def nouvel_identifiant(membres):
    """Renvoie le prochain identifiant libre (plus grand identifiant + 1)."""
    if not membres:
        return 1
    return max(membres) + 1


def ajouter_membre(membres, nom, prenom, age, telephone):
    """Ajoute un membre et renvoie son identifiant."""
    id_membre = nouvel_identifiant(membres)
    membres[id_membre] = {
        "nom": nom,
        "prenom": prenom,
        "age": age,
        "telephone": telephone,
    }
    return id_membre


def modifier_membre(membres, id_membre, nom, prenom, age, telephone):
    """Modifie un membre existant. Renvoie False si l'identifiant n'existe pas."""
    if id_membre not in membres:
        return False
    membres[id_membre] = {
        "nom": nom,
        "prenom": prenom,
        "age": age,
        "telephone": telephone,
    }
    return True


def supprimer_membre(membres, inscriptions, id_membre):
    """Supprime un membre ET ses inscriptions. Renvoie False si le membre n'existe pas."""
    if id_membre not in membres:
        return False
    del membres[id_membre]
    # On garde uniquement les inscriptions des autres membres
    inscriptions[:] = [i for i in inscriptions if i["id_membre"] != id_membre]
    return True


def rechercher_par_identifiant(membres, id_membre):
    """Renvoie une liste de 0 ou 1 élément (id, informations)."""
    if id_membre in membres:
        return [(id_membre, membres[id_membre])]
    return []


def rechercher_par_nom(membres, texte):
    """Renvoie les membres dont le nom ou le prénom contient le texte (sans tenir compte des majuscules)."""
    texte = texte.lower()
    resultats = []
    for id_membre, m in membres.items():
        if texte in m["nom"].lower() or texte in m["prenom"].lower():
            resultats.append((id_membre, m))
    return resultats


def liste_triee_par_age(membres):
    """Renvoie la liste des membres triée par âge croissant."""
    # key indique le critère de tri : ici l'âge de chaque membre
    return sorted(membres.items(), key=lambda element: element[1]["age"])


def liste_par_identifiant(membres):
    """Renvoie la liste des membres triée par identifiant."""
    return sorted(membres.items())
