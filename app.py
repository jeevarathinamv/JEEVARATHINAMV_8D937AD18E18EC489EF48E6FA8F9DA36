from flask import Flask, render_template, session, request, redirect, flash, url_for
from werkzeug.utils import secure_filename
import pymysql
import os
from datetime import date

app = Flask(__name__)
app.secret_key = "abc123"

UPLOAD_FOLDER = "static/uploads"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Helper function to get database connection
def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="db_blog",
        cursorclass=pymysql.cursors.DictCursor
    )

@app.route('/')
@app.route('/login', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        username = request.form["uname"]
        password = request.form["password"]

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT * FROM tbl_users WHERE name=%s AND password=%s",
            (username, password)
        )

        data = cur.fetchone()
        cur.close()
        conn.close()

        if data:
            session["uid"] = data["uid"]
            session["username"] = data["name"]

            flash("Login Successful", "success")
            return redirect(url_for('home'))
        else:
            flash("Invalid Username or Password", "danger")

    return render_template("index.html")


@app.route('/logout')
def logout():
    session.clear()
    flash("Logout Successful", "success")
    return redirect(url_for('index'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form["uname"]
        email = request.form["email"]
        mobile = request.form["mobile_no"]
        password = request.form["password"]

        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM tbl_users WHERE name=%s",
            (username,)
        )

        user = cur.fetchone()

        if user:
            flash("Username already exists", "danger")
        else:
            cur.execute(
                """
                INSERT INTO tbl_users
                (name,email,mobile_no,password)
                VALUES (%s,%s,%s,%s)
                """,
                (username, email, mobile, password)
            )

            conn.commit()
            flash("Registration Successful", "success")

        cur.close()
        conn.close()

    return render_template("register.html")


@app.route('/home')
def home():
    if 'uid' not in session:
        return redirect(url_for('index'))

    # Home page showcases tagline and some featured items
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tbl_food ORDER BY fid DESC LIMIT 6")
    featured_food = cur.fetchall()
    cur.close()
    conn.close()

    return render_template("home.html", datas=featured_food)


@app.route('/food_menu')
def food_menu():
    if 'uid' not in session:
        return redirect(url_for('index'))

    category = request.args.get('category', '')

    conn = get_db_connection()
    cur = conn.cursor()

    if category:
        cur.execute("SELECT * FROM tbl_food WHERE category=%s ORDER BY fid DESC", (category,))
    else:
        cur.execute("SELECT * FROM tbl_food ORDER BY fid DESC")

    food_items = cur.fetchall()
    cur.close()
    conn.close()

    categories = ["Pizza", "Burger", "Biryani", "Chicken", "Chinese", "Desserts", "Drinks"]
    return render_template("food_menu.html", datas=food_items, categories=categories, selected_category=category)


@app.route('/food_details/<int:fid>')
def food_details(fid):
    if 'uid' not in session:
        return redirect(url_for('index'))

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM tbl_food WHERE fid=%s", (fid,))
    data = cur.fetchone()
    cur.close()
    conn.close()

    return render_template("food_details.html", datas=data)


@app.route('/addfood', methods=['GET', 'POST'])
def addfood():
    if 'uid' not in session:
        return redirect(url_for('index'))

    if request.method == 'POST':
        fname = request.form['fname']
        fdes = request.form['fdes']
        price = request.form['price']
        category = request.form['category']

        filename = ""

        if 'fimage' in request.files:
            image = request.files['fimage']

            if image.filename != "":
                filename = secure_filename(image.filename)

                image.save(
                    os.path.join(
                        app.config['UPLOAD_FOLDER'],
                        filename
                    )
                )

        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO tbl_food
            (fname, fdes, price, category, fimage)
            VALUES (%s,%s,%s,%s,%s)
        """,
        (
            fname,
            fdes,
            price,
            category,
            filename
        ))

        conn.commit()
        cur.close()
        conn.close()

        flash("Food Item Added Successfully", "success")
        return redirect(url_for('food_menu'))

    categories = ["Pizza", "Burger", "Biryani", "Chicken", "Chinese", "Desserts", "Drinks"]
    return render_template("addfood.html", categories=categories)


@app.route('/cart')
def cart():
    if 'uid' not in session:
        return redirect(url_for('index'))

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT c.*, f.fname, f.price, f.fimage
        FROM tbl_cart c
        INNER JOIN tbl_food f ON c.fid = f.fid
        WHERE c.uid = %s
    """, (session['uid'],))

    cart_items = cur.fetchall()

    total = 0
    for item in cart_items:
        item['subtotal'] = item['price'] * item['quantity']
        total += item['subtotal']

    cur.close()
    conn.close()

    return render_template("cart.html", cart_items=cart_items, total=total)


