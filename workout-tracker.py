import sqlite3
from datetime import date, datetime, timedelta

db_file = "workouts.db"
UNIT = "kg"

# Database setup

def get_connection():
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS workouts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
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
    
    print(f"{'ID':<4} {'Date':<11} {'Exercise':<20} {'Sets x Reps':<12} {'Weight':<10} Notes")
    for r in rows:
        sr = f"{r['sets']} x {r['reps']}"
        w = f"{r['weight']:g}{UNIT}"
        print(f"{r['id']:<4} {r['workout_date']:<11} {r['exercise']:<20} {sr:<12} {w:<10} {r['notes'] or ''}")

def personal_records():
    print("\n--- Personal records (heaviest weight per exercise) ---")
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT exercise, MAX(weight) AS best FROM workouts "
            "GROUP BY exercise ORDER BY exercise"
        ).fetchall()
    
    if not rows:
        print("No data yet.")
        return
    for r in rows:
        print(f"{r['exercise']:<25} {r['best']:g}{UNIT}")

def weekly_summary():
    print("\n--- Last 7 days ---")
    cutoff = (date.today() - timedelta(days=6)).isoformat()
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT exercise,
            COUNT(*) AS entries,
            SUM(sets * reps) AS total_reps,
            SUM(sets * reps * weight) AS volume
            FROM workouts
            WHERE workout_date >= ?
            GROUP BY exercise
            ORDER BY volume DESC
            """,
            (cutoff,),
        ).fetchall()

    if not rows:
        print("Nothing logged in the last 7 days.")
        return

    total_volume = 0
    for r in rows:
        total_volume += r["volume"]
        print(f"{r['exercise']:<22} {r['total_reps']} reps | volume {r['volume']:g}{UNIT}")
        print(f"\nTotal volume: {total_volume:g}{UNIT}")

def delete_workout():
    print("\n--- Delete an entry ---")
    entry_id = ask_int("ID to delete (see History): ")
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROm workouts WHERE id = ?", (entry_id,))
        print("Deleted." if cursor.rowcount else "No entry with that ID")

# Main menu loop

menu = """
========== WORKOUT TRACKER ==========
1) Log a workout
2) View history
3) Personal records
4) Weekly summary
5) Delete an entry
6) Quit
"""

actions = {
    "1": add_workout,
    "2": view_history,
    "3": personal_records,
    "4": weekly_summary,
    "5": delete_workout,
}

def main():
    init_db()
    while True:
        print(menu)
        choice = input("Choose an option: ").strip()
        if choice == "6":
            print("Keep training!")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Invalid option, try again.")

if __name__ == "__main__":
    main()