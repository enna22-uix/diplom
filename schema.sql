CREATE TABLE groups (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    specialty VARCHAR(100)
);

CREATE TABLE students (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    group_id INT REFERENCES groups(id),
    enrollment_year INT
);

CREATE TABLE grades (
    id SERIAL PRIMARY KEY,
    student_id INT REFERENCES students(id),
    subject VARCHAR(100) NOT NULL,
    grade_value INT CHECK (grade_value BETWEEN 2 AND 5),
    date DATE NOT NULL
);

CREATE TABLE attendance (
    id SERIAL PRIMARY KEY,
    student_id INT REFERENCES students(id),
    date DATE NOT NULL,
    status VARCHAR(50) NOT NULL
);

CREATE TABLE risk_predictions (
    id SERIAL PRIMARY KEY,
    student_id INT REFERENCES students(id),
    risk_level VARCHAR(20) NOT NULL,
    reason TEXT,
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);