# db.py
import psycopg2

import models

# DB connection

conn = psycopg2.connect(
    dbname="electronic_diary",
    host="localhost",
    user="postgres",
    password="saboathon0608",
    port="5432",
)
conn.autocommit = True


# ============================================================
# USERS
# ============================================================
def create_user(full_name: str, username: str, password_hash: str, role: str):
    with conn.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO users (full_name, username, password_hash, role)
            VALUES (%s, %s, %s, %s)
            RETURNING id, full_name, username, password_hash, role
            """,
            (full_name, username, password_hash, role),
        )
        return cursor.fetchone()


def get_user_by_username(username: str):
    with conn.cursor() as cursor:
        cursor.execute(
            """
            SELECT id, full_name, username, password_hash, role
            FROM users
            WHERE username = %s
            """,
            (username,),
        )
        return cursor.fetchone()


def update_user_role(username: str, role: str):
    with conn.cursor() as cursor:
        cursor.execute(
            "UPDATE users SET role = %s WHERE username = %s",
            (role, username),
        )


# ============================================================
# CLASSES
# ============================================================
def create_class(name: str):
    with conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO classes (name) VALUES (%s) RETURNING id, name",
            (name,),
        )
        return cursor.fetchone()


def get_all_classes():
    with conn.cursor() as cursor:
        cursor.execute("SELECT id, name FROM classes")
        return cursor.fetchall()

def update_class(class_id: int, name: str):
    with conn.cursor() as cursor:
        cursor.execute(
            """
            UPDATE classes
            SET name = %s
            WHERE id = %s
            RETURNING id, name
            """,
            (name, class_id),
        )
        return cursor.fetchone()


def delete_class(class_id: int):
    with conn.cursor() as cursor:
        cursor.execute(
            "DELETE FROM classes WHERE id = %s RETURNING id",
            (class_id,),
        )
        return cursor.fetchone()

# ============================================================
# SUBJECTS
# ============================================================
def create_subject(name: str):
    with conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO subjects (name) VALUES (%s) RETURNING id, name",
            (name,),
        )
        return cursor.fetchone()


def get_all_subjects():
    with conn.cursor() as cursor:
        cursor.execute("SELECT id, name FROM subjects")
        return cursor.fetchall()

def update_subject(subject_id: int, name: str):
    with conn.cursor() as cursor:
        cursor.execute(
            """
            UPDATE subjects
            SET name = %s
            WHERE id = %s
            RETURNING id, name
            """,
            (name, subject_id),
        )
        return cursor.fetchone()


def delete_subject(subject_id: int):
    with conn.cursor() as cursor:
        cursor.execute(
            "DELETE FROM subjects WHERE id = %s RETURNING id",
            (subject_id,),
        )
        return cursor.fetchone()

# ============================================================
# TEACHERS
# ============================================================
def create_teacher(full_name: str, subject_id: int):
    with conn.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO teachers (full_name, subject_id)
            VALUES (%s, %s)
            RETURNING id, full_name, subject_id
            """,
            (full_name, subject_id),
        )
        return cursor.fetchone()


def get_all_teachers():
    with conn.cursor() as cursor:
        cursor.execute("SELECT id, full_name, subject_id FROM teachers")
        return cursor.fetchall()

def update_teacher(teacher_id: int, full_name: str):
    with conn.cursor() as cursor:
        cursor.execute(
            """
            UPDATE teachers
            SET full_name = %s
            WHERE id = %s
            RETURNING id, name
            """,
            (full_name, teacher_id),
        )
        return cursor.fetchone()


def delete_teacher(teacher_id: int):
    with conn.cursor() as cursor:
        cursor.execute(
            "DELETE FROM teachers WHERE id = %s RETURNING id",
            (teacher_id,),
        )
        return cursor.fetchone()

# ============================================================
# STUDENTS
# ============================================================
def create_student(full_name: str, class_id: int):
    with conn.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO students (full_name, class_id)
            VALUES (%s, %s)
            RETURNING id, full_name, class_id
            """,
            (full_name, class_id),
        )
        return cursor.fetchone()


def get_all_students(class_id: int | None):
    with conn.cursor() as cursor:
        if class_id:
            cursor.execute(
                """
                SELECT id, full_name, class_id
                FROM students
                WHERE class_id = %s
                """,
                (class_id,),
            )
        else:
            cursor.execute(
                "SELECT id, full_name, class_id FROM students"
            )

        return cursor.fetchall()

def update_student(student_id: int, name: str):
    with conn.cursor() as cursor:
        cursor.execute(
            """
            UPDATE students
            SET name = %s
            WHERE id = %s
            RETURNING id, name
            """,
            (name, student_id),
        )
        return cursor.fetchone()


def delete_student(student_id: int):
    with conn.cursor() as cursor:
        cursor.execute(
            "DELETE FROM students WHERE id = %s RETURNING id",
            (student_id,),
        )
        return cursor.fetchone()

# ============================================================
# GRADES
# ============================================================
def add_grade(student_id: int, subject_id: int, grade: int, date: str):
    with conn.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO grades (student_id, subject_id, grade, date)
            VALUES (%s, %s, %s, %s)
            RETURNING id, student_id, subject_id, grade, date
            """,
            (student_id, subject_id, grade, date),
        )
        return cursor.fetchone()


def get_student_grades(student_id: int):
    with conn.cursor() as cursor:
        cursor.execute(
            """
            SELECT g.id, g.grade, g.date, s.name
            FROM grades g
            JOIN subjects s ON g.subject_id = s.id
            WHERE g.student_id = %s
            ORDER BY g.date DESC
            """,
            (student_id,),
        )
        return cursor.fetchall()


def get_class_grades(class_id: int, subject_id: int | None):
    with conn.cursor() as cursor:
        if subject_id:
            cursor.execute(
                """
                SELECT st.full_name, g.grade, g.date, s.name
                FROM grades g
                JOIN students st ON g.student_id = st.id
                JOIN subjects s ON g.subject_id = s.id
                WHERE st.class_id = %s AND g.subject_id = %s
                """,
                (class_id, subject_id),
            )
        else:
            cursor.execute(
                """
                SELECT st.full_name, g.grade, g.date, s.name
                FROM grades g
                JOIN students st ON g.student_id = st.id
                JOIN subjects s ON g.subject_id = s.id
                WHERE st.class_id = %s
                """,
                (class_id,),
            )

        return cursor.fetchall()
