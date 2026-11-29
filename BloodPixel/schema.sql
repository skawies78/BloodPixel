CREATE DATABASE IF NOT EXISTS bloodpixel_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE bloodpixel_db;

CREATE TABLE IF NOT EXISTS donors (
    donor_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    blood_group ENUM('A+','A-','B+','B-','AB+','AB-','O+','O-') NOT NULL,
    city VARCHAR(100) NOT NULL,
    area VARCHAR(100) DEFAULT '',
    phone VARCHAR(20) NOT NULL,
    availability ENUM('Available','Unavailable') NOT NULL DEFAULT 'Available',
    is_verified BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_donor_search (blood_group, city, availability, is_verified)
);

CREATE TABLE IF NOT EXISTS blood_requests (
    request_id INT AUTO_INCREMENT PRIMARY KEY,
    patient_name VARCHAR(100) NOT NULL,
    blood_group ENUM('A+','A-','B+','B-','AB+','AB-','O+','O-') NOT NULL,
    city VARCHAR(100) NOT NULL,
    hospital_name VARCHAR(150) NOT NULL,
    units TINYINT UNSIGNED NOT NULL,
    urgency ENUM('Urgent','Within 24 hours','Planned') NOT NULL DEFAULT 'Urgent',
    status ENUM('Pending','In progress','Fulfilled','Cancelled') NOT NULL DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_request_search (blood_group, city, status)
);

-- Optional fictional test record. It is hidden until manually verified.
INSERT INTO donors (full_name, blood_group, city, area, phone, availability, is_verified)
SELECT 'Demo Donor', 'O+', 'Bidar', 'Demo Area', '0000000000', 'Available', TRUE
WHERE NOT EXISTS (
    SELECT 1 FROM donors WHERE full_name = 'Demo Donor' AND city = 'Bidar'
);
