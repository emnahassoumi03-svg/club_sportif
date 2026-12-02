GESTION DES INSCRIPTIONS A UN CLUB SPORTIF
==========================================

DEUX FACONS D'UTILISER LE PROJET (memes donnees, memes modules)

1) Version console
   - Double-clic sur lancer.bat   ou   py -V:3.15 main.py

2) Version web (frontend HTML/CSS/JS + backend Python Flask)
   - Double-clic sur lancer_web.bat   ou   py -V:3.15 app.py
   - Le navigateur s'ouvre sur http://127.0.0.1:5000
   - Pour arreter le serveur : Ctrl+C dans le terminal

Installer les bibliotheques (une seule fois)
  py -V:3.15 -m pip install flask fpdf2

Creer l'executable de la version console
  - Double-clic sur build_exe.bat  ->  dist\ClubSportif.exe

Dossiers crees automatiquement
  data\     fichiers membres.txt, activites.txt, inscriptions.txt
  exports\  fichiers CSV et PDF generes

BACKEND (traitement, aucune interface)
  membres.py, activites.py, inscriptions.py, statistiques.py,
  stockage.py, exports.py
  app.py              serveur Flask : recoit les requetes et repond en JSON
  validation_web.py   verification des donnees recues

FRONTEND (ce que l'utilisateur voit)
  Console : main.py, validation.py
  Web     : static\index.html (structure), static\style.css (apparence),
            static\app.js (comportement, communique avec app.py)
