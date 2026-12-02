"""Backend web du club sportif (Flask).

Le backend ne contient AUCUN affichage : il reçoit des requêtes HTTP du
frontend (HTML/CSS/JS), utilise les modules de traitement existants
(membres.py, activites.py, ...) et répond en JSON.

Lancer : py -V:3.15 app.py   (le navigateur s'ouvre sur http://127.0.0.1:5000)
"""

from functools import wraps
import os
import secrets
import threading
import webbrowser

from flask import Flask, jsonify, request, send_file, send_from_directory, session
from werkzeug.security import check_password_hash, generate_password_hash

import activites as ac
import database as db
import exports as ex
import inscriptions as ins
import membres as mb
import statistiques as st
import stockage as sto
import validation_web as vw

DOSSIER_STATIC = os.path.join(sto.dossier_base(), "static")
app = Flask(__name__, static_folder=DOSSIER_STATIC, static_url_path="")
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)

# Les données sont chargées une seule fois au démarrage, puis gardées en mémoire
membres = sto.charger_membres()
activites = sto.charger_activites()
inscriptions = sto.charger_inscriptions()


def sauvegarder():
    """Écrit les données vers SQLite après chaque modification."""
    sto.sauvegarder_tout(membres, activites, inscriptions)


def erreur(message, code=400):
    """Réponse d'erreur au format JSON."""
    return jsonify({"erreur": message}), code


def donnees_json():
    """Récupère le JSON envoyé par le frontend (dictionnaire vide si invalide)."""
    return request.get_json(silent=True) or {}


def utilisateur_connecte():
    """Renvoie les informations de l'utilisateur connecté ou None."""
    uid = session.get("user_id")
    if not uid:
        return None
    return db.un(
        "SELECT id, nom, email, role, id_membre FROM utilisateurs WHERE id = ?",
        (uid,),
    )


def connexion_requise(fn):
    """Exige une session authentifiée."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not utilisateur_connecte():
            return erreur("Connexion requise.", 401)
        return fn(*args, **kwargs)
    return wrapper


def admin_requis(fn):
    """Exige le rôle administrateur pour les opérations de modification."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        u = utilisateur_connecte()
        if not u:
            return erreur("Connexion requise.", 401)
        if u["role"] != "admin":
            return erreur("Accès réservé à l'administrateur.", 403)
        return fn(*args, **kwargs)
    return wrapper


# ------------------------------------------------------------------ page

@app.get("/")
def accueil():
    return send_from_directory(DOSSIER_STATIC, "index.html")


@app.get("/tarifs")
def page_tarifs():
    return send_from_directory(DOSSIER_STATIC, "tarifs.html")


@app.get("/planning")
def page_planning():
    return send_from_directory(DOSSIER_STATIC, "planning.html")


@app.get("/gestion")
def page_gestion():
    return send_from_directory(DOSSIER_STATIC, "gestion.html")


# -------------------------------------------------------- authentification

@app.get("/api/auth/me")
def api_auth_me():
    return jsonify({"utilisateur": utilisateur_connecte()})


