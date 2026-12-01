CREATE DATABASE IF NOT EXISTS simrs_demo CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE simrs_demo;
CREATE TABLE IF NOT EXISTS patients (
 id INT AUTO_INCREMENT PRIMARY KEY,
 medical_record_no VARCHAR(30) NOT NULL UNIQUE,
 full_name VARCHAR(120) NOT NULL,
 birth_date DATE NULL,
 gender ENUM('Laki-laki','Perempuan') NOT NULL,
 phone VARCHAR(30) NULL,
 address TEXT NULL,
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS registrations (
 id INT AUTO_INCREMENT PRIMARY KEY,
 registration_code VARCHAR(40) NOT NULL UNIQUE,
 patient_id INT NOT NULL,
 registration_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 service_type ENUM('Rawat Jalan','Rawat Inap','IGD','Laboratorium') NOT NULL DEFAULT 'Rawat Jalan',
 doctor_name VARCHAR(120) NULL,
 status ENUM('Menunggu','Diproses','Selesai','Batal') NOT NULL DEFAULT 'Menunggu',
 CONSTRAINT fk_registration_patient FOREIGN KEY(patient_id) REFERENCES patients(id)
);
CREATE TABLE IF NOT EXISTS rooms (
 id INT AUTO_INCREMENT PRIMARY KEY,
 room_number VARCHAR(20) NOT NULL UNIQUE,
 room_class ENUM('VIP','Kelas I','Kelas II','Kelas III') NOT NULL,
 daily_rate DECIMAL(12,2) NOT NULL DEFAULT 0,
 status ENUM('Tersedia','Terisi','Perawatan') NOT NULL DEFAULT 'Tersedia',
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS bills (
 id INT AUTO_INCREMENT PRIMARY KEY,
 bill_code VARCHAR(40) NOT NULL UNIQUE,
 patient_id INT NOT NULL,
 description VARCHAR(255) NOT NULL,
 total DECIMAL(12,2) NOT NULL,
 status ENUM('Belum Dibayar','Lunas') NOT NULL DEFAULT 'Belum Dibayar',
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT fk_bill_patient FOREIGN KEY(patient_id) REFERENCES patients(id)
);
CREATE TABLE IF NOT EXISTS payments (
 id INT AUTO_INCREMENT PRIMARY KEY,
 bill_id INT NOT NULL,
 amount DECIMAL(12,2) NOT NULL,
 payment_method ENUM('Tunai','Transfer','QRIS Demo') NOT NULL DEFAULT 'Tunai',
 status VARCHAR(40) NOT NULL DEFAULT 'Simulasi Berhasil',
 paid_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT fk_payment_bill FOREIGN KEY(bill_id) REFERENCES bills(id)
);
INSERT IGNORE INTO patients (medical_record_no,full_name,birth_date,gender,phone,address) VALUES
('RM-000101','Andi Pratama','1992-03-15','Laki-laki','081200000101','Alamat Dummy, Yogyakarta'),
('RM-000102','Siti Rahmawati','1988-11-22','Perempuan','081200000102','Alamat Dummy, Sleman'),
('RM-000103','Budi Santoso','2001-07-09','Laki-laki','081200000103','Alamat Dummy, Bantul'),
('RM-000104','Dewi Lestari','1995-01-30','Perempuan','081200000104','Alamat Dummy, Yogyakarta');
INSERT IGNORE INTO rooms (room_number,room_class,daily_rate,status) VALUES
('A-101','VIP',750000,'Tersedia'),('A-102','VIP',750000,'Terisi'),('B-201','Kelas I',450000,'Tersedia'),('B-202','Kelas I',450000,'Perawatan'),('C-301','Kelas II',300000,'Tersedia'),('D-401','Kelas III',175000,'Tersedia');
INSERT IGNORE INTO registrations (registration_code,patient_id,service_type,doctor_name,status) VALUES
('REG-DEMO-001',1,'Rawat Jalan','Dr. Arif Demo','Menunggu'),('REG-DEMO-002',2,'Laboratorium','Unit Lab Demo','Diproses'),('REG-DEMO-003',3,'Rawat Jalan','Dr. Maya Demo','Selesai');
INSERT IGNORE INTO bills (bill_code,patient_id,description,total,status) VALUES
('INV-DEMO-001',1,'Konsultasi umum (dummy)',150000,'Belum Dibayar'),('INV-DEMO-002',2,'Pemeriksaan laboratorium (dummy)',275000,'Lunas'),('INV-DEMO-003',3,'Konsultasi dan obat (dummy)',220000,'Belum Dibayar');
