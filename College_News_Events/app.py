from flask import Flask, render_template, session, request, redirect, flash, url_for
from werkzeug.utils import secure_filename
import pymysql
import os
from datetime import date

app = Flask(__name__)
app.secret_key = 'college_news_events_secret_key'

# Configuration
UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Database Connection Helper
def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="college_news",
        cursorclass=pymysql.cursors.DictCursor
    )

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# -------------------------------------------------------------
# PUBLIC / AUTH ROUTES
# -------------------------------------------------------------

@app.route('/')
def index():
    if 'uid' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('admin'))
        return redirect(url_for('home'))
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                sql = "SELECT * FROM tbl_users WHERE email = %s AND password = %s"
                cursor.execute(sql, (email, password))
                user = cursor.fetchone()
            conn.close()

            if user:
                session['uid'] = user['uid']
                session['username'] = user['name']
                session['role'] = user['role']

                flash('Login successful!', 'success')
                if user['role'] == 'admin':
                    return redirect(url_for('admin'))
                else:
                    return redirect(url_for('home'))
            else:
                flash('Invalid username/password', 'danger')
                return redirect(url_for('login'))
        except Exception as e:
            flash('Database connection error: ' + str(e), 'danger')
            return redirect(url_for('login'))

    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        mobile_no = request.form.get('mobile_no', '').strip()
        password = request.form.get('password', '').strip()

        if not name or not email or not mobile_no or not password:
            flash('Please fill in all required fields.', 'warning')
            return render_template('register.html')

        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                # Check if email exists
                cursor.execute("SELECT uid FROM tbl_users WHERE email = %s", (email,))
                if cursor.fetchone():
                    conn.close()
                    flash('Email address is already registered.', 'warning')
                    return render_template('register.html')

                sql = "INSERT INTO tbl_users (name, email, mobile_no, password, role) VALUES (%s, %s, %s, %s, %s)"
                cursor.execute(sql, (name, email, mobile_no, password, 'user'))
                conn.commit()
            conn.close()

            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash('Error during registration: ' + str(e), 'danger')
            return render_template('register.html')

    return render_template('register.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('Logout successful!', 'info')
    return redirect(url_for('login'))


@app.route('/home')
def home():
    if 'uid' not in session:
        flash('Please login to access this page.', 'warning')
        return redirect(url_for('login'))

    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT n.*, u.name as publisher FROM tbl_news n LEFT JOIN tbl_users u ON n.uid = u.uid ORDER BY n.ndate DESC LIMIT 6")
            news_list = cursor.fetchall()

            cursor.execute("SELECT e.*, u.name as publisher FROM tbl_events e LEFT JOIN tbl_users u ON e.uid = u.uid ORDER BY e.event_date ASC LIMIT 6")
            events_list = cursor.fetchall()
        conn.close()
    except Exception as e:
        news_list = []
        events_list = []
        flash('Error loading home data: ' + str(e), 'danger')

    return render_template('home.html', news_list=news_list, events_list=events_list)


# -------------------------------------------------------------
# NEWS MODULE
# -------------------------------------------------------------

@app.route('/addnews', methods=['GET', 'POST'])
def addnews():
    if 'uid' not in session:
        flash('Please login to access this page.', 'warning')
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()

        file = request.files.get('image')
        filename = None

        if file and file.filename != '' and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        today = date.today().strftime('%Y-%m-%d')
        uid = session['uid']

        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                sql = "INSERT INTO tbl_news (title, description, image, category, ndate, uid) VALUES (%s, %s, %s, %s, %s, %s)"
                cursor.execute(sql, (title, description, filename, category, today, uid))
                conn.commit()
            conn.close()

            flash('News added successfully!', 'success')
            if session.get('role') == 'admin':
                return redirect(url_for('manage_news'))
            return redirect(url_for('home'))
        except Exception as e:
            flash('Error adding news: ' + str(e), 'danger')

    return render_template('addnews.html')


@app.route('/editnews/<int:nid>', methods=['GET', 'POST'])
def editnews(nid):
    if 'uid' not in session:
        flash('Please login to access this page.', 'warning')
        return redirect(url_for('login'))

    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM tbl_news WHERE nid = %s", (nid,))
        news = cursor.fetchone()

    if not news:
        conn.close()
        flash('News item not found.', 'danger')
        return redirect(url_for('home'))

    # Access control: only author or admin can edit
    if session.get('role') != 'admin' and news['uid'] != session.get('uid'):
        conn.close()
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('home'))

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()

        file = request.files.get('image')
        filename = news['image']

        if file and file.filename != '' and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        try:
            with conn.cursor() as cursor:
                sql = "UPDATE tbl_news SET title = %s, category = %s, description = %s, image = %s WHERE nid = %s"
                cursor.execute(sql, (title, category, description, filename, nid))
                conn.commit()
            conn.close()

            flash('News updated successfully!', 'success')
            if session.get('role') == 'admin':
                return redirect(url_for('manage_news'))
            return redirect(url_for('singlenews', nid=nid))
        except Exception as e:
            conn.close()
            flash('Error updating news: ' + str(e), 'danger')

    conn.close()
    return render_template('editnews.html', news=news)


