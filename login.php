
<?php
require_once 'db.php';

if (!empty($_SESSION['admin_logged_in'])) {
    header('Location: index.php');
    exit;
}

$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $user = trim($_POST['username'] ?? '');
    $pass = $_POST['password'] ?? '';

    if ($user === ADMIN_USERNAME && $pass === ADMIN_PASSWORD) {
        $_SESSION['admin_logged_in'] = true;
        $_SESSION['admin_user'] = $user;
        header('Location: index.php');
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
<title>Admin Login — Bot Control</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }
  body {
    min-height: 100vh;
    display: grid;
    place-items: center;
    background: radial-gradient(circle at 15% 20%, #ff2e9333, transparent 40%),
                radial-gradient(circle at 85% 25%, #00e5ff33, transparent 40%),
                radial-gradient(circle at 50% 90%, #ffd6002b, transparent 45%),
                #070913;
    overflow: hidden;
    color: #f8fafc;
  }
  .orb {
    position: absolute;
    border-radius: 50%;
    filter: blur(70px);
    animation: floatOrb 8s ease-in-out infinite alternate;
    pointer-events: none;
  }
  .orb.yellow { width: 240px; height: 240px; background: #ffd60044; top: 8%; left: 10%; }
  .orb.pink { width: 280px; height: 280px; background: #ff2e9344; bottom: 10%; right: 12%; animation-delay: 2s; }
  .orb.blue { width: 220px; height: 220px; background: #00e5ff44; top: 60%; left: 20%; animation-delay: 4s; }
  @keyframes floatOrb {
    from { transform: translate(0, 0) scale(1); }
    to { transform: translate(28px, -24px) scale(1.12); }
  }
  .card {
    position: relative;
    z-index: 2;
    width: 100%;
    max-width: 400px;
    padding: 36px 30px;
    border-radius: 24px;
    background: rgba(15, 20, 38, 0.72);
    border: 1px solid rgba(255, 255, 255, 0.14);
    backdrop-filter: blur(18px);
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.55);
    animation: cardIn 0.6s cubic-bezier(0.22, 1, 0.36, 1);
  }
  @keyframes cardIn {
    from { opacity: 0; transform: translateY(20px) scale(0.97); }
    to { opacity: 1; transform: translateY(0) scale(1); }
  }
  .badge-row { display: flex; gap: 8px; margin-bottom: 14px; }
  .dot { width: 12px; height: 12px; border-radius: 50%; }
  .dot.y { background: #ffd600; box-shadow: 0 0 12px #ffd600; }
  .dot.p { background: #ff2e93; box-shadow: 0 0 12px #ff2e93; }
  .dot.b { background: #00e5ff; box-shadow: 0 0 12px #00e5ff; }
  h1 { font-size: 1.65rem; margin-bottom: 6px; letter-spacing: -0.02em; }
  p.sub { font-size: 0.9rem; color: #94a3b8; margin-bottom: 24px; }
  label { display: block; font-size: 0.85rem; color: #cbd5e1; margin-bottom: 6px; }
  input {
    width: 100%;
    padding: 12px 14px;
    margin-bottom: 16px;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.14);
    background: rgba(2, 6, 23, 0.75);
    color: #fff;
    font-size: 0.95rem;
    transition: border-color 0.25s, box-shadow 0.25s;
  }
  input:focus {
    outline: none;
    border-color: #00e5ff;
    box-shadow: 0 0 0 3px rgba(0, 229, 255, 0.2);
  }
  button {
    width: 100%;
    padding: 13px;
    border: none;
    border-radius: 12px;
    font-size: 1rem;
    font-weight: 700;
    color: #070913;
    background: linear-gradient(90deg, #ffd600, #ff2e93, #00e5ff);
    background-size: 200% 200%;
    animation: btnGrad 4s ease infinite;
    cursor: pointer;
    transition: transform 0.18s ease, box-shadow 0.2s ease;
  }
  button:hover { transform: translateY(-2px); box-shadow: 0 10px 25px rgba(255, 46, 147, 0.35); }
  @keyframes btnGrad {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
  }
  .err {
    background: rgba(244, 63, 94, 0.18);
    border: 1px solid rgba(244, 63, 94, 0.45);
    color: #fda4af;
    padding: 10px 12px;
    border-radius: 10px;
    margin-bottom: 16px;
    font-size: 0.88rem;
  }
</style>
</head>
<body>
  <div class="orb yellow"></div>
  <div class="orb pink"></div>
  <div class="orb blue"></div>

  <form class="card" method="POST">
    <div class="badge-row">
      <span class="dot y"></span>
      <span class="dot p"></span>
      <span class="dot b"></span>
    </div>
    <h1>Admin Control</h1>
    <p class="sub">Sign in to manage Telegram bot photo, text & buttons</p>

    <?php if ($error): ?>
      <div class="err"><?= htmlspecialchars($error) ?></div>
    <?php endif; ?>

    <label for="username">Username</label>
    <input id="username" name="username" type="text" required autocomplete="username">

    <label for="password">Password</label>
    <input id="password" name="password" type="password" required autocomplete="current-password">

    <button type="submit">Enter Dashboard</button>
  </form>
</body>
</html>