@app.route('/add_to_cart/<int:fid>', methods=['POST'])
def add_to_cart(fid):
    if 'uid' not in session:
        return redirect(url_for('index'))

    quantity = int(request.form.get('quantity', 1))

    conn = get_db_connection()
    cur = conn.cursor()

    # Check if item already exists in the cart
    cur.execute("SELECT * FROM tbl_cart WHERE uid = %s AND fid = %s", (session['uid'], fid))
    existing_item = cur.fetchone()

    if existing_item:
        new_qty = existing_item['quantity'] + quantity
        cur.execute("UPDATE tbl_cart SET quantity = %s WHERE cart_id = %s", (new_qty, existing_item['cart_id']))
    else:
        cur.execute("INSERT INTO tbl_cart (uid, fid, quantity) VALUES (%s, %s, %s)", (session['uid'], fid, quantity))

    conn.commit()
    cur.close()
    conn.close()

    flash("Added to Cart successfully!", "success")
    return redirect(url_for('cart'))


@app.route('/update_cart/<int:cart_id>', methods=['POST'])
def update_cart(cart_id):
    if 'uid' not in session:
        return redirect(url_for('index'))

    action = request.form.get('action')

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM tbl_cart WHERE cart_id = %s AND uid = %s", (cart_id, session['uid']))
    cart_item = cur.fetchone()

    if cart_item:
        if action == 'increase':
            new_qty = cart_item['quantity'] + 1
            cur.execute("UPDATE tbl_cart SET quantity = %s WHERE cart_id = %s", (new_qty, cart_id))
        elif action == 'decrease':
            new_qty = cart_item['quantity'] - 1
            if new_qty > 0:
                cur.execute("UPDATE tbl_cart SET quantity = %s WHERE cart_id = %s", (new_qty, cart_id))
            else:
                cur.execute("DELETE FROM tbl_cart WHERE cart_id = %s", (cart_id,))
        elif action == 'remove':
            cur.execute("DELETE FROM tbl_cart WHERE cart_id = %s", (cart_id,))

        conn.commit()

    cur.close()
    conn.close()
    return redirect(url_for('cart'))


@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if 'uid' not in session:
        return redirect(url_for('index'))

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT c.*, f.fname, f.price, f.fimage
        FROM tbl_cart c
        INNER JOIN tbl_food f ON c.fid = f.fid
        WHERE c.uid = %s
    """, (session['uid'],))

    cart_items = cur.fetchall()

    if not cart_items:
        cur.close()
        conn.close()
        flash("Your cart is empty!", "danger")
        return redirect(url_for('food_menu'))

    total = 0
    for item in cart_items:
        item['subtotal'] = item['price'] * item['quantity']
        total += item['subtotal']

    if request.method == 'POST':
        address = request.form.get('address')

        if not address:
            flash("Please enter a delivery address", "danger")
        else:
            # Place order
            cur.execute("""
                INSERT INTO tbl_orders (uid, total_amount, delivery_address, status)
                VALUES (%s, %s, %s, %s)
            """, (session['uid'], total, address, 'Pending'))

            # Get last inserted order ID
            oid = cur.lastrowid

            # Save ordered items in tbl_order_items
            for item in cart_items:
                cur.execute("""
                    INSERT INTO tbl_order_items (oid, fid, quantity, price)
                    VALUES (%s, %s, %s, %s)
                """, (oid, item['fid'], item['quantity'], item['price']))

            # Clear Cart
            cur.execute("DELETE FROM tbl_cart WHERE uid = %s", (session['uid'],))
            conn.commit()

            cur.close()
            conn.close()

            flash("Order placed successfully!", "success")
            return redirect(url_for('my_orders'))

    cur.close()
    conn.close()

    return render_template("checkout.html", cart_items=cart_items, total=total)


@app.route('/my_orders')
def my_orders():
    if 'uid' not in session:
        return redirect(url_for('index'))

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM tbl_orders WHERE uid = %s ORDER BY oid DESC", (session['uid'],))
    orders = cur.fetchall()

    cur.close()
    conn.close()

    return render_template("my_orders.html", orders=orders)


@app.route('/order_details/<int:oid>')
def order_details(oid):
    if 'uid' not in session:
        return redirect(url_for('index'))

    conn = get_db_connection()
    cur = conn.cursor()

    # Retrieve order info
    cur.execute("SELECT * FROM tbl_orders WHERE oid = %s AND uid = %s", (oid, session['uid']))
    order = cur.fetchone()

    if not order:
        cur.close()
        conn.close()
        flash("Order not found!", "danger")
        return redirect(url_for('my_orders'))

    # Retrieve ordered items
    cur.execute("""
        SELECT oi.*, f.fname, f.fimage
        FROM tbl_order_items oi
        LEFT JOIN tbl_food f ON oi.fid = f.fid
        WHERE oi.oid = %s
    """, (oid,))
    order_items = cur.fetchall()

    cur.close()
    conn.close()

    return render_template("order_details.html", order=order, order_items=order_items)


if __name__ == '__main__':
    app.run(debug=True)
