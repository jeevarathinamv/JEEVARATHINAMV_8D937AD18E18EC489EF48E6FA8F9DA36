-- Student ID Card Request & Replacement System
-- Database Schema for MySQL / XAMPP Server

CREATE DATABASE IF NOT EXISTS `student_id_db`;
USE `student_id_db`;

-- Table structure for `users`
CREATE TABLE IF NOT EXISTS `users` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `full_name` VARCHAR(100) NOT NULL,
    `register_number` VARCHAR(50) UNIQUE,
    `department` VARCHAR(100),
    `email` VARCHAR(100) UNIQUE NOT NULL,
    `phone` VARCHAR(20),
    `password` VARCHAR(255) NOT NULL,
    `role` ENUM('student', 'admin') DEFAULT 'student',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Table structure for `id_requests`
CREATE TABLE IF NOT EXISTS `id_requests` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `student_id` INT NOT NULL,
    `card_type` ENUM('New ID Card', 'Lost ID Card', 'Damaged ID Card') NOT NULL,
    `reason` TEXT NOT NULL,
    `status` ENUM('Pending', 'Approved', 'Ready', 'Issued', 'Rejected') DEFAULT 'Pending',
    `admin_remark` TEXT,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`student_id`) REFERENCES `users`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Seed default Admin user (Password: admin123)
INSERT INTO `users` (`full_name`, `register_number`, `department`, `email`, `phone`, `password`, `role`)
VALUES ('System Admin', 'ADMIN001', 'Administration', 'admin@college.edu', '9876543210', 'admin123', 'admin')
ON DUPLICATE KEY UPDATE `id`=`id`;
