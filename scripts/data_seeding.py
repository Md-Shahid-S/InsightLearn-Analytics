import sqlite3
import random
from datetime import datetime, timedelta

def seed_data():
    conn = sqlite3.connect('data/student_db.sqlite')
    cursor = conn.cursor()

    # 1. Clear existing data (to avoid duplicates during testing)
    cursor.execute("DELETE FROM attempts")
    cursor.execute("DELETE FROM test_series")
    cursor.execute("DELETE FROM students")

    # 2. Create Test Series
    subjects = [
        ('Aptitude', 'Easy', 100),
        ('SQL', 'Medium', 100),
        ('Python', 'Hard', 100),
        ('Data Interpretation', 'Medium', 100)
    ]
    for sub, diff, marks in subjects:
        cursor.execute("INSERT INTO test_series (subject, difficulty, total_marks) VALUES (?, ?, ?)", (sub, diff, marks))
    
    test_ids = [row[0] for row in cursor.execute("SELECT test_id FROM test_series").fetchall()]

    # 3. Create Students and their Scores
    tiers = ['Free', 'Premium']
    
    for i in range(1, 101):
        name = f"Student_{i}"
        email = f"student{i}@example.com"
        tier = random.choice(tiers)
        cursor.execute("INSERT INTO students (name, email, subscription_tier) VALUES (?, ?, ?)", (name, email, tier))
        student_id = cursor.lastrowid

        # Assign a "Persona" to the student
        persona = random.choice(['Topper', 'Rusher', 'Struggler', 'Average'])

        # Each student takes 5-8 random tests
        num_tests = random.randint(5, 8)
        for _ in range(num_tests):
            t_id = random.choice(test_ids)
            
            if persona == 'Topper':
                score = random.uniform(85, 100)
                time = random.randint(35, 50)
            elif persona == 'Rusher':
                score = random.uniform(10, 40)
                time = random.randint(5, 15)
            elif persona == 'Struggler':
                score = random.uniform(30, 60)
                time = random.randint(40, 60)
            else: # Average
                score = random.uniform(50, 80)
                time = random.randint(20, 40)

            attempt_date = (datetime.now() - timedelta(days=random.randint(0, 30))).strftime('%Y-%m-%d %H:%M:%S')
            
            cursor.execute('''
                INSERT INTO attempts (student_id, test_id, score_obtained, time_spent_mins, attempt_timestamp)
                VALUES (?, ?, ?, ?, ?)
            ''', (student_id, t_id, round(score, 2), time, attempt_date))

    conn.commit()
    conn.close()
    print("✅ Successfully seeded 100 students with unique performance personas!")

if __name__ == "__main__":
    seed_data()