import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
import pymysql
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'your_secret_key'
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')

# Ensure upload folder exists
os.makedirs(os.path.join(app.root_path, app.config['UPLOAD_FOLDER']), exist_ok=True)

# MySQL Configuration
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'db': 'college_db',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db_connection():
    try:
        conn = pymysql.connect(**db_config)
        return conn
    except pymysql.MySQLError as e:
        print(f"Error connecting to MySQL: {e}")
        return None

# Routes
@app.route('/')
def index():
    conn = get_db_connection()
    news = []
    if conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM news ORDER BY date DESC LIMIT 5")
            news = cursor.fetchall()
        conn.close()
    return render_template('index.html', news=news)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/courses')
def courses():
    conn = get_db_connection()
    courses_list = []
    if conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM courses")
            courses_list = cursor.fetchall()
        conn.close()
    return render_template('courses.html', courses=courses_list)

@app.route('/departments')
def departments():
    return render_template('departments.html')

@app.route('/faculty')
def faculty():
    conn = get_db_connection()
    faculty_list = []
    if conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM faculty")
            faculty_list = cursor.fetchall()
        conn.close()
    return render_template('faculty.html', faculty=faculty_list)

@app.route('/gallery')
def gallery():
    conn = get_db_connection()
    gallery_items = []
    if conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM gallery")
            gallery_items = cursor.fetchall()
        conn.close()
    return render_template('gallery.html', gallery=gallery_items)

@app.route('/placement')
def placement():
    return render_template('placement.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        subject = request.form['subject']
        message = request.form['message']

        conn = get_db_connection()
        if conn:
            with conn.cursor() as cursor:
                cursor.execute("INSERT INTO contact_messages (name, email, subject, message) VALUES (%s, %s, %s, %s)",
                               (name, email, subject, message))
            conn.commit()
            conn.close()
            flash('Message sent successfully!', 'success')
            return redirect(url_for('contact'))

    return render_template('contact.html')

@app.route('/admission', methods=['GET', 'POST'])
def admission():
    conn = get_db_connection()
    courses_list = []
    if conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT id, name FROM courses")
            courses_list = cursor.fetchall()

        if request.method == 'POST':
            student_name = request.form['student_name']
            email = request.form['email']
            phone = request.form['phone']
            course_id = request.form['course_id']
            address = request.form['address']

            with conn.cursor() as cursor:
                cursor.execute("INSERT INTO admissions (student_name, email, phone, course_id, address) VALUES (%s, %s, %s, %s, %s)",
                               (student_name, email, phone, course_id, address))
            conn.commit()
            conn.close()
            flash('Admission form submitted successfully!', 'success')
            return redirect(url_for('admission'))

        conn.close()
    return render_template('admission.html', courses=courses_list)

# Admin Panel Routes
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        if conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM admin WHERE username = %s AND password = %s", (username, password))
                admin = cursor.fetchone()
            conn.close()

            if admin:
                session['admin_logged_in'] = True
                session['admin_username'] = admin['username']
                return redirect(url_for('admin_dashboard'))
            else:
                flash('Invalid Credentials', 'danger')

    return render_template('admin/login.html')

@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('admin_login'))

@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    return render_template('admin/dashboard.html')

# Manage Courses
@app.route('/admin/courses', methods=['GET', 'POST'])
def manage_courses():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        duration = request.form['duration']
        fees = request.form['fees']

        with conn.cursor() as cursor:
            cursor.execute("INSERT INTO courses (name, description, duration, fees) VALUES (%s, %s, %s, %s)",
                           (name, description, duration, fees))
        conn.commit()
        flash('Course added successfully!', 'success')
        return redirect(url_for('manage_courses'))

    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM courses")
        courses_list = cursor.fetchall()
    conn.close()
    return render_template('admin/manage_courses.html', courses=courses_list)

