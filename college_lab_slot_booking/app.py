import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from db import init_db, execute_query
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'college_lab_booking_secret_key_123')

# Initialize Database
with app.app_context():
    init_db()

# Decorators for auth
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    if 'user_id' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('admin_bookings'))
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        register_number = request.form.get('register_number', '').strip()
        department = request.form.get('department', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not name or not register_number or not department or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('register.html')

        # Check existing user
        existing_email = execute_query("SELECT id FROM users WHERE email = %s", (email,), fetch_one=True)
        if existing_email:
            flash('Email is already registered.', 'danger')
            return render_template('register.html')

        existing_reg = execute_query("SELECT id FROM users WHERE register_number = %s", (register_number,), fetch_one=True)
        if existing_reg:
            flash('Register number is already registered.', 'danger')
            return render_template('register.html')

        hashed_pw = generate_password_hash(password)
        execute_query(
            "INSERT INTO users (name, register_number, department, email, password, role) VALUES (%s, %s, %s, %s, %s, %s)",
            (name, register_number, department, email, hashed_pw, 'student'),
            commit=True
        )
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = execute_query("SELECT * FROM users WHERE email = %s", (email,), fetch_one=True)
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['email'] = user['email']
            session['role'] = user['role']
            flash(f'Welcome back, {user["name"]}!', 'success')
            if user['role'] == 'admin':
                return redirect(url_for('admin_bookings'))
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'danger')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

# ---------------- STUDENT ROUTES ----------------

@app.route('/dashboard')
@login_required
def dashboard():
    user_id = session['user_id']
    bookings = execute_query(
        """SELECT b.id, b.booking_date, b.purpose, b.status, b.created_at,
                  l.lab_name, l.lab_code, l.location,
                  t.slot_label
           FROM bookings b
           JOIN labs l ON b.lab_id = l.id
           JOIN time_slots t ON b.time_slot_id = t.id
           WHERE b.user_id = %s
           ORDER BY b.booking_date DESC, b.created_at DESC""",
        (user_id,),
        fetch_all=True
    )
    return render_template('dashboard.html', bookings=bookings)

