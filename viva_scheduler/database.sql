-- Viva & Project Review Scheduler Database Schema
-- Compatible with XAMPP (MySQL / MariaDB)

CREATE DATABASE IF NOT EXISTS viva_scheduler_db;
USE viva_scheduler_db;

-- Table: users (Stores authentication and role information)
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role ENUM('student', 'admin', 'guide') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table: students (Stores student registration and project details)
CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE,
    student_name VARCHAR(100) NOT NULL,
    register_number VARCHAR(50) NOT NULL UNIQUE,
    project_title VARCHAR(255) NOT NULL,
    guide_name VARCHAR(100) NOT NULL,
    preferred_date DATE DEFAULT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Table: schedules (Stores viva schedule details assigned by Admin)
CREATE TABLE IF NOT EXISTS schedules (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT UNIQUE NOT NULL,
    viva_date DATE NOT NULL,
    time_slot VARCHAR(50) NOT NULL,
    panel_members VARCHAR(255) NOT NULL,
    status ENUM('Scheduled', 'Completed') DEFAULT 'Scheduled',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
);

-- Table: evaluations (Stores marks and remarks submitted by Guide/Panel)
CREATE TABLE IF NOT EXISTS evaluations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT UNIQUE NOT NULL,
    marks DECIMAL(5, 2) DEFAULT NULL,
    remarks TEXT DEFAULT NULL,
    evaluated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
);

-- Sample Seed Data for Instant XAMPP / Demo Setup
-- Passwords below are hashed using werkzeug security or plain text fallback in demo mode

-- Default Admin: admin / admin123
INSERT IGNORE INTO users (id, username, password, role) VALUES
(1, 'admin', 'scrypt:32768:8:1$7fM3z4wG0d$89a74136e6eb7b4472cbfb9d992161f4c7ad6e25f826376c66d2179838fb0bc3b7e70ec476bd42878c751e1ba1f1b2123dcdbd2b65392683fb39bfefbd52a8b9', 'admin');

-- Default Guides: guide1 / guide123, guide2 / guide123
INSERT IGNORE INTO users (id, username, password, role) VALUES
(2, 'Dr. Aris', 'scrypt:32768:8:1$7fM3z4wG0d$89a74136e6eb7b4472cbfb9d992161f4c7ad6e25f826376c66d2179838fb0bc3b7e70ec476bd42878c751e1ba1f1b2123dcdbd2b65392683fb39bfefbd52a8b9', 'guide'),
(3, 'Prof. Ramesh', 'scrypt:32768:8:1$7fM3z4wG0d$89a74136e6eb7b4472cbfb9d992161f4c7ad6e25f826376c66d2179838fb0bc3b7e70ec476bd42878c751e1ba1f1b2123dcdbd2b65392683fb39bfefbd52a8b9', 'guide');

-- Sample Student Users: 2024MCA001, 2024MCA002
INSERT IGNORE INTO users (id, username, password, role) VALUES
(4, '2024MCA001', 'scrypt:32768:8:1$7fM3z4wG0d$89a74136e6eb7b4472cbfb9d992161f4c7ad6e25f826376c66d2179838fb0bc3b7e70ec476bd42878c751e1ba1f1b2123dcdbd2b65392683fb39bfefbd52a8b9', 'student'),
(5, '2024MCA002', 'scrypt:32768:8:1$7fM3z4wG0d$89a74136e6eb7b4472cbfb9d992161f4c7ad6e25f826376c66d2179838fb0bc3b7e70ec476bd42878c751e1ba1f1b2123dcdbd2b65392683fb39bfefbd52a8b9', 'student');

INSERT IGNORE INTO students (id, user_id, student_name, register_number, project_title, guide_name, preferred_date) VALUES
(1, 4, 'Rahul Kumar', '2024MCA001', 'AI Viva & Project Review Scheduler', 'Dr. Aris', '2025-04-10'),
(2, 5, 'Priya Sharma', '2024MCA002', 'Smart College Management System', 'Prof. Ramesh', '2025-04-12');
