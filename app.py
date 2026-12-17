import os
from functools import wraps
from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from inscriptions import (
    ajouter_reservation,
    compter_reservations,
    compter_seances,
    lister_reservations,
    lister_seances,
)
from membres import (
    ajouter_membre_admin,
    authentifier_membre,
    compter_membres_actifs,
    creer_compte,
    lister_membres,
)
from stockage import init_db

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "sportclub-pro-dev-key-2026")

init_db()


def login_requis(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Veuillez vous connecter avec votre e-mail et mot de passe.")
            return redirect(url_for("connexion"))
        return f(*args, **kwargs)
    return wrapper


@app.route("/")
def index():
    return render_template("index.html", seances=lister_seances())


@app.route("/connexion", methods=["GET", "POST"])
def connexion():
    if request.method == "POST":
        action = (request.form.get("action") or "login").strip().lower()
        role = (request.form.get("role") or "membre").strip().lower()

        if action == "register":
            nom = request.form.get("nom", "")
            email = request.form.get("email", "")
            password = request.form.get("password", "")
            ok, msg, user = creer_compte(nom, email, password, role)
            flash(msg)
            if ok and user:
                session["user_id"] = user["id"]
                session["user_nom"] = user["nom"]
                session["user_email"] = user["email"]
                session["role"] = user["role"]
                return redirect(url_for("gestion" if user["role"] == "admin" else "planning"))
            return redirect(url_for("connexion"))

        email = request.form.get("email", "")
        password = request.form.get("password", "")
        ok, msg, user = authentifier_membre(email, password, role)
        flash(msg)
        if ok and user:
            session["user_id"] = user["id"]
            session["user_nom"] = user["nom"]
            session["user_email"] = user["email"]
            session["role"] = user["role"]
            return redirect(url_for("gestion" if user["role"] == "admin" else "planning"))

        return redirect(url_for("connexion"))

    return render_template("connexion.html")


@app.route("/deconnexion")
def deconnexion():
    session.clear()
    flash("Vous êtes déconnecté.")
    return redirect(url_for("connexion"))


@app.route("/planning", methods=["GET", "POST"])
def planning():
    if request.method == "POST":
        seance = request.form.get("seance", "")
        creneau = request.form.get("creneau", "")
        nom = request.form.get("nom") or session.get("user_nom", "")
        telephone = request.form.get("telephone", "")
        ok, msg = ajouter_reservation(seance, creneau, nom, telephone)

        if request.headers.get("X-Requested-With") == "XMLHttpRequest" or request.accept_mimetypes.best == "application/json":
            return jsonify({"ok": ok, "message": msg}), (200 if ok else 400)

        flash(msg)
        return redirect(url_for("planning"))

    return render_template(
        "planning.html",
        seances=lister_seances(),
        reservations=lister_reservations(),
    )


@app.route("/gestion", methods=["GET", "POST"])
@login_requis
def gestion():
    if session.get("role") != "admin":
        flash("Accès réservé au rôle 'admin'.")
        return redirect(url_for("planning"))

    if request.method == "POST":
        nom = request.form.get("nom", "")
        email = request.form.get("email", "")
        role = request.form.get("role", "membre")
        ok, msg = ajouter_membre_admin(nom, email, role)

        if request.headers.get("X-Requested-With") == "XMLHttpRequest" or request.accept_mimetypes.best == "application/json":
            return jsonify({"ok": ok, "message": msg}), (200 if ok else 400)

        flash(msg)
        return redirect(url_for("gestion"))

    stats = {
        "membres": compter_membres_actifs(),
        "seances": compter_seances(),
        "reservations": compter_reservations(),
    }
    return render_template("gestion.html", stats=stats, membres=lister_membres())
@app.route("/api/auth/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or {}
    ok, msg, user = authentifier_membre(
        data.get("email", ""), data.get("mot_de_passe", "")
    )
    if not ok or not user:
        return jsonify({"erreur": msg}), 401
    session["user_id"] = user["id"]
    session["user_nom"] = user["nom"]
    session["user_email"] = user["email"]
    session["role"] = user["role"]
    return jsonify({"ok": True, "utilisateur": user})


@app.route("/api/auth/register", methods=["POST"])
def api_register():
    data = request.get_json(silent=True) or {}
    ok, msg, user = creer_compte(
        data.get("nom", ""),
        data.get("email", ""),
        data.get("mot_de_passe", ""),
        "membre",
    )
    if not ok or not user:
        return jsonify({"erreur": msg}), 400
    session["user_id"] = user["id"]
    session["user_nom"] = user["nom"]
    session["user_email"] = user["email"]
    session["role"] = user["role"]
    return jsonify({"ok": True, "utilisateur": user}), 201


@app.route("/api/auth/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)