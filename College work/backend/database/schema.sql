-- ====================================================================
-- SMART STUDENT PERFORMANCE & ANALYTICS SYSTEM (SRS v1.1)
-- Database: MySQL / Compatible Relational Schema
-- Created for: GLA University - B.Tech AI & ML Capstone Project
-- Student: Aditya Chaudhary (Roll: 22515500002)
-- ====================================================================

-- Drop tables in reverse order of foreign key dependency if they exist
DROP TABLE IF EXISTS predictions;
DROP TABLE IF EXISTS model_runs;
DROP TABLE IF EXISTS academic_records;
DROP TABLE IF EXISTS assignments;
DROP TABLE IF EXISTS marks;
DROP TABLE IF EXISTS attendance;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS users;

-- --------------------------------------------------------------------
-- 1. USERS TABLE (Authentication & Role Management - FR-1, NFR-2)
-- --------------------------------------------------------------------
CREATE TABLE users (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'STUDENT', -- 'STUDENT', 'TEACHER', 'ADMIN'
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_user_email (email),
    INDEX idx_user_role (role)
);

-- --------------------------------------------------------------------
-- 2. STUDENTS TABLE (Student Profile & Academic Metadata - FR-2)
-- --------------------------------------------------------------------
CREATE TABLE students (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL UNIQUE,
    student_name VARCHAR(100) NOT NULL,
    roll_number VARCHAR(50) NOT NULL UNIQUE,
    course_program VARCHAR(100) NOT NULL DEFAULT 'B.Tech AI & ML',
    section VARCHAR(20) NOT NULL DEFAULT 'NE',
    gender VARCHAR(10) DEFAULT 'M',          -- 'M' or 'F'
    age INT DEFAULT 18,                     -- 15 - 22
    address_type VARCHAR(10) DEFAULT 'U',   -- 'U' (Urban) or 'R' (Rural)
    family_size VARCHAR(10) DEFAULT 'GT3',  -- 'LE3' or 'GT3'
    parental_status VARCHAR(10) DEFAULT 'T',-- 'T' (Together) or 'A' (Apart)
    guardian VARCHAR(20) DEFAULT 'mother',  -- 'mother', 'father', 'other'
    medu INT DEFAULT 3,                     -- Mother's education (0-4)
    fedu INT DEFAULT 3,                     -- Father's education (0-4)
    travel_time INT DEFAULT 1,              -- 1: <15m, 2: 15-30m, 3: 30m-1h, 4: >1h
    school_support BOOLEAN DEFAULT FALSE,
    family_support BOOLEAN DEFAULT TRUE,
    paid_classes BOOLEAN DEFAULT FALSE,
    extracurricular BOOLEAN DEFAULT TRUE,
    higher_education BOOLEAN DEFAULT TRUE,
    internet_access BOOLEAN DEFAULT TRUE,
    romantic_relationship BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_student_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_student_roll (roll_number),
    INDEX idx_student_section (section)
);

-- --------------------------------------------------------------------
-- 3. ATTENDANCE TABLE (Attendance Tracking - FR-2, FR-3)
-- --------------------------------------------------------------------
CREATE TABLE attendance (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    student_id BIGINT NOT NULL,
    subject VARCHAR(100) NOT NULL,
    total_classes INT NOT NULL DEFAULT 60,
    attended_classes INT NOT NULL DEFAULT 52,
    attendance_percentage DECIMAL(5,2) NOT NULL, -- Range: 0.00 to 100.00
    absences INT NOT NULL DEFAULT 8,            -- Used as feature in regression
    period VARCHAR(50) NOT NULL DEFAULT 'Semester 5 (2026)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_attendance_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    INDEX idx_attendance_student (student_id),
    INDEX idx_attendance_subject (subject)
);

-- --------------------------------------------------------------------
-- 4. MARKS TABLE (Assessment & Exam Scores - FR-2, FR-3)
-- --------------------------------------------------------------------
CREATE TABLE marks (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    student_id BIGINT NOT NULL,
    subject VARCHAR(100) NOT NULL,
    assessment_type VARCHAR(50) NOT NULL, -- 'G1' (Period 1), 'G2' (Period 2), 'Midterm', 'Quiz'
    marks DECIMAL(5,2) NOT NULL,          -- Numeric grade on 0-20 scale (or scaled)
    max_marks DECIMAL(5,2) NOT NULL DEFAULT 20.00,
    period VARCHAR(50) NOT NULL DEFAULT 'Semester 5 (2026)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_marks_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    INDEX idx_marks_student (student_id),
    INDEX idx_marks_assessment (assessment_type)
);

