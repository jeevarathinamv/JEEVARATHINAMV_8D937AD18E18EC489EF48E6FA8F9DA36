-- Database Schema for FoodieGo
CREATE DATABASE IF NOT EXISTS db_blog;
USE db_blog;

-- Drop order items table first if exists
DROP TABLE IF EXISTS tbl_order_items;

-- Users table
CREATE TABLE IF NOT EXISTS tbl_users (
    uid INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    mobile_no VARCHAR(20) NOT NULL,
    password VARCHAR(100) NOT NULL
);

-- Food table
CREATE TABLE IF NOT EXISTS tbl_food (
    fid INT AUTO_INCREMENT PRIMARY KEY,
    fname VARCHAR(100) NOT NULL,
    fdes TEXT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    category VARCHAR(50) NOT NULL,
    fimage VARCHAR(255) NOT NULL
);

-- Cart table
CREATE TABLE IF NOT EXISTS tbl_cart (
    cart_id INT AUTO_INCREMENT PRIMARY KEY,
    uid INT NOT NULL,
    fid INT NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    FOREIGN KEY (uid) REFERENCES tbl_users(uid) ON DELETE CASCADE,
    FOREIGN KEY (fid) REFERENCES tbl_food(fid) ON DELETE CASCADE
);

-- Orders table
CREATE TABLE IF NOT EXISTS tbl_orders (
    oid INT AUTO_INCREMENT PRIMARY KEY,
    uid INT NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    delivery_address TEXT NOT NULL,
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) NOT NULL DEFAULT 'Pending',
    FOREIGN KEY (uid) REFERENCES tbl_users(uid) ON DELETE CASCADE
);

-- Order Items table
CREATE TABLE IF NOT EXISTS tbl_order_items (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    oid INT NOT NULL,
    fid INT,
    quantity INT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (oid) REFERENCES tbl_orders(oid) ON DELETE CASCADE,
    FOREIGN KEY (fid) REFERENCES tbl_food(fid) ON DELETE SET NULL
);

-- Populate tbl_food with sample items for different categories
-- Categories: Pizza, Burger, Biryani, Chicken, Chinese, Desserts, Drinks
DELETE FROM tbl_food;
INSERT INTO tbl_food (fid, fname, fdes, price, category, fimage) VALUES
(1, 'Classic Margherita Pizza', 'Fresh mozzarella, sweet tomato sauce, and aromatic basil on a perfectly baked thin crust.', 299.00, 'Pizza', 'margherita_pizza.jpg'),
(2, 'Double Cheese Chicken Burger', 'Juicy grilled chicken patty topped with melted cheddar, crisp lettuce, and special sauce.', 189.00, 'Burger', 'chicken_burger.jpg'),
(3, 'Hyderabadi Chicken Biryani', 'Saffron-infused long-grain basmati rice layered with tender marinated chicken and rich spices.', 349.00, 'Biryani', 'chicken_biryani.jpg'),
(4, 'Crispy Chicken 65', 'Spicy, deep-fried chicken bites flavored with curry leaves and green chilies.', 220.00, 'Chicken', 'chicken_65.jpg'),
(5, 'Veg Hakka Noodles', 'Stir-fried wheat noodles with crisp julienned vegetables and authentic Chinese seasonings.', 160.00, 'Chinese', 'hakka_noodles.jpg'),
(6, 'Chocolate Lava Cake', 'Delectable chocolate dessert with a warm, gooey chocolate filling oozing from the center.', 120.00, 'Desserts', 'lava_cake.jpg'),
(7, 'Fresh Mojito', 'Cool and refreshing beverage made with lime, muddled mint leaves, sugar, and carbonated water.', 99.00, 'Drinks', 'mojito.jpg');
