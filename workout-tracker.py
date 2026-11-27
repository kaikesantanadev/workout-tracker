import sqlite3
from datetime import date, datetime, timedelta

db_file = "workouts.db"
unit = "kg"

# Database setup

def get_connection():
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS workout (
            id INTEGET PRIMARY KEY AUTOINCREMENT,
            workout_date TEXT NOT NULL, -- stored as YYYY-MM-DD
            exercise TEXT NOT NULL,
            sets INTEGER NOT NULL,
            reps INTEGER NOT NULL,
            weight REAL NOT NULL,
            notes TEXT
            )
            """
        )

# Input helpers (keep asking until user types something valid)

def ask_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This can't be empty")

def ask_int(prompt):
    while True:
        try:
            value = int(input(prompt))
            if value > 0:
                return value
            print("Enter a number greater than 0.")
        except ValueError:
            print("Enter a whole number.")

def ask_float(prompt):
    while True:
        try:
            value = float(input(prompt).replace(",", "."))
            if value >= 0:
                return value
            print("Weight can't be negative.")
        except ValueError:
            print("Please enter a number (e.g. 52.5)")

def ask_date(prompt):
    """Accepts YYYY-MM-DD, or just Enter for today."""
    while True:
        raw = input(prompt).strip()
        if not raw:
            return date.today().isoformat()
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date().isoformat()
        except ValueError:
            print("Use the format YYYY-MM-DD")

# Features

def add_workout():
    print("\n--- Log a workout ---")
    workout_date = ask_date("Date (YYYY-MM-DD, Enter = today): ")
    exercise = ask_text("Exercise (e.g. Bench Press):").title()
    sets = ask_int("Sets: ")
    reps = ask_int("Reps per set: ")
    weight = ask_float(f"Weight ({UNIT}): ")
    notes = input("Notes (optional): ").strip()

    with get_connection() as conn:
        conn.execute(
            "INSERT INTO workouts (workout_date, exercise, sets, reps, weight, notes) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (workout_date, exercise, sets, reps, weight, notes),
        )
    print(f"Saved: {exercise}, {sets}x{reps} @ {weight} {UNIT}")

def view_history():
    print("\n--- Workout history (latest 20) ---")
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM workouts ORDER BY workout_date DESC, id DESC LIMIT 20"
        ).fetchall()
    
    if not rows:
        print("No workouts logged yet.")
        return