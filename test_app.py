import unittest
from app import app, get_db_connection

class FoodieGoTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        self.client = app.test_client()

        # Ensure test user exists in database
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM tbl_users WHERE name = %s", ('testuser',))
        cur.execute("""
            INSERT INTO tbl_users (name, email, mobile_no, password)
            VALUES (%s, %s, %s, %s)
        """, ('testuser', 'test@test.com', '1234567890', 'testpass'))

        # Ensure a clean cart for the test user
        cur.execute("SELECT uid FROM tbl_users WHERE name = %s", ('testuser',))
        user = cur.fetchone()
        self.uid = user['uid']
        cur.execute("DELETE FROM tbl_cart WHERE uid = %s", (self.uid,))
        conn.commit()
        cur.close()
        conn.close()

    def test_login_logout(self):
        # 1. Test standard login
        response = self.client.post('/login', data=dict(
            uname='testuser',
            password='testpass'
        ), follow_redirects=True)
        self.assertIn(b'Login Successful', response.data)

        # 2. Test logout
        response = self.client.get('/logout', follow_redirects=True)
        self.assertIn(b'Logout Successful', response.data)

    def test_cart_operations_and_checkout(self):
        # Log in first
        with self.client as c:
            response = c.post('/login', data=dict(
                uname='testuser',
                password='testpass'
            ), follow_redirects=True)
            self.assertIn(b'Login Successful', response.data)

            # Add item 1 (Classic Margherita Pizza) to cart
            response = c.post('/add_to_cart/1', data=dict(quantity=2), follow_redirects=True)
            self.assertIn(b'Added to Cart successfully', response.data)
            self.assertIn(b'Classic Margherita Pizza', response.data)

            # View Cart
            response = c.get('/cart')
            self.assertIn(b'Classic Margherita Pizza', response.data)
            # 2 * 299 = 598
            self.assertIn(b'598', response.data)

            # Checkout Process
            response = c.get('/checkout')
            self.assertIn(b'Checkout', response.data)

            response = c.post('/checkout', data=dict(
                address='123 Tasty Lane, FoodCity'
            ), follow_redirects=True)
            self.assertIn(b'Order placed successfully!', response.data)

            # View My Orders and check order details
            response = c.get('/my_orders')
            self.assertIn(b'123 Tasty Lane, FoodCity', response.data)

if __name__ == '__main__':
    unittest.main()
