import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_db_connection, init_db

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'apex_college_secret_key_2025_secure_hash')

# Initialize DB on start
init_db()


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
        if 'user_id' not in session or session.get('user_role') != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function


# --- Public Portal Routes ---

@app.route('/')
def home():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM tbl_news ORDER BY id DESC LIMIT 3")
    latest_news = cur.fetchall()

    cur.execute("SELECT * FROM tbl_events ORDER BY id DESC LIMIT 3")
    upcoming_events = cur.fetchall()

    cur.execute("SELECT * FROM tbl_announcements ORDER BY id DESC LIMIT 5")
    announcements = cur.fetchall()

    cur.execute("SELECT * FROM tbl_gallery ORDER BY id DESC LIMIT 6")
    gallery_preview = cur.fetchall()

    conn.close()
    return render_template('index.html',
                           latest_news=latest_news,
                           upcoming_events=upcoming_events,
                           announcements=announcements,
                           gallery_preview=gallery_preview)


@app.route('/news')
def news():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tbl_news ORDER BY id DESC")
    news_list = cur.fetchall()
    conn.close()
    return render_template('news.html', news_list=news_list)


@app.route('/events')
def events():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tbl_events ORDER BY id DESC")
    events_list = cur.fetchall()
    conn.close()
    return render_template('events.html', events_list=events_list)


@app.route('/announcements')
def announcements():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tbl_announcements ORDER BY id DESC")
    announcements_list = cur.fetchall()
    conn.close()
    return render_template('announcements.html', announcements_list=announcements_list)


@app.route('/gallery')
def gallery():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tbl_gallery ORDER BY id DESC")
    gallery_items = cur.fetchall()
    conn.close()
    return render_template('gallery.html', gallery_items=gallery_items)


# --- User Authentication & Dashboard ---

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        phone = request.form.get('phone', '').strip()

        if not full_name or not email or not password:
            flash('Please complete all required fields.', 'danger')
            return render_template('register.html')

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT id FROM tbl_users WHERE email = %s", (email,))
        if cur.fetchone():
            conn.close()
            flash('An account with this email already exists.', 'danger')
            return render_template('register.html')

        hashed_pass = generate_password_hash(password)
        cur.execute("""
            INSERT INTO tbl_users (full_name, email, password, phone, role)
            VALUES (%s, %s, %s, %s, 'user')
        """, (full_name, email, hashed_pass, phone))
        conn.commit()
        conn.close()

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM tbl_users WHERE email = %s", (email,))
        user = cur.fetchone()
        conn.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['full_name']
            session['user_email'] = user['email']
            session['user_role'] = user['role']

            flash(f'Welcome back, {user["full_name"]}!', 'success')
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('user_dashboard'))
        else:
            flash('Invalid email or password.', 'danger')

    return render_template('login.html')


@app.route('/dashboard')
@login_required
def user_dashboard():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM tbl_announcements ORDER BY id DESC LIMIT 5")
    recent_announcements = cur.fetchall()

    cur.execute("SELECT * FROM tbl_events ORDER BY id DESC LIMIT 3")
    upcoming_events = cur.fetchall()

    cur.execute("SELECT * FROM tbl_news ORDER BY id DESC LIMIT 3")
    latest_news = cur.fetchall()

    conn.close()
    return render_template('dashboard.html',
                           recent_announcements=recent_announcements,
                           upcoming_events=upcoming_events,
                           latest_news=latest_news)


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('login'))


