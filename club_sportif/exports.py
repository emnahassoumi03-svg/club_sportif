"""Export des listes au format CSV et PDF.

Les fichiers sont créés dans le dossier exports/ avec la date du jour dans le nom.
Le PDF nécessite la bibliothèque fpdf2 : pip install fpdf2
"""

import csv
import os
from datetime import date

from stockage import dossier_base


def _chemin_export(nom_base, extension):
    """Construit le chemin du fichier à créer (et crée le dossier exports/ si besoin)."""
    dossier = os.path.join(dossier_base(), "exports")
    os.makedirs(dossier, exist_ok=True)
    nom_fichier = f"{nom_base}_{date.today().isoformat()}.{extension}"
    return os.path.join(dossier, nom_fichier)


def exporter_csv(nom_base, entetes, lignes):
    """Crée un fichier CSV (séparateur ';', lisible par Excel) et renvoie son chemin."""
    chemin = _chemin_export(nom_base, "csv")
    with open(chemin, "w", newline="", encoding="utf-8-sig") as fichier:
        ecrivain = csv.writer(fichier, delimiter=";")
        ecrivain.writerow(entetes)
        ecrivain.writerows(lignes)
    return chemin


def _compatible_pdf(valeur):
    """Convertit une valeur en texte accepté par la police standard du PDF (latin-1)."""
    return str(valeur).encode("latin-1", "replace").decode("latin-1")


def exporter_pdf(nom_base, titre, entetes, lignes):
    """Crée un PDF avec un titre, la date et un tableau. Renvoie son chemin.

    Lève ImportError si fpdf2 n'est pas installé.
    """
    from fpdf import FPDF  # importé ici pour que le reste du programme marche sans fpdf2

    chemin = _chemin_export(nom_base, "pdf")
    pdf = FPDF()
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, _compatible_pdf(titre), new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_font("Helvetica", size=10)
    texte_date = "Généré le " + date.today().strftime("%d/%m/%Y")
    pdf.cell(0, 8, _compatible_pdf(texte_date), new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(4)

    with pdf.table() as tableau:
        ligne = tableau.row()
        for entete in entetes:
            ligne.cell(_compatible_pdf(entete))
        for donnees in lignes:
            ligne = tableau.row()
            for valeur in donnees:
                ligne.cell(_compatible_pdf(valeur))

    pdf.output(chemin)
    return chemin
