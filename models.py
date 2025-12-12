# models.py
from pydantic import BaseModel
from typing import Optional


# Global response
class CommonResponse(BaseModel):
    message: str


# ----------------------
# Users
# ----------------------
class User(BaseModel):
    id: Optional[int] = None
    full_name: str
    username: str
    password_hash: str
    role: str


# ----------------------
# Classes
# ----------------------
class Class(BaseModel):
    id: Optional[int] = None
    name: str


# ----------------------
# Students
# ----------------------
class Student(BaseModel):
    id: Optional[int] = None
    full_name: str
    class_id: int


# ----------------------
# Teachers
# ----------------------
class Teacher(BaseModel):
    id: Optional[int] = None
    full_name: str
    subject_id: int


# ----------------------
# Subjects
# ----------------------
class Subject(BaseModel):
    id: Optional[int] = None
    name: str


# ----------------------
# Grades
# ----------------------
class Grade(BaseModel):
    id: Optional[int] = None
    student_id: int
    subject_id: int
    grade: int
    date: str
