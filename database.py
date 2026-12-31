
import sqlite3
from pathlib import Path

DB_NAME = Path(__file__).parent / "expenses.db"


def connect_db():
    return sqlite3.connect(DB_NAME)


def create_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            expense_date TEXT NOT NULL,
            notes TEXT
        )
    """)

    conn.commit()
    conn.close()


def add_expense(title, amount, category, expense_date, notes):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO expenses
        (title, amount, category, expense_date, notes)
        VALUES (?, ?, ?, ?, ?)
    """, (title, amount, category, expense_date, notes))

    conn.commit()
    conn.close()


def get_expenses():
    conn = connect_db()

    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, title, amount, category, expense_date, notes
        FROM expenses
        ORDER BY expense_date DESC, id DESC
    """)

    expenses = cursor.fetchall()
    conn.close()

    return expenses


def delete_expense(expense_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM expenses WHERE id = ?",
        (expense_id,)
    )

    conn.commit()
    conn.close()
