import psycopg2

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 5433,
    "database": "student_risk",
    "user": "postgres",
    "password": "anna12345"
}

def analyze_students():
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    # 1. Средний балл по каждому студенту
    cur.execute("""
        SELECT s.id, s.full_name,
               ROUND(AVG(g.grade_value)::numeric, 2) AS avg_grade
        FROM students s
        LEFT JOIN grades g ON g.student_id = s.id
        GROUP BY s.id, s.full_name
        ORDER BY s.id;
    """)
    avg_grades = cur.fetchall()

    # 2. Процент пропусков по каждому студенту
    cur.execute("""
        SELECT s.id, s.full_name,
               COUNT(a.id) AS total,
               COUNT(CASE WHEN a.status = 'Не был' THEN 1 END) AS missed,
               ROUND(
                   COUNT(CASE WHEN a.status = 'Не был' THEN 1 END) * 100.0
                   / NULLIF(COUNT(a.id), 0), 2
               ) AS miss_percent
        FROM students s
        LEFT JOIN attendance a ON a.student_id = s.id
        GROUP BY s.id, s.full_name
        ORDER BY s.id;
    """)
    attendance = cur.fetchall()

    # 3. Вывод результатов
    print("=" * 70)
    print("СРЕДНИЙ БАЛЛ ПО СТУДЕНТАМ")
    print("=" * 70)
    for student_id, full_name, avg_grade in avg_grades:
        print(f"ID {student_id} | {full_name} | средний балл: {avg_grade}")

    print()
    print("=" * 70)
    print("ПОСЕЩАЕМОСТЬ ПО СТУДЕНТАМ")
    print("=" * 70)
    for student_id, full_name, total, missed, miss_percent in attendance:
        print(f"ID {student_id} | {full_name} | всего: {total} | пропусков: {missed} | % пропусков: {miss_percent}")

    cur.close()
    conn.close()

if __name__ == "__main__":
    analyze_students()