-- --------------------------------------------------------------------
-- 5. ASSIGNMENTS TABLE (Coursework Performance - FR-2)
-- --------------------------------------------------------------------
CREATE TABLE assignments (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    student_id BIGINT NOT NULL,
    subject VARCHAR(100) NOT NULL,
    title VARCHAR(150) NOT NULL,
    score DECIMAL(5,2) NOT NULL,
    max_score DECIMAL(5,2) NOT NULL DEFAULT 100.00,
    submission_status VARCHAR(20) NOT NULL DEFAULT 'SUBMITTED', -- 'SUBMITTED', 'PENDING', 'LATE'
    due_date DATE,
    submission_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_assignments_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    INDEX idx_assignments_student (student_id)
);

-- --------------------------------------------------------------------
-- 6. ACADEMIC RECORDS TABLE (Habits, Study Time & Lifestyle - FR-2, FR-4)
-- --------------------------------------------------------------------
CREATE TABLE academic_records (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    student_id BIGINT NOT NULL,
    study_hours INT NOT NULL DEFAULT 2,          -- 1: <2h, 2: 2-5h, 3: 5-10h, 4: >10h
    previous_failures INT NOT NULL DEFAULT 0,    -- 0 to 4 past failures
    previous_performance DECIMAL(5,2) DEFAULT 12.00, -- Historical GPA / Average
    academic_period VARCHAR(50) NOT NULL DEFAULT 'Semester 5 (2026)',
    family_relationship INT DEFAULT 4,           -- 1 (very bad) to 5 (excellent)
    free_time INT DEFAULT 3,                     -- 1 (very low) to 5 (very high)
    go_out INT DEFAULT 3,                        -- 1 (very low) to 5 (very high)
    workday_alcohol INT DEFAULT 1,               -- 1 (very low) to 5 (very high)
    weekend_alcohol INT DEFAULT 1,               -- 1 (very low) to 5 (very high)
    health_status INT DEFAULT 5,                 -- 1 (very bad) to 5 (very good)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_academic_records_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    INDEX idx_academic_records_student (student_id)
);

-- --------------------------------------------------------------------
-- 7. PREDICTIONS TABLE (ML Inferences & XAI Explanations - FR-4, FR-5)
-- --------------------------------------------------------------------
CREATE TABLE predictions (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    student_id BIGINT NOT NULL,
    predicted_score DECIMAL(5,2) NOT NULL,       -- Estimated G3 (0.00 - 20.00)
    model_name VARCHAR(100) NOT NULL,            -- e.g. 'RandomForestRegressor-v1'
    risk_level VARCHAR(20) NOT NULL DEFAULT 'MODERATE', -- 'CRITICAL', 'MODERATE', 'SAFE'
    status VARCHAR(20) NOT NULL DEFAULT 'SUCCESS',      -- 'SUCCESS', 'FALLBACK', 'PENDING'
    feature_inputs_json TEXT,                    -- Snapshot of features fed into model
    explanation_json TEXT,                       -- SHAP / Feature attribution breakdown
    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_predictions_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    INDEX idx_predictions_student (student_id),
    INDEX idx_predictions_risk (risk_level)
);

-- --------------------------------------------------------------------
-- 8. MODEL RUNS TABLE (ML Experiment Tracking & Evaluation - Section 8.1)
-- --------------------------------------------------------------------
CREATE TABLE model_runs (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    model_name VARCHAR(100) NOT NULL,
    model_type VARCHAR(50) NOT NULL,             -- 'RandomForest', 'LinearRegression', 'GradientBoosting'
    feature_set TEXT NOT NULL,
    mae DECIMAL(6,4) NOT NULL,                   -- Primary metric (SRS D6)
    rmse DECIMAL(6,4) NOT NULL,
    r2_score DECIMAL(6,4) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT FALSE,    -- Currently serving in production
    training_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_model_runs_active (is_active)
);
