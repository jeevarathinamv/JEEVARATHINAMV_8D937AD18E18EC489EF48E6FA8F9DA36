# College Parcel Collection Management System

A simple, modern, and clean web application developed using **Python Flask**, **Bootstrap 5**, and **MySQL (XAMPP)**. Designed specifically as an MCA Mini-Project for easy demonstration and code explanation.

---

## 🌟 Key Features & Modules

1. **Student Registration & Login**
   - Register with Name, Register Number, Department, Phone Number, Email, and Password.
   - Secure session-based authentication.

2. **Parcel Entry – Admin Panel**
   - Record incoming student parcels with Register Number, Tracking Number, Courier Name, Arrival Date, and Status.
   - Search and filter parcels by Register Number, Tracking Number, Courier Name, or Status.

3. **Student Parcel View**
   - Students can log in to view all parcels addressed to their Register Number.
   - Displays courier details, arrival date, tracking code, and collection status.

4. **Notification Module**
   - Dynamic real-time notification alert banner on student dashboard: **"Parcel Received – Please Collect"**.

5. **Collection Status Management**
   - Status options: **Pending** & **Collected**.
   - Admins can easily toggle/update parcel collection status with a single click.

---

## 🚀 Technical Stack

- **Frontend**: HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons
- **Backend**: Python Flask
- **Database**: MySQL (XAMPP Server) / Automatic SQLite Fallback (`college_parcel.db`)
- **Editor**: VS Code

---

## 🛠️ Step-by-Step Setup Guide

### 1. Prerequisites
- Download and install [XAMPP](https://www.apachefriends.org/index.html) (Apache & MySQL).
- Download and install [Python 3.x](https://www.python.org/).
- Code Editor: [VS Code](https://code.visualstudio.com/).

### 2. Database Setup via XAMPP (phpMyAdmin)
1. Open XAMPP Control Panel and start **Apache** and **MySQL**.
2. Open your browser and go to `http://localhost/phpmyadmin/`.
3. Click on the **SQL** tab or **Import** tab.
4. Copy the content from `database.sql` (or import `database.sql` directly) and click **Go**.
5. This creates the `parcel_db` database, `users` and `parcels` tables, and loads initial sample data.

### 3. Application Setup in VS Code
1. Open VS Code and open the `college_parcel_management/` directory.
2. Open a terminal in VS Code (`Ctrl + ~` or `Terminal -> New Terminal`).
3. Install required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

### 4. Running the Application
Run `app.py`:
```bash
python app.py
```
Or:
```bash
python3 app.py
```
Open your web browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 🔑 Demo Credentials

| Role | Username / Identifier | Password |
|------|-----------------------|----------|
| **Admin** | `ADMIN001` | `admin123` |
| **Student** | `REG202401` | `student123` |

---

## 📁 Project Structure

```
college_parcel_management/
├── app.py                 # Main Flask Application & API Routes
├── database.sql           # MySQL Database Schema & Seed Data
├── requirements.txt       # Python Dependencies
├── test_app.py            # Unit Test Suite
├── README.md              # Documentation & Demonstration Guide
├── static/
│   └── css/
│       └── style.css      # Custom Bootstrap Styling & Animations
└── templates/
    ├── base.html          # Shared Layout Navbar & Footer
    ├── index.html         # Landing Page
    ├── login.html         # Authentication Page
    ├── register.html      # Student Signup Page
    ├── admin_dashboard.html # Admin Parcel Entry & Status Management
    ├── admin_students.html  # List of Registered Students
    └── student_dashboard.html # Student Parcel View & Notifications
```

---

## 🧪 Testing

To run the automated test suite:
```bash
python -m unittest test_app.py
```
All tests verify student signup, admin entry, parcel status toggling, and notification displays.
