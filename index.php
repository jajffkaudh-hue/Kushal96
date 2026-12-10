<?php
require_once __DIR__ . '/db.php';

$filter = $_GET['type'] ?? 'all';
if ($filter === 'photo' || $filter === 'video') {
    $stmt = $conn->prepare("SELECT * FROM media_items WHERE media_type = ? ORDER BY id DESC");
    $stmt->bind_param("s", $filter);
    $stmt->execute();
    $rows = $stmt->get_result();
} else {
    $filter = 'all';
    $rows = $conn->query("SELECT * FROM media_items ORDER BY id DESC");
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title><?= e(SITE_NAME) ?> - Media Feed</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }
  body {
    min-height: 100vh;
    background: radial-gradient(circle at top, #172554, #05070e 65%);
    color: #f8fafc;
    padding: 18px;
  }
  .wrap { max-width: 1020px; margin: 0 auto; }
  header {
    display: flex; flex-wrap: wrap; gap: 12px; justify-content: space-between; align-items: center;
    background: rgba(15, 23, 42, 0.78); backdrop-filter: blur(14px);
    border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 16px; padding: 16px 20px; margin-bottom: 18px;
  }
  h1 { font-size: 1.2rem; color: #38bdf8; }
  .tabs a {
    text-decoration: none; color: #cbd5e1; padding: 7px 13px; border-radius: 9px;
    border: 1px solid rgba(148, 163, 184, 0.25); font-size: 0.85rem; margin-left: 6px;
  }
  .tabs a.active { background: #facc15; color: #090d16; font-weight: 700; border-color: #facc15; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 16px; }
  .card {
    background: rgba(15, 23, 42, 0.78); border: 1px solid rgba(56, 189, 248, 0.22);
    border-radius: 16px; overflow: hidden; padding: 12px;
  }
  .card img, .card video {
    width: 100%; height: 190px; object-fit: cover; border-radius: 12px; background: #000; display: block;
  }
  .title { margin-top: 10px; font-weight: 700; font-size: 0.98rem; }
  .tag {
    display: inline-block; margin-top: 6px; font-size: 0.72rem; padding: 3px 8px;
    border-radius: 99px; background: rgba(56, 189, 248, 0.16); color: #7dd3fc;
  }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>🔥 <?= e(SITE_NAME) ?></h1>
    <div class="tabs">
      <a class="<?= $filter === 'all' ? 'active' : '' ?>" href="?type=all">All</a>
      <a class="<?= $filter === 'photo' ? 'active' : '' ?>" href="?type=photo">Photos</a>
      <a class="<?= $filter === 'video' ? 'active' : '' ?>" href="?type=video">Videos</a>
      <a href="login.php">Admin</a>
    </div>
  </header>

  <div class="grid">
    <?php while ($item = $rows->fetch_assoc()): ?>
      <div class="card">
        <?php if ($item['media_type'] === 'video'): ?>
          <video src="<?= e($item['file_path']) ?>" controls preload="metadata"></video>
        <?php else: ?>
          <img src="<?= e($item['file_path']) ?>" alt="<?= e($item['title']) ?>" loading="lazy">
        <?php endif; ?>
        <div class="title"><?= e($item['title']) ?></div>
        <span class="tag"><?= strtoupper(e($item['media_type'])) ?></span>
      </div>
    <?php endwhile; ?>
  </div>
</div>
</body>
</html>
