
import os
import math
import mysql.connector

from flask import Flask, render_template, request
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)


# MySQL Database Connection
def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQLHOST", "localhost"),
        port=int(os.getenv("MYSQLPORT", "3306")),
        user=os.getenv("MYSQLUSER", "root"),
        password=os.getenv("MYSQLPASSWORD", ""),
        database=os.getenv("MYSQLDATABASE", "pythagoras_db")
    )


# Home Page
@app.route("/")
def home():
    return render_template("index.html")


# Calculate Hypotenuse
@app.route("/calculate", methods=["POST"])
def calculate():

    try:
        a = float(request.form["side_a"])
        b = float(request.form["side_b"])

        if a <= 0 or b <= 0:
            return render_template(
                "index.html",
                error="Please enter positive numbers."
            )

        # Pythagoras Theorem
        c = math.sqrt(a * a + b * b)

        conn = get_db_connection()

        try:
            cursor = conn.cursor()

            query = """
            INSERT INTO calculations
            (side_a, side_b, hypotenuse)
            VALUES (%s, %s, %s)
            """

            cursor.execute(query, (a, b, c))
            conn.commit()

        finally:
            cursor.close()
            conn.close()

        return render_template(
            "index.html",
            side_a=a,
            side_b=b,
            result=round(c, 2)
        )

    except ValueError:
        return render_template(
            "index.html",
            error="Please enter valid numbers."
        )

    except mysql.connector.Error:
        return render_template(
            "index.html",
            error="Database connection failed. Please check database settings."
        )


# View Calculation History
@app.route("/history")
def history():

    try:
        conn = get_db_connection()

        try:
            cursor = conn.cursor(dictionary=True)

            cursor.execute(
                "SELECT * FROM calculations ORDER BY id DESC"
            )

            records = cursor.fetchall()

        finally:
            cursor.close()
            conn.close()

        return render_template(
            "index.html",
            records=records
        )

    except mysql.connector.Error:
        return render_template(
            "index.html",
            error="Unable to retrieve calculation history."
        )


if __name__ == "__main__":
    app.run(debug=False)
