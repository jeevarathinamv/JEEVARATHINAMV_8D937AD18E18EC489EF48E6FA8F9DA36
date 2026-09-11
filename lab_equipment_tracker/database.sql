-- Database Schema for College Lab Equipment Repair Tracker
-- Database: lab_equipment_db (MySQL / XAMPP)

CREATE DATABASE IF NOT EXISTS `lab_equipment_db`;
USE `lab_equipment_db`;

-- Users Table
CREATE TABLE IF NOT EXISTS `users` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `username` VARCHAR(50) NOT NULL UNIQUE,
    `password` VARCHAR(255) NOT NULL,
    `full_name` VARCHAR(100) NOT NULL,
    `role` VARCHAR(20) NOT NULL DEFAULT 'staff', -- 'staff' or 'admin'
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Complaints / Repair Requests Table
CREATE TABLE IF NOT EXISTS `complaints` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `user_id` INT NOT NULL,
    `equipment_name` VARCHAR(100) NOT NULL,
    `lab_name` VARCHAR(100) NOT NULL,
    `equipment_id` VARCHAR(50) NOT NULL,
    `problem_desc` TEXT NOT NULL,
    `date_reported` DATE NOT NULL,
    `status` VARCHAR(20) NOT NULL DEFAULT 'Pending', -- 'Pending', 'In Repair', 'Repaired'
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE CASCADE
);

-- Seed Default Admin and Staff Accounts (Passwords stored plain or hashed, handled in app)
-- Admin: admin / admin123
-- Staff: staff1 / staff123
INSERT INTO `users` (`username`, `password`, `full_name`, `role`) VALUES
('admin', 'admin123', 'Lab Administrator', 'admin'),
('staff1', 'staff123', 'John Doe (Lab Assistant)', 'staff')
ON DUPLICATE KEY UPDATE `id`=`id`;
