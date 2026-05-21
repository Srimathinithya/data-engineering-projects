from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List

class StudentSchema(BaseModel):
    student_id: int = Field(..., description="Unique 4-digit Student ID")
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    department: str = Field(..., min_length=2)
    enrollment_year: int = Field(..., ge=2020, le=2028)
    courses: Optional[List[str]] = []

    class Config:
        json_schema_extra = {
            "example": {
                "student_id": 2001,
                "name": "Jane Doe",
                "email": "jane.doe@univ.edu",
                "department": "Computer Science",
                "enrollment_year": 2025,
                "courses": ["CS101", "MATH201"]
            }
        }

class UpdateStudentSchema(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    department: Optional[str] = None
    enrollment_year: Optional[int] = None
    courses: Optional[List[str]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Jane Smith",
                "department": "Electrical Engineering"
            }
        }