@app.route('/deletenews/<int:nid>', methods=['POST', 'GET'])
def deletenews(nid):
    if 'uid' not in session:
        flash('Please login to access this page.', 'warning')
        return redirect(url_for('login'))

    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM tbl_news WHERE nid = %s", (nid,))
        news = cursor.fetchone()

        if news:
            if session.get('role') == 'admin' or news['uid'] == session.get('uid'):
                cursor.execute("DELETE FROM tbl_news WHERE nid = %s", (nid,))
                conn.commit()
                flash('News deleted successfully!', 'success')
            else:
                flash('Unauthorized operation.', 'danger')
        else:
            flash('News item not found.', 'danger')
    conn.close()

    if session.get('role') == 'admin':
        return redirect(url_for('manage_news'))
    return redirect(url_for('home'))


@app.route('/singlenews/<int:nid>')
def singlenews(nid):
    if 'uid' not in session:
        flash('Please login to access this page.', 'warning')
        return redirect(url_for('login'))

    conn = get_db_connection()
    with conn.cursor() as cursor:
        sql = "SELECT n.*, u.name as publisher FROM tbl_news n LEFT JOIN tbl_users u ON n.uid = u.uid WHERE n.nid = %s"
        cursor.execute(sql, (nid,))
        news = cursor.fetchone()
    conn.close()

    if not news:
        flash('News item not found.', 'danger')
        return redirect(url_for('home'))

    return render_template('singlenews.html', news=news)


# -------------------------------------------------------------
# EVENT MODULE
# -------------------------------------------------------------

@app.route('/addevent', methods=['GET', 'POST'])
def addevent():
    if 'uid' not in session:
        flash('Please login to access this page.', 'warning')
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', '').strip()
        event_date = request.form.get('event_date', '').strip()
        venue = request.form.get('venue', '').strip()
        description = request.form.get('description', '').strip()

        file = request.files.get('image')
        filename = None

        if file and file.filename != '' and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        uid = session['uid']

        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                sql = "INSERT INTO tbl_events (title, description, image, event_date, venue, category, uid) VALUES (%s, %s, %s, %s, %s, %s, %s)"
                cursor.execute(sql, (title, description, filename, event_date, venue, category, uid))
                conn.commit()
            conn.close()

            flash('Event added successfully!', 'success')
            if session.get('role') == 'admin':
                return redirect(url_for('manage_events'))
            return redirect(url_for('home'))
        except Exception as e:
            flash('Error adding event: ' + str(e), 'danger')

    return render_template('addevent.html')


@app.route('/editevent/<int:eid>', methods=['GET', 'POST'])
def editevent(eid):
    if 'uid' not in session:
        flash('Please login to access this page.', 'warning')
        return redirect(url_for('login'))

    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM tbl_events WHERE eid = %s", (eid,))
        event = cursor.fetchone()

    if not event:
        conn.close()
        flash('Event not found.', 'danger')
        return redirect(url_for('home'))

    if session.get('role') != 'admin' and event['uid'] != session.get('uid'):
        conn.close()
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('home'))

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', '').strip()
        event_date = request.form.get('event_date', '').strip()
        venue = request.form.get('venue', '').strip()
        description = request.form.get('description', '').strip()

        file = request.files.get('image')
        filename = event['image']

        if file and file.filename != '' and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        try:
            with conn.cursor() as cursor:
                sql = "UPDATE tbl_events SET title = %s, category = %s, event_date = %s, venue = %s, description = %s, image = %s WHERE eid = %s"
                cursor.execute(sql, (title, category, event_date, venue, description, filename, eid))
                conn.commit()
            conn.close()

            flash('Event updated successfully!', 'success')
            if session.get('role') == 'admin':
                return redirect(url_for('manage_events'))
            return redirect(url_for('singleevent', eid=eid))
        except Exception as e:
            conn.close()
            flash('Error updating event: ' + str(e), 'danger')

    conn.close()
    return render_template('editevent.html', event=event)


