from flask import Flask, render_template, request, redirect, session, url_for
import mysql.connector
import os
from werkzeug.security import generate_password_hash, check_password_hash

# ================= APP =================
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "secret123")

# ================= MYSQL =================
def get_db():
    return mysql.connector.connect(
        host=os.environ.get("MYSQLHOST"),
        user=os.environ.get("MYSQLUSER"),
        password=os.environ.get("MYSQLPASSWORD"),
        database=os.environ.get("MYSQLDATABASE"),
        port=int(os.environ.get("MYSQLPORT", 3306))
    )

# ================= HOME =================
@app.route("/")
def home():
    return render_template("index.html", user=session.get("user"))

# ================= DESTINATION =================
@app.route("/destination")
def destination():
    return render_template("destination.html")

# ================= REGISTER =================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            username = request.form.get("username")
            email = request.form.get("email")
            password = request.form.get("password")

            hashed_password = generate_password_hash(password)

            db = get_db()
            cursor = db.cursor()

            cursor.execute("SELECT user_id FROM users WHERE email=%s", (email,))
            if cursor.fetchone():
                return "Email already exists"

            cursor.execute(
                "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                (username, email, hashed_password)
            )
            db.commit()

            return redirect(url_for("login"))

        except Exception as e:
            return f"ERROR: {e}"

    return render_template("register.html")

# ================= LOGIN =================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            "SELECT user_id, username, password FROM users WHERE email=%s",
            (email,)
        )
        user = cursor.fetchone()

        if user and check_password_hash(user["password"], password):
            session["user"] = user["username"]
            session["user_id"] = user["user_id"]
            return redirect(url_for("home"))

        return "Invalid Email or Password"

    return render_template("login.html")

# ================= BOOKING =================
@app.route("/booking", methods=["GET", "POST"])
def booking():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        destination = request.form.get("destination")
        travel_date = request.form.get("travel_date")
        travelers = request.form.get("travelers")

        db = get_db()
        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO bookings (user_id, destination, travel_date, travelers) VALUES (%s,%s,%s,%s)",
            (session["user_id"], destination, travel_date, travelers)
        )
        db.commit()

        return render_template(
            "booking_success.html",
            destination=destination,
            travel_date=travel_date,
            travelers=travelers
        )

    return render_template("booking.html")

# ================= CONTACT =================
@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        message = request.form.get("message")

        db = get_db()
        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO contact_messages (name, email, message) VALUES (%s,%s,%s)",
            (name, email, message)
        )
        db.commit()

        return redirect(url_for("home"))

    return render_template("contactus.html")

# ================= LOGOUT =================
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

# ================= RUN =================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
