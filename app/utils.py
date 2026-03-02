import pandas as pd
from . import mysql
import matplotlib 
matplotlib.use('Agg')  
import matplotlib.pyplot as plt
import os  

def get_summary_data():
    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT t.amount, c.name, c.type, t.date
        FROM transactions t
        JOIN categories c ON t.category_id = c.id
    """)

    data = cur.fetchall()
    cur.close()

    if not data:
        return {
            "total_income": 0,
            "total_expense": 0,
            "balance": 0,
            "category_summary": {}
        }

    df = pd.DataFrame(data, columns=["amount", "category", "type", "date"])

    total_income = df[df["type"] == "income"]["amount"].sum()
    total_expense = df[df["type"] == "expense"]["amount"].sum()
    balance = total_income - total_expense

    category_summary = (
        df[df["type"] == "expense"]
        .groupby("category")["amount"]
        .sum()
        .to_dict()
    )

    return {
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": balance,
        "category_summary": category_summary
    }


def generate_charts():
    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT c.name, t.amount
        FROM transactions t
        JOIN categories c ON t.category_id = c.id
        WHERE c.type = 'expense'
    """)

    data = cur.fetchall()
    cur.close()

    if not data:
        return

    df = pd.DataFrame(data, columns=["category", "amount"])

    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

    category_sum = df.groupby("category")["amount"].sum()

    if category_sum.empty:
        return

    # Ensure images folder exists
    os.makedirs("app/static/images", exist_ok=True)

    plt.figure()
    category_sum.plot.pie(autopct='%1.1f%%')
    plt.ylabel('')
    plt.title("Expense Distribution")
    plt.savefig("app/static/images/pie_chart.png")
    plt.close()