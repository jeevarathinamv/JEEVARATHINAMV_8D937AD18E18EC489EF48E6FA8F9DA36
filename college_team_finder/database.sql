-- College Project Team Finder System
-- Database Setup Script for MySQL / XAMPP

CREATE DATABASE IF NOT EXISTS college_team_finder;
USE college_team_finder;

-- Table for Admin User
CREATE TABLE IF NOT EXISTS tbl_admin (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);

-- Table for Student Details
CREATE TABLE IF NOT EXISTS tbl_students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    reg_no VARCHAR(50) NOT NULL UNIQUE,
    department VARCHAR(100) NOT NULL,
    skills TEXT NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table for Teams
CREATE TABLE IF NOT EXISTS tbl_teams (
    id INT AUTO_INCREMENT PRIMARY KEY,
    team_name VARCHAR(100) NOT NULL,
    project_title VARCHAR(150) NOT NULL,
    leader_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (leader_id) REFERENCES tbl_students(id) ON DELETE CASCADE
);

-- Table for Team Members
CREATE TABLE IF NOT EXISTS tbl_team_members (
    id INT AUTO_INCREMENT PRIMARY KEY,
    team_id INT NOT NULL,
    student_id INT NOT NULL,
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (team_id) REFERENCES tbl_teams(id) ON DELETE CASCADE,
    FOREIGN KEY (student_id) REFERENCES tbl_students(id) ON DELETE CASCADE
);

-- Table for Team Join/Invite Requests
CREATE TABLE IF NOT EXISTS tbl_team_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sender_id INT NOT NULL,
    receiver_id INT NOT NULL,
    message VARCHAR(255) DEFAULT '',
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sender_id) REFERENCES tbl_students(id) ON DELETE CASCADE,
    FOREIGN KEY (receiver_id) REFERENCES tbl_students(id) ON DELETE CASCADE
);

-- Default Admin Account Insert
INSERT IGNORE INTO tbl_admin (id, username, password) VALUES (1, 'admin', 'admin123');
