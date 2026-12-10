<?php
require_once __DIR__ . '/data.php';

$DB_HOST = getenv('DB_HOST') ?: 'localhost';
$DB_USER = getenv('DB_USER') ?: 'root';
$DB_PASS = getenv('DB_PASS') ?: '';
$DB_NAME = getenv('DB_NAME') ?: 'kushal_media_db';

$DB_CONNECTED = false;
$conn = @new mysqli($DB_HOST, $DB_USER, $DB_PASS, $DB_NAME);

if (!$conn->connect_error) {
    $conn->set_charset('utf8mb4');
    $conn->query("
        CREATE TABLE IF NOT EXISTS media_items (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            file_path VARCHAR(255) NOT NULL,
            media_type VARCHAR(20) NOT NULL DEFAULT 'photo',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    ");
    $DB_CONNECTED = true;
}
