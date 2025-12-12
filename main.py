from fastapi import FastAPI, Depends, HTTPException, status, Query
from pydantic import BaseModel

import db
import models
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
)

app = FastAPI()


@app.get("/ping")
def ping_pong():
    return {"ping": "pong"}


# ============================================================
#                      AUTH
# ============================================================

class RegisterRequest(BaseModel):
    full_name: str
    username: str
    password: str
    role: str = "student"   # student | teacher | admin


class LoginRequest(BaseModel):
    username: str
    password: str


@app.post("/auth/sign-up", status_code=status.HTTP_201_CREATED)
def register(body: RegisterRequest):
    existing = db.get_user_by_username(body.username)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already exists",
        )

    password_hash = hash_password(body.password)
    db.create_user(body.full_name, body.username, password_hash, body.role)

    return models.CommonResponse(message="User created successfully")


@app.post("/auth/sign-in")
def login(body: LoginRequest):
    user = db.get_user_by_username(body.username)

    if not user or not verify_password(body.password, user[3]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    # (id, full_name, username, password_hash, role)
    token = create_access_token({"sub": user[2], "role": user[4]})

    return {"access_token": token, "token_type": "bearer"}

# ---------- CLASSES CRUD ----------

@app.post("/classes", status_code=201)
def create_class(body: models.Class, user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Only admin can create classes")

    if not body.name:
        raise HTTPException(400, "Name required")

    db.create_class(body.name)
    return models.CommonResponse(message="Class created successfully")


@app.get("/classes")
def get_classes(user=Depends(get_current_user)):
    rows = db.get_all_classes()
    return {"classes": rows}


@app.get("/classes/{class_id}")
def get_class_by_id(class_id: int, user=Depends(get_current_user)):
    row = db.get_class_by_id(class_id)
    if not row:
        raise HTTPException(404, "Class not found")
    return {"class": row}


@app.put("/classes/{class_id}")
def update_class(class_id: int, body: models.Class, user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Only admin can update classes")

    db.update_class(class_id, body.name)
    return models.CommonResponse(message="Class updated successfully")


@app.delete("/classes/{class_id}")
def delete_class(class_id: int, user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Only admin can delete classes")

    db.delete_class(class_id)
    return models.CommonResponse(message="Class deleted successfully")


# ---------- SUBJECTS CRUD ----------

@app.post("/subjects", status_code=201)
def create_subject(body: models.Subject, user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Only admin can create subjects")

    db.create_subject(body.name)
    return models.CommonResponse(message="Subject created successfully")


@app.get("/subjects")
def get_subjects(user=Depends(get_current_user)):
    return {"subjects": db.get_all_subjects()}


@app.get("/subjects/{subject_id}")
def get_subject_by_id(subject_id: int, user=Depends(get_current_user)):
    row = db.get_subject_by_id(subject_id)
    if not row:
        raise HTTPException(404, "Subject not found")
    return {"subject": row}


@app.put("/subjects/{subject_id}")
def update_subject(
        subject_id: int,
        body: models.Subject,
        user=Depends(get_current_user),
):
    if user["role"] != "admin":
        raise HTTPException(403, "Only admin can update subjects")

    db.update_subject(subject_id, body.name)
    return models.CommonResponse(message="Subject updated successfully")


@app.delete("/subjects/{subject_id}")
def delete_subject(subject_id: int, user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Only admin can delete subjects")

    db.delete_subject(subject_id)
    return models.CommonResponse(message="Subject deleted successfully")

# ---------- TEACHERS CRUD ----------

@app.post("/teachers", status_code=201)
def create_teacher(body: models.Teacher, user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Only admin can create teachers")

    if not body.full_name or not body.subject_id:
        raise HTTPException(400, "Fill all fields")

    db.create_teacher(body.full_name, body.subject_id)
    return models.CommonResponse(message="Teacher created successfully")


@app.get("/teachers")
def get_teachers(user=Depends(get_current_user)):
    return {"teachers": db.get_all_teachers()}


@app.get("/teachers/{teacher_id}")
def get_teacher_by_id(teacher_id: int, user=Depends(get_current_user)):
    row = db.get_teacher_by_id(teacher_id)
    if not row:
        raise HTTPException(404, "Teacher not found")
    return {"teacher": row}


@app.put("/teachers/{teacher_id}")
def update_teacher(
        teacher_id: int,
        body: models.Teacher,
        user=Depends(get_current_user),
):
    if user["role"] != "admin":
        raise HTTPException(403, "Only admin can update teachers")

    db.update_teacher(teacher_id, body.full_name, body.subject_id)
    return models.CommonResponse(message="Teacher updated successfully")


@app.delete("/teachers/{teacher_id}")
def delete_teacher(teacher_id: int, user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Only admin can delete teachers")

    db.delete_teacher(teacher_id)
    return models.CommonResponse(message="Teacher deleted successfully")

# ---------- STUDENTS CRUD ----------

@app.post("/students", status_code=201)
def create_student(body: models.Student, user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Only admin can create students")

    db.create_student(body.full_name, body.class_id)
    return models.CommonResponse(message="Student created successfully")


@app.get("/students")
def get_students(
        class_id: int | None = Query(default=None),
        user=Depends(get_current_user),
):
    return {"students": db.get_all_students(class_id)}


@app.get("/students/{student_id}")
def get_student_by_id(student_id: int, user=Depends(get_current_user)):
    row = db.get_student_by_id(student_id)
    if not row:
        raise HTTPException(404, "Student not found")
    return {"student": row}


@app.put("/students/{student_id}")
def update_student(
        student_id: int,
        body: models.Student,
        user=Depends(get_current_user),
):
    if user["role"] != "admin":
        raise HTTPException(403, "Only admin can update students")

    db.update_student(student_id, body.full_name, body.class_id)
    return models.CommonResponse(message="Student updated successfully")


@app.delete("/students/{student_id}")
def delete_student(student_id: int, user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Only admin can delete students")

    db.delete_student(student_id)
    return models.CommonResponse(message="Student deleted successfully")

# ---------- GRADES CRUD ----------

@app.post("/grades", status_code=201)
def create_grade(body: models.Grade, user=Depends(get_current_user)):
    if user["role"] not in ["teacher", "admin"]:
        raise HTTPException(403, "Only teachers/admins can add grades")

    db.add_grade(body.student_id, body.subject_id, body.grade, body.date)
    return models.CommonResponse(message="Grade created successfully")


@app.get("/grades")
def get_all_grades(user=Depends(get_current_user)):
    if user["role"] not in ["teacher", "admin"]:
        raise HTTPException(403, "Only teachers/admins can view all grades")

    return {"grades": db.get_all_grades()}


@app.get("/grades/{grade_id}")
def get_grade_by_id(grade_id: int, user=Depends(get_current_user)):
    row = db.get_grade_by_id(grade_id)
    if not row:
        raise HTTPException(404, "Grade not found")
    return {"grade": row}


@app.put("/grades/{grade_id}")
def update_grade(
        grade_id: int,
        body: models.Grade,
        user=Depends(get_current_user),
):
    if user["role"] not in ["teacher", "admin"]:
        raise HTTPException(403, "Not allowed")

    db.update_grade(grade_id, body.student_id, body.subject_id, body.grade, body.date)
    return models.CommonResponse(message="Grade updated successfully")


@app.delete("/grades/{grade_id}")
def delete_grade(grade_id: int, user=Depends(get_current_user)):
    if user["role"] not in ["teacher", "admin"]:
        raise HTTPException(403, "Not allowed")

    db.delete_grade(grade_id)
    return models.CommonResponse(message="Grade deleted successfully")


# ---------- USERS CRUD ----------

@app.get("/users")
def get_all_users(user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Only admin can view users")

    users = db.get_all_users()
    return {"users": users}


@app.get("/users/{user_id}")
def get_user_by_id(user_id: int, user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Only admin can view users")

    result = db.get_user_by_id(user_id)
    if not result:
        raise HTTPException(404, "User not found")

    return {"user": result}


@app.put("/users/{user_id}")
def update_user(
        user_id: int,
        body: models.User,
        user=Depends(get_current_user),
):
    if user["role"] != "admin":
        raise HTTPException(403, "Only admin can update users")

    db.update_user(user_id, body.full_name, body.username, body.role)
    return models.CommonResponse(message="User updated successfully")


@app.delete("/users/{user_id}")
def delete_user(user_id: int, user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Only admin can delete users")

    db.delete_user(user_id)
    return models.CommonResponse(message="User deleted successfully")
