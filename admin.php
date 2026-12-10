<?php
session_start();

$ADMIN_USER = getenv('ADMIN_USER') ?: 'admin';
$ADMIN_PASS = getenv('ADMIN_PASS') ?: 'admin123';
$BOT_USERNAME = getenv('BOT_USERNAME') ?: '@Possssy_bot';
$ADMIN_CHAT_ID = getenv('ADMIN_CHAT_ID') ?: '9154278073';
$AI_ENABLED = !empty(getenv('FIREWORKS_API_KEY'));

$STATE_FILE = __DIR__ . '/panel_state.json';
$UPLOAD_DIR = __DIR__ . '/upload';
if (!is_dir($UPLOAD_DIR)) {
    @mkdir($UPLOAD_DIR, 0775, true);
}

$defaultState = [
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

if (!file_exists($STATE_FILE)) {
    file_put_contents($STATE_FILE, json_encode($defaultState, JSON_PRETTY_PRINT));
}
$state = json_decode(file_get_contents($STATE_FILE), true);
if (!is_array($state)) {
    $state = $defaultState;
}
$state = array_merge($defaultState, $state);

function saveState(string $file, array $data): void {
    file_put_contents($file, json_encode($data, JSON_PRETTY_PRINT));
}

function h(string $v): string {
    return htmlspecialchars($v, ENT_QUOTES, 'UTF-8');
}

// Login handling
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['do_login'])) {
    $u = trim($_POST['username'] ?? '');
    $p = $_POST['password'] ?? '';
    if ($u === $ADMIN_USER && $p === $ADMIN_PASS) {
        $_SESSION['panel_auth'] = true;
        header('Location: admin.php');
        exit;
    } else {
        $loginError = 'Galat username ya password!';
    }
}

if (isset($_GET['logout'])) {
    session_destroy();
    header('Location: admin.php');
    exit;
}