# --- Admin Routes & Management ---

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM tbl_users WHERE email = %s AND role = 'admin'", (email,))
        admin = cur.fetchone()
        conn.close()

        if admin and check_password_hash(admin['password'], password):
            session['user_id'] = admin['id']
            session['user_name'] = admin['full_name']
            session['user_email'] = admin['email']
            session['user_role'] = 'admin'
            flash('Admin authentication successful.', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid admin credentials.', 'danger')

    return render_template('admin_login.html')


@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) as cnt FROM tbl_news")
    news_count = cur.fetchone()['cnt']

    cur.execute("SELECT COUNT(*) as cnt FROM tbl_events")
    events_count = cur.fetchone()['cnt']

    cur.execute("SELECT COUNT(*) as cnt FROM tbl_announcements")
    announcements_count = cur.fetchone()['cnt']

    cur.execute("SELECT COUNT(*) as cnt FROM tbl_gallery")
    gallery_count = cur.fetchone()['cnt']

    cur.execute("SELECT COUNT(*) as cnt FROM tbl_users WHERE role = 'user'")
    users_count = cur.fetchone()['cnt']

    conn.close()
    return render_template('admin/dashboard.html',
                           news_count=news_count,
                           events_count=events_count,
                           announcements_count=announcements_count,
                           gallery_count=gallery_count,
                           users_count=users_count)


# --- Admin CRUD: News ---

@app.route('/admin/news', methods=['GET', 'POST'])
@admin_required
def admin_news():
    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', 'General').strip()
        content = request.form.get('content', '').strip()
        image_url = request.form.get('image_url', '').strip() or 'https://images.unsplash.com/photo-1562774053-701939374585?auto=format&fit=crop&w=800&q=80'

        if title and content:
            cur.execute("""
                INSERT INTO tbl_news (title, category, content, image_url)
                VALUES (%s, %s, %s, %s)
            """, (title, category, content, image_url))
            conn.commit()
            flash('News article published successfully.', 'success')
            conn.close()
            return redirect(url_for('admin_news'))

    cur.execute("SELECT * FROM tbl_news ORDER BY id DESC")
    news_list = cur.fetchall()
    conn.close()
    return render_template('admin/news.html', news_list=news_list)


