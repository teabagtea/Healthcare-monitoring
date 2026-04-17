import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'health.db')

def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS medications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            dosage TEXT NOT NULL,
            time TEXT NOT NULL,
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS health_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            steps INTEGER DEFAULT 0,
            calories INTEGER DEFAULT 0,
            water_ml INTEGER DEFAULT 0,
            sleep_hours REAL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Seed a default user
    try:
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", ('demo', 'demo123'))
    except sqlite3.IntegrityError:
        pass

    conn.commit()
    conn.close()

# ── Auth ──────────────────────────────────────────────
def verify_user(username, password):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM users WHERE username=? AND password=?", (username, password)
    ).fetchone()
    conn.close()
    return dict(row) if row else None

def create_user(username, password):
    conn = get_connection()
    try:
        conn.execute("INSERT INTO users (username, password) VALUES (?,?)", (username, password))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

# ── Medications ───────────────────────────────────────
def add_medication(user_id, name, dosage, time, notes=''):
    conn = get_connection()
    conn.execute(
        "INSERT INTO medications (user_id, name, dosage, time, notes) VALUES (?,?,?,?,?)",
        (user_id, name, dosage, time, notes)
    )
    conn.commit()
    conn.close()

def get_medications(user_id):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM medications WHERE user_id=? ORDER BY time", (user_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def delete_medication(med_id):
    conn = get_connection()
    conn.execute("DELETE FROM medications WHERE id=?", (med_id,))
    conn.commit()
    conn.close()

# ── Health Data ───────────────────────────────────────
def upsert_health_data(user_id, date, steps, calories, water_ml, sleep_hours):
    conn = get_connection()
    existing = conn.execute(
        "SELECT id FROM health_data WHERE user_id=? AND date=?", (user_id, date)
    ).fetchone()
    if existing:
        conn.execute(
            "UPDATE health_data SET steps=?, calories=?, water_ml=?, sleep_hours=? WHERE id=?",
            (steps, calories, water_ml, sleep_hours, existing['id'])
        )
    else:
        conn.execute(
            "INSERT INTO health_data (user_id, date, steps, calories, water_ml, sleep_hours) VALUES (?,?,?,?,?,?)",
            (user_id, date, steps, calories, water_ml, sleep_hours)
        )
    conn.commit()
    conn.close()

def get_health_data(user_id, limit=30):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM health_data WHERE user_id=? ORDER BY date DESC LIMIT ?",
        (user_id, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

# ── Chat ──────────────────────────────────────────────
def save_chat_message(user_id, role, message):
    conn = get_connection()
    conn.execute(
        "INSERT INTO chat_history (user_id, role, message) VALUES (?,?,?)",
        (user_id, role, message)
    )
    conn.commit()
    conn.close()

def get_chat_history(user_id, limit=50):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM chat_history WHERE user_id=? ORDER BY created_at DESC LIMIT ?",
        (user_id, limit)
    ).fetchall()
    conn.close()
    return list(reversed([dict(r) for r in rows]))

def clear_chat_history(user_id):
    conn = get_connection()
    conn.execute("DELETE FROM chat_history WHERE user_id=?", (user_id,))
    conn.commit()
    conn.close()
