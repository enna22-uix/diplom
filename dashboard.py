import streamlit as st
import psycopg2
from psycopg2.extras import RealDictCursor
import pandas as pd

st.set_page_config(page_title="Student Risk Dashboard", layout="wide")

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 5433,
    "database": "student_risk",
    "user": "postgres",
    "password": "anna12345"
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

st.title("Система раннего выявления риска академической неуспеваемости")
st.markdown("Дашборд студентов: средний балл, посещаемость и уровень риска")

conn = get_connection()

query = """
SELECT s.id, s.full_name, g.name AS group_name,
       ROUND(AVG(gr.grade_value)::numeric, 2) AS avg_grade,
       ROUND(
           COUNT(CASE WHEN a.status = 'Не был' THEN 1 END) * 100.0
           / NULLIF(COUNT(a.id), 0), 2
       ) AS miss_percent,
       r.risk_level, r.reason
FROM students s
LEFT JOIN groups g ON g.id = s.group_id
LEFT JOIN grades gr ON gr.student_id = s.id
LEFT JOIN attendance a ON a.student_id = s.id
LEFT JOIN risk_predictions r ON r.student_id = s.id
GROUP BY s.id, s.full_name, g.name, r.risk_level, r.reason
ORDER BY s.id;
"""

df = pd.read_sql(query, conn)
conn.close()

# Фильтр по уровню риска
st.sidebar.header("Фильтры")
risk_filter = st.sidebar.selectbox(
    "Уровень риска",
    ["Все", "Высокий", "Средний", "Низкий"]
)

if risk_filter != "Все":
    df_filtered = df[df["risk_level"] == risk_filter]
else:
    df_filtered = df

st.subheader("Список студентов")
st.dataframe(df_filtered, use_container_width=True)

st.subheader("Студенты в зоне риска (Высокий)")
high_risk = df[df["risk_level"] == "Высокий"]
st.dataframe(high_risk, use_container_width=True)

st.subheader("Распределение по уровням риска")
risk_counts = df["risk_level"].value_counts()
st.bar_chart(risk_counts)