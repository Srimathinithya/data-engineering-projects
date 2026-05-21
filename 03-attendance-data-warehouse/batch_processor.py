import os
import sys
import logging
import psycopg2
import pandas as pd
from datetime import datetime

# Setup logger
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Connection parameters for custom warehouse port 5433
DB_HOST = "localhost"
DB_PORT = 5433
DB_NAME = "attendance_dw"
DB_USER = "dw_admin"
DB_PASSWORD = "dw_password123"

def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )

def setup_date_dimension(conn, dates_series):
    """Populates the Date Dimension table dynamically from data dates."""
    cursor = conn.cursor()
    logger.info("Updating Date Dimension...")
    
    unique_dates = pd.to_datetime(dates_series.unique())
    for dt in unique_dates:
        date_key = int(dt.strftime("%Y%m%d"))
        day_name = dt.strftime("%A")
        day_of_month = dt.day
        month_name = dt.strftime("%B")
        quarter = (dt.month - 1) // 3 + 1
        year = dt.year
        is_weekend = dt.weekday() >= 5
        
        insert_query = """
            INSERT INTO dim_date (date_key, date, day_name, day_of_month, month_name, quarter, year, is_weekend)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (date_key) DO NOTHING;
        """
        cursor.execute(insert_query, (date_key, dt.date(), day_name, day_of_month, month_name, quarter, year, is_weekend))
        
    conn.commit()
    cursor.close()
    logger.info("Date Dimension updated.")

def load_dimension_tables(conn):
    """Loads Students and Courses CSV metadata into dimensions."""
    cursor = conn.cursor()
    logger.info("Loading Dimension tables...")

    # Load Students
    if os.path.exists("raw_logs/students.csv"):
        students_df = pd.read_csv("raw_logs/students.csv")
        for _, row in students_df.iterrows():
            cursor.execute("""
                INSERT INTO dim_student (student_key, name, email, department, enrollment_year)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (student_key) DO UPDATE SET
                    name = EXCLUDED.name,
                    email = EXCLUDED.email,
                    department = EXCLUDED.department,
                    enrollment_year = EXCLUDED.enrollment_year;
            """, (int(row['student_key']), row['name'], row['email'], row['department'], int(row['enrollment_year'])))

    # Load Courses
    if os.path.exists("raw_logs/courses.csv"):
        courses_df = pd.read_csv("raw_logs/courses.csv")
        for _, row in courses_df.iterrows():
            cursor.execute("""
                INSERT INTO dim_course (course_key, course_name, credits, department)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (course_key) DO UPDATE SET
                    course_name = EXCLUDED.course_name,
                    credits = EXCLUDED.credits,
                    department = EXCLUDED.department;
            """, (row['course_key'], row['course_name'], int(row['credits']), row['department']))

    conn.commit()
    cursor.close()
    logger.info("Dimension tables populated.")

def load_fact_table(conn):
    """Loads raw attendance logs, transforms columns, maps foreign keys, and inserts into partitioned fact table."""
    cursor = conn.cursor()
    logger.info("Loading Fact Table...")
    
    if not os.path.exists("raw_logs/attendance_raw.csv"):
        logger.error("Raw attendance file not found! Please run attendance_generator.py first.")
        return
        
    raw_df = pd.read_csv("raw_logs/attendance_raw.csv")
    setup_date_dimension(conn, raw_df['date'])

    for _, row in raw_df.iterrows():
        # Clean check_in_time
        check_in = row['check_in_time']
        check_in_ts = datetime.strptime(check_in, "%Y-%m-%d %H:%M:%S") if pd.notna(check_in) and check_in != "" else None
        
        # Calculate Date Key (YYYYMMDD)
        dt = pd.to_datetime(row['date'])
        date_key = int(dt.strftime("%Y%m%d"))
        
        # Map device
        device_id = row['device_id'] if pd.notna(row['device_id']) and row['device_id'] != "" else None
        
        # Check if record already exists to make script idempotent
        cursor.execute("""
            SELECT fact_id FROM fact_attendance 
            WHERE student_key = %s AND course_key = %s AND date_key = %s
        """, (int(row['student_id']), row['course_code'], date_key))
        
        exists = cursor.fetchone()
        
        if not exists:
            cursor.execute("""
                INSERT INTO fact_attendance (student_key, course_key, date_key, status, check_in_time, device_id)
                VALUES (%s, %s, %s, %s, %s, %s);
            """, (int(row['student_id']), row['course_code'], date_key, row['status'], check_in_ts, device_id))
            
    conn.commit()
    cursor.close()
    logger.info("Fact Table load complete.")

def main():
    logger.info("Starting Batch Processing pipeline...")
    
    # Try using Spark for large-scale data modeling (or show Spark logic structure)
    try:
        from pyspark.sql import SparkSession
        spark = SparkSession.builder \
            .appName("AttendanceDWBatch") \
            .config("spark.jars", "postgresql-42.6.0.jar") \
            .getOrCreate()
        logger.info("Spark Session established. (Using PySpark configuration)")
        # In a real environment, you would use:
        # df = spark.read.csv("raw_logs/attendance_raw.csv", header=True)
        # transform and write via JDBC
        spark.stop()
    except Exception as spark_err:
        logger.info(f"PySpark not initialized locally: {spark_err}. Proceeding with optimized Pandas-to-SQL batch ETL engine.")
        
    try:
        conn = get_db_connection()
        load_dimension_tables(conn)
        load_fact_table(conn)
        conn.close()
        logger.info("Batch execution finished successfully.")
    except Exception as e:
        logger.error(f"ETL Execution failed: {e}")
        logger.info("Ensure the Docker container is running by typing: docker-compose up -d")

if __name__ == "__main__":
    main()
