import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 5433,
    "database": "student_risk",
    "user": "postgres",
    "password": "anna12345"
}

def load_csv_to_db():
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    # Очистка таблиц перед загрузкой
    cur.execute("TRUNCATE risk_predictions, attendance, grades, students, groups RESTART IDENTITY CASCADE;")

    # 1. Группы
    groups_df = pd.read_csv("data/groups.csv")
    execute_values(cur,
        "INSERT INTO groups (id, name, specialty) VALUES %s",
        groups_df[["id", "name", "specialty"]].values.tolist())

    # 2. Студенты
    students_df = pd.read_csv("data/students.csv")
    execute_values(cur,
        "INSERT INTO students (id, full_name, group_id, enrollment_year) VALUES %s",
        students_df[["id", "full_name", "group_id", "enrollment_year"]].values.tolist())

    # 3. Оценки
    grades_df = pd.read_csv("data/grades.csv")
    execute_values(cur,
        "INSERT INTO grades (student_id, subject, grade_value, date) VALUES %s",
        grades_df[["student_id", "subject", "grade_value", "date"]].values.tolist())

    # 4. Посещаемость
    att_df = pd.read_csv("data/attendance.csv")
    execute_values(cur,
        "INSERT INTO attendance (student_id, date, status) VALUES %s",
        att_df[["student_id", "date", "status"]].values.tolist())

    # Сброс последовательностей
    cur.execute("SELECT setval('groups_id_seq', (SELECT MAX(id) FROM groups));")
    cur.execute("SELECT setval('students_id_seq', (SELECT MAX(id) FROM students));")

    conn.commit()
    cur.close()
    conn.close()
    print("Данные успешно загружены в базу student_risk!")

if __name__ == "__main__":
    load_csv_to_db()