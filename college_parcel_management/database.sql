-- College Parcel Collection Management System Database Schema
-- Database Name: parcel_db

CREATE DATABASE IF NOT EXISTS `parcel_db`;
USE `parcel_db`;

-- Table structure for `users`
CREATE TABLE IF NOT EXISTS `users` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(100) NOT NULL,
    `reg_no` VARCHAR(50) UNIQUE NOT NULL,
    `department` VARCHAR(100) NOT NULL,
    `phone` VARCHAR(20) NOT NULL,
    `email` VARCHAR(100) UNIQUE NOT NULL,
    `password` VARCHAR(255) NOT NULL,
    `role` ENUM('admin', 'student') NOT NULL DEFAULT 'student',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Table structure for `parcels`
CREATE TABLE IF NOT EXISTS `parcels` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `reg_no` VARCHAR(50) NOT NULL,
    `tracking_no` VARCHAR(100) NOT NULL,
    `courier_name` VARCHAR(100) NOT NULL,
    `arrival_date` DATE NOT NULL,
    `status` ENUM('Pending', 'Collected') NOT NULL DEFAULT 'Pending',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`reg_no`) REFERENCES `users`(`reg_no`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Sample Data Insertion

-- Admin Account (Password: admin123)
INSERT INTO `users` (`name`, `reg_no`, `department`, `phone`, `email`, `password`, `role`) VALUES
('System Admin', 'ADMIN001', 'Administration', '9876543210', 'admin@college.edu', 'admin123', 'admin');

-- Sample Student Account (Password: student123)
INSERT INTO `users` (`name`, `reg_no`, `department`, `phone`, `email`, `password`, `role`) VALUES
('John Doe', 'REG202401', 'Computer Applications (MCA)', '9876543211', 'john@student.edu', 'student123', 'student'),
('Jane Smith', 'REG202402', 'Information Technology', '9876543212', 'jane@student.edu', 'student123', 'student');

-- Sample Parcels
INSERT INTO `parcels` (`reg_no`, `tracking_no`, `courier_name`, `arrival_date`, `status`) VALUES
('REG202401', 'TRK987654321', 'Amazon Transport', '2025-05-10', 'Pending'),
('REG202401', 'TRK123456789', 'Blue Dart', '2025-05-08', 'Collected'),
('REG202402', 'TRK555444333', 'DTDC', '2025-05-11', 'Pending');
