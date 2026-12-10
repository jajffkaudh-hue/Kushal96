
<?php
// Site & Admin Configuration
define('SITE_NAME', 'KUSHAL WEB MEDIA');
define('ADMIN_USER', 'admin');
// Password: Change this in production (default: Admin@123)
define('ADMIN_PASS_HASH', '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi');

define('UPLOAD_DIR', __DIR__ . '/upload');
define('UPLOAD_URL', 'upload');
define('BOT_API_KEY', 'CHANGE_THIS_BOT_SYNC_KEY');

$ALLOWED_PHOTO_EXT = ['jpg', 'jpeg', 'png', 'webp', 'gif'];
$ALLOWED_VIDEO_EXT = ['mp4', 'webm', 'mov', 'mkv'];
$MAX_FILE_SIZE = 100 * 1024 * 1024; // 100 MB

if (!is_dir(UPLOAD_DIR)) {
    @mkdir(UPLOAD_DIR, 0775, true);
}

function e(string $str): string {
    return htmlspecialchars($str, ENT_QUOTES, 'UTF-8');
}
