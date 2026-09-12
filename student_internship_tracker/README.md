# Student Internship Document Tracker

A clean, modern, beginner-friendly **Student Internship Document Tracker** built using **Python Flask**, **HTML5**, **CSS3**, **Bootstrap 5**, and **MySQL (XAMPP)**. Designed specifically for MCA/CS mini-projects and easy project demonstration.

---

## 🌟 Key Features & Modules

1. **Student Registration & Authentication**
   - Register with Name, Register Number, Department, Email ID, and Password.
   - Secure login and session management for Students and Admin.

2. **Internship Application Submission**
   - Submit internship details: Company Name, Role/Position, Start Date, End Date, and Application Date.

3. **Document Upload Module**
   - Upload essential internship documents:
     - Resume
     - College ID
     - Offer Letter
     - Internship Certificate
     - Other Required Document
   - File validations for PDF, DOC, DOCX, PNG, JPG formats.

4. **Document Verification & Admin Panel**
   - System Admin login (`admin@college.edu` / `admin123`).
   - View, download, and review submitted student documents.
   - Verify or Reject specific documents with custom remarks.

5. **Status Tracking Dashboard**
   - Real-time status updates:
     - Application Status: **Pending / Approved / Rejected**
     - Document Status: **Pending / Verified / Rejected**
   - Visual badges and summary metrics for students and admins.

---

## 📁 Project Directory Structure

```text
student_internship_tracker/
│
├── app.py                      # Main Flask Application
├── db.py                       # PyMySQL Connection & SQLite Fallback
├── database.sql                # MySQL Database Setup Script
├── test_app.py                 # Automated Test Suite
├── README.md                   # Setup & Demo Documentation
│
├── static/
│   └── css/
│       └── style.css           # Custom Modern Styling
│
├── templates/
│   ├── base.html               # Navigation & Global Layout
│   ├── index.html              # Landing Page
│   ├── login.html              # Student / Admin Login
│   ├── register.html           # Student Registration
│   ├── student_dashboard.html  # Student Dashboard & Tracker
│   ├── apply.html              # Internship Application Form
│   ├── upload_documents.html   # Document Upload Form
│   ├── admin_dashboard.html    # Admin Control Panel
│   └── admin_view_application.html # Admin Verification View
│
└── uploads/                    # Uploaded Document Files
```

---

## 🛠️ Step-by-Step Setup Guide

### 1. Prerequisites
- **XAMPP Control Panel** (MySQL & Apache)
- **Python 3.8+**
- **VS Code** (or any preferred IDE)

### 2. Database Setup (XAMPP MySQL)
1. Open **XAMPP Control Panel** and start **Apache** and **MySQL**.
2. Open your browser and navigate to `http://localhost/phpmyadmin`.
3. Click on **SQL** tab and execute the script inside `database.sql`:
   ```sql
   CREATE DATABASE IF NOT EXISTS `internship_db`;
   ```
4. Alternatively, import `database.sql` into phpMyAdmin.

*Note: If MySQL is not running, the application automatically falls back to an embedded SQLite database (`internship_tracker.db`) for smooth testing!*

### 3. Application Setup in VS Code
1. Open VS Code and open the `student_internship_tracker` folder.
2. Open the terminal in VS Code (`Ctrl + ~`) and install dependencies:
   ```bash
   pip install flask pymysql werkzeug
   ```
3. Run the Flask application:
   ```bash
   python app.py
   ```
4. Open your web browser and visit `http://127.0.0.1:5000`.

---

## 🔑 Default Login Credentials

| Role | Email / Register No | Password |
|------|--------------------|----------|
| **Admin** | `admin@college.edu` or `ADMIN001` | `admin123` |
| **Student** | Register on the app or use student credentials | Set during registration |

---

## 🎯 How to Demo for MCA Mini-Project Presentation

1. **Demonstrate Student Workflow:**
   - Register a new student account (e.g. Name: `Alex`, Reg No: `22MCA012`).
   - Log in as student and click **New Application**.
   - Fill in company details (e.g. `Google`, `Software Engineer Intern`).
   - Upload documents (Resume, College ID, Offer Letter).
   - Show the **Student Dashboard** showing status as `Pending`.

2. **Demonstrate Admin Verification Workflow:**
   - Log out and log in as Admin (`admin@college.edu` / `admin123`).
   - View the new application from the **Admin Dashboard**.
   - Click **Verify Docs** to view uploaded student files.
   - Change document status to `Verified` or `Rejected` and add remarks.
   - Change overall application status to `Approved`.

3. **Verify Real-Time Student Dashboard Update:**
   - Log back in as the student and show updated `Approved` status and verified document badges.

---

## 🧪 Running Automated Tests
To run the automated integration test suite:
```bash
python test_app.py
```
