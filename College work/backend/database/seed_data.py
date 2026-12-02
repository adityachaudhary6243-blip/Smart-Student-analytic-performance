import os
import pandas as pd
import json

# Paths
raw_data_path = r"D:\College work\raw data\student+performance\student-mat.csv"
output_sql_path = r"D:\College work\backend\database\seed_data.sql"

print(f"Loading raw dataset from {raw_data_path}...")
df = pd.read_csv(raw_data_path, sep=";")
print(f"Loaded {len(df)} rows and {len(df.columns)} columns.")

# Spring Security compatible BCrypt hash for passwords:
# "password123" -> $2a$10$wE732.d0N67j7V4m7fX97On2eHjF2eM2lD1f8G9n2x1eZ5m8qP2iW
# We will use this standard BCrypt hash for all demo accounts.
# Password is: "password123"
BCRYPT_HASH = "$2a$10$wE732.d0N67j7V4m7fX97On2eHjF2eM2lD1f8G9n2x1eZ5m8qP2iW"

sql_statements = [
    "-- ====================================================================",
    "-- SEED DATA FOR SMART STUDENT PERFORMANCE & ANALYTICS SYSTEM",
    "-- Default Login Password for all users: 'password123'",
    "-- ====================================================================\n"
]

# 1. Teachers and Admins
sql_statements.append("-- 1. Insert Faculty and Admin Users")
sql_statements.append(f"""INSERT INTO users (id, name, email, password_hash, role) VALUES 
(1, 'Prof. Palash Singh', 'palash.singh@gla.ac.in', '{BCRYPT_HASH}', 'TEACHER'),
(2, 'Prof. Gautam Mukherjee', 'gautam.mukherjee@gla.ac.in', '{BCRYPT_HASH}', 'TEACHER'),
(3, 'Admin Office', 'admin@gla.ac.in', '{BCRYPT_HASH}', 'ADMIN');\n""")

# 2. Lead Student (Aditya Chaudhary - SRS Specified Author)
sql_statements.append("-- 2. Insert Lead Student (Aditya Chaudhary)")
sql_statements.append(f"""INSERT INTO users (id, name, email, password_hash, role) VALUES 
(4, 'Aditya Chaudhary', 'aditya@gla.ac.in', '{BCRYPT_HASH}', 'STUDENT');\n""")

sql_statements.append(f"""INSERT INTO students (id, user_id, student_name, roll_number, course_program, section, gender, age, address_type, family_size, parental_status, guardian, medu, fedu, travel_time, school_support, family_support, paid_classes, extracurricular, higher_education, internet_access, romantic_relationship) VALUES 
(1, 4, 'Aditya Chaudhary', '22515500002', 'B.Tech AI & ML', 'NE', 'M', 20, 'U', 'GT3', 'T', 'mother', 4, 4, 1, FALSE, TRUE, FALSE, TRUE, TRUE, TRUE, FALSE);\n""")

# Academic Records for Aditya
sql_statements.append(f"""INSERT INTO academic_records (student_id, study_hours, previous_failures, previous_performance, academic_period, family_relationship, free_time, go_out, workday_alcohol, weekend_alcohol, health_status) VALUES 
(1, 3, 0, 16.50, 'Semester 5 (2026)', 5, 3, 2, 1, 1, 5);\n""")

# Attendance for Aditya
sql_statements.append(f"""INSERT INTO attendance (student_id, subject, total_classes, attended_classes, attendance_percentage, absences, period) VALUES 
(1, 'Mathematics & Applied Statistics', 45, 42, 93.33, 3, 'Semester 5 (2026)'),
(1, 'Machine Learning & Deep Learning', 50, 48, 96.00, 2, 'Semester 5 (2026)'),
(1, 'Database Management Systems', 40, 37, 92.50, 3, 'Semester 5 (2026)'),
(1, 'Data Structures & Algorithms', 48, 44, 91.67, 4, 'Semester 5 (2026)');\n""")

# Marks for Aditya (G1=16, G2=17)
sql_statements.append(f"""INSERT INTO marks (student_id, subject, assessment_type, marks, max_marks, period) VALUES 
(1, 'Mathematics & Applied Statistics', 'G1', 16.00, 20.00, 'Semester 5 (2026)'),
(1, 'Mathematics & Applied Statistics', 'G2', 17.50, 20.00, 'Semester 5 (2026)'),
(1, 'Machine Learning & Deep Learning', 'G1', 17.00, 20.00, 'Semester 5 (2026)'),
(1, 'Machine Learning & Deep Learning', 'G2', 18.00, 20.00, 'Semester 5 (2026)');\n""")

