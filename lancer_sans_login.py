import webbrowser, threading
import app as A
import database as db

def admin_automatique():
    return db.un("SELECT id, nom, email, role, id_membre FROM utilisateurs WHERE role = 'admin' LIMIT 1")

A.utilisateur_connecte = admin_automatique

if __name__ == "__main__":
    db.initialiser_db()
    threading.Timer(1.0, lambda: webbrowser.open("http://127.0.0.1:5000/gestion")).start()
    A.app.run(debug=False, host="127.0.0.1", port=5000)
