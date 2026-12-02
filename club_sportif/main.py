"""Gestion des inscriptions à un club sportif - programme principal.

Ce fichier contient les menus et l'affichage. La logique de traitement
se trouve dans les autres modules (membres, activites, inscriptions, ...).
Lancer le programme : python main.py
"""

import stockage as sto
import membres as mb
import activites as ac
import inscriptions as ins
import statistiques as st
import exports as ex
from validation import (
    saisir_texte,
    saisir_entier,
    saisir_nombre_positif,
    saisir_telephone,
    saisir_code_activite,
    confirmer,
)


# ================================================================ affichage

def afficher_menu(titre, options):
    """Affiche un menu numéroté et renvoie le choix saisi."""
    print(f"\n=== {titre} ===")
    for numero, texte in options:
        print(f"{numero}. {texte}")
    return input("Votre choix : ").strip()


def afficher_membres(liste):
    """Affiche un tableau de membres. liste = [(id, informations), ...]."""
    if not liste:
        print("Aucun membre à afficher.")
        return
    print(f"\n{'ID':<5}{'Nom':<16}{'Prénom':<16}{'Âge':<6}{'Téléphone':<10}")
    print("-" * 53)
    for id_membre, m in liste:
        print(f"{id_membre:<5}{m['nom']:<16}{m['prenom']:<16}{m['age']:<6}{m['telephone']:<10}")


def afficher_activites(lignes):
    """Affiche un tableau d'activités. lignes = [(code, nom, tarif, capacité, places restantes), ...]."""
    if not lignes:
        print("Aucune activité à afficher.")
        return
    print(f"\n{'Code':<8}{'Nom':<18}{'Tarif/mois':<13}{'Capacité':<10}{'Places libres':<13}")
    print("-" * 62)
    for code, nom, tarif, capacite, restantes in lignes:
        print(f"{code:<8}{nom:<18}{tarif:<13.2f}{capacite:<10}{restantes:<13}")


def sauvegarder(membres, activites, inscriptions):
    """Sauvegarde les trois fichiers."""
    sto.sauvegarder_tout(membres, activites, inscriptions)


# ============================================================ menu membres

def saisir_infos_membre():
    """Demande les informations d'un membre et les renvoie."""
    nom = saisir_texte("Nom : ")
    prenom = saisir_texte("Prénom : ")
    age = saisir_entier("Âge (5 à 100) : ", 5, 100)
    telephone = saisir_telephone("Téléphone (8 chiffres) : ")
    return nom, prenom, age, telephone


def action_ajouter_membre(membres, activites, inscriptions):
    nom, prenom, age, telephone = saisir_infos_membre()
    id_membre = mb.ajouter_membre(membres, nom, prenom, age, telephone)
    sauvegarder(membres, activites, inscriptions)
    print(f"Membre ajouté avec l'identifiant {id_membre}.")


def action_modifier_membre(membres, activites, inscriptions):
    id_membre = saisir_entier("Identifiant du membre à modifier : ", 1)
    if id_membre not in membres:
        print("Aucun membre avec cet identifiant.")
        return
    afficher_membres(mb.rechercher_par_identifiant(membres, id_membre))
    print("Saisissez les nouvelles informations :")
    nom, prenom, age, telephone = saisir_infos_membre()
    mb.modifier_membre(membres, id_membre, nom, prenom, age, telephone)
    sauvegarder(membres, activites, inscriptions)
    print("Membre modifié.")


def action_supprimer_membre(membres, activites, inscriptions):
    id_membre = saisir_entier("Identifiant du membre à supprimer : ", 1)
    if id_membre not in membres:
        print("Aucun membre avec cet identifiant.")
        return
    afficher_membres(mb.rechercher_par_identifiant(membres, id_membre))
    if confirmer("Supprimer ce membre et toutes ses inscriptions ?"):
        mb.supprimer_membre(membres, inscriptions, id_membre)
        sauvegarder(membres, activites, inscriptions)
        print("Membre supprimé.")
    else:
        print("Suppression annulée.")


def action_rechercher_membre(membres):
    print("1. Par identifiant")
    print("2. Par nom (ou prénom)")
    choix = input("Votre choix : ").strip()
    if choix == "1":
        id_membre = saisir_entier("Identifiant : ", 1)
        afficher_membres(mb.rechercher_par_identifiant(membres, id_membre))
    elif choix == "2":
        texte = saisir_texte("Nom à rechercher : ")
        afficher_membres(mb.rechercher_par_nom(membres, texte))
    else:
        print("Choix invalide.")


def menu_membres(membres, activites, inscriptions):
    options = [
        ("1", "Ajouter un membre"),
        ("2", "Modifier un membre"),
        ("3", "Supprimer un membre"),
        ("4", "Rechercher un membre"),
        ("5", "Liste des membres triée par âge"),
        ("6", "Liste complète des membres"),
        ("0", "Retour"),
    ]
    while True:
        choix = afficher_menu("GESTION DES MEMBRES", options)
        if choix == "1":
            action_ajouter_membre(membres, activites, inscriptions)
        elif choix == "2":
            action_modifier_membre(membres, activites, inscriptions)
        elif choix == "3":
            action_supprimer_membre(membres, activites, inscriptions)
        elif choix == "4":
            action_rechercher_membre(membres)
        elif choix == "5":
            afficher_membres(mb.liste_triee_par_age(membres))
        elif choix == "6":
            afficher_membres(mb.liste_par_identifiant(membres))
        elif choix == "0":
            return
        else:
            print("Choix invalide.")


