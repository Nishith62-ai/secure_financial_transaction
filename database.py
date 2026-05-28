import sqlite3

def init_db():
    conn = sqlite3.connect("fraud.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        amount REAL,
        risk_score REAL,
        fraud INTEGER
    )
    """)

    conn.commit()
    conn.close()


def insert_transaction(user_id, amount, risk_score, fraud):
    conn = sqlite3.connect("fraud.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO transactions (user_id, amount, risk_score, fraud) VALUES (?, ?, ?, ?)",
        (user_id, amount, risk_score, fraud)
    )

    conn.commit()
    conn.close()


def get_user_risk(user_id):
    conn = sqlite3.connect("fraud.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT AVG(risk_score) FROM transactions WHERE user_id=?",
        (user_id,)
    )

    avg = cursor.fetchone()[0]
    conn.close()

    if avg is None:
        return 0

    if avg < 0.3:
        return 0
    elif avg < 0.6:
        return 1
    elif avg < 0.8:
        return 2
    else:
        return 3