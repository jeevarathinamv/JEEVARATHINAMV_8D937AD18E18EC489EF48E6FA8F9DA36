from flask import Flask, render_template, request, redirect, url_for, session, flash
from db import get_db, init_db

app = Flask(__name__)
app.secret_key = 'college_team_finder_secret_key'

# Initialize Database tables on start
init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        reg_no = request.form.get('reg_no', '').strip()
        department = request.form.get('department', '').strip()
        skills = request.form.get('skills', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        if not (name and reg_no and department and skills and email and password):
            flash('All fields are required!', 'danger')
            return redirect(url_for('register'))

        conn = get_db()
        cursor = conn.cursor()

        # Check existing user
        cursor.execute("SELECT id FROM tbl_students WHERE reg_no = %s OR email = %s", (reg_no, email))
        existing = cursor.fetchone()
        if existing:
            flash('Register number or email already exists!', 'warning')
            cursor.close()
            conn.close()
            return redirect(url_for('register'))

        cursor.execute(
            "INSERT INTO tbl_students (name, reg_no, department, skills, email, password) VALUES (%s, %s, %s, %s, %s, %s)",
            (name, reg_no, department, skills, email, password)
        )
        conn.commit()
        cursor.close()
        conn.close()

        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tbl_students WHERE email = %s AND password = %s", (email, password))
        student = cursor.fetchone()
        cursor.close()
        conn.close()

        if student:
            session['student_id'] = student['id']
            session['student_name'] = student['name']
            flash(f"Welcome back, {student['name']}!", 'success')
            return redirect(url_for('profile'))
        else:
            flash('Invalid email or password.', 'danger')
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'student_id' not in session:
        flash('Please login to access your profile.', 'warning')
        return redirect(url_for('login'))

    student_id = session['student_id']
    conn = get_db()
    cursor = conn.cursor()

    if request.method == 'POST':
        department = request.form.get('department', '').strip()
        skills = request.form.get('skills', '').strip()

        if department and skills:
            cursor.execute(
                "UPDATE tbl_students SET department = %s, skills = %s WHERE id = %s",
                (department, skills, student_id)
            )
            conn.commit()
            flash('Profile updated successfully!', 'success')

    cursor.execute("SELECT * FROM tbl_students WHERE id = %s", (student_id,))
    student = cursor.fetchone()

    # Check if student is in any team
    cursor.execute("""
        SELECT t.id as team_id, t.team_name, t.project_title, t.leader_id
        FROM tbl_team_members tm
        JOIN tbl_teams t ON tm.team_id = t.id
        WHERE tm.student_id = %s
    """, (student_id,))
    my_team = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template('profile.html', student=student, my_team=my_team)

@app.route('/find_members')
def find_members():
    if 'student_id' not in session:
        flash('Please login to find team members.', 'warning')
        return redirect(url_for('login'))

    current_user_id = session['student_id']
    search_dept = request.args.get('department', '').strip()
    search_skill = request.args.get('skill', '').strip()

    conn = get_db()
    cursor = conn.cursor()

    query = "SELECT * FROM tbl_students WHERE id != %s"
    params = [current_user_id]

    if search_dept:
        query += " AND department LIKE %s"
        params.append(f"%{search_dept}%")

    if search_skill:
        query += " AND skills LIKE %s"
        params.append(f"%{search_skill}%")

    cursor.execute(query, params)
    students = cursor.fetchall()

    # Get list of requested student IDs sent by current user
    cursor.execute("SELECT receiver_id, status FROM tbl_team_requests WHERE sender_id = %s", (current_user_id,))
    requests_sent = {req['receiver_id']: req['status'] for req in cursor.fetchall()}

    cursor.close()
    conn.close()

    return render_template(
        'find_members.html',
        students=students,
        requests_sent=requests_sent,
        search_dept=search_dept,
        search_skill=search_skill
    )

@app.route('/send_request/<int:receiver_id>', methods=['POST'])
def send_request(receiver_id):
    if 'student_id' not in session:
        flash('Please login to send team requests.', 'warning')
        return redirect(url_for('login'))

    sender_id = session['student_id']
    message = request.form.get('message', 'Would you like to join my project team?').strip()

    if sender_id == receiver_id:
        flash('You cannot send a request to yourself.', 'warning')
        return redirect(url_for('find_members'))

    conn = get_db()
    cursor = conn.cursor()

    # Check if request already exists
    cursor.execute(
        "SELECT id FROM tbl_team_requests WHERE sender_id = %s AND receiver_id = %s",
        (sender_id, receiver_id)
    )
    if cursor.fetchone():
        flash('Team request already sent to this student.', 'info')
    else:
        cursor.execute(
            "INSERT INTO tbl_team_requests (sender_id, receiver_id, message) VALUES (%s, %s, %s)",
            (sender_id, receiver_id, message)
        )
        conn.commit()
        flash('Team request sent successfully!', 'success')

    cursor.close()
    conn.close()
    return redirect(url_for('find_members'))

@app.route('/teams')
def teams():
    if 'student_id' not in session:
        flash('Please login to view team management.', 'warning')
        return redirect(url_for('login'))

    student_id = session['student_id']
    conn = get_db()
    cursor = conn.cursor()

    # Get current user's team
    cursor.execute("""
        SELECT t.id as team_id, t.team_name, t.project_title, t.leader_id, s.name as leader_name
        FROM tbl_team_members tm
        JOIN tbl_teams t ON tm.team_id = t.id
        JOIN tbl_students s ON t.leader_id = s.id
        WHERE tm.student_id = %s
    """, (student_id,))
    my_team = cursor.fetchone()

    team_members = []
    if my_team:
        cursor.execute("""
            SELECT s.id, s.name, s.reg_no, s.department, s.skills, s.email, tm.joined_at
            FROM tbl_team_members tm
            JOIN tbl_students s ON tm.student_id = s.id
            WHERE tm.team_id = %s
        """, (my_team['team_id'],))
        team_members = cursor.fetchall()

    # Incoming requests
    cursor.execute("""
        SELECT tr.id as request_id, tr.message, tr.status, tr.created_at,
               s.id as sender_id, s.name as sender_name, s.department as sender_dept, s.skills as sender_skills, s.email as sender_email
        FROM tbl_team_requests tr
        JOIN tbl_students s ON tr.sender_id = s.id
        WHERE tr.receiver_id = %s AND tr.status = 'pending'
    """, (student_id,))
    incoming_requests = cursor.fetchall()

    # Outgoing requests
    cursor.execute("""
        SELECT tr.id as request_id, tr.message, tr.status, tr.created_at,
               s.name as receiver_name, s.department as receiver_dept, s.skills as receiver_skills
        FROM tbl_team_requests tr
        JOIN tbl_students s ON tr.receiver_id = s.id
        WHERE tr.sender_id = %s
    """, (student_id,))
    outgoing_requests = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        'teams.html',
        my_team=my_team,
        team_members=team_members,
        incoming_requests=incoming_requests,
        outgoing_requests=outgoing_requests
    )