@app.post("/api/auth/register")
def api_auth_register():
    data = donnees_json()
    nom = str(data.get("nom", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    mdp = str(data.get("mot_de_passe", ""))

    if len(nom) < 2:
        return erreur("Le nom doit contenir au moins 2 caractères.")
    if "@" not in email or "." not in email:
        return erreur("Adresse e-mail invalide.")
    if len(mdp) < 6:
        return erreur("Le mot de passe doit contenir au moins 6 caractères.")

    if db.un("SELECT id FROM utilisateurs WHERE email = ?", (email,)):
        return erreur("Cet e-mail est déjà utilisé.", 409)

    user_id = db.inserer(
        """
        INSERT INTO utilisateurs (nom, email, mot_de_passe_hash, role)
        VALUES (?, ?, ?, 'membre')
        """,
        (nom, email, generate_password_hash(mdp)),
    )

    session["user_id"] = user_id
    return jsonify({
        "message": "Compte créé avec succès.",
        "utilisateur": {"id": user_id, "nom": nom, "email": email, "role": "membre"},
    }), 201


@app.post("/api/auth/login")
def api_auth_login():
    data = donnees_json()
    email = str(data.get("email", "")).strip().lower()
    mdp = str(data.get("mot_de_passe", ""))

    if not email or not mdp:
        return erreur("E-mail et mot de passe obligatoires.")

    user = db.un(
        "SELECT id, nom, email, mot_de_passe_hash, role, id_membre FROM utilisateurs WHERE email = ?",
        (email,),
    )

    if not user or not check_password_hash(user["mot_de_passe_hash"], mdp):
        return erreur("Identifiants incorrects.", 401)

    session["user_id"] = user["id"]
    return jsonify({
        "message": "Connexion réussie.",
        "utilisateur": {
            "id": user["id"],
            "nom": user["nom"],
            "email": user["email"],
            "role": user["role"],
            "id_membre": user["id_membre"],
        },
    })


@app.post("/api/auth/logout")
def api_auth_logout():
    session.clear()
    return jsonify({"message": "Déconnexion effectuée."})


# --------------------------------------------------------------- membres

@app.get("/api/membres")
def api_lister_membres():
    """Liste des membres. Paramètres : q (recherche par id, nom ou téléphone), tri (id ou age)."""
    q = request.args.get("q", "").strip()
    tri = request.args.get("tri", "id")
    if q:
        if q.isdigit() and int(q) in membres:
            liste = mb.rechercher_par_identifiant(membres, int(q))
        else:
            liste = mb.rechercher_par_nom(membres, q)
            if not liste:
                liste = [
                    (i, m) for i, m in membres.items()
                    if q.lower() in str(m.get("telephone", "")).lower()
                ]
    else:
        liste = list(membres.items())
    liste = sorted(liste, key=lambda e: e[1]["age"] if tri == "age" else e[0])
    return jsonify([{"id": i, **m} for i, m in liste])


@app.post("/api/membres")
@admin_requis
def api_ajouter_membre():
    ok, resultat = vw.valider_membre(donnees_json())
    if not ok:
        return erreur(resultat)
    nom, prenom, age, telephone = resultat
    id_membre = mb.ajouter_membre(membres, nom, prenom, age, telephone)
    sauvegarder()
    return jsonify({"id": id_membre, "message": f"Membre ajouté (identifiant {id_membre})."}), 201


@app.put("/api/membres/<int:id_membre>")
@admin_requis
def api_modifier_membre(id_membre):
    ok, resultat = vw.valider_membre(donnees_json())
    if not ok:
        return erreur(resultat)
    nom, prenom, age, telephone = resultat
    if not mb.modifier_membre(membres, id_membre, nom, prenom, age, telephone):
        return erreur("Aucun membre avec cet identifiant.", 404)
    sauvegarder()
    return jsonify({"message": "Membre modifié."})


@app.delete("/api/membres/<int:id_membre>")
@admin_requis
def api_supprimer_membre(id_membre):
    if not mb.supprimer_membre(membres, inscriptions, id_membre):
        return erreur("Aucun membre avec cet identifiant.", 404)
    sauvegarder()
    return jsonify({"message": "Membre supprimé (ainsi que ses inscriptions)."})


# ------------------------------------------------------------- activités

@app.get("/api/activites")
def api_lister_activites():
    lignes = ac.lister_activites(activites, inscriptions)
    return jsonify([
        {
            "code_act": code,
            "nom_act": nom,
            "tarif_mensuel": tarif,
            "capacite": capacite,
            "inscrits": capacite - restantes,
            "places_restantes": restantes,
        }
        for code, nom, tarif, capacite, restantes in lignes
    ])


@app.post("/api/activites")
@admin_requis
def api_ajouter_activite():
    ok, resultat = vw.valider_activite(donnees_json(), avec_code=True)
    if not ok:
        return erreur(resultat)
    code, nom, tarif, capacite = resultat
    if not ac.ajouter_activite(activites, code, nom, tarif, capacite):
        return erreur("Ce code d'activité existe déjà.", 409)
    sauvegarder()
    return jsonify({"message": "Activité ajoutée."}), 201


@app.put("/api/activites/<code>")
@admin_requis
def api_modifier_activite(code):
    ok, resultat = vw.valider_activite(donnees_json(), avec_code=False)
    if not ok:
        return erreur(resultat)
    _, nom, tarif, capacite = resultat
    succes, message = ac.modifier_activite(activites, inscriptions, code.upper(), nom, tarif, capacite)
    if not succes:
        return erreur(message)
    sauvegarder()
    return jsonify({"message": message})


@app.delete("/api/activites/<code>")
@admin_requis
def api_supprimer_activite(code):
    if not ac.supprimer_activite(activites, inscriptions, code.upper()):
        return erreur("Aucune activité avec ce code.", 404)
    sauvegarder()
    return jsonify({"message": "Activité supprimée (ainsi que ses inscriptions)."})


# ---------------------------------------------------------- inscriptions

@app.get("/api/inscriptions")
def api_lister_inscriptions():
    """Inscriptions d'une activité (paramètre code) ou toutes les inscriptions."""
    code = request.args.get("code", "").strip().upper()
    resultat = []
    for i in inscriptions:
        if code and i["code_act"] != code:
            continue
        if i["id_membre"] not in membres or i["code_act"] not in activites:
            continue
        m = membres[i["id_membre"]]
        resultat.append({
            "id_membre": i["id_membre"],
            "nom": m["nom"],
            "prenom": m["prenom"],
            "code_act": i["code_act"],
            "nom_act": activites[i["code_act"]]["nom_act"],
            "date_inscription": i["date_inscription"],
        })
    return jsonify(resultat)


@app.post("/api/inscriptions")
@admin_requis
def api_inscrire():
    data = donnees_json()
    try:
        id_membre = int(data.get("id_membre"))
    except (TypeError, ValueError):
        return erreur("L'identifiant du membre doit être un nombre entier.")
    code = str(data.get("code_act", "")).strip().upper()
    if not code:
        return erreur("Le code de l'activité est obligatoire.")

    succes, message = ins.inscrire_membre(membres, activites, inscriptions, id_membre, code)
    if not succes:
        return erreur(message, 409)
    sauvegarder()
    return jsonify({"message": message}), 201


@app.delete("/api/inscriptions/<int:id_membre>/<code>")
@admin_requis
def api_annuler_inscription(id_membre, code):
    if not ins.annuler_inscription(inscriptions, id_membre, code.upper()):
        return erreur("Cette inscription n'existe pas.", 404)
    sauvegarder()
    return jsonify({"message": "Inscription annulée."})


# ----------------------------------------------------------- statistiques

@app.get("/api/statistiques")
def api_statistiques():
    compteurs = st.inscrits_par_activite(activites, inscriptions)
    codes_pop, maximum = st.activites_les_plus_populaires(activites, inscriptions)
    par_activite = [
        {
            "code_act": code,
            "nom_act": a["nom_act"],
            "inscrits": compteurs[code],
            "capacite": a["capacite"],
            "taux": round(100 * compteurs[code] / a["capacite"]) if a["capacite"] else 0,
        }
        for code, a in sorted(activites.items())
    ]
    return jsonify({
        "nombre_membres": st.nombre_membres(membres),
        "populaires": [{"code_act": c, "nom_act": activites[c]["nom_act"]} for c in codes_pop],
        "maximum": maximum,
        "par_activite": par_activite,
    })


# --------------------------------------------------------------- exports

def _donnees_export(nom):
    """Renvoie (titre, entêtes, lignes) pour la liste demandée, ou None."""
    if nom == "membres":
        lignes = [
            (i, m["nom"], m["prenom"], m["age"], m["telephone"])
            for i, m in mb.liste_par_identifiant(membres)
        ]
        return "Liste des membres", ["ID", "Nom", "Prénom", "Âge", "Téléphone"], lignes
    if nom == "activites":
        lignes = ac.lister_activites(activites, inscriptions)
        return (
            "Liste des activités",
            ["Code", "Nom", "Tarif mensuel", "Capacité", "Places restantes"],
            lignes,
        )
    if nom == "inscriptions":
        lignes = [
            (i["id_membre"], membres[i["id_membre"]]["nom"],
             membres[i["id_membre"]]["prenom"], i["code_act"], i["date_inscription"])
            for i in inscriptions
            if i["id_membre"] in membres and i["code_act"] in activites
        ]
        return "Liste des inscriptions", ["ID membre", "Nom", "Prénom", "Activité", "Date"], lignes
    return None


@app.get("/api/export/<nom>/<format_fichier>")
@connexion_requise
def api_exporter(nom, format_fichier):
    nom_base = nom
    if nom == "inscrits":
        code = request.args.get("code", "").strip().upper()
        if code not in activites:
            return erreur("Activité inconnue.", 404)
        titre = f"Inscrits - {activites[code]['nom_act']}"
        entetes = ["ID membre", "Nom", "Prénom", "Date d'inscription"]
        lignes = ins.inscrits_activite(membres, inscriptions, code)
        nom_base = f"inscrits_{code}"
    else:
        donnees = _donnees_export(nom)
        if donnees is None:
            return erreur("Liste inconnue (membres, activites ou inscrits).", 404)
        titre, entetes, lignes = donnees

    if format_fichier == "csv":
        chemin = ex.exporter_csv(nom_base, entetes, lignes)
    elif format_fichier == "pdf":
        try:
            chemin = ex.exporter_pdf(nom_base, titre, entetes, lignes)
        except ImportError:
            return erreur("La bibliothèque fpdf2 n'est pas installée (pip install fpdf2).", 500)
    else:
        return erreur("Format inconnu (csv ou pdf).", 404)
    return send_file(chemin, as_attachment=True)


# ------------------------------------------------------------- démarrage

if __name__ == "__main__":
    db.initialiser_db()
    threading.Timer(1.0, lambda: webbrowser.open("http://127.0.0.1:5000")).start()
    app.run(debug=False, host="127.0.0.1", port=5000)