@app.route('/deleteevent/<int:eid>', methods=['POST', 'GET'])
def deleteevent(eid):
    if 'uid' not in session:
        flash('Please login to access this page.', 'warning')
        return redirect(url_for('login'))

    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM tbl_events WHERE eid = %s", (eid,))
        event = cursor.fetchone()

        if event:
            if session.get('role') == 'admin' or event['uid'] == session.get('uid'):
                cursor.execute("DELETE FROM tbl_events WHERE eid = %s", (eid,))
                conn.commit()
                flash('Event deleted successfully!', 'success')
            else:
                flash('Unauthorized operation.', 'danger')
        else:
            flash('Event not found.', 'danger')
    conn.close()

    if session.get('role') == 'admin':
        return redirect(url_for('manage_events'))
    return redirect(url_for('home'))


@app.route('/singleevent/<int:eid>')
def singleevent(eid):
    if 'uid' not in session:
        flash('Please login to access this page.', 'warning')
        return redirect(url_for('login'))

    conn = get_db_connection()
    with conn.cursor() as cursor:
        sql = "SELECT e.*, u.name as publisher FROM tbl_events e LEFT JOIN tbl_users u ON e.uid = u.uid WHERE e.eid = %s"
        cursor.execute(sql, (eid,))
        event = cursor.fetchone()
    conn.close()

    if not event:
        flash('Event not found.', 'danger')
        return redirect(url_for('home'))

    return render_template('singleevent.html', event=event)


# -------------------------------------------------------------
# ADMIN DASHBOARD & MANAGEMENT
# -------------------------------------------------------------

@app.route('/admin')
def admin():
    if 'uid' not in session or session.get('role') != 'admin':
        flash('Admin authorization required.', 'danger')
        return redirect(url_for('login'))

    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) as total_users FROM tbl_users")
            total_users = cursor.fetchone()['total_users']

            cursor.execute("SELECT COUNT(*) as total_news FROM tbl_news")
            total_news = cursor.fetchone()['total_news']

            cursor.execute("SELECT COUNT(*) as total_events FROM tbl_events")
            total_events = cursor.fetchone()['total_events']

            cursor.execute("SELECT n.*, u.name as publisher FROM tbl_news n LEFT JOIN tbl_users u ON n.uid = u.uid ORDER BY n.nid DESC LIMIT 5")
            recent_news = cursor.fetchall()

            cursor.execute("SELECT e.*, u.name as publisher FROM tbl_events e LEFT JOIN tbl_users u ON e.uid = u.uid ORDER BY e.eid DESC LIMIT 5")
            recent_events = cursor.fetchall()

        conn.close()
    except Exception as e:
        total_users = total_news = total_events = 0
        recent_news = []
        recent_events = []
        flash('Error fetching admin statistics: ' + str(e), 'danger')

    return render_template('admin.html', total_users=total_users, total_news=total_news, total_events=total_events, recent_news=recent_news, recent_events=recent_events)


@app.route('/manage_news')
def manage_news():
    if 'uid' not in session or session.get('role') != 'admin':
        flash('Admin authorization required.', 'danger')
        return redirect(url_for('login'))

    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT n.*, u.name as publisher FROM tbl_news n LEFT JOIN tbl_users u ON n.uid = u.uid ORDER BY n.nid DESC")
            news_list = cursor.fetchall()
        conn.close()
    except Exception as e:
        news_list = []
        flash('Error fetching news list: ' + str(e), 'danger')

    return render_template('manage_news.html', news_list=news_list)


@app.route('/manage_events')
def manage_events():
    if 'uid' not in session or session.get('role') != 'admin':
        flash('Admin authorization required.', 'danger')
        return redirect(url_for('login'))

    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT e.*, u.name as publisher FROM tbl_events e LEFT JOIN tbl_users u ON e.uid = u.uid ORDER BY e.eid DESC")
            events_list = cursor.fetchall()
        conn.close()
    except Exception as e:
        events_list = []
        flash('Error fetching events list: ' + str(e), 'danger')

    return render_template('manage_events.html', events_list=events_list)


@app.route('/manage_users')
def manage_users():
    if 'uid' not in session or session.get('role') != 'admin':
        flash('Admin authorization required.', 'danger')
        return redirect(url_for('login'))

    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT uid, name, email, mobile_no, role FROM tbl_users ORDER BY uid DESC")
            users_list = cursor.fetchall()
        conn.close()
    except Exception as e:
        users_list = []
        flash('Error fetching users list: ' + str(e), 'danger')

    return render_template('manage_users.html', users_list=users_list)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