@app.route('/admin/courses/edit/<int:id>', methods=['GET', 'POST'])
def edit_course(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        duration = request.form['duration']
        fees = request.form['fees']

        with conn.cursor() as cursor:
            cursor.execute("UPDATE courses SET name=%s, description=%s, duration=%s, fees=%s WHERE id=%s",
                           (name, description, duration, fees, id))
        conn.commit()
        conn.close()
        flash('Course updated successfully!', 'success')
        return redirect(url_for('manage_courses'))

    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM courses WHERE id=%s", (id,))
        course = cursor.fetchone()
    conn.close()
    return render_template('admin/edit_course.html', course=course)

@app.route('/admin/courses/delete/<int:id>')
def delete_course(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("DELETE FROM courses WHERE id=%s", (id,))
    conn.commit()
    conn.close()
    flash('Course deleted successfully!', 'danger')
    return redirect(url_for('manage_courses'))

# Manage Faculty
@app.route('/admin/faculty', methods=['GET', 'POST'])
def manage_faculty():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    if request.method == 'POST':
        name = request.form['name']
        designation = request.form['designation']
        department = request.form['department']
        file = request.files['image']

        filename = ''
        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.root_path, app.config['UPLOAD_FOLDER'], filename))

        with conn.cursor() as cursor:
            cursor.execute("INSERT INTO faculty (name, designation, department, image) VALUES (%s, %s, %s, %s)",
                           (name, designation, department, filename))
        conn.commit()
        flash('Faculty added successfully!', 'success')
        return redirect(url_for('manage_faculty'))

    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM faculty")
        faculty_list = cursor.fetchall()
    conn.close()
    return render_template('admin/manage_faculty.html', faculty=faculty_list)

@app.route('/admin/faculty/edit/<int:id>', methods=['GET', 'POST'])
def edit_faculty(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    if request.method == 'POST':
        name = request.form['name']
        designation = request.form['designation']
        department = request.form['department']
        file = request.files['image']

        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.root_path, app.config['UPLOAD_FOLDER'], filename))
            with conn.cursor() as cursor:
                cursor.execute("UPDATE faculty SET name=%s, designation=%s, department=%s, image=%s WHERE id=%s",
                               (name, designation, department, filename, id))
        else:
            with conn.cursor() as cursor:
                cursor.execute("UPDATE faculty SET name=%s, designation=%s, department=%s WHERE id=%s",
                               (name, designation, department, id))

        conn.commit()
        conn.close()
        flash('Faculty updated successfully!', 'success')
        return redirect(url_for('manage_faculty'))

    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM faculty WHERE id=%s", (id,))
        member = cursor.fetchone()
    conn.close()
    return render_template('admin/edit_faculty.html', member=member)

@app.route('/admin/faculty/delete/<int:id>')
def delete_faculty(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("DELETE FROM faculty WHERE id=%s", (id,))
    conn.commit()
    conn.close()
    flash('Faculty deleted successfully!', 'danger')
    return redirect(url_for('manage_faculty'))

# Manage News
@app.route('/admin/news', methods=['GET', 'POST'])
def manage_news():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']

        with conn.cursor() as cursor:
            cursor.execute("INSERT INTO news (title, content) VALUES (%s, %s)", (title, content))
        conn.commit()
        flash('News added successfully!', 'success')
        return redirect(url_for('manage_news'))

    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM news ORDER BY date DESC")
        news_list = cursor.fetchall()
    conn.close()
    return render_template('admin/manage_news.html', news=news_list)

# Manage Gallery
@app.route('/admin/gallery', methods=['GET', 'POST'])
def manage_gallery():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    if request.method == 'POST':
        title = request.form['title']
        file = request.files['image']

        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.root_path, app.config['UPLOAD_FOLDER'], filename))

            with conn.cursor() as cursor:
                cursor.execute("INSERT INTO gallery (title, image) VALUES (%s, %s)", (title, filename))
            conn.commit()
            flash('Image uploaded successfully!', 'success')
            return redirect(url_for('manage_gallery'))

    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM gallery")
        gallery_list = cursor.fetchall()
    conn.close()
    return render_template('admin/manage_gallery.html', gallery=gallery_list)

@app.route('/admin/gallery/delete/<int:id>')
def delete_gallery(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("DELETE FROM gallery WHERE id=%s", (id,))
    conn.commit()
    conn.close()
    flash('Image deleted successfully!', 'danger')
    return redirect(url_for('manage_gallery'))

# View Messages
@app.route('/admin/messages')
def view_messages():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM contact_messages ORDER BY date DESC")
        messages = cursor.fetchall()
    conn.close()
    return render_template('admin/view_messages.html', messages=messages)

# View Admissions
@app.route('/admin/admissions')
def view_admissions():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT admissions.*, courses.name as course_name
            FROM admissions
            LEFT JOIN courses ON admissions.course_id = courses.id
            ORDER BY date DESC
        """)
        admissions_list = cursor.fetchall()
    conn.close()
    return render_template('admin/view_admissions.html', admissions=admissions_list)

if __name__ == '__main__':
    app.run(debug=True)
