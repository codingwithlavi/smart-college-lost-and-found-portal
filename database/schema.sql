-- =======================================================
-- Smart College Lost & Found Portal - Database Schema
-- Database: smart_lost_found
-- =======================================================

CREATE DATABASE IF NOT EXISTS smart_lost_found;
USE smart_lost_found;

-- 1. Users Table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    student_id VARCHAR(50) NOT NULL UNIQUE,
    mobile VARCHAR(15) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'student',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Lost Items Table
CREATE TABLE IF NOT EXISTS lost_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    item_name VARCHAR(100) NOT NULL,
    category VARCHAR(50) DEFAULT 'Other',
    description TEXT NOT NULL,
    date_lost DATE NOT NULL,
    location VARCHAR(150) NOT NULL,
    image_url VARCHAR(255) DEFAULT NULL,
    contact_phone VARCHAR(20) DEFAULT NULL,
    contact_email VARCHAR(120) DEFAULT NULL,
    status ENUM('lost', 'claimed', 'recovered') DEFAULT 'lost',
    date_posted TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- 3. Found Items Table
CREATE TABLE IF NOT EXISTS found_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    item_name VARCHAR(100) NOT NULL,
    category VARCHAR(50) DEFAULT 'Other',
    description TEXT NOT NULL,
    date_found DATE NOT NULL,
    location VARCHAR(150) NOT NULL,
    storage_location VARCHAR(150) DEFAULT 'Campus Security Desk',
    image_url VARCHAR(255) DEFAULT NULL,
    contact_phone VARCHAR(20) DEFAULT NULL,
    contact_email VARCHAR(120) DEFAULT NULL,
    status ENUM('found', 'returned', 'handed_over') DEFAULT 'found',
    date_posted TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- 4. Claims Table
CREATE TABLE IF NOT EXISTS claims (
    id INT AUTO_INCREMENT PRIMARY KEY,
    item_type ENUM('lost', 'found') NOT NULL,
    item_id INT NOT NULL,
    claimant_id INT NOT NULL,
    proof_description TEXT NOT NULL,
    status ENUM('pending', 'approved', 'rejected') DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (claimant_id) REFERENCES users(id) ON DELETE CASCADE
);

-- =======================================================
-- Sample Initial Data (Optional testing records)
-- =======================================================

INSERT INTO users (id, name, email, student_id, mobile, password_hash, role)
VALUES 
(1, 'Demo Student', 'student@college.edu', 'MCA2026-001', '9876543210', 'scrypt:32768:8:1$uH2tL8zN7dJ3kK2l$874b2f3cf17d3b5b1fbfa329c2ea5b80b72c91cfb53e4bcfc70f074465d7fe4e1a0b3f81e3a6c0245a49d10e53a277db63aa1f621184a44ca76fbf43b2f567f8', 'student')
ON DUPLICATE KEY UPDATE email=email;

INSERT INTO lost_items (id, user_id, item_name, category, description, date_lost, location, contact_phone, contact_email, status)
VALUES 
(1, 1, 'Black Leather Wallet', 'Wallet', 'Contains college ID card and library card.', CURDATE() - INTERVAL 2 DAY, 'College Canteen', '9876543210', 'student@college.edu', 'lost'),
(2, 1, 'HP Laptop Charger', 'Laptop', 'Type-C charger left in Lab 3.', CURDATE() - INTERVAL 1 DAY, 'Computer Lab 3', '9876543210', 'student@college.edu', 'lost')
ON DUPLICATE KEY UPDATE item_name=item_name;

INSERT INTO found_items (id, user_id, item_name, category, description, date_found, location, storage_location, contact_phone, status)
VALUES 
(1, 1, 'Scientific Calculator (Casio)', 'Electronics', 'Classwiz calculator found on desk 14.', CURDATE() - INTERVAL 1 DAY, 'Lecture Hall 204', 'Security Desk', '9876543210', 'found'),
(2, 1, 'Blue Water Bottle', 'Other', 'Stainless steel water bottle found on reading table.', CURDATE(), 'Central Library', 'Library Reception', '9876543210', 'found')
ON DUPLICATE KEY UPDATE item_name=item_name;
