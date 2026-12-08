CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'user'
);
INSERT INTO users (username, password, role) VALUES ('admin', 'SuP3r_S3cr3t_P4ss_998877_R4nd', 'admin');
INSERT INTO users (username, password, role) VALUES ('wiener', 'peter', 'user');
