from flask import Blueprint, render_template, request, redirect, url_for, flash
from auth import admin_required
from database import get_db_connection

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    return render_template("admin/dashboard.html")

@admin_bp.route("/books", methods=["GET", "POST"])
@admin_required
def books():
    conn = get_db_connection()

    if request.method == "POST":
        title = request.form["title"]
        author = request.form["author"]

        if not title or not author:
            flash("All fields are required.", "danger")
        else:
            conn.execute("INSERT INTO books (title, author, available) VALUES (?, ?, 1)", (title, author))
            conn.commit()
            flash("Book added successfully.", "success")
        return redirect(url_for("admin.books"))

    books = conn.execute("SELECT * FROM books").fetchall()
    conn.close()
    return render_template("admin/books.html", books=books)
