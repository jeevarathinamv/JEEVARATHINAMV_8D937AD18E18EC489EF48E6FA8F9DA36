# Student Certificate Request & Verification System

A simple, clean, and modern web application for college student certificate requests, admin approvals, and public QR code certificate verification. Built as an MCA mini project using Python Flask, HTML5, CSS3, Bootstrap 5, and MySQL.

---

## 📌 Features

### 1. Student Module
- **Registration & Login**: Secure student registration with name, register number, department, email, and password.
- **Certificate Request**: Request certificates (e.g., Bonafide Certificate, Course Completion, Conduct Certificate, Transfer Certificate, Migration Certificate).
- **Track Status**: Real-time request tracking (Pending, Approved, Rejected).
- **View Certificate & QR Code**: View approved certificates complete with institution branding and downloadable/scannable QR code.

### 2. Admin Module
- **Admin Login**: Dedicated admin login access.
- **Request Management**: Dashboard showing student requests with filtering and search.
- **Approval Workflow**: Approve or reject student certificate requests.
- **Automatic QR Code Generation**: Upon approval, the system generates a unique QR code linked directly to the public verification page.

### 3. Public Verification Module
- **QR Code Verification**: Anyone can scan the QR code using a smartphone camera or visit the verification link.
- **Instant Status Check**: Displays "Certificate Verified" badge, Student Name, Register Number, Department, Certificate Type, Unique Certificate ID, and Issue Date.

---

## 📁 Project Structure

```text
student_certificate_system/
│
├── app.py                      # Flask Application Server
├── db.py                       # MySQL / SQLite Database Connection Handler
├── database.sql                # MySQL Database Schema & Initial Data
├── requirements.txt            # Python Dependencies
├── README.md                   # Project Documentation
│
├── static/
│   ├── css/
│   │   └── style.css           # Custom Styling & College Certificate Theme
│   └── qrcodes/                # Directory for generated QR code images
│
└── templates/
    ├── base.html               # Base layout template with Bootstrap 5 navbar & footer
    ├── login.html              # Student & Admin Login Page
    ├── register.html           # Student Registration Page
    ├── student_dashboard.html  # Student Dashboard & Request History
    ├── request_certificate.html# Certificate Request Form
    ├── admin_dashboard.html    # Admin Approval Dashboard
    ├── view_certificate.html   # Official Certificate Document View
    └── verify.html             # Public QR Verification Page
```

---

## 🚀 How to Run in VS Code

### Prerequisites
- Python 3.8 or higher installed
- MySQL Server (Optional: If MySQL is not running, the application automatically uses an embedded SQLite database `student_certificate.db` so it runs out-of-the-box!)

### Steps
1. **Clone/Open Project in VS Code**
   Open the `student_certificate_system` folder in VS Code.

2. **Set up Virtual Environment (Optional but Recommended)**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On Linux / macOS:
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Database Setup (MySQL)**
   - Import `database.sql` into your MySQL server (e.g., via phpMyAdmin or MySQL Workbench):
     ```bash
     mysql -u root -p < database.sql
     ```
   - Update database credentials in `db.py` or environment variables if needed.

   *(Note: If MySQL connection fails, the system automatically initializes `student_certificate.db` using SQLite so you can test immediately!)*

5. **Run the Application**
   ```bash
   python app.py
   ```
   Open your browser at: `http://127.0.0.1:5000`

---

## 🔑 Default Credentials

- **Admin Login**:
  - Email: `admin@college.edu`
  - Password: `admin123`

- **Student Account**:
  - Register new account via the Register page or log in with created credentials.

---

## 💻 Tech Stack
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Backend**: Python 3, Flask
- **Database**: PyMySQL / SQLite
- **QR Code**: `qrcode` Python library with `Pillow`
