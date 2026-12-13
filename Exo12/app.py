# TP7 - Exo 12 : formulaire d'insertion (Flask + MySQL)
# ------------------------------------------------------------------
# /formAdd affiche le formulaire, /addPerson traite l'envoi (slides 96-99).
# Connexion au SGBD : host, port, utilisateur, mot de passe (slides 101-103).
# ------------------------------------------------------------------

import mysql.connector
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Parametres obligatoires de l'enonce
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "pass_root",
    "database": "db_persons",
}


def get_connection():
    # Ouvre et retourne une connexion vers db_persons (slides 101-103).
    return mysql.connector.connect(**DB_CONFIG)


@app.route("/formAdd")
def formAdd():
    # Affiche le formulaire d'ajout (exo 12).
    return render_template("formAdd.html")


@app.route("/addPerson", methods=["GET", "POST"])
def addPerson():
    if request.method == "POST":
        nom = request.form.get("valNom", "").strip()
        prenom = request.form.get("valPrenom", "").strip()
        points_saisi = request.form.get("valPoints", "").strip()

        # int() leve une valeur si la saisie n'est pas un entier (slide 34).
        try:
            points = int(points_saisi)
        except ValueError:
            points = None

        if nom and prenom and points is not None:
            conn = get_connection()
            cursor = conn.cursor()
            # Parametres %s : les saisies restent des donnees, pas du SQL.
            cursor.execute(
                "INSERT INTO person (NOM, PRENOM, POINTS) VALUES (%s, %s, %s)",
                (nom, prenom, points),
            )
            conn.commit()  # valide l'insertion (slides 112-114)
            cursor.close()
            conn.close()
            return redirect(url_for("formAdd"))

    return render_template("formAdd.html")


if __name__ == "__main__":
    app.run(debug=True)
