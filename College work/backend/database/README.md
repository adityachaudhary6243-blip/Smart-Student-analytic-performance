# Database Schema & Seed Data - Smart Student Performance & Analytics System

**GLA University, Greater Noida**  
**Bachelor of Technology in Artificial Intelligence & Machine Learning**  
**Author:** Aditya Chaudhary (Roll No: 22515500002 | Section: NE)  
**Supervisors:** Mr. Palash Singh | Mr. Gautam Mukherjee  
**Specification:** SRS Version 1.1 (Stage 1 Deliverable)

---

## 📌 Overview
This directory contains the relational database architecture, DDL schema, and automated data seeding pipeline for the **Smart Student Performance & Analytics System**.

The database architecture is designed in strict compliance with **SRS Section 8 (Data Requirements)** and enforces:
* **FR-1 & NFR-2:** Authentication and Role-Based Access Control (RBAC) with BCrypt password hashing.
* **FR-2 & NFR-3:** Academic data management with numeric range constraints and foreign key referential integrity.
* **FR-3 & FR-4:** Storage for assessments, attendance %, historical academic records, and ML prediction results.

---

## 🗄️ Database Entities & Structure

```mermaid
erDiagram
    USERS ||--|| STUDENTS : "user_id"
    STUDENTS ||--o{ ATTENDANCE : "student_id"
    STUDENTS ||--o{ MARKS : "student_id"
    STUDENTS ||--o{ ASSIGNMENTS : "student_id"
    STUDENTS ||--|| ACADEMIC_RECORDS : "student_id"
    STUDENTS ||--o{ PREDICTIONS : "student_id"
```

1. **`users`**: System authentication credentials (`email`, `password_hash`, `role` ∈ `['STUDENT', 'TEACHER', 'ADMIN']`).
2. **`students`**: Student academic profile, personal metadata, roll number, course, and socio-academic factors.
3. **`attendance`**: Class attendance tracking, total vs. attended classes, attendance percentage, and absences count.
4. **`marks`**: Examination and assessment records ($G1$, $G2$, Midterms) strictly bounded within the $0.0\text{--}20.0$ grade scale.
5. **`assignments`**: Coursework submissions, titles, deadlines, submission status, and score percentages.
6. **`academic_records`**: Weekly study hours, past academic failures, family relationship scale, free time, and health indicators.
7. **`predictions`**: Persisted machine learning inference results (predicted $G3$ score), confidence intervals, risk bands (`CRITICAL`, `MODERATE`, `SAFE`), and JSON feature attribution logs.
8. **`model_runs`**: Experiment tracking metadata for ML evaluation ($MAE$, $RMSE$, $R^2$, training timestamps).

---

## 📂 Files in this Directory

* **`schema.sql`**: Complete DDL SQL script defining all 8 tables, primary keys, foreign keys with cascading rules, and lookup indexes.
* **`seed_data.py`**: Automated ETL data pipeline that extracts records from `raw data/student+performance/student-mat.csv`, formats Indian student names/roll numbers, maps marks and absences, and outputs `seed_data.sql`.
* **`seed_data.sql`**: Pre-generated SQL insert statements populating **64 users** and **61 student records**, including default faculty and lead student profiles.
* **`validate_data.py`**: Verification suite ensuring zero foreign-key violations and validating all numeric boundaries (NFR-3).

---

## 🔑 Default Seed Credentials

All seed accounts are initialized with default password: `password123` *(pre-hashed with Spring Security BCrypt)*:

| Role | Name | Email | Password |
| :--- | :--- | :--- | :--- |
| **Faculty (Supervisor)** | Prof. Palash Singh | `palash.singh@gla.ac.in` | `password123` |
| **Faculty (Reviewer)** | Prof. Gautam Mukherjee | `gautam.mukherjee@gla.ac.in` | `password123` |
| **Administrator** | Admin Office | `admin@gla.ac.in` | `password123` |
| **Lead Student** | Aditya Chaudhary (22515500002) | `aditya@gla.ac.in` | `password123` |
| **Student Peers** | Cohort Students 1–60 | `student1@gla.ac.in` ... `student60@gla.ac.in` | `password123` |

---

## 🚀 How to Run / Import

### In MySQL Workbench or MySQL CLI:
```bash
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS smart_student_db;"
mysql -u root -p smart_student_db < schema.sql
mysql -u root -p smart_student_db < seed_data.sql
```

### In Spring Boot:
Place `schema.sql` and `seed_data.sql` into `src/main/resources/` and set:
```properties
spring.sql.init.mode=always
spring.jpa.hibernate.ddl-auto=none
```
