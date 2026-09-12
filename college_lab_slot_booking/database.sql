-- College Lab Slot Booking System Database Schema
CREATE DATABASE IF NOT EXISTS lab_booking_db;
USE lab_booking_db;

-- Users table (Students and Admin)
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    register_number VARCHAR(50) UNIQUE,
    department VARCHAR(100),
    email VARCHAR(120) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'student',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Labs table
CREATE TABLE IF NOT EXISTS labs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    lab_name VARCHAR(100) NOT NULL,
    lab_code VARCHAR(50) UNIQUE NOT NULL,
    capacity INT DEFAULT 30,
    location VARCHAR(100)
);

-- Time Slots table
CREATE TABLE IF NOT EXISTS time_slots (
    id INT AUTO_INCREMENT PRIMARY KEY,
    slot_label VARCHAR(50) NOT NULL
);

-- Bookings table
CREATE TABLE IF NOT EXISTS bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    lab_id INT NOT NULL,
    time_slot_id INT NOT NULL,
    booking_date DATE NOT NULL,
    purpose TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (lab_id) REFERENCES labs(id) ON DELETE CASCADE,
    FOREIGN KEY (time_slot_id) REFERENCES time_slots(id) ON DELETE CASCADE
);

-- Sample Data
INSERT IGNORE INTO labs (id, lab_name, lab_code, capacity, location) VALUES
(1, 'Advanced Computing Lab', 'ACL-101', 40, 'Block A, 1st Floor'),
(2, 'AI & Data Science Lab', 'ADL-202', 35, 'Block B, 2nd Floor'),
(3, 'Web Development Lab', 'WDL-303', 30, 'Block C, Ground Floor');

INSERT IGNORE INTO time_slots (id, slot_label) VALUES
(1, '09:00 AM - 11:00 AM'),
(2, '11:15 AM - 01:15 PM'),
(3, '02:00 PM - 04:00 PM'),
(4, '04:15 PM - 06:15 PM');
