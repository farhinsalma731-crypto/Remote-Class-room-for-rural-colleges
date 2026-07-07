"""
Remote Control for Rural Colleges - Backend
--------------------------------------------
A Flask application that lets authenticated users switch electrical /
electronic devices (fan, light, motor, pump, etc.) ON or OFF from a browser,
and view live sensor readings (temperature, humidity, voltage, current).

The database is SQLite, which ships with Python's standard library
(the `sqlite3` module) -- no external database server needs to be installed.
A file called `college.db` will be created automatically the first time
the app runs.

Run with:  python app.py
Then open: http://127.0.0.1:5000
"""

import sqlite3
import random
import os
from datetime import datetime
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, jsonify, flash
)
from werkzeug.security import generate_password_hash, check_password_hash

# ---------------------------------------------------------------------------
# App configuration
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)

app = Flask(
    __name__,
    template_folder=os.path.join(PROJECT_DIR, "templates"),
    static_folder=os.path.join(PROJECT_DIR, "static"),
)
app.secret_key = "rural-college-remote-control-secret-key"  # change in production

DB_PATH = os.path.join(BASE_DIR, "college.db")

# Devices seeded into the database the first time the app runs.
DEFAULT_DEVICES = [
    ("Lecture Hall Fan",      "Fan",    "Block A - Room 101"),
    ("Corridor Light",        "Light",  "Block A - Corridor"),
    ("Lab Exhaust Motor",     "Motor",  "Electronics Lab"),
    ("Overhead Water Pump",   "Pump",   "College Water Tank"),
    ("Staff Room AC",         "AC",     "Staff Room"),
    ("Security Flood Light",  "Light",  "Main Gate"),
]


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables (if they do not exist yet) and seed default devices."""
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS devices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL,
            location TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'OFF',
            updated_at TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS sensor_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            temperature REAL,
            humidity REAL,
            voltage REAL,
            current REAL,
            recorded_at TEXT
        )
    """)

    # Seed devices only once
    cur.execute("SELECT COUNT(*) AS c FROM devices")
    if cur.fetchone()["c"] == 0:
        for name, dtype, location in DEFAULT_DEVICES:
            cur.execute(
                "INSERT INTO devices (name, type, location, status, updated_at) "
                "VALUES (?, ?, ?, 'OFF', ?)",
                (name, dtype, location, datetime.now().isoformat()),
            )

    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# Auth helpers
# ---------------------------------------------------------------------------
def login_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)
    return wrapped


# ---------------------------------------------------------------------------
# Page routes
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        if not username or not email or not password:
            flash("All fields are required.", "error")
            return redirect(url_for("signup"))

        if password != confirm:
            flash("Passwords do not match.", "error")
            return redirect(url_for("signup"))

        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO users (username, email, password_hash, created_at) "
                "VALUES (?, ?, ?, ?)",
                (username, email, generate_password_hash(password),
                 datetime.now().isoformat()),
            )
            conn.commit()
        except sqlite3.IntegrityError:
            flash("Username or email already exists.", "error")
            conn.close()
            return redirect(url_for("signup"))
        conn.close()

        flash("Account created successfully. Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cur.fetchone()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "error")
        return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", username=session.get("username"))


# ---------------------------------------------------------------------------
# API routes (used by the dashboard's JavaScript)
# ---------------------------------------------------------------------------
@app.route("/api/devices", methods=["GET"])
@login_required
def api_get_devices():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM devices ORDER BY id")
    devices = [dict(row) for row in cur.fetchall()]
    conn.close()
    return jsonify(devices)


@app.route("/api/devices/<int:device_id>/toggle", methods=["POST"])
@login_required
def api_toggle_device(device_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM devices WHERE id = ?", (device_id,))
    device = cur.fetchone()

    if device is None:
        conn.close()
        return jsonify({"error": "Device not found"}), 404

    new_status = "OFF" if device["status"] == "ON" else "ON"
    cur.execute(
        "UPDATE devices SET status = ?, updated_at = ? WHERE id = ?",
        (new_status, datetime.now().isoformat(), device_id),
    )
    conn.commit()
    conn.close()

    return jsonify({"id": device_id, "status": new_status})


@app.route("/api/sensors", methods=["GET"])
@login_required
def api_get_sensors():
    """
    Returns a simulated live sensor reading.
    Replace this function with real sensor / microcontroller readings
    (e.g. from an ESP32 or Arduino posting data over Wi-Fi) in a real deployment.
    """
    reading = {
        "temperature": round(random.uniform(24.0, 38.0), 1),   # deg C
        "humidity": round(random.uniform(35.0, 80.0), 1),      # %
        "voltage": round(random.uniform(210.0, 240.0), 1),     # V
        "current": round(random.uniform(0.5, 8.0), 2),         # A
        "recorded_at": datetime.now().strftime("%H:%M:%S"),
    }

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO sensor_logs (temperature, humidity, voltage, current, recorded_at) "
        "VALUES (?, ?, ?, ?, ?)",
        (reading["temperature"], reading["humidity"], reading["voltage"],
         reading["current"], datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()

    return jsonify(reading)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
