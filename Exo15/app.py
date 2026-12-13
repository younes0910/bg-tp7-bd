# TP7 - Exo 15 : selection / affichage des personnes (Flask + MySQL)
# ------------------------------------------------------------------
# Copie de Exo 14 + la route "/" qui affiche les personnes (slides 101-114
# pour le SELECT, 75-82 pour les templates Jinja2).
# ------------------------------------------------------------------

import mysql.connector
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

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


@app.route("/")
def index():
    # SELECT sur toute la table, puis lignes -> dictionnaires pour Jinja2
    # (slide 30 : dictionnaire).
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT ID, NOM, PRENOM, POINTS FROM person")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    persons = [
        {"id": row[0], "nom": row[1], "prenom": row[2], "points": row[3]}
        for row in rows
    ]
    return render_template("index.html", persons=persons)


@app.route("/formAdd")
def formAdd():
    return render_template("formAdd.html")


@app.route("/addPerson", methods=["GET", "POST"])
def addPerson():
    if request.method == "POST":
        nom = request.form.get("valNom", "").strip()
        prenom = request.form.get("valPrenom", "").strip()
        points_saisi = request.form.get("valPoints", "").strip()

        try:
            points = int(points_saisi)
        except ValueError:
            points = None

        if nom and prenom and points is not None:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO person (NOM, PRENOM, POINTS) VALUES (%s, %s, %s)",
                (nom, prenom, points),
            )
            conn.commit()
            cursor.close()
            conn.close()
            return redirect(url_for("index"))

    return render_template("formAdd.html")


@app.route("/formUpdate")
def formUpdate():
    return render_template("formUpdate.html")


@app.route("/updatePerson", methods=["GET", "POST"])
def updatePerson():
    if request.method == "POST":
        id_saisi = request.form.get("valId", "").strip()
        nom = request.form.get("valNom", "").strip()
        prenom = request.form.get("valPrenom", "").strip()
        points_saisi = request.form.get("valPoints", "").strip()

        try:
            id_personne = int(id_saisi)
            points = int(points_saisi)
        except ValueError:
            id_personne = None
            points = None

        if id_personne and nom and prenom and points is not None:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE person SET NOM = %s, PRENOM = %s, POINTS = %s WHERE ID = %s",
                (nom, prenom, points, id_personne),
            )
            conn.commit()
            cursor.close()
            conn.close()
            return redirect(url_for("index"))

    return render_template("formUpdate.html")


@app.route("/formDelete")
def formDelete():
    return render_template("formDelete.html")


@app.route("/deletePerson", methods=["GET", "POST"])
def deletePerson():
    if request.method == "POST":
        id_saisi = request.form.get("valId", "").strip()

        try:
            id_personne = int(id_saisi)
        except ValueError:
            id_personne = None

        if id_personne:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM person WHERE ID = %s", (id_personne,))
            conn.commit()
            cursor.close()
            conn.close()
            return redirect(url_for("index"))

    return render_template("formDelete.html")


if __name__ == "__main__":
    app.run(debug=True)
