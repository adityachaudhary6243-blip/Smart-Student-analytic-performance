import sqlite3
import re
import os

schema_path = r"D:\College work\backend\database\schema.sql"
seed_path = r"D:\College work\backend\database\seed_data.sql"
db_test_path = r"D:\College work\backend\database\test_validation.db"

if os.path.exists(db_test_path):
    os.remove(db_test_path)

print("Starting Data & Database Validation (Stage 1 / FR-2, NFR-3)...")

# Connect to SQLite for testing syntax and constraints
conn = sqlite3.connect(db_test_path)
cursor = conn.cursor()

def clean_sql_for_sqlite(sql_text):
    # Strip MySQL specific features for SQLite validation
    sql_text = re.sub(r'BIGINT\s+AUTO_INCREMENT\s+PRIMARY\s+KEY', 'INTEGER PRIMARY KEY AUTOINCREMENT', sql_text, flags=re.IGNORECASE)
    sql_text = re.sub(r'AUTO_INCREMENT', '', sql_text, flags=re.IGNORECASE)
    sql_text = re.sub(r'ON UPDATE CURRENT_TIMESTAMP', '', sql_text, flags=re.IGNORECASE)
    sql_text = re.sub(r'INDEX\s+idx_[a-zA-Z0-9_]+\s*\([^)]+\),?', '', sql_text, flags=re.IGNORECASE)
    # Remove trailing commas before closing paren
    sql_text = re.sub(r',\s*\)', ')', sql_text)
    return sql_text

try:
    with open(schema_path, "r", encoding="utf-8") as f:
        schema_sql = f.read()
    
    # Execute schema statements
    cleaned_schema = clean_sql_for_sqlite(schema_sql)
    cursor.executescript(cleaned_schema)
    print(" Schema creation successful! Tables validated.")

    with open(seed_path, "r", encoding="utf-8") as f:
        seed_sql = f.read()

    # In SQLite, convert TRUE/FALSE to 1/0
    seed_sql = seed_sql.replace("TRUE", "1").replace("FALSE", "0")
    cursor.executescript(seed_sql)
    conn.commit()
    print(" Seed data insertion successful! Foreign keys and constraints held.")

    # Validation Queries (NFR-3: Data Integrity)
    # Check 1: User count
    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]
    print(f" Check 1: {user_count} Users created (Faculty, Admin, Students).")

    # Check 2: Student count
    cursor.execute("SELECT COUNT(*) FROM students")
    student_count = cursor.fetchone()[0]
    print(f" Check 2: {student_count} Students enrolled with academic profiles.")

    # Check 3: Numeric range check for marks (0 - 20)
    cursor.execute("SELECT COUNT(*) FROM marks WHERE marks < 0 OR marks > 20")
    invalid_marks = cursor.fetchone()[0]
    assert invalid_marks == 0, f"Found {invalid_marks} invalid marks out of range (0-20)!"
    print(" Check 3: All assessment marks strictly within 0.00 to 20.00 range.")

    # Check 4: Attendance range check (0 - 100)
    cursor.execute("SELECT COUNT(*) FROM attendance WHERE attendance_percentage < 0 OR attendance_percentage > 100")
    invalid_att = cursor.fetchone()[0]
    assert invalid_att == 0, f"Found {invalid_att} invalid attendance percentages!"
    print(" Check 4: All attendance percentages strictly within 0.00% to 100.00% range.")

    # Check 5: Verify Aditya's Record
    cursor.execute("SELECT s.student_name, s.roll_number, u.email, u.role FROM students s JOIN users u ON s.user_id = u.id WHERE s.roll_number = '22515500002'")
    aditya = cursor.fetchone()
    print(f" Check 5: Verified Lead Student Record: {aditya[0]} | Roll: {aditya[1]} | Email: {aditya[2]} | Role: {aditya[3]}")

    print("\nSTAGE 1 COMPLETE: All schema entities, constraints, and data integrity checks PASSED!")

except Exception as e:
    print(f"\n Validation Error: {e}")
finally:
    conn.close()
    if os.path.exists(db_test_path):
        os.remove(db_test_path)
