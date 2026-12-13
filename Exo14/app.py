# TP7 - Exo 14 : formulaire de suppression (Flask + MySQL)
# ------------------------------------------------------------------
# Copie de Exo 13 + les routes /formDelete et /deletePerson (slides 96-99,
# 101-103, 112-114 pour le DELETE).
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
            return redirect(url_for("formAdd"))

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
            return redirect(url_for("formUpdate"))

    return render_template("formUpdate.html")


@app.route("/formDelete")
def formDelete():
    # Affiche le formulaire de suppression (exo 14).
    return render_template("formDelete.html")


@app.route("/deletePerson", methods=["GET", "POST"])
def deletePerson():
    if request.method == "POST":
        id_saisi = request.form.get("valId", "").strip()

        try:
            id_personne = int(id_saisi)
        except ValueError:
            id_personne = None

        # WHERE sur ID : sans lui, toute la table serait supprimee.
        if id_personne:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM person WHERE ID = %s", (id_personne,))
            conn.commit()
            cursor.close()
            conn.close()
            return redirect(url_for("formDelete"))

    return render_template("formDelete.html")


if __name__ == "__main__":
    app.run(debug=True)
