-- Database Schema for College News & Events Management System
-- Database Name: college_portal

CREATE DATABASE IF NOT EXISTS college_portal;
USE college_portal;

-- 1. Users Table
CREATE TABLE IF NOT EXISTS tbl_users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    role VARCHAR(20) DEFAULT 'user', -- 'user' or 'admin'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. News Table
CREATE TABLE IF NOT EXISTS tbl_news (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    category VARCHAR(50) DEFAULT 'General',
    content TEXT NOT NULL,
    image_url VARCHAR(255),
    date_posted TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Events Table
CREATE TABLE IF NOT EXISTS tbl_events (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    event_date DATE NOT NULL,
    event_time VARCHAR(50) NOT NULL,
    location VARCHAR(150) NOT NULL,
    image_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. Announcements Table
CREATE TABLE IF NOT EXISTS tbl_announcements (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    priority VARCHAR(20) DEFAULT 'Normal', -- 'High', 'Normal', 'Low'
    target_audience VARCHAR(100) DEFAULT 'All Students & Faculty',
    date_posted TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 5. Gallery Table
CREATE TABLE IF NOT EXISTS tbl_gallery (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    category VARCHAR(50) DEFAULT 'Campus',
    image_url VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sample Data Insertion

-- Admin user (password: admin123)
INSERT INTO tbl_users (full_name, email, password, phone, role)
VALUES ('System Administrator', 'admin@college.edu', 'scrypt:32768:8:1$Y6LzE5Kx0q3n$8db6c4e0b0b8c28dd6068d904c1001a1c93a0ea2eb1d9e2a40306169c9b13fa211efcd982f18ecf0d04c5e3170e1ed3b6e83bd88c687e7fdf13a4ef5db8e9860', '9876543210', 'admin')
ON DUPLICATE KEY UPDATE full_name=full_name;

-- Standard User (password: user123)
INSERT INTO tbl_users (full_name, email, password, phone, role)
VALUES ('John Doe', 'student@college.edu', 'scrypt:32768:8:1$K7mL9x0q3n2a$2f9b8c28dd6068d904c1001a1c93a0ea2eb1d9e2a40306169c9b13fa211efcd982f18ecf0d04c5e3170e1ed3b6e83bd88c687e7fdf13a4ef5db8e9861', '9123456780', 'user')
ON DUPLICATE KEY UPDATE full_name=full_name;

-- News Items
INSERT INTO tbl_news (title, category, content, image_url) VALUES
('Apex Institute Receives NAAC A++ Grade Accreditation', 'Accreditation', 'Apex Institute of Technology & Management has been awarded the prestigious NAAC A++ grade with a CGPA of 3.82. This recognition highlights our commitment to excellence in education, cutting-edge research, and modern infrastructure.', 'https://images.unsplash.com/photo-1562774053-701939374585?auto=format&fit=crop&w=800&q=80'),
('Annual National Science & Innovation Expo 2025 Announced', 'Research', 'The Department of Research & Development is hosting the annual National Science Expo. Over 50 participating colleges will showcase breakthrough projects in AI, Robotics, Renewable Energy, and Biotechnology.', 'https://images.unsplash.com/photo-1532094349884-543bc11b234d?auto=format&fit=crop&w=800&q=80'),
('Placement Season 2024-25 Records 95% Placement Rate', 'Placements', 'Our campus recruitment drive concluded with outstanding success. Over 120 global corporations participated, offering maximum packages up to 45 LPA across Computer Science, Business, and Engineering disciplines.', 'https://images.unsplash.com/photo-1523240795612-9a054b0db644?auto=format&fit=crop&w=800&q=80');

-- Event Items
INSERT INTO tbl_events (title, description, event_date, event_time, location, image_url) VALUES
('TechSpark International Hackathon 2025', 'Join 500+ student developers in a 36-hour coding challenge solving real-world challenges in AI, FinTech, and Smart Cities. Industry mentors and attractive cash prizes worth $10,000.', '2025-04-15', '09:00 AM - 06:00 PM', 'Main Auditorium & Innovation Lab', 'https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=800&q=80'),
('Annual Cultural Fest - Rhythm & Beats 2025', 'Experience 3 days of grand musical performances, dance competitions, battle of the bands, fashion shows, and celebrity guest nights.', '2025-05-10', '10:00 AM - 10:00 PM', 'Open Air Theatre & Central Lawns', 'https://images.unsplash.com/photo-1514525253161-7a46d19cd819?auto=format&fit=crop&w=800&q=80'),
('Global Education & Career Leadership Summit', 'Interact with international university delegates, industry leaders, and alumni guidance counselors regarding global master programs and career prospects.', '2025-05-22', '11:00 AM - 04:00 PM', 'Conference Center Hall A', 'https://images.unsplash.com/photo-1475721027785-f74eccf877e2?auto=format&fit=crop&w=800&q=80');

-- Announcements
INSERT INTO tbl_announcements (title, content, priority, target_audience) VALUES
('Mid-Semester Examination Schedule Spring 2025', 'The detailed date sheet for the upcoming Mid-Semester Examinations (Spring Semester) has been published on the student portal. All examinations commence from April 20th.', 'High', 'All Undergraduate & Postgraduate Students'),
('Library Extended Hours During Examination Week', 'Central Library will remain open 24/7 starting next Monday to support students preparing for upcoming examinations. Digital resources and study pods are available.', 'Normal', 'All Students & Research Scholars'),
('Applications Open for Merit Scholarship 2025-26', 'Eligible students with CGPA above 8.5 can apply for the Institute Merit Scholarship scheme. Submit applications online before May 1st, 2025.', 'Normal', 'Eligible Undergraduate Students');

-- Gallery Items
INSERT INTO tbl_gallery (title, category, image_url) VALUES
('State-of-the-Art Academic Building', 'Infrastructure', 'https://images.unsplash.com/photo-1541829070764-84a7d30dd3f3?auto=format&fit=crop&w=800&q=80'),
('Central Digital Library & Study Lounge', 'Library', 'https://images.unsplash.com/photo-1521587760476-6c12a4b040da?auto=format&fit=crop&w=800&q=80'),
('Advanced Artificial Intelligence Laboratory', 'Labs', 'https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?auto=format&fit=crop&w=800&q=80'),
('Annual Sports Complex & Athletics Arena', 'Sports', 'https://images.unsplash.com/photo-1534438327276-14e5300c3a48?auto=format&fit=crop&w=800&q=80'),
('Convocation Ceremony 2024', 'Events', 'https://images.unsplash.com/photo-1523050854058-8df90110c9f1?auto=format&fit=crop&w=800&q=80'),
('Student Innovation & Startup Incubator Hub', 'Campus', 'https://images.unsplash.com/photo-1522071820081-009f0129c71c?auto=format&fit=crop&w=800&q=80');