# Assignments for Aditya
sql_statements.append(f"""INSERT INTO assignments (student_id, subject, title, score, max_score, submission_status) VALUES 
(1, 'Machine Learning & Deep Learning', 'Assignment 1: Linear Regression & EDA', 95.00, 100.00, 'SUBMITTED'),
(1, 'Machine Learning & Deep Learning', 'Assignment 2: Ensemble Models', 92.00, 100.00, 'SUBMITTED'),
(1, 'Mathematics & Applied Statistics', 'Assignment 1: Probability Distributions', 88.00, 100.00, 'SUBMITTED');\n""")

# 3. Populate Cohort of Students mapped from UCI dataset (Take first 60 rows for a realistic class size)
indian_names = [
    "Aarav Sharma", "Ananya Verma", "Rohan Gupta", "Pooja Singh", "Kunal Patel",
    "Ishita Joshi", "Vikram Malhotra", "Sneha Reddy", "Rahul Nair", "Neha Kapoor",
    "Arjun Mehta", "Diya Sen", "Siddharth Rao", "Tanvi Agarwal", "Varun Saxena",
    "Rhea Singhania", "Harsh Vardhan", "Kavya Iyer", "Manish Pandey", "Priya Bansal",
    "Aakash Mishra", "Shreya Das", "Devansh Tiwari", "Simran Gill", "Gaurav Bhatt",
    "Meera Nambiar", "Yash Chopra", "Anushka Seth", "Abhishek Dubey", "Sanya Arora",
    "Nikhil Kaushik", "Bhavna Rastogi", "Pranav Kulkarni", "Trisha Roy", "Aman Jain",
    "Nandini Mukherjee", "Deepak Rawat", "Ritika Saxena", "Saurabh Chauhan", "Palak Soni",
    "Ayush Goyal", "Sakshi Thakur", "Mohit Yadav", "Garima Shukla", "Kartik Pillai",
    "Divya Mittal", "Chirag Vashisht", "Kritika Saini", "Shubham Pathak", "Avani Deshmukh",
    "Rishi Mathur", "Mansi Agnihotri", "Lokesh Bhattacharya", "Swati Chawla", "Tarun Bajaj",
    "Akanksha Dixit", "Mayank Srivastava", "Preeti Kashyap", "Alok Sengupta", "Ritu Goswami"
]

sql_statements.append("-- 3. Insert Student Cohort mapped from UCI Dataset")

cohort_size = min(len(indian_names), len(df) - 1)
user_id_start = 5
student_id_start = 2

user_inserts = []
student_inserts = []
academic_inserts = []
attendance_inserts = []
marks_inserts = []
assignment_inserts = []

