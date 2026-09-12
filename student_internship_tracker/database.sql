-- Student Internship Document Tracker Database Schema
-- Database: internship_db

CREATE DATABASE IF NOT EXISTS `internship_db`;
USE `internship_db`;

-- Drop tables if they exist (for clean setup)
DROP TABLE IF EXISTS `documents`;
DROP TABLE IF EXISTS `internship_applications`;
DROP TABLE IF EXISTS `users`;

-- Users Table (Students & Admins)
CREATE TABLE `users` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(100) NOT NULL,
    `register_number` VARCHAR(50) UNIQUE DEFAULT NULL,
    `department` VARCHAR(100) DEFAULT NULL,
    `email` VARCHAR(100) NOT NULL UNIQUE,
    `password` VARCHAR(255) NOT NULL,
    `role` VARCHAR(20) NOT NULL DEFAULT 'student',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Internship Applications Table
CREATE TABLE `internship_applications` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `student_id` INT NOT NULL,
    `company_name` VARCHAR(150) NOT NULL,
    `internship_role` VARCHAR(100) NOT NULL,
    `start_date` DATE NOT NULL,
    `end_date` DATE NOT NULL,
    `application_date` DATE NOT NULL,
    `status` VARCHAR(20) NOT NULL DEFAULT 'Pending',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`student_id`) REFERENCES `users`(`id`) ON DELETE CASCADE
);

-- Uploaded Documents Table
CREATE TABLE `documents` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `application_id` INT NOT NULL,
    `document_type` VARCHAR(100) NOT NULL,
    `file_path` VARCHAR(255) NOT NULL,
    `original_filename` VARCHAR(255) NOT NULL,
    `status` VARCHAR(20) NOT NULL DEFAULT 'Pending',
    `remarks` TEXT DEFAULT NULL,
    `uploaded_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`application_id`) REFERENCES `internship_applications`(`id`) ON DELETE CASCADE
);

-- Insert Default Admin Account (Password: admin123)
-- werkzeug generate_password_hash or plain fallback handled in code
INSERT INTO `users` (`name`, `register_number`, `department`, `email`, `password`, `role`)
VALUES ('System Admin', 'ADMIN001', 'Administration', 'admin@college.edu', 'pbkdf2:sha256:600000$adminhash$admin123', 'admin');