@app.route('/create_team', methods=['POST'])
def create_team():
    if 'student_id' not in session:
        flash('Please login to create a team.', 'warning')
        return redirect(url_for('login'))

    student_id = session['student_id']
    team_name = request.form.get('team_name', '').strip()
    project_title = request.form.get('project_title', '').strip()

    if not (team_name and project_title):
        flash('Team Name and Project Title are required.', 'danger')
        return redirect(url_for('teams'))

    conn = get_db()
    cursor = conn.cursor()

    # Check if user is already in a team
    cursor.execute("SELECT id FROM tbl_team_members WHERE student_id = %s", (student_id,))
    if cursor.fetchone():
        flash('You are already part of a team. Leave your current team first.', 'warning')
        cursor.close()
        conn.close()
        return redirect(url_for('teams'))

    cursor.execute(
        "INSERT INTO tbl_teams (team_name, project_title, leader_id) VALUES (%s, %s, %s)",
        (team_name, project_title, student_id)
    )
    conn.commit()
    team_id = cursor.lastrowid

    # Add leader to team members
    cursor.execute(
        "INSERT INTO tbl_team_members (team_id, student_id) VALUES (%s, %s)",
        (team_id, student_id)
    )
    conn.commit()

    cursor.close()
    conn.close()

    flash(f"Team '{team_name}' created successfully!", 'success')
    return redirect(url_for('teams'))

