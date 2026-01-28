from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_jwt_extended import (
    create_access_token,
    set_access_cookies,
    unset_jwt_cookies,
    verify_jwt_in_request,
    get_jwt,
)
import bcrypt
from database import get_db_connection
from functools import wraps

auth_bp = Blueprint("auth", __name__)

# ---------------- REGISTER ----------------
@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        role = request.form["role"]

        if not username or not password or not role:
            flash("All fields are required.", "danger")
            return redirect(url_for("auth.register"))

        hashed_pw = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

        try:
            conn = get_db_connection()
            conn.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                (username, hashed_pw, role),
            )
            conn.commit()
            conn.close()
            flash("Registration successful. Please login.", "success")
            return redirect(url_for("auth.login"))
        except Exception:
            flash("Username already exists.", "danger")
            return redirect(url_for("auth.register"))

    return render_template("register.html")


# ---------------- LOGIN ----------------
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        conn.close()

        if user and bcrypt.checkpw(password.encode(), user["password"].encode()):
            # IMPORTANT FIX:
            # identity MUST be a STRING
            access_token = create_access_token(
                identity=str(user["id"]),
                additional_claims={
                    "username": user["username"],
                    "role": user["role"],
                },
            )

            response = redirect(
                url_for("admin.dashboard")
                if user["role"] == "admin"
                else url_for("member.dashboard")
            )
            set_access_cookies(response, access_token)

            flash("Login successful!", "success")
            return response

        flash("Invalid username or password.", "danger")
        return redirect(url_for("auth.login"))

    return render_template("login.html")


# ---------------- LOGOUT ----------------
@auth_bp.route("/logout")
def logout():
    response = redirect(url_for("auth.login"))
    unset_jwt_cookies(response)
    flash("You have been logged out.", "info")
    return response


# ---------------- DECORATORS ----------------
def login_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
        except Exception:
            flash("Please login to continue.", "warning")
            return redirect(url_for("auth.login"))
        return view_func(*args, **kwargs)
    return wrapper


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
        except Exception:
            flash("Please login to continue.", "warning")
            return redirect(url_for("auth.login"))

        claims = get_jwt()
        if claims.get("role") != "admin":
            flash("You are not authorized to access admin pages.", "danger")
            return redirect(url_for("auth.login"))

        return view_func(*args, **kwargs)
    return wrapper


def member_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
        except Exception:
            flash("Please login to continue.", "warning")
            return redirect(url_for("auth.login"))

        claims = get_jwt()
        if claims.get("role") != "member":
            flash("You are not authorized to access member pages.", "danger")
            return redirect(url_for("auth.login"))

        return view_func(*args, **kwargs)
    return wrapper
