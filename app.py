from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import date
import sqlite3

app = FastAPI(title="Expense Tracker")


def get_connection():
    conn = sqlite3.connect("expenses.db")
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            expense_date TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


create_table()


class Expense(BaseModel):
    amount: float
    category: str
    description: str
    expense_date: date


@app.post("/expenses")
def add_expense(expense: Expense):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO expenses(amount, category, description, expense_date)
        VALUES (?, ?, ?, ?)
        """,
        (
            expense.amount,
            expense.category,
            expense.description,
            str(expense.expense_date),
        ),
    )

    conn.commit()
    expense_id = cursor.lastrowid
    conn.close()

    return {"id": expense_id, "message": "Expense added"}


@app.get("/expenses")
def list_expenses():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM expenses")
    expenses = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return expenses


@app.get("/expenses/range")
def expenses_by_date(start_date: date, end_date: date):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT * FROM expenses
        WHERE expense_date BETWEEN ? AND ?
        """,
        (str(start_date), str(end_date)),
    )

    expenses = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return expenses


@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM expenses WHERE id = ?",
        (expense_id,),
    )

    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Expense not found")

    conn.close()

    return {"message": "Expense deleted"}