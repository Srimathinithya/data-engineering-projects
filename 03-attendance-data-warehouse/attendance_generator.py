import os
import csv
import random
from datetime import datetime, timedelta

def generate_mock_data():
    os.makedirs("raw_logs", exist_ok=True)
    
    # 1. Generate Student Metadata
    students = [
        {"student_key": 1001, "name": "Alice Johnson", "email": "alice@univ.edu", "department": "Computer Science", "enrollment_year": 2024},
        {"student_key": 1002, "name": "Bob Smith", "email": "bob@univ.edu", "department": "Computer Science", "enrollment_year": 2024},
        {"student_key": 1003, "name": "Charlie Brown", "email": "charlie@univ.edu", "department": "Electrical Engineering", "enrollment_year": 2023},
        {"student_key": 1004, "name": "Diana Prince", "email": "diana@univ.edu", "department": "Mechanical Engineering", "enrollment_year": 2025},
        {"student_key": 1005, "name": "Evan Wright", "email": "evan@univ.edu", "department": "Electrical Engineering", "enrollment_year": 2024},
    ]
    
    with open("raw_logs/students.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["student_key", "name", "email", "department", "enrollment_year"])
        writer.writeheader()
        writer.writerows(students)

    # 2. Generate Course Metadata
    courses = [
        {"course_key": "CS101", "course_name": "Introduction to Programming", "credits": 4, "department": "Computer Science"},
        {"course_key": "EE201", "course_name": "Circuit Analysis", "credits": 3, "department": "Electrical Engineering"},
        {"course_key": "ME101", "course_name": "Engineering Graphics", "credits": 3, "department": "Mechanical Engineering"},
    ]
    
    with open("raw_logs/courses.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["course_key", "course_name", "credits", "department"])
        writer.writeheader()
        writer.writerows(courses)

    # 3. Generate Daily Logs for a range of dates in May 2026
    start_date = datetime(2026, 5, 12)
    device_ids = ["DEV-ROOM-101", "DEV-ROOM-202", "DEV-ROOM-303"]
    statuses = ["PRESENT", "PRESENT", "PRESENT", "LATE", "ABSENT"] # weight present
    
    logs = []
    
    # Generate logs for 5 weekdays
    for day_offset in range(5):
        current_date = start_date + timedelta(days=day_offset)
        # Skip weekends
        if current_date.weekday() >= 5:
            continue
            
        for student in students:
            # Map course depending on department
            if student["department"] == "Computer Science":
                course = "CS101"
            elif student["department"] == "Electrical Engineering":
                course = "EE201"
            else:
                course = "ME101"
                
            status = random.choice(statuses)
            
            # Setup check in timestamp
            if status != "ABSENT":
                # Class starts at 09:00 AM
                if status == "PRESENT":
                    check_in_time = current_date.replace(hour=8, minute=random.randint(45, 59), second=random.randint(0, 59))
                else: # LATE
                    check_in_time = current_date.replace(hour=9, minute=random.randint(1, 15), second=random.randint(0, 59))
                check_in_str = check_in_time.strftime("%Y-%m-%d %H:%M:%S")
            else:
                check_in_str = ""
                
            logs.append({
                "student_id": student["student_key"],
                "course_code": course,
                "date": current_date.strftime("%Y-%m-%d"),
                "status": status,
                "check_in_time": check_in_str,
                "device_id": random.choice(device_ids) if status != "ABSENT" else ""
            })
            
    with open("raw_logs/attendance_raw.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["student_id", "course_code", "date", "status", "check_in_time", "device_id"])
        writer.writeheader()
        writer.writerows(logs)

    print("Successfully generated mock source log files in 'raw_logs/' folder.")

if __name__ == "__main__":
    generate_mock_data()
