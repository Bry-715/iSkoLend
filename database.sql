-- Removes the old database (and its sample data) so this script gives a clean start
DROP DATABASE IF EXISTS iskolend_db;
CREATE DATABASE iskolend_db;
USE iskolend_db;

CREATE TABLE IF NOT EXISTS equipment (
    equipment_id INT AUTO_INCREMENT PRIMARY KEY,
    equipment_name VARCHAR(100) NOT NULL UNIQUE,
    total_qty INT NOT NULL,
    available_qty INT NOT NULL
);

CREATE TABLE IF NOT EXISTS borrowings (
    borrow_id INT AUTO_INCREMENT PRIMARY KEY,
    borrower_name VARCHAR(100) NOT NULL,
    section VARCHAR(20) NOT NULL,
    course VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL,
    contact_no VARCHAR(20) NOT NULL,
    student_no VARCHAR(20) NOT NULL,
    equipment_id INT NOT NULL,
    date_borrowed DATE NOT NULL,
    due_date DATE NOT NULL,
    date_returned DATE NULL,
    status VARCHAR(10) NOT NULL DEFAULT 'Borrowed',
    FOREIGN KEY (equipment_id) REFERENCES equipment(equipment_id)
);

INSERT INTO equipment (equipment_name, total_qty, available_qty) VALUES
    -- Student Supplies (45 pcs)
    ('Scientific Calculator', 15, 15),
    ('Extension Cord', 5, 5),
    ('HDMI Cable', 5, 5),
    ('Stapler / Puncher', 5, 5),
    ('Drafting Tools (Set Square / Ruler)', 5, 5),
    ('Whiteboard Marker & Eraser Set', 4, 4),
    ('Scissors / Cutter', 3, 3),
    ('Portable Projector / Clicker', 3, 3),
    -- Sports Equipment (30 pcs)
    ('Volleyball', 3, 3),
    ('Basketball', 3, 3),
    ('Volleyball Net', 3, 3),
    ('Badminton Set (2 Rackets + Shuttlecock)', 6, 6),
    ('Chess Set', 5, 5),
    ('Table Tennis Set (2 Paddles + Ball)', 4, 4),
    ('Jump Rope', 4, 4),
    ('Ball Pump with Needle', 2, 2);
