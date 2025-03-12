from flask import Blueprint, render_template, request, redirect, session, url_for, flash
from controllers.database import db
from models.model import User
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        full_name = request.form["full_name"]
        qualification = request.form.get("qualification")
        # dob = request.form.get("dob")
        date_of_birth_str = request.form["dob"]
        date_of_birth = datetime.strptime(date_of_birth_str, "%Y-%m-%d").date()
        existing = User.query.filter_by(username=username).first()
        if existing:
            flash("User already exists!")
            return redirect(url_for("auth.register"))

        user = User(
            username=username,
            password=password,
            full_name=full_name,
            qualification=qualification,
            date_of_birth=date_of_birth,  # <-- Now it's a proper Python date object
            is_admin=False,
        )
        db.session.add(user)
        db.session.commit()
        flash("Registration successful!")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        print(username , password)
        user = User.query.filter_by(username=username).first()
        print(username , password ,user.password)
        if user and user.password == password:
            session["user_id"] = user.id
            session["is_admin"] = user.is_admin
            flash("Login successful!")
            if user.is_admin:
                return redirect(url_for("auth.admin_dashboard"))
            return redirect(url_for("auth.user_dashboard"))
        else:
            flash("Invalid credentials!")
            return redirect(url_for("auth.login"))
    return render_template("login.html")


@auth_bp.route("/admin-dashboard")
def admin_dashboard():
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))
    if not session.get("is_admin"):
        return redirect(url_for("auth.user_dashboard"))
    return render_template("/admin/admin_dashboard.html")


@auth_bp.route("/user-dashboard")
def user_dashboard():
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))
    if session.get("is_admin"):
        return redirect(url_for("auth.admin_dashboard"))
    return render_template("user_dashboard.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.")
    return redirect(url_for("auth.login"))
