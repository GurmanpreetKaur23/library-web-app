from flask import Blueprint, render_template, redirect, url_for, flash
from flask_jwt_extended import get_jwt_identity
from auth import member_required
from database import get_db_connection

member_bp = Blueprint("member", __name__, url_prefix="/member")


# ---------------- DASHBOARD ----------------
@member_bp.route("/dashboard")
@member_required
def dashboard():
    return render_template("member/dashboard.html")


# ---------------- VIEW AVAILABLE BOOKS ----------------
@member_bp.route("/books")
@member_required
def view_books():
    conn = get_db_connection()
    books = conn.execute(
        "SELECT * FROM books WHERE available = 1"
    ).fetchall()
    conn.close()
    return render_template("member/books.html", books=books)


# ---------------- BORROW BOOK ----------------
@member_bp.route("/borrow/<int:book_id>")
@member_required
def borrow_book(book_id):
    # JWT identity is user_id (string) → convert to int
    user_id = int(get_jwt_identity())

    conn = get_db_connection()

    book = conn.execute(
        "SELECT * FROM books WHERE id = ? AND available = 1",
        (book_id,)
    ).fetchone()

    if not book:
        flash("Book not available.", "danger")
        conn.close()
        return redirect(url_for("member.view_books"))

    conn.execute(
        "INSERT INTO borrowed_books (user_id, book_id, borrowed_at) "
        "VALUES (?, ?, datetime('now'))",
        (user_id, book_id)
    )

    conn.execute(
        "UPDATE books SET available = 0 WHERE id = ?",
        (book_id,)
    )

    conn.commit()
    conn.close()

    flash("Book borrowed successfully.", "success")
    return redirect(url_for("member.view_books"))


# ---------------- RETURN BOOK ----------------
@member_bp.route("/return/<int:book_id>")
@member_required
def return_book(book_id):
    user_id = int(get_jwt_identity())

    conn = get_db_connection()

    borrowed = conn.execute(
        "SELECT * FROM borrowed_books WHERE book_id = ? AND user_id = ?",
        (book_id, user_id)
    ).fetchone()

    if not borrowed:
        flash("You cannot return this book.", "danger")
        conn.close()
        return redirect(url_for("member.view_books"))

    conn.execute(
        "DELETE FROM borrowed_books WHERE id = ?",
        (borrowed["id"],)
    )

    conn.execute(
        "UPDATE books SET available = 1 WHERE id = ?",
        (book_id,)
    )

    conn.commit()
    conn.close()

    flash("Book returned successfully.", "success")
    return redirect(url_for("member.view_books"))
