<?php
require_once 'db.php';

if (empty($_SESSION['admin_logged_in'])) {
    header('Location: login.php');
    exit;
}

$savedMsg = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $photoUrl = trim($_POST['start_photo_url'] ?? '');
    $welcomeText = $_POST['welcome_text'] ?? '';
    $buyText = $_POST['how_to_buy_text'] ?? '';
    $complaintText = $_POST['complaint_text'] ?? '';

    $stmt = $conn->prepare("UPDATE bot_settings SET start_photo_url = ?, welcome_text = ?, how_to_buy_text = ?, complaint_text = ? WHERE id = 1");
    $stmt->bind_param("ssss", $photoUrl, $welcomeText, $buyText, $complaintText);
    $stmt->execute();
    $stmt->close();

    if (!empty($_POST['btn_label']) && is_array($_POST['btn_label'])) {
        $uStmt = $conn->prepare("UPDATE bot_buttons SET badge_emoji = ?, label = ?, action_type = ?, action_value = ? WHERE id = ?");
        foreach ($_POST['btn_label'] as $id => $label) {
            $btnId = (int)$id;
            $cleanLabel = trim($label);
            $emoji = trim($_POST['btn_emoji'][$id] ?? '🟦');
            $type = ($_POST['btn_type'][$id] ?? 'callback') === 'url' ? 'url' : 'callback';
            $val = trim($_POST['btn_action'][$id] ?? 'info');
            $uStmt->bind_param("ssssi", $emoji, $cleanLabel, $type, $val, $btnId);
            $uStmt->execute();
        }
        $uStmt->close();
    }

    $savedMsg = 'Settings aur buttons save ho gaye!';
}

$settings = $conn->query("SELECT * FROM bot_settings WHERE id = 1")->fetch_assoc();
$buttonsRes = $conn->query("SELECT * FROM bot_buttons ORDER BY slot_order ASC");
$buttons = [];
while ($row = $buttonsRes->fetch_assoc()) {
    $buttons[] = $row;
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Bot Admin Panel</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }
  body {
    min-height: 100vh;
    background: #070913;
    color: #f8fafc;
    padding: 24px;
  }
  .wrap { max-width: 980px; margin: 0 auto; }
  .topbar {
    display: flex; justify-content: space-between; align-items: center;
    padding: 18px 22px; border-radius: 18px;
    background: rgba(15, 23, 42, 0.85); border: 1px solid rgba(255,255,255,0.1);
    margin-bottom: 22px;
  }
  .topbar h1 { font-size: 1.35rem; }
  .logout {
    color: #070913; background: #ffd600; text-decoration: none;
    padding: 8px 16px; border-radius: 10px; font-weight: 700; font-size: 0.9rem;
  }
  .panel {
    background: rgba(15, 23, 42, 0.8); border: 1px solid rgba(255,255,255,0.1);
    border-radius: 20px; padding: 22px; margin-bottom: 20px;
  }
  h2 { font-size: 1.1rem; margin-bottom: 14px; color: #38bdf8; }
  label { display: block; font-size: 0.85rem; color: #cbd5e1; margin: 10px 0 6px; }
  input[type="text"], textarea, select {
    width: 100%; padding: 10px 12px; border-radius: 10px;
    border: 1px solid rgba(255,255,255,0.14); background: #020617; color: #fff;
  }
  textarea { min-height: 85px; resize: vertical; }
  .btn-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 14px; }
  .btn-card {
    padding: 14px; border-radius: 14px; background: #020617;
    border: 1px solid rgba(255,255,255,0.1);
  }
  .tag { display: inline-block; font-size: 0.75rem; padding: 3px 8px; border-radius: 999px; margin-bottom: 8px; font-weight: 700; color: #070913; }
  .t-yellow { background: #ffd600; }
  .t-pink { background: #ff2e93; color: #fff; }
  .t-blue { background: #00e5ff; }
  .save-btn {
    padding: 14px 28px; border: none; border-radius: 12px; cursor: pointer;
    font-size: 1rem; font-weight: 800; color: #070913;
    background: linear-gradient(90deg, #ffd600, #ff2e93, #00e5ff);
  }
  .ok {
    background: rgba(16, 185, 129, 0.18); border: 1px solid rgba(16, 185, 129, 0.45);
    color: #6ee7b7; padding: 12px 16px; border-radius: 12px; margin-bottom: 18px;
  }
</style>
</head>
<body>
<div class="wrap">
  <div class="topbar">
    <h1>Telegram Bot Control Panel</h1>
    <a class="logout" href="logout.php">Logout</a>
  </div>

  <?php if ($savedMsg): ?>
    <div class="ok"><?= htmlspecialchars($savedMsg) ?></div>
  <?php endif; ?>

  <form method="POST">
    <div class="panel">
      <h2>1. Start Photo & Welcome Text</h2>
      <label>Start Photo URL</label>
      <input type="text" name="start_photo_url" value="<?= htmlspecialchars($settings['start_photo_url'] ?? '') ?>">

      <label>Welcome Text (HTML allowed)</label>
      <textarea name="welcome_text"><?= htmlspecialchars($settings['welcome_text'] ?? '') ?></textarea>

      <label>How to Buy Reply Text</label>
      <textarea name="how_to_buy_text"><?= htmlspecialchars($settings['how_to_buy_text'] ?? '') ?></textarea>

      <label>Complaint Prompt Text</label>
      <textarea name="complaint_text"><?= htmlspecialchars($settings['complaint_text'] ?? '') ?></textarea>
    </div>

    <div class="panel">
      <h2>2. Buttons Control (7 Top + Bottom Left/Right)</h2>
      <div class="btn-grid">
        <?php foreach ($buttons as $idx => $b):
          $colorClass = ($idx % 3 === 0) ? 't-yellow' : (($idx % 3 === 1) ? 't-blue' : 't-pink');
        ?>
        <div class="btn-card">
          <span class="tag <?= $colorClass ?>"><?= htmlspecialchars($b['section']) ?> #<?= (int)$b['slot_order'] ?></span>
          <label>Color Badge Emoji (🟨 / 🟦 / 🟪 / 🟩)</label>
          <input type="text" name="btn_emoji[<?= (int)$b['id'] ?>]" value="<?= htmlspecialchars($b['badge_emoji']) ?>">

          <label>Button Label</label>
          <input type="text" name="btn_label[<?= (int)$b['id'] ?>]" value="<?= htmlspecialchars($b['label']) ?>">

          <label>Action Type</label>
          <select name="btn_type[<?= (int)$b['id'] ?>]">
            <option value="callback" <?= $b['action_type'] === 'callback' ? 'selected' : '' ?>>Callback</option>
            <option value="url" <?= $b['action_type'] === 'url' ? 'selected' : '' ?>>URL Link</option>
          </select>

          <label>Callback Data or URL</label>
          <input type="text" name="btn_action[<?= (int)$b['id'] ?>]" value="<?= htmlspecialchars($b['action_value']) ?>">
        </div>
        <?php endforeach; ?>
      </div>
    </div>

    <button class="save-btn" type="submit">Save Changes</button>
  </form>
</div>
</body>
</html>
