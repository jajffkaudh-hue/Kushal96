<?php
// Site, Bot & Admin Configuration
define('SITE_NAME', getenv('SITE_NAME') ?: 'KUSHAL WEB MEDIA');
define('ADMIN_USER', getenv('ADMIN_USER') ?: 'admin');
define('ADMIN_PLAIN_PASS', getenv('ADMIN_PASS') ?: 'Admin@123');
// Password: Change ADMIN_PASS in environment variables for production
define('ADMIN_PASS_HASH', getenv('ADMIN_PASS_HASH') ?: '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi');

define('BOT_USERNAME', getenv('BOT_USERNAME') ?: '@Possssy_bot');
define('ADMIN_CHAT_ID', getenv('ADMIN_CHAT_ID') ?: '9154278073');
define('BOT_API_KEY', getenv('BOT_API_KEY') ?: 'CHANGE_THIS_BOT_SYNC_KEY');
define('FIREWORKS_API_KEY', getenv('FIREWORKS_API_KEY') ?: '');

define('UPLOAD_DIR', __DIR__ . '/upload');
define('UPLOAD_URL', 'upload');
define('STATE_FILE', __DIR__ . '/panel_state.json');

$ALLOWED_PHOTO_EXT = ['jpg', 'jpeg', 'png', 'webp', 'gif'];
$ALLOWED_VIDEO_EXT = ['mp4', 'webm', 'mov', 'mkv'];
$MAX_FILE_SIZE = 100 * 1024 * 1024; // 100 MB

if (!is_dir(UPLOAD_DIR)) {
    @mkdir(UPLOAD_DIR, 0775, true);
}

$DEFAULT_PANEL_STATE = [
    'total_users' => 882,
    'premium_users' => 4,
    'revenue' => 286,
    'joined_today' => 268,
    'approved_count' => 7,
    'pending_payments' => 0,
    'rejected_count' => 10,
    'broadcasts_sent' => 0,
    'demo_videos' => 1,
    'upi_id' => '',
    'qr_uploaded' => false,
    'welcome_media_set' => true,
    'categories' => ['General', 'Videos', 'Photos', 'Payments', 'Support'],
    'media_items' => [],
];

function e(string $str): string {
    return htmlspecialchars($str, ENT_QUOTES, 'UTF-8');
}

function is_admin_authenticated(): bool {
    return !empty($_SESSION['admin_logged_in']) || !empty($_SESSION['panel_auth']);
}

function verify_admin_credentials(string $user, string $pass): bool {
    if ($user !== ADMIN_USER) {
        return false;
    }
    if (password_verify($pass, ADMIN_PASS_HASH)) {
        return true;
    }
    return hash_equals(ADMIN_PLAIN_PASS, $pass);
}

function load_panel_state(): array {
    global $DEFAULT_PANEL_STATE;
    if (!file_exists(STATE_FILE)) {
        file_put_contents(STATE_FILE, json_encode($DEFAULT_PANEL_STATE, JSON_PRETTY_PRINT));
    }
    $raw = @file_get_contents(STATE_FILE);
    $decoded = json_decode($raw ?: '', true);
    if (!is_array($decoded)) {
        $decoded = [];
    }
    return array_merge($DEFAULT_PANEL_STATE, $decoded);
}

function save_panel_state(array $state): void {
    file_put_contents(STATE_FILE, json_encode($state, JSON_PRETTY_PRINT));
}

function current_panel_url(string $script = 'admin.php'): string {
    $envUrl = getenv('PANEL_URL') ?: (getenv('RENDER_EXTERNAL_URL') ?: '');
    if ($envUrl !== '') {
        return rtrim($envUrl, '/') . '/' . ltrim($script, '/');
    }
    $scheme = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? 'https' : 'http';
    $host = $_SERVER['HTTP_HOST'] ?? 'localhost:10000';
    $dir = rtrim(dirname($_SERVER['SCRIPT_NAME'] ?? '/'), '/\\');
    return $scheme . '://' . $host . ($dir ? $dir : '') . '/' . ltrim($script, '/');
}
