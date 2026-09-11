# College Lab Equipment Repair Tracker

A simple, clean, modern, and beginner-friendly web application for managing and tracking college laboratory equipment repair requests.

Built with **Python Flask**, **HTML5**, **CSS3**, **Bootstrap 5**, and **MySQL (XAMPP)**, designed for MCA mini projects.

---

## 🌟 Key Features

### 1. User Authentication
- **Staff / Lab Assistant Login & Registration**: Staff members can register and log in to report equipment issues.
- **Admin Authentication**: Admin account (`admin` / `admin123`) with full management access.

### 2. Equipment Problem Reporting
- Staff can report issues by providing:
  - Equipment Name
  - Lab Name / Location
  - Equipment ID / Serial Number
  - Problem Description
  - Report Date

### 3. Repair Tracking
- Automatic status tracking across three stages:
  - 🟡 **Pending**: Newly reported issue awaiting admin inspection.
  - 🔵 **In Repair**: Equipment undergoing maintenance/repair.
  - 🟢 **Repaired**: Repair complete and equipment functional.

### 4. Search & Filters (Staff & Admin)
- Live search by equipment name, ID, or lab name.
- Filter complaints by status (`Pending`, `In Repair`, `Repaired`).

### 5. Admin Control Panel
- Comprehensive overview of all complaints submitted across labs.
- Quick status updates for repair lifecycle.
- Deletion capability for completed or invalid complaint records.

---

## 📂 Project Structure

```
lab_equipment_tracker/
├── app.py                  # Main Flask application & route handlers
├── db.py                   # PyMySQL database connector with SQLite auto-fallback
├── database.sql            # MySQL Database schema & seed data for XAMPP
├── test_app.py             # Automated unit tests for routes and workflows
├── README.md               # Documentation & setup guide
├── static/
│   └── css/
│       └── style.css       # Custom modern UI styling
└── templates/
    ├── base.html           # Master layout with Bootstrap 5 navbar and footer
    ├── login.html          # User login page
    ├── register.html       # Staff registration page
    ├── dashboard.html      # Staff metrics & recent complaints dashboard
    ├── report_problem.html # Equipment problem submission form
    ├── view_complaints.html# Staff complaint search & tracking table
    └── admin_dashboard.html# Admin control panel for updates & management
```

---

## 🚀 Setup Instructions (XAMPP & VS Code)

### Prerequisites
1. **XAMPP Server** (Apache & MySQL)
2. **Python 3.x**
3. **VS Code** (or any text editor)

---

### Step 1: Database Setup in XAMPP

1. Start **Apache** and **MySQL** in the **XAMPP Control Panel**.
2. Open your browser and go to `http://localhost/phpmyadmin`.
3. Click on **Import** tab.
4. Choose the `lab_equipment_tracker/database.sql` file and click **Go**.
   - This creates `lab_equipment_db` with `users` and `complaints` tables and initial seed data.

---

### Step 2: Install Python Dependencies

Open terminal / command prompt in VS Code and run:

```bash
pip install flask pymysql
```

---

### Step 3: Run Application

Run the Flask application:

```bash
python app.py
```

Open `http://127.0.0.1:5000` in your web browser.

---

## 🔐 Default Credentials

| Role | Username | Password |
|---|---|---|
| **Admin** | `admin` | `admin123` |
| **Staff** | `staff1` | `staff123` |

---

## 🧪 Running Unit Tests

To run the automated test suite:

```bash
python test_app.py
```
