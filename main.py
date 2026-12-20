from fastapi import FastAPI, HTTPException
import psycopg2
from psycopg2.extras import RealDictCursor

app = FastAPI(title="Student Risk API")

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 5433,
    "database": "student_risk",
    "user": "postgres",
    "password": "anna12345"
}

def get_db_connection():
    return psycopg2.connect(**DB_CONFIG)

@app.get("/")
def root():
    return {"message": "Student Risk API is running"}

@app.get("/students")
def get_students():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT * FROM students ORDER BY id;")
    students = cur.fetchall()
    cur.close()
    conn.close()
    return students

@app.get("/students/{student_id}")
def get_student(student_id: int):
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT * FROM students WHERE id = %s;", (student_id,))
    student = cur.fetchone()
    cur.close()
    conn.close()
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return student
@app.get("/risk")
def get_risks():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("""
        SELECT r.id, r.student_id, s.full_name, r.risk_level, r.reason, r.calculated_at
        FROM risk_predictions r
        JOIN students s ON s.id = r.student_id
        ORDER BY r.student_id;
    """)
    risks = cur.fetchall()
    cur.close()
    conn.close()
    return risks

@app.get("/risk/{student_id}")
def get_risk(student_id: int):
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("""
        SELECT r.id, r.student_id, s.full_name, r.risk_level, r.reason, r.calculated_at
        FROM risk_predictions r
        JOIN students s ON s.id = r.student_id
        WHERE r.student_id = %s;
    """, (student_id,))
    risk = cur.fetchone()
    cur.close()
    conn.close()
    if risk is None:
        raise HTTPException(status_code=404, detail="Risk prediction not found for this student")
    return risk