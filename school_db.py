"""
School database from the "SQL and Relational Databases: Lessons 1–2" deck.

Creates school.db (SQLite) with five tables:
  teachers, courses, books, students, enrollments
fills them with the sample rows used on the slides,
and runs a few of the queries from lesson 2.

Run:  python school_db.py
"""
import os
import sqlite3

DB_FILE = "school.db"

SCHEMA = """
CREATE TABLE teachers (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    teacher_name TEXT NOT NULL,
    subject      TEXT NOT NULL
);

CREATE TABLE courses (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    course_name TEXT NOT NULL,
    teacher_id  INTEGER,
    FOREIGN KEY (teacher_id) REFERENCES teachers(id)
);

CREATE TABLE books (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    book_title TEXT NOT NULL,
    author     TEXT NOT NULL,
    course_id  INTEGER,
    FOREIGN KEY (course_id) REFERENCES courses(id)
);

CREATE TABLE students (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT NOT NULL,
    age          INTEGER NOT NULL
);

-- Junction table: many-to-many between students and courses
CREATE TABLE enrollments (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id        INTEGER NOT NULL,
    course_id         INTEGER NOT NULL,
    registration_date TEXT,
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (course_id)  REFERENCES courses(id),
    UNIQUE (student_id, course_id)
);
"""


def create_database(path=DB_FILE):
    # Start from an empty file each time so the script can be re-run
    if os.path.exists(path):
        os.remove(path)

    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON;")  # SQLite checks links only when this is on
    conn.executescript(SCHEMA)

    # Order matters: tables that others point to are filled first
    conn.executemany(
        "INSERT INTO teachers (teacher_name, subject) VALUES (?, ?)",
        [
            ("Ms. Johnson", "Math"),
            ("Mr. Lee", "Computer Science"),
            ("Ms. Garcia", "Literature"),
        ],
    )
    conn.executemany(
        "INSERT INTO courses (course_name, teacher_id) VALUES (?, ?)",
        [
            ("Algebra", 1),
            ("Python", 2),
            ("Databases", 2),
            ("Poetry", 3),
        ],
    )
    conn.executemany(
        "INSERT INTO books (book_title, author, course_id) VALUES (?, ?, ?)",
        [
            ("Learning SQL", "Alan Beaulieu", 3),
            ("Fluent Python", "Luciano Ramalho", 2),
        ],
    )
    conn.executemany(
        "INSERT INTO students (student_name, age) VALUES (?, ?)",
        [
            ("Anna Smith", 16),
            ("Mike Brown", 15),
            ("Kate Wilson", 16),
            ("Dan Clark", 17),
        ],
    )
    conn.executemany(
        "INSERT INTO enrollments (student_id, course_id, registration_date) VALUES (?, ?, ?)",
        [
            (1, 3, "2026-09-01"),  # Anna  -> Databases
            (1, 2, "2026-09-01"),  # Anna  -> Python
            (2, 2, "2026-09-02"),  # Mike  -> Python
            (3, 3, "2026-09-02"),  # Kate  -> Databases
            (4, 1, "2026-09-03"),  # Dan   -> Algebra
        ],
    )
    conn.commit()
    return conn


def show(conn, title, sql):
    print(f"\n--- {title} ---")
    print(sql.strip())
    cur = conn.execute(sql)
    print(" | ".join(col[0] for col in cur.description))
    for row in cur.fetchall():
        print(" | ".join(str(value) for value in row))


def main():
    conn = create_database()

    show(conn, "SELECT", "SELECT student_name, age FROM students;")

    show(conn, "WHERE and ORDER BY", """
SELECT student_name, age
FROM students
WHERE age >= 16
ORDER BY age DESC;""")

    show(conn, "JOIN: each course and its teacher", """
SELECT courses.course_name, teachers.teacher_name
FROM courses
JOIN teachers ON courses.teacher_id = teachers.id;""")

    show(conn, "Two JOINs: who takes which course", """
SELECT students.student_name, courses.course_name
FROM enrollments
JOIN students ON enrollments.student_id = students.id
JOIN courses  ON enrollments.course_id  = courses.id;""")

    # Foreign keys at work: there is no teacher number 99
    print("\n--- Data integrity check ---")
    try:
        conn.execute("INSERT INTO courses (course_name, teacher_id) VALUES ('Chemistry', 99);")
    except sqlite3.IntegrityError as error:
        print("The database refused the row:", error)

    conn.close()
    print(f"\nDone: the database is saved in {DB_FILE}")


if __name__ == "__main__":
    main()