@app.route('/book-slot', methods=['GET', 'POST'])
@login_required
def book_slot():
    if request.method == 'POST':
        lab_id = request.form.get('lab_id')
        time_slot_id = request.form.get('time_slot_id')
        booking_date = request.form.get('booking_date')
        purpose = request.form.get('purpose', '').strip()

        if not lab_id or not time_slot_id or not booking_date or not purpose:
            flash('All fields are required for slot booking.', 'danger')
            return redirect(url_for('book_slot'))

        # Prevent duplicate booking for the same lab, date, and time slot (if Approved or Pending)
        existing_booking = execute_query(
            """SELECT id, status FROM bookings
               WHERE lab_id = %s AND time_slot_id = %s AND booking_date = %s AND status != 'Rejected'""",
            (lab_id, time_slot_id, booking_date),
            fetch_one=True
        )

        if existing_booking:
            flash('This slot for the selected lab and date is already booked or requested.', 'warning')
            return redirect(url_for('book_slot'))

        # Check if student already booked the same time slot elsewhere on that date
        student_existing = execute_query(
            """SELECT id FROM bookings
               WHERE user_id = %s AND time_slot_id = %s AND booking_date = %s AND status != 'Rejected'""",
            (session['user_id'], time_slot_id, booking_date),
            fetch_one=True
        )

        if student_existing:
            flash('You already have a booking request for this time slot on the selected date.', 'warning')
            return redirect(url_for('book_slot'))

        execute_query(
            """INSERT INTO bookings (user_id, lab_id, time_slot_id, booking_date, purpose, status)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (session['user_id'], lab_id, time_slot_id, booking_date, purpose, 'Pending'),
            commit=True
        )

        flash('Lab slot booking request submitted successfully!', 'success')
        return redirect(url_for('dashboard'))

    labs = execute_query("SELECT * FROM labs ORDER BY lab_name", fetch_all=True)
    time_slots = execute_query("SELECT * FROM time_slots ORDER BY id", fetch_all=True)
    today_date = datetime.today().strftime('%Y-%m-%d')
    return render_template('book_slot.html', labs=labs, time_slots=time_slots, today_date=today_date)

@app.route('/availability')
@login_required
def availability():
    selected_date = request.args.get('date', datetime.today().strftime('%Y-%m-%d'))
    selected_lab_id = request.args.get('lab_id', '')

    labs = execute_query("SELECT * FROM labs ORDER BY lab_name", fetch_all=True)
    time_slots = execute_query("SELECT * FROM time_slots ORDER BY id", fetch_all=True)

    # Fetch active bookings (Pending or Approved) for the date
    if selected_lab_id:
        booked_rows = execute_query(
            """SELECT b.lab_id, b.time_slot_id, b.status, u.name as student_name, l.lab_name, t.slot_label
               FROM bookings b
               JOIN users u ON b.user_id = u.id
               JOIN labs l ON b.lab_id = l.id
               JOIN time_slots t ON b.time_slot_id = t.id
               WHERE b.booking_date = %s AND b.lab_id = %s AND b.status != 'Rejected'""",
            (selected_date, selected_lab_id),
            fetch_all=True
        )
    else:
        booked_rows = execute_query(
            """SELECT b.lab_id, b.time_slot_id, b.status, u.name as student_name, l.lab_name, t.slot_label
               FROM bookings b
               JOIN users u ON b.user_id = u.id
               JOIN labs l ON b.lab_id = l.id
               JOIN time_slots t ON b.time_slot_id = t.id
               WHERE b.booking_date = %s AND b.status != 'Rejected'""",
            (selected_date,),
            fetch_all=True
        )

    # Map booked slots for quick lookup: (lab_id, time_slot_id) -> booking details
    booked_map = {(b['lab_id'], b['time_slot_id']): b for b in booked_rows}

    return render_template(
        'availability.html',
        labs=labs,
        time_slots=time_slots,
        selected_date=selected_date,
        selected_lab_id=int(selected_lab_id) if selected_lab_id and selected_lab_id.isdigit() else None,
        booked_map=booked_map
    )

# ---------------- ADMIN ROUTES ----------------

@app.route('/admin/bookings')
@admin_required
def admin_bookings():
    filter_status = request.args.get('status', 'All')

    if filter_status in ['Pending', 'Approved', 'Rejected']:
        bookings = execute_query(
            """SELECT b.id, b.booking_date, b.purpose, b.status, b.created_at,
                      u.name as student_name, u.register_number, u.department, u.email,
                      l.lab_name, l.lab_code,
                      t.slot_label
               FROM bookings b
               JOIN users u ON b.user_id = u.id
               JOIN labs l ON b.lab_id = l.id
               JOIN time_slots t ON b.time_slot_id = t.id
               WHERE b.status = %s
               ORDER BY b.booking_date DESC, b.created_at DESC""",
            (filter_status,),
            fetch_all=True
        )
    else:
        bookings = execute_query(
            """SELECT b.id, b.booking_date, b.purpose, b.status, b.created_at,
                      u.name as student_name, u.register_number, u.department, u.email,
                      l.lab_name, l.lab_code,
                      t.slot_label
               FROM bookings b
               JOIN users u ON b.user_id = u.id
               JOIN labs l ON b.lab_id = l.id
               JOIN time_slots t ON b.time_slot_id = t.id
               ORDER BY b.booking_date DESC, b.created_at DESC""",
            fetch_all=True
        )

    return render_template('admin_bookings.html', bookings=bookings, filter_status=filter_status)

@app.route('/admin/bookings/<int:booking_id>/action', methods=['POST'])
@admin_required
def update_booking_status(booking_id):
    action = request.form.get('action')
    if action in ['Approve', 'Reject']:
        new_status = 'Approved' if action == 'Approve' else 'Rejected'

        # If approving, verify no other booking for same lab, slot, date is already Approved
        if new_status == 'Approved':
            target_booking = execute_query("SELECT lab_id, time_slot_id, booking_date FROM bookings WHERE id = %s", (booking_id,), fetch_one=True)
            if target_booking:
                conflicting = execute_query(
                    """SELECT id FROM bookings
                       WHERE lab_id = %s AND time_slot_id = %s AND booking_date = %s
                         AND status = 'Approved' AND id != %s""",
                    (target_booking['lab_id'], target_booking['time_slot_id'], target_booking['booking_date'], booking_id),
                    fetch_one=True
                )
                if conflicting:
                    flash('Cannot approve: another booking is already approved for this slot.', 'danger')
                    return redirect(url_for('admin_bookings'))

        execute_query("UPDATE bookings SET status = %s WHERE id = %s", (new_status, booking_id), commit=True)
        flash(f'Booking request has been {new_status.lower()}.', 'success')
    return redirect(url_for('admin_bookings'))

@app.route('/admin/labs', methods=['GET', 'POST'])
@admin_required
def manage_labs():
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            lab_name = request.form.get('lab_name', '').strip()
            lab_code = request.form.get('lab_code', '').strip().upper()
            capacity = request.form.get('capacity', 30)
            location = request.form.get('location', '').strip()

            if not lab_name or not lab_code:
                flash('Lab Name and Lab Code are required.', 'danger')
            else:
                existing = execute_query("SELECT id FROM labs WHERE lab_code = %s", (lab_code,), fetch_one=True)
                if existing:
                    flash('A lab with this lab code already exists.', 'warning')
                else:
                    execute_query(
                        "INSERT INTO labs (lab_name, lab_code, capacity, location) VALUES (%s, %s, %s, %s)",
                        (lab_name, lab_code, capacity, location),
                        commit=True
                    )
                    flash('Lab added successfully!', 'success')

        elif action == 'delete':
            lab_id = request.form.get('lab_id')
            if lab_id:
                execute_query("DELETE FROM labs WHERE id = %s", (lab_id,), commit=True)
                flash('Lab deleted successfully.', 'info')

        return redirect(url_for('manage_labs'))

    labs = execute_query("SELECT * FROM labs ORDER BY id", fetch_all=True)
    return render_template('admin_labs.html', labs=labs)

@app.route('/admin/slots', methods=['GET', 'POST'])
@admin_required
def manage_slots():
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            slot_label = request.form.get('slot_label', '').strip()
            if not slot_label:
                flash('Time slot label is required.', 'danger')
            else:
                execute_query("INSERT INTO time_slots (slot_label) VALUES (%s)", (slot_label,), commit=True)
                flash('Time slot added successfully!', 'success')
        elif action == 'delete':
            slot_id = request.form.get('slot_id')
            if slot_id:
                execute_query("DELETE FROM time_slots WHERE id = %s", (slot_id,), commit=True)
                flash('Time slot deleted successfully.', 'info')

        return redirect(url_for('manage_slots'))

    slots = execute_query("SELECT * FROM time_slots ORDER BY id", fetch_all=True)
    return render_template('manage_slots.html', slots=slots)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
