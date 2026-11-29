-- Scholarship system schema: users stores account identities and roles; scholarships stores scholarship details and availability; scholarship_applications stores student requests and their workflow status; scholarship_history stores processed scholarship outcomes.
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL,
    student_id VARCHAR(50)
);

-- Existing databases with a users table created before student_id was added must run:
-- ALTER TABLE users ADD COLUMN student_id VARCHAR(50);

CREATE TABLE scholarships (
    id INT AUTO_INCREMENT PRIMARY KEY,
    scholarship_name VARCHAR(100) NOT NULL,
    category VARCHAR(100) NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    eligibility VARCHAR(255) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Active'
);

CREATE TABLE scholarship_applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    scholarship_id INT NOT NULL,
    application_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL,
    application_reason TEXT,
    FOREIGN KEY (student_id) REFERENCES users(id),
    FOREIGN KEY (scholarship_id) REFERENCES scholarships(id)
);

-- Existing databases with scholarship_applications created before application_reason was added must run:
-- ALTER TABLE scholarship_applications ADD COLUMN application_reason TEXT;

CREATE TABLE scholarship_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    scholarship_id INT NOT NULL,
    processed_date DATE,
    status VARCHAR(20) NOT NULL,
    FOREIGN KEY (student_id) REFERENCES users(id),
    FOREIGN KEY (scholarship_id) REFERENCES scholarships(id)
);

INSERT IGNORE INTO users (name, email, password, role) VALUES
    ('Admin', 'admin@example.com', 'admin123', 'Scholarship Officer'),
    ('End User', 'end_user@example.com', 'user123', 'Student');
