import sqlite3
import os

# Ensure the data directory exists
os.makedirs('data', exist_ok=True)

DB_PATH = 'data/student_db.sqlite'

def get_connection():
    """Establishes a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # This allows accessing columns by name
    return conn

def init_db():
    """Creates tables with strict constraints to ensure data integrity."""
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Students Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            enrollment_date DATE DEFAULT CURRENT_DATE,
            subscription_tier TEXT CHECK(subscription_tier IN ('Free', 'Premium')) NOT NULL
        )
    ''')

    # 2. Test Series Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS test_series (
            test_id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            total_marks INTEGER CHECK(total_marks > 0),
            difficulty TEXT CHECK(difficulty IN ('Easy', 'Medium', 'Hard')) NOT NULL
        )
    ''')

    # 3. Attempts Table (The core data for analysis)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attempts (
            attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            test_id INTEGER NOT NULL,
            score_obtained REAL CHECK(score_obtained >= 0),
            time_spent_mins INTEGER CHECK(time_spent_mins > 0),
            attempt_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students (student_id) ON DELETE CASCADE,
            FOREIGN KEY (test_id) REFERENCES test_series (test_id)
        )
    ''')

    # 4. Student Metrics (Features for your KNN model)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS student_metrics (
            student_id INTEGER PRIMARY KEY,
            avg_score REAL DEFAULT 0,
            total_tests INTEGER DEFAULT 0,
            last_active_days INTEGER DEFAULT 0,
            risk_category TEXT DEFAULT 'Stable',
            FOREIGN KEY (student_id) REFERENCES students (student_id) ON DELETE CASCADE
        )
    ''')

    conn.commit()
    conn.close()
    print(f"✅ Database initialized with constraints at: {DB_PATH}")

if __name__ == "__main__":
    init_db()