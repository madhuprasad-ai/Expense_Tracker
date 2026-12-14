"""Simple terminal expense tracker (Python + SQLite).

Run: python expense_tracker.py
Data is saved in expenses.db next to the script.
"""

import sqlite3
from datetime import date, datetime

DB_FILE = "expenses.db"

def connect():
    conn =  sqlite3.connect(DB_FILE)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS expenses (
           id INTEGER PRIMARY KEY AUTOINCREMENT,
           date TEXT NOT NULL,
           category TEXT NOT NULL,
           amount REAL NOT NULL,
           note TEXT
        )
        """
    )
    return conn

def ask_amount():
    while True:
        try:
            amount =  float(input("Amount: "))
            if amount <= 0:
                raise ValueError
            return amount 
        except ValueError:
            print("Please enter a positive number.")

def ask_date():
    while True:
        raw = input("Date (YYYY-MM-DD, blank = today):").strip()
        if not raw:
            return date.today().isoformat()
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date().isoformat()
        except ValueError:
            print("Use the format YYYY-MM-DD.")

    
def add_expense(conn):
    day = ask_date()
    category = input("Category (food, travel, bills...):").strip().lower() or "other"
    amount = ask_amount()
    note =  input("Note (Optional):").strip()
    conn.execute(
        "insert into expenses (date, category, amount, note) values (?, ?, ?, ?)",
        (day, category, amount, note),
    )
    conn.commit()
    print("Expense added.")
            

def list_expenses(conn):
    rows =  conn.execute(
        "select id, date, category, amount, note from expenses order by date desc, id desc"
    ).fetchall()
    if not rows:
        print("No expenses yet.")
        return
    print(f"\n{'ID':<4} {'Date':<11} {'Category':<12} {'Amount':<10} Note")
    print("-" * 55)
    for id_, day, cat, amt, note in rows:
        print(f"{id_:<4} {day:<11} {cat:<12} {amt:>10.2f}  {note or ''}")


def delete_expense(conn):
    try:
        id_ = int(input("ID to delete: "))
    except ValueError:
        print("Invalid ID.")
        return
    cur = conn.execute("DELETE FROM expenses where id = ?", (id_,))
    conn.commit()
    print("Deleted." if cur.rowcount else "No expense with that ID.")

def monthly_summary(conn):
    month = input("Month (YYYY-MM, blank = this month):").strip()
    if not month:
        month = date.today().strftime("%Y-%m")
    rows = conn.execute(
        """
        select category, sum(amount) from expenses 
        where strftime('%Y-%m', date) = ?
        group by category order by sum(amount) desc
        """,
        (month,)
    ).fetchall()
    if not rows:
        print(f"No expenses for {month}.")
        return
    total = sum(amt for _, amt in rows)
    print(f"\nSummary for {month}")
    print("-" * 35)
    for cat, amt in rows:
         print(f"{cat:<15} {amt:>10.2f}  ({amt / total:>5.1%})")
    print("-" * 35)
    print(f"{'Total':<15} {total:>10.2f}")

MENU = """
=== Expense Tracker ===
1. Add expense
2. List expenses
3. Monthly summary
4. Delete expense
5. Quit
"""

def main():
    conn = connect()
    actions = {
        "1": add_expense,
        "2": list_expenses,
        "3": monthly_summary,
        "4": delete_expense,
    }
    while True:
        print(MENU)
        choice =  input("Choose: ").strip()
        if choice == "5":
            print("Bye!")
            break
        action = actions.get(choice)
        if action:
            action(conn)
        else:
            print("Invalid choice.")
    conn.close()

if __name__ == "__main__":
    main()