@app.route('/admin/news/edit/<int:news_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_news(news_id):
    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', 'General').strip()
        content = request.form.get('content', '').strip()
        image_url = request.form.get('image_url', '').strip()

        cur.execute("""
            UPDATE tbl_news
            SET title = %s, category = %s, content = %s, image_url = %s
            WHERE id = %s
        """, (title, category, content, image_url, news_id))
        conn.commit()
        conn.close()
        flash('News article updated successfully.', 'success')
        return redirect(url_for('admin_news'))

    cur.execute("SELECT * FROM tbl_news WHERE id = %s", (news_id,))
    article = cur.fetchone()
    conn.close()
    return render_template('admin/edit_news.html', article=article)


@app.route('/admin/news/delete/<int:news_id>', methods=['POST'])
@admin_required
def admin_delete_news(news_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM tbl_news WHERE id = %s", (news_id,))
    conn.commit()
    conn.close()
    flash('News article deleted.', 'info')
    return redirect(url_for('admin_news'))


# --- Admin CRUD: Events ---

@app.route('/admin/events', methods=['GET', 'POST'])
@admin_required
def admin_events():
    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        event_date = request.form.get('event_date', '').strip()
        event_time = request.form.get('event_time', '').strip()
        location = request.form.get('location', '').strip()
        image_url = request.form.get('image_url', '').strip() or 'https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=800&q=80'

        if title and description and event_date:
            cur.execute("""
                INSERT INTO tbl_events (title, description, event_date, event_time, location, image_url)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (title, description, event_date, event_time, location, image_url))
            conn.commit()
            flash('Event created successfully.', 'success')
            conn.close()
            return redirect(url_for('admin_events'))

    cur.execute("SELECT * FROM tbl_events ORDER BY id DESC")
    events_list = cur.fetchall()
    conn.close()
    return render_template('admin/events.html', events_list=events_list)


@app.route('/admin/events/edit/<int:event_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_event(event_id):
    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        event_date = request.form.get('event_date', '').strip()
        event_time = request.form.get('event_time', '').strip()
        location = request.form.get('location', '').strip()
        image_url = request.form.get('image_url', '').strip()

        cur.execute("""
            UPDATE tbl_events
            SET title = %s, description = %s, event_date = %s, event_time = %s, location = %s, image_url = %s
            WHERE id = %s
        """, (title, description, event_date, event_time, location, image_url, event_id))
        conn.commit()
        conn.close()
        flash('Event updated successfully.', 'success')
        return redirect(url_for('admin_events'))

    cur.execute("SELECT * FROM tbl_events WHERE id = %s", (event_id,))
    event_item = cur.fetchone()
    conn.close()
    return render_template('admin/edit_event.html', event_item=event_item)


@app.route('/admin/events/delete/<int:event_id>', methods=['POST'])
@admin_required
def admin_delete_event(event_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM tbl_events WHERE id = %s", (event_id,))
    conn.commit()
    conn.close()
    flash('Event deleted.', 'info')
    return redirect(url_for('admin_events'))


# --- Admin CRUD: Announcements ---

@app.route('/admin/announcements', methods=['GET', 'POST'])
@admin_required
def admin_announcements():
    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        priority = request.form.get('priority', 'Normal').strip()
        target_audience = request.form.get('target_audience', 'All Students & Faculty').strip()

        if title and content:
            cur.execute("""
                INSERT INTO tbl_announcements (title, content, priority, target_audience)
                VALUES (%s, %s, %s, %s)
            """, (title, content, priority, target_audience))
            conn.commit()
            flash('Announcement published successfully.', 'success')
            conn.close()
            return redirect(url_for('admin_announcements'))

    cur.execute("SELECT * FROM tbl_announcements ORDER BY id DESC")
    announcements_list = cur.fetchall()
    conn.close()
    return render_template('admin/announcements.html', announcements_list=announcements_list)


@app.route('/admin/announcements/edit/<int:ann_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_announcement(ann_id):
    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        priority = request.form.get('priority', 'Normal').strip()
        target_audience = request.form.get('target_audience', 'All Students & Faculty').strip()

        cur.execute("""
            UPDATE tbl_announcements
            SET title = %s, content = %s, priority = %s, target_audience = %s
            WHERE id = %s
        """, (title, content, priority, target_audience, ann_id))
        conn.commit()
        conn.close()
        flash('Announcement updated successfully.', 'success')
        return redirect(url_for('admin_announcements'))

    cur.execute("SELECT * FROM tbl_announcements WHERE id = %s", (ann_id,))
    announcement = cur.fetchone()
    conn.close()
    return render_template('admin/edit_announcement.html', announcement=announcement)


@app.route('/admin/announcements/delete/<int:ann_id>', methods=['POST'])
@admin_required
def admin_delete_announcement(ann_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM tbl_announcements WHERE id = %s", (ann_id,))
    conn.commit()
    conn.close()
    flash('Announcement deleted.', 'info')
    return redirect(url_for('admin_announcements'))


# --- Admin CRUD: Gallery ---

@app.route('/admin/gallery', methods=['GET', 'POST'])
@admin_required
def admin_gallery():
    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', 'Campus').strip()
        image_url = request.form.get('image_url', '').strip()

        if title and image_url:
            cur.execute("""
                INSERT INTO tbl_gallery (title, category, image_url)
                VALUES (%s, %s, %s)
            """, (title, category, image_url))
            conn.commit()
            flash('Image added to gallery.', 'success')
            conn.close()
            return redirect(url_for('admin_gallery'))

    cur.execute("SELECT * FROM tbl_gallery ORDER BY id DESC")
    gallery_items = cur.fetchall()
    conn.close()
    return render_template('admin/gallery.html', gallery_items=gallery_items)


@app.route('/admin/gallery/delete/<int:item_id>', methods=['POST'])
@admin_required
def admin_delete_gallery(item_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM tbl_gallery WHERE id = %s", (item_id,))
    conn.commit()
    conn.close()
    flash('Gallery image removed.', 'info')
    return redirect(url_for('admin_gallery'))


# --- Admin View Registered Users ---

@app.route('/admin/users')
@admin_required
def admin_users():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, full_name, email, phone, role, created_at FROM tbl_users ORDER BY id DESC")
    users = cur.fetchall()
    conn.close()
    return render_template('admin/users.html', users=users)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
