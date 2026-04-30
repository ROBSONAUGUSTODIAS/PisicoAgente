import os
import sqlite3
import bcrypt
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "psicolagente.db"


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    conn = get_connection()
    c = conn.cursor()

    c.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT    UNIQUE NOT NULL,
            password_hash TEXT    NOT NULL,
            role          TEXT    NOT NULL DEFAULT 'user',
            created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS patients (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL,
            age         INTEGER,
            gender      TEXT,
            diagnosis   TEXT,
            notes       TEXT,
            created_by  INTEGER NOT NULL,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (created_by) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS documents (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            filename    TEXT    NOT NULL,
            content     TEXT    NOT NULL,
            uploaded_by INTEGER NOT NULL,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (uploaded_by) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS chat_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            patient_id  INTEGER,
            role        TEXT    NOT NULL,
            content     TEXT    NOT NULL,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id)    REFERENCES users(id),
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        );

        CREATE TABLE IF NOT EXISTS reports (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id   INTEGER NOT NULL,
            title        TEXT    NOT NULL,
            content      TEXT    NOT NULL,
            generated_by INTEGER NOT NULL,
            created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id)   REFERENCES patients(id),
            FOREIGN KEY (generated_by) REFERENCES users(id)
        );
    """)

    conn.commit()
    _seed_default_users(c, conn)
    conn.close()


def _seed_default_users(c: sqlite3.Cursor, conn: sqlite3.Connection) -> None:
    _user_pw = os.environ.get("SEED_USER_PASSWORD", "Psic0Angente@#")
    _admin_pw = os.environ.get("SEED_ADMIN_PASSWORD", "Sup0rte@#")
    default_users = [
        ("Xavier", _user_pw,  "user"),
        ("admin",  _admin_pw, "admin"),
    ]
    for username, password, role in default_users:
        c.execute("SELECT id FROM users WHERE username = ?", (username,))
        if not c.fetchone():
            pw_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
            c.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (username, pw_hash, role),
            )
    conn.commit()


# ── Helpers reutilizáveis ────────────────────────────────────────────────────

def get_user_by_credentials(username: str, password: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT id, username, password_hash, role FROM users WHERE username = ?",
        (username,),
    )
    row = c.fetchone()
    conn.close()
    if row and bcrypt.checkpw(password.encode(), row["password_hash"].encode()):
        return {"id": row["id"], "username": row["username"], "role": row["role"]}
    return None


def get_patients(user_id: int):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT id, name, age, gender, diagnosis, notes, created_at "
        "FROM patients WHERE created_by = ? ORDER BY name",
        (user_id,),
    )
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def insert_patient(name, age, gender, diagnosis, notes, user_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO patients (name, age, gender, diagnosis, notes, created_by) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (name, age, gender, diagnosis, notes, user_id),
    )
    conn.commit()
    pid = c.lastrowid
    conn.close()
    return pid


def get_chat_history(user_id: int, patient_id=None):
    conn = get_connection()
    c = conn.cursor()
    if patient_id:
        c.execute(
            "SELECT role, content FROM chat_history "
            "WHERE user_id=? AND patient_id=? ORDER BY created_at",
            (user_id, patient_id),
        )
    else:
        c.execute(
            "SELECT role, content FROM chat_history "
            "WHERE user_id=? AND patient_id IS NULL ORDER BY created_at",
            (user_id,),
        )
    rows = [{"role": r["role"], "content": r["content"]} for r in c.fetchall()]
    conn.close()
    return rows


def save_message(user_id, patient_id, role, content):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO chat_history (user_id, patient_id, role, content) VALUES (?, ?, ?, ?)",
        (user_id, patient_id, role, content),
    )
    conn.commit()
    conn.close()


def clear_chat_history(user_id, patient_id=None):
    conn = get_connection()
    c = conn.cursor()
    if patient_id:
        c.execute(
            "DELETE FROM chat_history WHERE user_id=? AND patient_id=?",
            (user_id, patient_id),
        )
    else:
        c.execute(
            "DELETE FROM chat_history WHERE user_id=? AND patient_id IS NULL",
            (user_id,),
        )
    conn.commit()
    conn.close()


def insert_document(filename, content, user_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO documents (filename, content, uploaded_by) VALUES (?, ?, ?)",
        (filename, content, user_id),
    )
    conn.commit()
    conn.close()


def get_all_documents():
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT d.filename, u.username, d.created_at "
        "FROM documents d JOIN users u ON d.uploaded_by = u.id "
        "ORDER BY d.created_at DESC"
    )
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def insert_report(patient_id, title, content, user_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO reports (patient_id, title, content, generated_by) VALUES (?, ?, ?, ?)",
        (patient_id, title, content, user_id),
    )
    conn.commit()
    conn.close()


def get_reports(user_id: int):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT r.id, p.name, r.title, r.created_at, r.content "
        "FROM reports r JOIN patients p ON r.patient_id = p.id "
        "WHERE r.generated_by = ? ORDER BY r.created_at DESC",
        (user_id,),
    )
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_stats():
    conn = get_connection()
    c = conn.cursor()
    stats = {}
    for table in ("users", "patients", "documents", "chat_history", "reports"):
        c.execute(f"SELECT COUNT(*) FROM {table}")
        stats[table] = c.fetchone()[0]
    conn.close()
    return stats


def get_all_users():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, username, role, created_at FROM users ORDER BY created_at")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def insert_user(username, password, role):
    conn = get_connection()
    c = conn.cursor()
    pw_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    c.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, pw_hash, role),
    )
    conn.commit()
    conn.close()
