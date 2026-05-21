from fastapi import FastAPI, HTTPException, status
from app.database import db_client
from app.models import StudentSchema, UpdateStudentSchema
from typing import List

app = FastAPI(
    title="Student Information & Data Management API",
    description="Scalable administrative student registry backed by MongoDB",
    version="1.0.0"
)

@app.get("/", tags=["Root"])
def read_root():
    return {"message": "Welcome to Student Information API. MongoDB and FastAPI ready."}

@app.post("/students", response_model=StudentSchema, status_code=status.HTTP_201_CREATED, tags=["Students"])
def create_student(student: StudentSchema):
    collection = db_client.collection
    # Check if student already exists
    existing = collection.find_one({"student_id": student.student_id})
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Student with ID {student.student_id} already exists."
        )
    
    student_dict = student.dict()
    collection.insert_one(student_dict)
    return student

@app.get("/students/{student_id}", response_model=StudentSchema, tags=["Students"])
def get_student(student_id: int):
    collection = db_client.collection
    student = collection.find_one({"student_id": student_id})
    if not student:
        raise HTTPException(
            status_code=404,
            detail=f"Student with ID {student_id} not found."
        )
    return student

@app.put("/students/{student_id}", response_model=StudentSchema, tags=["Students"])
def update_student(student_id: int, student_data: UpdateStudentSchema):
    collection = db_client.collection
    # Check if student exists
    existing = collection.find_one({"student_id": student_id})
    if not existing:
        raise HTTPException(
            status_code=404,
            detail=f"Student with ID {student_id} not found."
        )
    
    update_dict = {k: v for k, v in student_data.dict().items() if v is not None}
    if update_dict:
        collection.update_one({"student_id": student_id}, {"$set": update_dict})
        
    updated_student = collection.find_one({"student_id": student_id})
    return updated_student

@app.delete("/students/{student_id}", tags=["Students"])
def delete_student(student_id: int):
    collection = db_client.collection
    result = collection.delete_one({"student_id": student_id})
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail=f"Student with ID {student_id} not found."
        )
    return {"message": f"Student with ID {student_id} deleted successfully."}

@app.get("/students/department/{dept}", response_model=List[StudentSchema], tags=["Students"])
def get_students_by_department(dept: str):
    collection = db_client.collection
    # Case-insensitive query leveraging indexes
    cursor = collection.find({"department": {"$regex": f"^{dept}$", "$options": "i"}})
    students = list(cursor)
    return students
