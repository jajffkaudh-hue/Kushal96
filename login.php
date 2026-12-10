<?php
session_start();
require_once __DIR__ . '/data.php';

if (is_admin_authenticated()) {
    header('Location: admin.php');
    exit;
}

$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $user = trim($_POST['username'] ?? '');
    $pass = $_POST['password'] ?? '';

    if (verify_admin_credentials($user, $pass)) {
        session_regenerate_id(true);
        $_SESSION['admin_logged_in'] = true;
        $_SESSION['panel_auth'] = true;
        $_SESSION['admin_user'] = $user;
        header('Location: admin.php');
        exit;
    } else {
        $error = 'Galat username ya password! Dobara try karein.';
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Admin Login — <?= e(SITE_NAME) ?></title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }
  body {
    min-height: 100vh;
    background:
      radial-gradient(circle at 15% 20%, rgba(239, 68, 68, 0.24), transparent 35%),
      radial-gradient(circle at 85% 25%, rgba(59, 130, 246, 0.28), transparent 40%),
      radial-gradient(circle at 50% 90%, rgba(250, 204, 21, 0.18), transparent 42%),
      #04060b;
    color: #f8fafc;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
    overflow: hidden;
  }
  .orb {
    position: fixed;
    border-radius: 50%;
    filter: blur(60px);
    pointer-events: none;
    z-index: 0;
    animation: floatOrb 7s ease-in-out infinite alternate;
  }
  .orb.blue { width: 220px; height: 220px; background: rgba(56, 189, 248, 0.22); top: 8%; left: 10%; }
  .orb.red { width: 200px; height: 200px; background: rgba(244, 63, 94, 0.2); bottom: 10%; right: 12%; animation-delay: 1.5s; }
  @keyframes floatOrb {
    from { transform: translateY(0px) scale(1); }
    to { transform: translateY(-16px) scale(1.06); }
  }
  .card {
    position: relative;
    z-index: 1;
    width: 100%;
    max-width: 410px;
    background: rgba(10, 15, 29, 0.72);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid rgba(56, 189, 248, 0.35);
    box-shadow:
      0 0 38px rgba(37, 99, 235, 0.25),
      0 0 18px rgba(244, 63, 94, 0.14),
      inset 0 1px 0 rgba(250, 204, 21, 0.25);
    border-radius: 20px;
    padding: 30px 26px;
  }
  .badge {
    display: inline-block;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    color: #facc15;
    background: rgba(250, 204, 21, 0.12);
    border: 1px solid rgba(250, 204, 21, 0.38);
    padding: 4px 10px;
    border-radius: 999px;
    margin-bottom: 12px;
  }
  h1 {
    font-size: 1.45rem;
    font-weight: 800;
    margin-bottom: 6px;
    background: linear-gradient(90deg, #38bdf8, #facc15, #fb7185);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  p.sub { color: #94a3b8; font-size: 0.86rem; margin-bottom: 22px; }
  label { display: block; font-size: 0.82rem; font-weight: 600; color: #e2e8f0; margin-bottom: 6px; }
  input {
    width: 100%;
    padding: 12px 14px;
    border-radius: 11px;
    border: 1px solid rgba(148, 163, 184, 0.25);
    background: rgba(4, 6, 11, 0.82);
    color: #fff;
    margin-bottom: 16px;
    outline: none;
    transition: border-color 0.2s, box-shadow 0.2s;
  }
  input:focus {
    border-color: #facc15;
    box-shadow: 0 0 14px rgba(56, 189, 248, 0.35), 0 0 6px rgba(250, 204, 21, 0.35);
  }
  button {
    width: 100%;
    padding: 12px;
    border: none;
    border-radius: 11px;
    font-weight: 800;
    font-size: 0.96rem;
    cursor: pointer;
    color: #05070e;
    background: linear-gradient(90deg, #38bdf8, #facc15, #fb7185);
    box-shadow: 0 6px 22px rgba(59, 130, 246, 0.32);
    transition: transform 0.15s ease, filter 0.15s ease;
  }
  button:hover { transform: translateY(-1px); filter: brightness(1.06); }
  .err {
    background: rgba(244, 63, 94, 0.18);
    border: 1px solid rgba(244, 63, 94, 0.6);
    color: #fecdd3;
    padding: 10px 12px;
    border-radius: 10px;
    font-size: 0.84rem;
    margin-bottom: 16px;
    text-align: center;
  }
  .links {
    display: flex;
    justify-content: space-between;
    margin-top: 18px;
    font-size: 0.84rem;
  }
  .links a { color: #38bdf8; text-decoration: none; }
  .links a.warn { color: #facc15; }
  .links a:hover { text-decoration: underline; }
</style>
</head>
<body>
  <div class="orb blue"></div>
  <div class="orb red"></div>
  <div class="card">
    <span class="badge">Neon Glass Auth</span>
    <h1><?= e(SITE_NAME) ?></h1>
    <p class="sub">Bot &amp; Media Control Login</p>
    <?php if ($error !== ''): ?><div class="err"><?= e($error) ?></div><?php endif; ?>
    <form method="POST">
      <label>Username</label>
      <input type="text" name="username" required autocomplete="username" value="<?= e(ADMIN_USER) ?>" placeholder="admin">
      <label>Password</label>
      <input type="password" name="password" required autocomplete="current-password" placeholder="Enter password">
      <button type="submit">Unlock Dashboard</button>
    </form>
    <div class="links">
      <a href="index.php">← Media Feed</a>
      <a class="warn" href="admin.php">Admin Panel →</a>
    </div>
  </div>
</body>
</html>
