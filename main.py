import os
from functools import wraps

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash
)

from database import create_table
from auth import register_user, login_user


app = Flask(__name__)

# Development fallback. Set SECRET_KEY as an environment
# variable before deploying the application.
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "local-development-key-change-before-deployment"
)

create_table()


def login_required(route):
    @wraps(route)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access that page.")
            return redirect(url_for("login"))

        return route(*args, **kwargs)

    return wrapper


@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        success, message = register_user(name, email, password)

        flash(message)

        if success:
            return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "")
        password = request.form.get("password", "")

        user = login_user(email, password)

        if user:
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            flash("Welcome back!")
            return redirect(url_for("dashboard"))

        flash("Incorrect email or password.")

    return render_template("login.html")


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template(
        "dashboard.html",
        name=session.get("user_name")
    )


@app.route("/logout", methods=["POST"])
@login_required
def logout():

    session.clear()

    flash("You have been logged out.")

    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)