# ========================================================== menu activités

def saisir_infos_activite():
    """Demande le nom, le tarif et la capacité d'une activité."""
    nom = saisir_texte("Nom de l'activité : ")
    tarif = saisir_nombre_positif("Tarif mensuel : ")
    capacite = saisir_entier("Capacité (nombre de places) : ", 1)
    return nom, tarif, capacite


def action_ajouter_activite(membres, activites, inscriptions):
    code = saisir_code_activite("Code de l'activité (ex : NAT) : ")
    if code in activites:
        print("Ce code existe déjà.")
        return
    nom, tarif, capacite = saisir_infos_activite()
    ac.ajouter_activite(activites, code, nom, tarif, capacite)
    sauvegarder(membres, activites, inscriptions)
    print("Activité ajoutée.")


def action_modifier_activite(membres, activites, inscriptions):
    code = saisir_code_activite("Code de l'activité à modifier : ")
    if code not in activites:
        print("Aucune activité avec ce code.")
        return
    nom, tarif, capacite = saisir_infos_activite()
    succes, message = ac.modifier_activite(activites, inscriptions, code, nom, tarif, capacite)
    if succes:
        sauvegarder(membres, activites, inscriptions)
    print(message)


def action_supprimer_activite(membres, activites, inscriptions):
    code = saisir_code_activite("Code de l'activité à supprimer : ")
    if code not in activites:
        print("Aucune activité avec ce code.")
        return
    if confirmer("Supprimer cette activité et toutes ses inscriptions ?"):
        ac.supprimer_activite(activites, inscriptions, code)
        sauvegarder(membres, activites, inscriptions)
        print("Activité supprimée.")
    else:
        print("Suppression annulée.")


def menu_activites(membres, activites, inscriptions):
    options = [
        ("1", "Ajouter une activité"),
        ("2", "Modifier une activité"),
        ("3", "Supprimer une activité"),
        ("4", "Afficher les activités et les tarifs"),
        ("0", "Retour"),
    ]
    while True:
        choix = afficher_menu("GESTION DES ACTIVITÉS", options)
        if choix == "1":
            action_ajouter_activite(membres, activites, inscriptions)
        elif choix == "2":
            action_modifier_activite(membres, activites, inscriptions)
        elif choix == "3":
            action_supprimer_activite(membres, activites, inscriptions)
        elif choix == "4":
            afficher_activites(ac.lister_activites(activites, inscriptions))
        elif choix == "0":
            return
        else:
            print("Choix invalide.")


# ======================================================= menu inscriptions

def action_inscrire(membres, activites, inscriptions):
    afficher_activites(ac.lister_activites(activites, inscriptions))
    id_membre = saisir_entier("Identifiant du membre : ", 1)
    code = saisir_code_activite("Code de l'activité : ")
    succes, message = ins.inscrire_membre(membres, activites, inscriptions, id_membre, code)
    if succes:
        sauvegarder(membres, activites, inscriptions)
    print(message)


def action_annuler(membres, activites, inscriptions):
    id_membre = saisir_entier("Identifiant du membre : ", 1)
    code = saisir_code_activite("Code de l'activité : ")
    if not ins.est_inscrit(inscriptions, id_membre, code):
        print("Cette inscription n'existe pas.")
    elif confirmer("Annuler cette inscription ?"):
        ins.annuler_inscription(inscriptions, id_membre, code)
        sauvegarder(membres, activites, inscriptions)
        print("Inscription annulée.")
    else:
        print("Annulation abandonnée.")


def action_inscrits_activite(membres, activites, inscriptions):
    code = saisir_code_activite("Code de l'activité : ")
    if code not in activites:
        print("Aucune activité avec ce code.")
        return
    inscrits = ins.inscrits_activite(membres, inscriptions, code)
    print(f"\nInscrits à {activites[code]['nom_act']} ({len(inscrits)}/{activites[code]['capacite']}) :")
    if not inscrits:
        print("Aucun inscrit.")
    for id_membre, nom, prenom, date_inscription in inscrits:
        print(f"  {id_membre:<5}{nom:<16}{prenom:<16}inscrit le {date_inscription}")


def action_activites_membre(membres, activites, inscriptions):
    id_membre = saisir_entier("Identifiant du membre : ", 1)
    if id_membre not in membres:
        print("Aucun membre avec cet identifiant.")
        return
    liste = ins.activites_du_membre(activites, inscriptions, id_membre)
    if not liste:
        print("Ce membre n'est inscrit à aucune activité.")
    for code, nom, date_inscription in liste:
        print(f"  {code:<8}{nom:<18}inscrit le {date_inscription}")


