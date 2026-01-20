from flask import Flask, render_template, request, jsonify, session, redirect
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

# Use env variable in production
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret")

DB = "users.db"


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    db = get_db()
    db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS confessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    db.commit()
    db.close()


# Initialize DB at startup (IMPORTANT for gunicorn)
init_db()


@app.route("/")
def home():
    if "user" in session:
        return redirect("/dashboard")
    return render_template("login.html")


@app.route("/signup", methods=["POST"])
def signup():
    data = request.json
    username = data["username"]
    password = data["password"]

    password_hash = generate_password_hash(password)

    db = get_db()
    try:
        db.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash)
        )
        db.commit()
        return jsonify({"ok": True})
    except sqlite3.IntegrityError:
        return jsonify({"error": "User exists"}), 409
    finally:
        db.close()


@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data["username"]
    password = data["password"]

    db = get_db()
    row = db.execute(
        "SELECT password_hash FROM users WHERE username=?",
        (username,)
    ).fetchone()
    db.close()

    if row and check_password_hash(row["password_hash"], password):
        session["user"] = username
        return jsonify({"ok": True})

    return jsonify({"ok": False}), 401


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")
    return render_template("dashboard.html")


@app.route("/confess", methods=["POST"])
def confess():
    if "user" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    content = request.json.get("content", "").strip()
    if not content:
        return jsonify({"error": "Empty confession"}), 400

    db = get_db()
    db.execute(
        "INSERT INTO confessions (content) VALUES (?)",
        (content,)
    )
    db.commit()
    db.close()
    return jsonify({"ok": True})


@app.route("/confessions")
def get_confessions():
    if "user" not in session:
        return jsonify([]), 401

    db = get_db()
    rows = db.execute(
        "SELECT content, created_at FROM confessions ORDER BY id DESC"
    ).fetchall()
    db.close()

    return jsonify([
        {"content": r["content"], "created_at": r["created_at"]}
        for r in rows
    ])


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# Local dev only
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
