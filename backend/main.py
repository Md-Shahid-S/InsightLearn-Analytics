from fastapi import FastAPI
import sqlite3
import pandas as pd

app = FastAPI(title="EduPredict API")

DB_PATH = "data/student_db.sqlite"

def query_db(query: str):
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

@app.get("/")
def home():
    return {"message": "Welcome to the EduPredict Analytics API"}

@app.get("/analytics/subject-performance")
def get_subject_performance():
    """Calculates avg score and time spent per subject."""
    query = """
        SELECT 
            t.subject, 
            AVG(a.score_obtained) as avg_score, 
            AVG(a.time_spent_mins) as avg_time,
            COUNT(a.attempt_id) as total_attempts
        FROM test_series t
        JOIN attempts a ON t.test_id = a.test_id
        GROUP BY t.subject
    """
    df = query_db(query)
    return df.to_dict(orient="records")

@app.get("/analytics/top-students")
def get_top_students(limit: int = 5):
    """Finds the top students using a simple aggregation."""
    query = f"""
        SELECT s.name, AVG(a.score_obtained) as final_score
        FROM students s
        JOIN attempts a ON s.student_id = a.student_id
        GROUP BY s.name
        ORDER BY final_score DESC
        LIMIT {limit}
    """
    df = query_db(query)
    return df.to_dict(orient="records")


from pydantic import BaseModel, Field

class TestAttempt(BaseModel):
    student_id: int
    test_id: int
    score_obtained: float = Field(ge=0) # Must be >= 0
    time_spent_mins: int = Field(gt=0)  # Must be > 0

@app.post("/attempts/add")
def add_test_attempt(attempt: TestAttempt):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO attempts (student_id, test_id, score_obtained, time_spent_mins)
            VALUES (?, ?, ?, ?)
        """, (attempt.student_id, attempt.test_id, attempt.score_obtained, attempt.time_spent_mins))
        
        conn.commit()
        return {"status": "success", "message": f"Record added for Student {attempt.student_id}"}
    
    except sqlite3.Error as e:
        return {"status": "error", "message": str(e)}
    finally:
        conn.close()


@app.get("/ml/student-features")
def get_ml_features():
    query = """
        SELECT 
            student_id,
            AVG(score_obtained) as avg_score,
            AVG(time_spent_mins) as avg_time,
            COUNT(attempt_id) as total_tests
        FROM attempts
        GROUP BY student_id
    """
    return query_db(query).to_dict(orient="records")