if (empty($_SESSION['panel_auth'])) {
    ?>
    <!DOCTYPE html>
    <html lang="en">
    <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PHP Admin Login</title>
    <style>
      * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, sans-serif; }
      body { min-height: 100vh; background: #070b14; color: #e2e8f0; display: flex; align-items: center; justify-content: center; padding: 18px; }
      .card { width: 100%; max-width: 370px; background: #0d1424; border: 1px solid #1e293b; border-radius: 14px; padding: 24px; }
      h2 { font-size: 1.15rem; margin-bottom: 6px; }
      p { font-size: 0.82rem; color: #94a3b8; margin-bottom: 16px; }
      label { display: block; font-size: 0.8rem; color: #94a3b8; margin-bottom: 5px; }
      input { width: 100%; padding: 10px 12px; border-radius: 9px; border: 1px solid #243249; background: #070b14; color: #fff; margin-bottom: 12px; }
      button { width: 100%; padding: 11px; border: none; border-radius: 9px; background: #3b82f6; color: #fff; font-weight: 700; cursor: pointer; }
      .err { background: rgba(239,68,68,0.16); border: 1px solid #ef4444; color: #fca5a5; padding: 9px; border-radius: 8px; font-size: 0.8rem; margin-bottom: 12px; }
    </style>
    </head>
    <body>
      <div class="card">
        <h2>ADMIN PANEL LOGIN</h2>
        <p>PHP Control Dashboard</p>
        <?php if (!empty($loginError)): ?><div class="err"><?= h($loginError) ?></div><?php endif; ?>
        <form method="POST">
          <input type="hidden" name="do_login" value="1">
          <label>Username</label>
          <input type="text" name="username" value="<?= h($ADMIN_USER) ?>" required>
          <label>Password</label>
          <input type="password" name="password" placeholder="Password" required>
          <button type="submit">Login</button>
        </form>
      </div>
    </body>
    </html>
    <?php
    exit;
}

$notice = '';

// Quick actions via GET
if (isset($_GET['act'])) {
    $act = $_GET['act'];
    if ($act === 'add_cat') {
        $state['categories'][] = 'Category ' . (count($state['categories']) + 1);
        $notice = 'Nayi category add ho gayi.';
    } elseif ($act === 'demo_inc') {
        $state['demo_videos']++;
        $notice = 'Demo videos count badh gaya.';
    } elseif ($act === 'prem_inc') {
        $state['premium_users']++;
        $notice = 'Premium users count badh gaya.';
    } elseif ($act === 'broadcast') {
        $state['broadcasts_sent']++;
        $notice = 'Broadcast count update ho gaya.';
    } elseif ($act === 'approve_pay') {
        $state['approved_count']++;
        $state['revenue'] += 35;
        $notice = 'Payment approved aur revenue update ho gaya.';
    } elseif ($act === 'set_upi') {
        $state['upi_id'] = 'admin@upi';
        $notice = 'UPI ID set ho gayi.';
    }
    saveState($STATE_FILE, $state);
}

// Media upload handling
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_FILES['media_file'])) {
    $title = trim($_POST['title'] ?? 'Uploaded Media');
    $file = $_FILES['media_file'];
    if ($file['error'] === UPLOAD_ERR_OK) {
        $ext = strtolower(pathinfo($file['name'], PATHINFO_EXTENSION));
        $newName = 'media_' . time() . '_' . bin2hex(random_bytes(3)) . ($ext ? '.' . $ext : '');
        $dest = $UPLOAD_DIR . '/' . $newName;
        if (move_uploaded_file($file['tmp_name'], $dest)) {
            $state['media_items'][] = [
                'title' => $title,
                'path' => 'upload/' . $newName,
                'ext' => $ext,
            ];
            saveState($STATE_FILE, $state);
            $notice = 'Media upload/upload folder mein save ho gaya.';
        }
    }
}

$scheme = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? 'https' : 'http';
$host = $_SERVER['HTTP_HOST'] ?? 'localhost:10000';
$panelUrl = $scheme . '://' . $host . '/admin.php';
$catCount = count($state['categories']);
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Admin Panel — Overview</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }
  body { background: #070b14; color: #e2e8f0; display: flex; min-height: 100vh; }
  .sidebar { width: 225px; flex-shrink: 0; background: #0a0f1c; border-right: 1px solid #172033; padding: 16px 12px; }
  .brand { font-weight: 800; font-size: 0.9rem; color: #f8fafc; padding: 6px 10px 14px; border-bottom: 1px solid #172033; margin-bottom: 6px; }
  .sec { font-size: 0.68rem; font-weight: 700; color: #64748b; letter-spacing: 0.8px; padding: 10px 10px 4px; text-transform: uppercase; }
  .nav-link { display: block; padding: 8px 10px; border-radius: 8px; color: #cbd5e1; text-decoration: none; font-size: 0.83rem; margin-bottom: 2px; }
  .nav-link.active, .nav-link:hover { background: #172554; color: #93c5fd; }
  .main { flex: 1; padding: 16px; max-width: 1120px; width: 100%; margin: 0 auto; }
  .topbar { display: flex; flex-wrap: wrap; gap: 10px; justify-content: space-between; align-items: center; background: #0d1424; border: 1px solid #172033; border-radius: 12px; padding: 12px 16px; margin-bottom: 14px; }
  .url-box { font-size: 0.78rem; color: #93c5fd; background: #070b14; border: 1px solid #1e293b; padding: 6px 10px; border-radius: 8px; word-break: break-all; }
  .banner { background: linear-gradient(90deg, #1d4ed8, #4f46e5); border-radius: 12px; padding: 14px 18px; margin-bottom: 14px; }
  .banner small { font-size: 0.75rem; opacity: 0.9; display: block; }
  .banner strong { font-size: 1.3rem; display: block; margin-top: 2px; }
  .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin-bottom: 14px; }
  .kpi { background: #0d1424; border: 1px solid #172033; border-radius: 12px; padding: 14px; }
  .kpi .num { font-size: 1.45rem; font-weight: 800; color: #38bdf8; }
  .kpi .lbl { font-size: 0.82rem; font-weight: 600; margin-top: 4px; }
  .kpi .sub { font-size: 0.74rem; color: #94a3b8; margin-top: 4px; }
  .two-col { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 12px; margin-bottom: 14px; }
  .panel { background: #0d1424; border: 1px solid #172033; border-radius: 12px; padding: 14px; margin-bottom: 14px; }
  .panel h3 { font-size: 0.92rem; margin-bottom: 12px; color: #f1f5f9; }
  .qa-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }
  .qa-btn { display: block; text-decoration: none; background: #0a0f1c; border: 1px solid #1e293b; border-radius: 10px; padding: 11px; color: #e2e8f0; }
  .qa-btn b { display: block; font-size: 0.83rem; }
  .qa-btn span { font-size: 0.73rem; color: #94a3b8; }
  .row { display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #151f32; font-size: 0.83rem; }
  .ok { color: #4ade80; font-weight: 600; }
  .bad { color: #f87171; font-weight: 600; }
  .notice { background: rgba(59,130,246,0.16); border: 1px solid #3b82f6; color: #bfdbfe; padding: 10px 14px; border-radius: 10px; margin-bottom: 12px; font-size: 0.83rem; }
  input[type="text"], input[type="file"] { width: 100%; padding: 9px 11px; border-radius: 8px; border: 1px solid #243249; background: #070b14; color: #fff; margin-bottom: 10px; }
  .btn { background: #3b82f6; color: #fff; border: none; padding: 9px 14px; border-radius: 8px; font-weight: 700; cursor: pointer; }
  .logout { color: #fda4af; text-decoration: none; font-size: 0.82rem; }
  @media (max-width: 760px) {
    body { flex-direction: column; }
    .sidebar { width: 100%; border-right: none; border-bottom: 1px solid #172033; }
  }
</style>
</head>
<body>
  <aside class="sidebar">
    <div class="brand">CONTROL PANEL</div>
    <div class="sec">Overview</div>
    <a class="nav-link active" href="admin.php">Dashboard</a>
    <div class="sec">Configuration</div>
    <a class="nav-link" href="admin.php?act=set_upi">Bot &amp; Payment Settings</a>
    <a class="nav-link" href="admin.php?act=add_cat">Categories</a>
    <a class="nav-link" href="admin.php?act=demo_inc">Demo Videos</a>
    <div class="sec">Management</div>
    <a class="nav-link" href="admin.php?act=approve_pay">Payment Requests</a>
    <a class="nav-link" href="admin.php?act=prem_inc">Users &amp; Premium</a>
    <a class="nav-link" href="admin.php?act=broadcast">Broadcast</a>
  </aside>

  <main class="main">
    <div class="topbar">
      <div><strong>Overview</strong></div>
      <div class="url-box">Admin Link: <?= h($panelUrl) ?></div>
      <div><a class="logout" href="admin.php?logout=1">Logout</a></div>
    </div>

    <?php if ($notice !== ''): ?><div class="notice"><?= h($notice) ?></div><?php endif; ?>

    <div class="banner">
      <small>PHP Admin Panel • Active</small>
      <strong>Live Control Dashboard</strong>
    </div>

    <div class="kpi-grid">
      <div class="kpi">
        <div class="num"><?= (int)$state['total_users'] ?></div>
        <div class="lbl">Total Users Ever</div>
        <div class="sub">Active platform users</div>
      </div>
      <div class="kpi">
        <div class="num" style="color:#a78bfa;"><?= (int)$state['premium_users'] ?></div>
        <div class="lbl">Premium Users</div>
        <div class="sub">Active members</div>
      </div>
      <div class="kpi">
        <div class="num" style="color:#4ade80;">₹<?= (int)$state['revenue'] ?></div>
        <div class="lbl">Total Revenue</div>
        <div class="sub"><?= (int)$state['approved_count'] ?> approved • <?= (int)$state['pending_payments'] ?> pending</div>
      </div>
      <div class="kpi">
        <div class="num" style="color:#fbbf24;"><?= (int)$state['joined_today'] ?></div>
        <div class="lbl">Joined Today</div>
        <div class="sub"><?= (int)$state['demo_videos'] ?> demo videos • <?= (int)$state['broadcasts_sent'] ?> broadcasts</div>
      </div>
    </div>

    <div class="two-col">
      <div class="panel">
        <h3>⚡ Quick Actions</h3>
        <div class="qa-grid">
          <a class="qa-btn" href="admin.php?act=approve_pay"><b>Pending Payments</b><span><?= (int)$state['pending_payments'] ?> waiting</span></a>
          <a class="qa-btn" href="admin.php?act=add_cat"><b>Categories</b><span><?= $catCount ?> categories</span></a>
          <a class="qa-btn" href="admin.php?act=broadcast"><b>Broadcast</b><span><?= (int)$state['broadcasts_sent'] ?> sent</span></a>
          <a class="qa-btn" href="admin.php?act=prem_inc"><b>Users &amp; Premium</b><span>Manage access</span></a>
          <a class="qa-btn" href="admin.php?act=demo_inc"><b>Demo Videos</b><span><?= (int)$state['demo_videos'] ?> videos</span></a>
          <a class="qa-btn" href="admin.php?act=set_upi"><b>Payment Settings</b><span>UPI &amp; QR</span></a>
        </div>
      </div>

      <div class="panel">
        <h3>🤖 Bot Status</h3>
        <div class="row"><span>Bot Token</span><span class="ok">✓ Set</span></div>
        <div class="row"><span>Admin Chat ID</span><span class="ok">✓ <?= h($ADMIN_CHAT_ID) ?></span></div>
        <div class="row"><span>UPI ID</span><?= $state['upi_id'] !== '' ? '<span class="ok">✓ ' . h($state['upi_id']) . '</span>' : '<span class="bad">✕ Not Set</span>' ?></div>
        <div class="row"><span>QR Code</span><?= !empty($state['qr_uploaded']) ? '<span class="ok">✓ Uploaded</span>' : '<span class="bad">✕ Not uploaded</span>' ?></div>
        <div class="row"><span>Welcome Media</span><span class="ok">✓ Set</span></div>
        <div class="row"><span>Categories</span><span style="color:#fbbf24;"><?= $catCount ?> categories set</span></div>
        <div class="row"><span>Bot Username</span><span><?= h($BOT_USERNAME) ?></span></div>
      </div>
    </div>

    <div class="panel">
      <h3>Upload Photo / Video (into upload/)</h3>
      <form method="POST" enctype="multipart/form-data">
        <input type="text" name="title" placeholder="Media title" required>
        <input type="file" name="media_file" required>
        <button class="btn" type="submit">Upload File</button>
      </form>
    </div>
  </main>
</body>
</html>
