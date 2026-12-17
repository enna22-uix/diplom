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

    # 1. Средний балл
    cur.execute("""
        SELECT s.id, s.full_name,
               ROUND(AVG(g.grade_value)::numeric, 2) AS avg_grade
        FROM students s
        LEFT JOIN grades g ON g.student_id = s.id
        GROUP BY s.id, s.full_name
        ORDER BY s.id;
    """)
    avg_grades = cur.fetchall()

    # 2. Посещаемость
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

    # 3. Вывод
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

    # 4. Расчёт рисков
    print()
    print("=" * 70)
    print("РАСЧЁТ РИСКОВ")
    print("=" * 70)

    # Очищаем старые записи
    cur.execute("TRUNCATE risk_predictions RESTART IDENTITY CASCADE;")

    # Словарь: student_id -> (avg_grade, miss_percent)
    att_dict = {row[0]: (row[2], row[4]) for row in attendance}

    for student_id, full_name, avg_grade in avg_grades:
        miss_percent = att_dict[student_id][1] if student_id in att_dict else 0

        # Правила (пример)
        if avg_grade is not None and (avg_grade < 3.5 or miss_percent > 30):
            risk_level = "Высокий"
            reason = f"Средний балл {avg_grade}, пропуски {miss_percent}%"
        elif avg_grade is not None and (avg_grade < 4.0 or miss_percent > 15):
            risk_level = "Средний"
            reason = f"Средний балл {avg_grade}, пропуски {miss_percent}%"
        else:
            risk_level = "Низкий"
            reason = "Показатели в норме"

        cur.execute(
            "INSERT INTO risk_predictions (student_id, risk_level, reason) VALUES (%s, %s, %s)",
            (student_id, risk_level, reason)
        )
        print(f"ID {student_id} | {full_name} | риск: {risk_level} | {reason}")

    conn.commit()
    cur.close()
    conn.close()
    print("\nРиски записаны в таблицу risk_predictions.")

if __name__ == "__main__":
    analyze_students()