@app.route('/respond_request/<int:request_id>/<string:action>')
def respond_request(request_id, action):
    if 'student_id' not in session:
        flash('Please login to respond to requests.', 'warning')
        return redirect(url_for('login'))

    student_id = session['student_id']
    if action not in ['accept', 'reject']:
        flash('Invalid action.', 'danger')
        return redirect(url_for('teams'))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tbl_team_requests WHERE id = %s AND receiver_id = %s", (request_id, student_id))
    req = cursor.fetchone()

    if not req:
        flash('Request not found.', 'danger')
        cursor.close()
        conn.close()
        return redirect(url_for('teams'))

    if action == 'accept':
        sender_id = req['sender_id']

        # Check sender's team
        cursor.execute("SELECT team_id FROM tbl_team_members WHERE student_id = %s", (sender_id,))
        sender_team = cursor.fetchone()

        # Check receiver's team
        cursor.execute("SELECT team_id FROM tbl_team_members WHERE student_id = %s", (student_id,))
        receiver_team = cursor.fetchone()

        if sender_team:
            target_team_id = sender_team['team_id']
        elif receiver_team:
            target_team_id = receiver_team['team_id']
        else:
            # Create a team automatically
            cursor.execute(
                "INSERT INTO tbl_teams (team_name, project_title, leader_id) VALUES (%s, %s, %s)",
                (f"Team_{sender_id}_{student_id}", "College Project", sender_id)
            )
            conn.commit()
            target_team_id = cursor.lastrowid
            cursor.execute("INSERT INTO tbl_team_members (team_id, student_id) VALUES (%s, %s)", (target_team_id, sender_id))

        # Add receiver to the team if not already in team
        if not receiver_team:
            cursor.execute("INSERT INTO tbl_team_members (team_id, student_id) VALUES (%s, %s)", (target_team_id, student_id))

        cursor.execute("UPDATE tbl_team_requests SET status = 'accepted' WHERE id = %s", (request_id,))
        conn.commit()
        flash('Request accepted and added to project team!', 'success')
    else:
        cursor.execute("UPDATE tbl_team_requests SET status = 'rejected' WHERE id = %s", (request_id,))
        conn.commit()
        flash('Request rejected.', 'info')

    cursor.close()
    conn.close()
    return redirect(url_for('teams'))

# Admin Module Routes
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tbl_admin WHERE username = %s AND password = %s", (username, password))
        admin = cursor.fetchone()
        cursor.close()
        conn.close()

        if admin:
            session['admin_logged_in'] = True
            session['admin_username'] = admin['username']
            flash('Admin logged in successfully.', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid admin credentials.', 'danger')
            return redirect(url_for('admin_login'))

    return render_template('admin_login.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin_logged_in'):
        flash('Admin authorization required.', 'warning')
        return redirect(url_for('admin_login'))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tbl_students ORDER BY id DESC")
    students = cursor.fetchall()

    cursor.execute("""
        SELECT t.id, t.team_name, t.project_title, t.created_at, s.name as leader_name,
               (SELECT COUNT(*) FROM tbl_team_members tm WHERE tm.team_id = t.id) as member_count
        FROM tbl_teams t
        JOIN tbl_students s ON t.leader_id = s.id
        ORDER BY t.id DESC
    """)
    teams = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template('admin_dashboard.html', students=students, teams=teams)

@app.route('/admin/delete_student/<int:student_id>', methods=['POST'])
def delete_student(student_id):
    if not session.get('admin_logged_in'):
        flash('Admin authorization required.', 'warning')
        return redirect(url_for('admin_login'))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tbl_students WHERE id = %s", (student_id,))
    conn.commit()
    cursor.close()
    conn.close()

    flash('Student deleted successfully.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete_team/<int:team_id>', methods=['POST'])
def delete_team(team_id):
    if not session.get('admin_logged_in'):
        flash('Admin authorization required.', 'warning')
        return redirect(url_for('admin_login'))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tbl_teams WHERE id = %s", (team_id,))
    conn.commit()
    cursor.close()
    conn.close()

    flash('Team deleted successfully.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    session.pop('admin_username', None)
    flash('Admin logged out.', 'info')
    return redirect(url_for('admin_login'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
