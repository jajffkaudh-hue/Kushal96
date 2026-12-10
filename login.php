<?php
session_start();
require_once __DIR__ . '/data.php';

if (!empty($_SESSION['admin_logged_in'])) {
    header('Location: admin.php');
    exit;
}

$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $user = trim($_POST['username'] ?? '');
    $pass = $_POST['password'] ?? '';

    if ($user === ADMIN_USER && password_verify($pass, ADMIN_PASS_HASH)) {
        session_regenerate_id(true);
        $_SESSION['admin_logged_in'] = true;
        $_SESSION['admin_user'] = $user;
        header('Location: admin.php');
        exit;
    } else {
        $error = 'Galat username ya password!';
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Admin Login - <?= e(SITE_NAME) ?></title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }
  body {
    min-height: 100vh;
    background: radial-gradient(circle at top left, #1a103c, #07080f 65%);
    color: #f8fafc;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
  }
  .card {
    width: 100%;
    max-width: 390px;
    background: rgba(15, 23, 42, 0.78);
    backdrop-filter: blur(16px);
    border: 1px solid rgba(56, 189, 248, 0.35);
    box-shadow: 0 0 35px rgba(59, 130, 246, 0.2), inset 0 0 20px rgba(239, 68, 68, 0.08);
    border-radius: 18px;
    padding: 28px;
  }
  h1 {
    font-size: 1.4rem;
    text-align: center;
    margin-bottom: 6px;
    background: linear-gradient(90deg, #38bdf8, #facc15, #f43f5e);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  p.sub { text-align: center; color: #94a3b8; font-size: 0.85rem; margin-bottom: 22px; }
  label { display: block; font-size: 0.85rem; color: #cbd5e1; margin-bottom: 6px; }
  input {
    width: 100%;
    padding: 12px 14px;
    border-radius: 10px;
    border: 1px solid rgba(148, 163, 184, 0.25);
    background: rgba(2, 6, 23, 0.75);
    color: #fff;
    margin-bottom: 16px;
    outline: none;
  }
  input:focus { border-color: #38bdf8; box-shadow: 0 0 12px rgba(56, 189, 248, 0.35); }
  button {
    width: 100%;
    padding: 12px;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    font-size: 0.95rem;
    cursor: pointer;
    color: #090d16;
    background: linear-gradient(90deg, #38bdf8, #facc15);
  }
  .err {
    background: rgba(244, 63, 94, 0.16);
    border: 1px solid rgba(244, 63, 94, 0.5);
    color: #fda4af;
    padding: 10px 12px;
    border-radius: 10px;
    font-size: 0.85rem;
    margin-bottom: 16px;
    text-align: center;
  }
  .back { display: block; text-align: center; margin-top: 16px; color: #38bdf8; text-decoration: none; font-size: 0.85rem; }
</style>
</head>
<body>
  <div class="card">
    <h1><?= e(SITE_NAME) ?></h1>
    <p class="sub">Admin Control Login</p>
    <?php if ($error): ?><div class="err"><?= e($error) ?></div><?php endif; ?>
    <form method="POST">
      <label>Username</label>
      <input type="text" name="username" required autocomplete="username" placeholder="admin">
      <label>Password</label>
      <input type="password" name="password" required autocomplete="current-password" placeholder="••••••••">
      <button type="submit">Login to Panel</button>
    </form>
    <a class="back" href="index.php">← Back to Browser View</a>
  </div>
</body>
</html>
