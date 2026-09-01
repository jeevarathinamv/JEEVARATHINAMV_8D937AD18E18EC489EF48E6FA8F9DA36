# Apex Institute of Technology & Management - College News & Events Management Portal

An official, modern, and responsive college information portal built using **Python Flask**, **MySQL + PyMySQL**, **HTML5/CSS3**, and **Bootstrap 5**.

---

## 🌟 Features

### 🏛️ Official Public Portal
- **Home Page**: Features college logo, navigation header, welcome carousel banner, marquee announcements, stats counters, latest news cards, upcoming events schedule, key college achievements, campus photo gallery, and comprehensive official footer.
- **News Page**: Dedicated feed for academic news, research highlights, and accreditation announcements.
- **Events Page**: Details on upcoming hackathons, cultural festivals, conferences, and seminars.
- **Announcements Page**: Official notices, date sheets, scholarship circulars, and target audience badges.
- **Gallery Page**: Visual showcase of campus infrastructure, state-of-the-art labs, library, and sports facilities.

### 🎓 Student Features
- **Student Registration**: Simple signup for new students.
- **Student Login**: Secure authentication.
- **Student Dashboard**: Personalized portal displaying key announcements, upcoming events, and user profile information.
- **Logout**: Session termination.

### 🛡️ Administrative Features
- **Admin Login**: Restricted authentication for portal administrators (`admin@college.edu`).
- **Admin Dashboard**: Overview stats for content counts and quick-access management modules.
- **News Management**: Add, Edit, and Delete news stories.
- **Events Management**: Schedule, Edit, and Delete campus events.
- **Announcements Management**: Create, Edit, and Delete official circulars with priority levels.
- **Gallery Management**: Add and Remove campus photos.
- **User Accounts Viewer**: Access registered student user accounts list.

---

## 🛠️ Technology Stack
- **Backend Framework**: Python Flask
- **Database**: MySQL / PyMySQL (Includes automated SQLite fallback support for development environments without active MySQL servers)
- **Frontend Framework**: Bootstrap 5 + Bootstrap Icons
- **Templating Engine**: Jinja2

---

## 🚀 Quick Setup and Run Instructions

### 1. Prerequisites
Ensure you have Python 3.8+ installed on your system.

### 2. Install Dependencies
Install the required packages using pip:
```bash
pip install flask pymysql werkzeug
```

### 3. Database Configuration (MySQL)
Execute `database.sql` on your MySQL server to set up the database and pre-populate sample data:

```bash
mysql -u root -p < database.sql
```

*(Optional Environment Variables for MySQL Connection)*:
```bash
export MYSQL_HOST=localhost
export MYSQL_USER=root
export MYSQL_PASSWORD=your_password
export MYSQL_DB=college_portal
export MYSQL_PORT=3306
```

> **Note:** If MySQL is not running locally, the application automatically initializes a local SQLite database (`college_portal.db`) pre-populated with sample data so you can run and test immediately!

### 4. Run the Application
Start the Flask application:
```bash
python3 app.py
```

Access the portal in your web browser at:
`http://127.0.0.1:5000`

---

## 🔑 Default Credentials

### Administrator Account
- **Email**: `admin@college.edu`
- **Password**: `admin123`

### Standard Student Account (Sample)
- **Email**: `student@college.edu`
- **Password**: `user123`

---

## 🧪 Running Automated Tests

To run the test suite covering authentication, public pages, and admin CRUD features:
```bash
python3 -m pytest -v
```