def menu_inscriptions(membres, activites, inscriptions):
    options = [
        ("1", "Inscrire un membre à une activité"),
        ("2", "Annuler une inscription"),
        ("3", "Afficher les inscrits d'une activité"),
        ("4", "Afficher les activités d'un membre"),
        ("0", "Retour"),
    ]
    while True:
        choix = afficher_menu("GESTION DES INSCRIPTIONS", options)
        if choix == "1":
            action_inscrire(membres, activites, inscriptions)
        elif choix == "2":
            action_annuler(membres, activites, inscriptions)
        elif choix == "3":
            action_inscrits_activite(membres, activites, inscriptions)
        elif choix == "4":
            action_activites_membre(membres, activites, inscriptions)
        elif choix == "0":
            return
        else:
            print("Choix invalide.")


# ============================================================ statistiques

def afficher_statistiques(membres, activites, inscriptions):
    print("\n=== STATISTIQUES ===")
    print(f"Nombre total de membres : {st.nombre_membres(membres)}")

    gagnantes, maximum = st.activites_les_plus_populaires(activites, inscriptions)
    if not gagnantes:
        print("Activité la plus populaire : aucune inscription pour le moment.")
    else:
        noms = ", ".join(activites[code]["nom_act"] for code in gagnantes)
        print(f"Activité la plus populaire : {noms} ({maximum} inscrit(s))")

    compteurs = st.inscrits_par_activite(activites, inscriptions)
    if compteurs:
        print("\nInscrits par activité :")
        for code, nombre in compteurs.items():
            capacite = activites[code]["capacite"]
            taux = nombre * 100 / capacite
            print(f"  {code:<8}{activites[code]['nom_act']:<18}{nombre}/{capacite}  ({taux:.0f} %)")


# ================================================================ exports

def exporter_liste(nom_base, titre, entetes, lignes):
    """Demande le format (CSV ou PDF) puis crée le fichier."""
    print("1. CSV")
    print("2. PDF")
    choix = input("Format : ").strip()
    try:
        if choix == "1":
            chemin = ex.exporter_csv(nom_base, entetes, lignes)
        elif choix == "2":
            chemin = ex.exporter_pdf(nom_base, titre, entetes, lignes)
        else:
            print("Choix invalide.")
            return
        print(f"Fichier créé : {chemin}")
    except ImportError:
        print("L'export PDF nécessite fpdf2. Installez-le avec : pip install fpdf2")
    except OSError as erreur:
        print(f"Impossible de créer le fichier : {erreur}")


def menu_exports(membres, activites, inscriptions):
    options = [
        ("1", "Exporter la liste des membres"),
        ("2", "Exporter la liste des activités"),
        ("3", "Exporter les inscrits d'une activité"),
        ("0", "Retour"),
    ]
    while True:
        choix = afficher_menu("EXPORTS", options)
        if choix == "1":
            lignes = [(i, m["nom"], m["prenom"], m["age"], m["telephone"])
                      for i, m in mb.liste_par_identifiant(membres)]
            exporter_liste("membres", "Liste des membres",
                           ["ID", "Nom", "Prénom", "Âge", "Téléphone"], lignes)
        elif choix == "2":
            lignes = [(code, nom, tarif, capacite, capacite - restantes)
                      for code, nom, tarif, capacite, restantes in ac.lister_activites(activites, inscriptions)]
            exporter_liste("activites", "Liste des activités",
                           ["Code", "Nom", "Tarif mensuel", "Capacité", "Inscrits"], lignes)
        elif choix == "3":
            code = saisir_code_activite("Code de l'activité : ")
            if code not in activites:
                print("Aucune activité avec ce code.")
                continue
            lignes = ins.inscrits_activite(membres, inscriptions, code)
            exporter_liste(f"inscrits_{code}", f"Inscrits - {activites[code]['nom_act']}",
                           ["ID", "Nom", "Prénom", "Date d'inscription"], lignes)
        elif choix == "0":
            return
        else:
            print("Choix invalide.")


# ================================================================== main

def main():
    """Charge les données puis affiche le menu principal."""
    membres = sto.charger_membres()
    activites = sto.charger_activites()
    inscriptions = sto.charger_inscriptions()

    options = [
        ("1", "Gestion des membres"),
        ("2", "Gestion des activités"),
        ("3", "Gestion des inscriptions"),
        ("4", "Statistiques"),
        ("5", "Exports (CSV / PDF)"),
        ("0", "Quitter"),
    ]
    print("Bienvenue dans la gestion du club sportif.")
    while True:
        choix = afficher_menu("MENU PRINCIPAL", options)
        if choix == "1":
            menu_membres(membres, activites, inscriptions)
        elif choix == "2":
            menu_activites(membres, activites, inscriptions)
        elif choix == "3":
            menu_inscriptions(membres, activites, inscriptions)
        elif choix == "4":
            afficher_statistiques(membres, activites, inscriptions)
        elif choix == "5":
            menu_exports(membres, activites, inscriptions)
        elif choix == "0":
            sauvegarder(membres, activites, inscriptions)
            print("Données sauvegardées. Au revoir !")
            break
        else:
            print("Choix invalide.")


if __name__ == "__main__":
    main()
