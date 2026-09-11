import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
from db import init_db, execute_db

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "student_id_card_system_secret_key_2025")

# Initialize database on startup
init_db()

def login_required(role=None):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if "user_id" not in session:
                flash("Please log in to access this page.", "warning")
                return redirect(url_for("login"))
            if role and session.get("user_role") != role:
                flash("Unauthorized access.", "danger")
                if session.get("user_role") == "admin":
                    return redirect(url_for("admin_dashboard"))
                return redirect(url_for("student_dashboard"))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("student_dashboard") if session.get("user_role") == "student" else url_for("admin_dashboard"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        register_number = request.form.get("register_number", "").strip()
        department = request.form.get("department", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "").strip()

        if not (full_name and register_number and department and email and phone and password):
            flash("All fields are required.", "danger")
            return render_template("register.html")

        # Check existing user
        existing_email = execute_db("SELECT id FROM users WHERE email = %s", (email,), fetchone=True)
        if existing_email:
            flash("An account with this email already exists.", "danger")
            return render_template("register.html")

        existing_reg = execute_db("SELECT id FROM users WHERE register_number = %s", (register_number,), fetchone=True)
        if existing_reg:
            flash("An account with this Register Number already exists.", "danger")
            return render_template("register.html")

        execute_db("""
            INSERT INTO users (full_name, register_number, department, email, phone, password, role)
            VALUES (%s, %s, %s, %s, %s, %s, 'student')
        """, (full_name, register_number, department, email, phone, password))

        flash("Registration successful! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("student_dashboard") if session.get("user_role") == "student" else url_for("admin_dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        user = execute_db("SELECT * FROM users WHERE email = %s AND password = %s", (email, password), fetchone=True)

        if user:
            if user["role"] == "admin":
                flash("Admin account detected. Please use Admin Login.", "info")
                return redirect(url_for("admin_login"))

            session["user_id"] = user["id"]
            session["user_name"] = user["full_name"]
            session["user_email"] = user["email"]
            session["user_role"] = user["role"]
            flash(f"Welcome back, {user['full_name']}!", "success")
            return redirect(url_for("student_dashboard"))
        else:
            flash("Invalid email or password.", "danger")

    return render_template("login.html")

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if "user_id" in session:
        if session.get("user_role") == "admin":
            return redirect(url_for("admin_dashboard"))
        return redirect(url_for("student_dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        user = execute_db("SELECT * FROM users WHERE email = %s AND password = %s AND role = 'admin'", (email, password), fetchone=True)

        if user:
            session["user_id"] = user["id"]
            session["user_name"] = user["full_name"]
            session["user_email"] = user["email"]
            session["user_role"] = user["role"]
            flash("Admin logged in successfully.", "success")
            return redirect(url_for("admin_dashboard"))
        else:
            flash("Invalid admin credentials.", "danger")

    return render_template("admin_login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))

# --- Student Routes ---

@app.route("/dashboard")
@login_required(role="student")
def student_dashboard():
    user_id = session["user_id"]
    student_info = execute_db("SELECT * FROM users WHERE id = %s", (user_id,), fetchone=True)
    requests_list = execute_db("""
        SELECT * FROM id_requests
        WHERE student_id = %s
        ORDER BY created_at DESC
    """, (user_id,), fetchall=True)

    return render_template("student_dashboard.html", student=student_info, requests=requests_list)

@app.route("/request/new", methods=["GET", "POST"])
@login_required(role="student")
def new_request():
    user_id = session["user_id"]
    student_info = execute_db("SELECT * FROM users WHERE id = %s", (user_id,), fetchone=True)

    if request.method == "POST":
        card_type = request.form.get("card_type", "").strip()
        reason = request.form.get("reason", "").strip()

        if card_type not in ["New ID Card", "Lost ID Card", "Damaged ID Card"]:
            flash("Invalid card request type selected.", "danger")
            return render_template("new_request.html", student=student_info)

        if not reason:
            flash("Please provide a reason for the request.", "danger")
            return render_template("new_request.html", student=student_info)

        # Check if student already has an active pending request
        pending_req = execute_db("""
            SELECT id FROM id_requests
            WHERE student_id = %s AND status = 'Pending'
        """, (user_id,), fetchone=True)

        if pending_req:
            flash("You already have a pending request. Please wait for admin approval before submitting another.", "warning")
            return redirect(url_for("student_dashboard"))

        execute_db("""
            INSERT INTO id_requests (student_id, card_type, reason, status)
            VALUES (%s, %s, %s, 'Pending')
        """, (user_id, card_type, reason))

        flash("ID Card request submitted successfully!", "success")
        return redirect(url_for("student_dashboard"))

    return render_template("new_request.html", student=student_info)

# --- Admin Routes ---

@app.route("/admin/dashboard")
@login_required(role="admin")
def admin_dashboard():
    status_filter = request.args.get("status", "").strip()

    if status_filter in ["Pending", "Approved", "Ready", "Issued", "Rejected"]:
        query = """
            SELECT r.*, u.full_name, u.register_number, u.department, u.email, u.phone
            FROM id_requests r
            JOIN users u ON r.student_id = u.id
            WHERE r.status = %s
            ORDER BY r.created_at DESC
        """
        requests_list = execute_db(query, (status_filter,), fetchall=True)
    else:
        query = """
            SELECT r.*, u.full_name, u.register_number, u.department, u.email, u.phone
            FROM id_requests r
            JOIN users u ON r.student_id = u.id
            ORDER BY r.created_at DESC
        """
        requests_list = execute_db(query, fetchall=True)

    # Count statistics for admin dashboard
    stats = {
        "total": len(execute_db("SELECT id FROM id_requests", fetchall=True)),
        "pending": len(execute_db("SELECT id FROM id_requests WHERE status = 'Pending'", fetchall=True)),
        "approved": len(execute_db("SELECT id FROM id_requests WHERE status = 'Approved'", fetchall=True)),
        "ready": len(execute_db("SELECT id FROM id_requests WHERE status = 'Ready'", fetchall=True)),
        "issued": len(execute_db("SELECT id FROM id_requests WHERE status = 'Issued'", fetchall=True)),
        "rejected": len(execute_db("SELECT id FROM id_requests WHERE status = 'Rejected'", fetchall=True))
    }

    return render_template("admin_dashboard.html", requests=requests_list, stats=stats, current_filter=status_filter)

@app.route("/admin/request/<int:request_id>/update", methods=["POST"])
@login_required(role="admin")
def update_request_status(request_id):
    new_status = request.form.get("status", "").strip()
    admin_remark = request.form.get("admin_remark", "").strip()

    valid_statuses = ["Pending", "Approved", "Ready", "Issued", "Rejected"]
    if new_status not in valid_statuses:
        flash("Invalid status update.", "danger")
        return redirect(url_for("admin_dashboard"))

    req = execute_db("SELECT id FROM id_requests WHERE id = %s", (request_id,), fetchone=True)
    if not req:
        flash("Request not found.", "danger")
        return redirect(url_for("admin_dashboard"))

    execute_db("""
        UPDATE id_requests
        SET status = %s, admin_remark = %s
        WHERE id = %s
    """, (new_status, admin_remark, request_id))

    flash(f"Request #{request_id} status updated to '{new_status}'.", "success")
    return redirect(url_for("admin_dashboard"))

if __name__ == "__main__":
    app.run(debug=True, port=5000)
