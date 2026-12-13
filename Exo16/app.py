# TP7 - Persistance des donnees avec Flask + MySQL
# Fichier principal : app.py
#
# Le code est commente avec le numero de diapositive du cours :
#   - installation MySQL : slides 63-81 (exo 1)
#   - installation du module connecteur : slide 96
#   - configuration du connecteur (host, port, utilisateur, mot de passe) : slides 101-103
#   - formulaire, insertion, selection, mise a jour, suppression : slides 107-114
#   - Flask, routes, redirections : slides 40 et 51-58, 71-74
#   - templates Jinja2 : slides 75-82 et 92
#
# Parametres obligatoires (enonce) :
#   Host localhost, Port 3306, User root, Password pass_root
# Base : db_persons -> table person (ID, NOM, PRENOM, POINTS)

import mysql.connector
from flask import Flask, render_template, request, redirect, url_for

# ----------------------------------------------------------------------
# Import de Flask et creation de l'application (slide 40).
# L'application est l'objet qui regit les routes (slides 51-58).
# ----------------------------------------------------------------------
app = Flask(__name__)


# ----------------------------------------------------------------------
# Parametres de connexion au SGBD (slide 32 : on indique host, port,
# utilisateur et mot de passe pour se connecter a MySQL).
# ----------------------------------------------------------------------
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "pass_root",
    "database": "db_persons",
}


# ----------------------------------------------------------------------
# get_connection() -> connexion MySQL
# Ouvre et retourne une connexion vers la base db_persons (slides 101-103).
# Chaque route ouvre sa connexion, le fait utiliser, puis la ferme.
# ----------------------------------------------------------------------
def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


# ----------------------------------------------------------------------
# Route "/" : page d'accueil (exo 15, puis exo 16).
# SELECT sur toute la table (slides 101-114), puis on transforme les lignes
# en dictionnaires pour Jinja2 (slide 30 : dictionnaire).
# ----------------------------------------------------------------------
@app.route("/")
def index():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT ID, NOM, PRENOM, POINTS FROM person")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    # Chaque ligne du curseur est un tuple ; on la met dans un dictionnaire
    # pour que le template lise person.nom, person.points, etc. (slide 30).
    persons = [
        {"id": row[0], "nom": row[1], "prenom": row[2], "points": row[3]}
        for row in rows
    ]

    return render_template("index.html", persons=persons)


# ----------------------------------------------------------------------
# Route "/formAdd" (exo 12) : affiche le formulaire d'ajout.
# Simple GET : aucune donnee n'est envoyee a la base a ce stade.
# ----------------------------------------------------------------------
@app.route("/formAdd")
def formAdd():
    return render_template("formAdd.html")


# ----------------------------------------------------------------------
# Route "/addPerson" (exo 12) : traite l'envoi du formulaire.
# request.form contient les champs du formulaire (slide 98) ; la methode
# POST est decrite aux slides 96-99.
# On valide les saisies (slide 34 : condition) avant d'inserer.
# ----------------------------------------------------------------------
@app.route("/addPerson", methods=["GET", "POST"])
def addPerson():
    if request.method == "POST":
        nom = request.form.get("valNom", "").strip()
        prenom = request.form.get("valPrenom", "").strip()
        points_saisi = request.form.get("valPoints", "").strip()

        # int() lève une exception si ce n'est pas un entier (slide 34).
        try:
            points = int(points_saisi)
        except ValueError:
            points = None

        if nom and prenom and points is not None and points >= 0:
            conn = get_connection()
            cursor = conn.cursor()
            # Parametres %s : on ne fait jamais de concatenation de chaines
            # dans le SQL (que MySQL interprete comme des donnees).
            cursor.execute(
                "INSERT INTO person (NOM, PRENOM, POINTS) VALUES (%s, %s, %s)",
                (nom, prenom, points),
            )
            conn.commit()  # valide l'insertion (slides 112-114)
            cursor.close()
            conn.close()
            # Apres l'operation on retourne a la liste (redirect, slide 74).
            return redirect(url_for("index"))

    # En GET, ou en cas de saisie invalide : on affiche le formulaire.
    return render_template("formAdd.html")


# ----------------------------------------------------------------------
# Route "/formUpdate" (exo 13) : affiche le formulaire de mise a jour.
# ----------------------------------------------------------------------
@app.route("/formUpdate")
def formUpdate():
    return render_template("formUpdate.html")


# ----------------------------------------------------------------------
# Route "/updatePerson" (exo 13) : met a jour une personne existante.
# UPDATE avec WHERE sur la cle primaire ID (slides 112-114).
# ----------------------------------------------------------------------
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

        if id_personne and nom and prenom and points is not None and points >= 0:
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


# ----------------------------------------------------------------------
# Route "/formDelete" (exo 14) : affiche le formulaire de suppression.
# ----------------------------------------------------------------------
@app.route("/formDelete")
def formDelete():
    return render_template("formDelete.html")


# ----------------------------------------------------------------------
# Route "/deletePerson" (exo 14) : supprime une personne.
# DELETE avec WHERE sur ID (slides 112-114) : sans WHERE on efface toute la table.
# ----------------------------------------------------------------------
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


# ----------------------------------------------------------------------
# Route "/dataJson" (exo 16).
# On recharge toutes les lignes et on les renvoie au template sous forme
# de JSON (slides 92 et 99), comme dans l'etape 9 du TP6.
# ----------------------------------------------------------------------
@app.route("/dataJson")
def dataJson():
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
    payload = {
        "data": persons,
        "lignes": len(persons),
        "points": sum(person["points"] for person in persons),
    }

    return render_template(
        "dataJson.html", payload=payload, persons=persons,
        lignes=len(persons), points=payload["points"],
    )


# ----------------------------------------------------------------------
# Point d'entree : lance le serveur de development Flask (slides 54-58).
# ----------------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)