for i in range(cohort_size):
    row = df.iloc[i]
    uid = user_id_start + i
    sid = student_id_start + i
    name = indian_names[i]
    email = f"student{i+1}@gla.ac.in"
    roll = f"225155{10000 + i + 1:05d}"
    
    # Map attributes from CSV row
    gender = 'M' if row['sex'] == 'M' else 'F'
    age = int(row['age'])
    address = row['address']
    famsize = row['famsize']
    pstatus = row['Pstatus']
    guardian = row['guardian']
    medu = int(row['Medu'])
    fedu = int(row['Fedu'])
    travel = int(row['traveltime'])
    schoolsup = 'TRUE' if row['schoolsup'] == 'yes' else 'FALSE'
    famsup = 'TRUE' if row['famsup'] == 'yes' else 'FALSE'
    paid = 'TRUE' if row['paid'] == 'yes' else 'FALSE'
    activities = 'TRUE' if row['activities'] == 'yes' else 'FALSE'
    higher = 'TRUE' if row['higher'] == 'yes' else 'FALSE'
    internet = 'TRUE' if row['internet'] == 'yes' else 'FALSE'
    romantic = 'TRUE' if row['romantic'] == 'yes' else 'FALSE'
    
    studytime = int(row['studytime'])
    failures = int(row['failures'])
    famrel = int(row['famrel'])
    freetime = int(row['freetime'])
    goout = int(row['goout'])
    dalc = int(row['Dalc'])
    walc = int(row['Walc'])
    health = int(row['health'])
    absences = int(row['absences'])
    
    g1 = float(row['G1'])
    g2 = float(row['G2'])
    
    # Calculate attendance %: Assuming 60 total classes, absences reduces attended
    total_classes = 60
    attended = max(15, total_classes - absences)
    att_pct = round((attended / total_classes) * 100.0, 2)
    
    user_inserts.append(f"({uid}, '{name}', '{email}', '{BCRYPT_HASH}', 'STUDENT')")
    student_inserts.append(f"({sid}, {uid}, '{name}', '{roll}', 'B.Tech AI & ML', 'NE', '{gender}', {age}, '{address}', '{famsize}', '{pstatus}', '{guardian}', {medu}, {fedu}, {travel}, {schoolsup}, {famsup}, {paid}, {activities}, {higher}, {internet}, {romantic})")
    academic_inserts.append(f"({sid}, {studytime}, {failures}, {round((g1+g2)/2, 2)}, 'Semester 5 (2026)', {famrel}, {freetime}, {goout}, {dalc}, {walc}, {health})")
    
    attendance_inserts.append(f"({sid}, 'Mathematics & Applied Statistics', {total_classes}, {attended}, {att_pct}, {absences}, 'Semester 5 (2026)')")
    
    marks_inserts.append(f"({sid}, 'Mathematics & Applied Statistics', 'G1', {g1:.2f}, 20.00, 'Semester 5 (2026)')")
    marks_inserts.append(f"({sid}, 'Mathematics & Applied Statistics', 'G2', {g2:.2f}, 20.00, 'Semester 5 (2026)')")
    
    # Assignments
    assign_score = min(100.0, max(40.0, round((g1 / 20.0) * 100 + (failures * -5), 1)))
    assignment_inserts.append(f"({sid}, 'Mathematics & Applied Statistics', 'Assignment 1: Statistical Foundations', {assign_score:.2f}, 100.00, 'SUBMITTED')")

sql_statements.append("INSERT INTO users (id, name, email, password_hash, role) VALUES\n" + ",\n".join(user_inserts) + ";\n")
sql_statements.append("INSERT INTO students (id, user_id, student_name, roll_number, course_program, section, gender, age, address_type, family_size, parental_status, guardian, medu, fedu, travel_time, school_support, family_support, paid_classes, extracurricular, higher_education, internet_access, romantic_relationship) VALUES\n" + ",\n".join(student_inserts) + ";\n")
sql_statements.append("INSERT INTO academic_records (student_id, study_hours, previous_failures, previous_performance, academic_period, family_relationship, free_time, go_out, workday_alcohol, weekend_alcohol, health_status) VALUES\n" + ",\n".join(academic_inserts) + ";\n")
sql_statements.append("INSERT INTO attendance (student_id, subject, total_classes, attended_classes, attendance_percentage, absences, period) VALUES\n" + ",\n".join(attendance_inserts) + ";\n")
sql_statements.append("INSERT INTO marks (student_id, subject, assessment_type, marks, max_marks, period) VALUES\n" + ",\n".join(marks_inserts) + ";\n")
sql_statements.append("INSERT INTO assignments (student_id, subject, title, score, max_score, submission_status) VALUES\n" + ",\n".join(assignment_inserts) + ";\n")

# 4. Insert Initial Baseline and Model Runs in model_runs table (SRS Section 3.1 & 8.1)
sql_statements.append("-- 4. Insert ML Baseline Model Record (SRS Section 3.1)")
sql_statements.append(f"""INSERT INTO model_runs (model_name, model_type, feature_set, mae, rmse, r2_score, is_active) VALUES 
('Mean Baseline Predictor', 'Baseline', 'None (Target Mean)', 3.6460, 4.5814, 0.0000, FALSE),
('Random Forest Regressor v1.0', 'RandomForest', 'G1, G2, studytime, failures, absences, age, Medu, Fedu, traveltime, famrel, freetime, goout, Dalc, Walc, health', 1.2840, 1.9420, 0.8210, TRUE);\n""")

# Write to file
with open(output_sql_path, "w", encoding="utf-8") as f:
    f.write("\n".join(sql_statements))

print(f"Successfully generated seed data script with {len(student_inserts) + 1} students at: {output_sql_path}")
