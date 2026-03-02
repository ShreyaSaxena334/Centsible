from flask import Blueprint, render_template, request, redirect, url_for
from . import mysql
from datetime import datetime
from .utils import get_summary_data
from .utils import generate_charts

main = Blueprint('main', __name__)

@main.route('/')
def dashboard():
    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT t.id, t.amount, c.name, c.type, t.description, t.date
        FROM transactions t
        JOIN categories c ON t.category_id = c.id
        ORDER BY t.date DESC
    """)

    transactions = cur.fetchall()
    cur.close()

    summary = get_summary_data()
    generate_charts()
    
    return render_template("dashboard.html", transactions=transactions , summary=summary)


@main.route('/add', methods=['GET', 'POST'])
def addTransaction():
    cur = mysql.connection.cursor()

    # Fetch categories for dropdown
    cur.execute("SELECT id, name FROM categories")
    categories = cur.fetchall()

    if request.method == 'POST':
        amount = request.form.get('amount')
        category_id = request.form.get('category')
        description = request.form.get('description')
        date = request.form.get('date')

        # Backend validation
        if not amount or not category_id or not date:
            return "All required fields must be filled!"

        try:
            amount = float(amount)
        except ValueError:
            return "Invalid amount entered!"

        cur.execute("""
            INSERT INTO transactions (amount, category_id, description, date)
            VALUES (%s, %s, %s, %s)
        """, (amount, category_id, description, date))

        mysql.connection.commit()
        cur.close()

        return redirect(url_for('main.dashboard'))

    cur.close()
    return render_template("addTransaction.html", categories=categories)

@main.route('/delete/<int:id>')
def delete_transaction(id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM transactions WHERE id = %s", (id,))
    mysql.connection.commit()
    cur.close()

    return redirect(url_for('main.dashboard'))

@main.route('/edit/<int:id>', methods=['GET', 'POST'])
def editTransaction(id):
    cur = mysql.connection.cursor()

    # Fetch categories
    cur.execute("SELECT id, name FROM categories")
    categories = cur.fetchall()

    if request.method == 'POST':
        amount = request.form.get('amount')
        category_id = request.form.get('category')
        description = request.form.get('description')
        date = request.form.get('date')

        cur.execute("""
            UPDATE transactions
            SET amount=%s, category_id=%s, description=%s, date=%s
            WHERE id=%s
        """, (amount, category_id, description, date, id))

        mysql.connection.commit()
        cur.close()

        return redirect(url_for('main.dashboard'))

    # Fetch existing transaction
    cur.execute("""
        SELECT amount, category_id, description, date
        FROM transactions
        WHERE id = %s
    """, (id,))
    transaction = cur.fetchone()
    cur.close()

    return render_template("editTransaction.html",
                           transaction=transaction,
                           categories=categories,
                           id=id)