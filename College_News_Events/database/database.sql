-- Create database if not exists
CREATE DATABASE IF NOT EXISTS college_news;
USE college_news;

-- 1. tbl_users
CREATE TABLE IF NOT EXISTS tbl_users (
    uid INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    mobile_no VARCHAR(20) NOT NULL,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'user'
);

-- 2. tbl_news
CREATE TABLE IF NOT EXISTS tbl_news (
    nid INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    image VARCHAR(255) DEFAULT NULL,
    category VARCHAR(100) NOT NULL,
    ndate DATE NOT NULL,
    uid INT,
    FOREIGN KEY (uid) REFERENCES tbl_users(uid) ON DELETE SET NULL ON UPDATE CASCADE
);

-- 3. tbl_events
CREATE TABLE IF NOT EXISTS tbl_events (
    eid INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    image VARCHAR(255) DEFAULT NULL,
    event_date DATE NOT NULL,
    venue VARCHAR(200) NOT NULL,
    category VARCHAR(100) NOT NULL,
    uid INT,
    FOREIGN KEY (uid) REFERENCES tbl_users(uid) ON DELETE SET NULL ON UPDATE CASCADE
);

-- Insert Default Admin Account
INSERT INTO tbl_users (name, email, mobile_no, password, role)
SELECT 'System Admin', 'admin@college.edu', '9876543210', 'admin123', 'admin'
WHERE NOT EXISTS (
    SELECT uid FROM tbl_users WHERE email = 'admin@college.edu'
);
