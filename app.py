from flask import Flask, render_template, request, redirect, session
from flask_bcrypt import Bcrypt
import random

app = Flask(__name__)

app.secret_key = "secure_secret_key"

bcrypt = Bcrypt(app)

# Temporary Database
users = {}

# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# REGISTER
@app.route("/register", methods=["POST"])
def register():

    username = request.form["username"]
    password = request.form["password"]

    if username in users:
        return redirect("/")

    hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")

    users[username] = hashed_password

    return redirect("/")


# LOGIN
@app.route("/login", methods=["POST"])
def login():

    username = request.form["username"]
    password = request.form["password"]

    if username in users:

        if bcrypt.check_password_hash(users[username], password):

            # Generate OTP
            otp = random.randint(100000, 999999)

            print(f"\n========== YOUR OTP IS: {otp} ==========\n")

            session["otp"] = str(otp)
            session["temp_user"] = username

            return redirect("/verify-otp")

    return redirect("/")


# OTP PAGE
@app.route("/verify-otp")
def verify_otp_page():

    return render_template("otp.html")


# VERIFY OTP
@app.route("/verify-otp", methods=["POST"])
def verify_otp():

    entered_otp = request.form["otp"]

    if entered_otp == session.get("otp"):

        session["user"] = session["temp_user"]

        session.pop("otp", None)
        session.pop("temp_user", None)

        return redirect("/dashboard")

    return redirect("/verify-otp")


# DASHBOARD
@app.route("/dashboard")
def dashboard():

    if "user" in session:

        return render_template(
            "dashboard.html",
            username=session["user"]
        )

    return redirect("/")


# LOGOUT
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)