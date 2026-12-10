
<?php
session_start();
if (empty($_SESSION['admin_logged_in'])) {
    header('Location: login.php');
    exit;
}

require_once __DIR__ . '/db.php';

$msg = '';
$err = '';

// Delete media item
if (isset($_GET['delete'])) {
    $delId = (int)$_GET['delete'];
    $stmt = $conn->prepare("SELECT file_path FROM media_items WHERE id = ?");
    $stmt->bind_param("i", $delId);
    $stmt->execute();
    $res = $stmt->get_result();
    if ($row = $res->fetch_assoc()) {
        $fullPath = __DIR__ . '/' . ltrim($row['file_path'], '/');
        if (is_file($fullPath)) {
            @unlink($fullPath);
        }
        $delStmt = $conn->prepare("DELETE FROM media_items WHERE id = ?");
        $delStmt->bind_param("i", $delId);
        $delStmt->execute();
        $msg = "Item #$delId delete ho gaya.";
    }
}

// Upload new photo/video
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_FILES['media_file'])) {
    $title = trim($_POST['title'] ?? 'Untitled Media');
    $file = $_FILES['media_file'];

    if ($file['error'] !== UPLOAD_ERR_OK) {
        $err = "Upload error code: " . (int)$file['error'];
    } elseif ($file['size'] > $MAX_FILE_SIZE) {
        $err = "File 100MB se badi hai.";
    } else {
        $ext = strtolower(pathinfo($file['name'], PATHINFO_EXTENSION));
        if (in_array($ext, $ALLOWED_PHOTO_EXT, true)) {
            $type = 'photo';
        } elseif (in_array($ext, $ALLOWED_VIDEO_EXT, true)) {
            $type = 'video';
        } else {
            $type = '';
        }

        if ($type === '') {
            $err = "Unsupported file format (.$ext).";
        } else {
            $newName = $type . '_' . time() . '_' . bin2hex(random_bytes(4)) . '.' . $ext;
            $relPath = UPLOAD_URL . '/' . $newName;
            $destPath = UPLOAD_DIR . '/' . $newName;

            if (move_uploaded_file($file['tmp_name'], $destPath)) {
                $src = 'admin';
                $ins = $conn->prepare("INSERT INTO media_items (title, media_type, file_path, source) VALUES (?, ?, ?, ?)");
                $ins->bind_param("ssss", $title, $type, $relPath, $src);
                $ins->execute();
                $msg = strtoupper($type) . " upload ho gaya!";
            } else {
                $err = "File move karne mein problem aayi (upload/ permission check karein).";
            }
        }
    }
}

$totalMedia = (int)$conn->query("SELECT COUNT(*) AS c FROM media_items")->fetch_assoc()['c'];
$totalUsers = (int)$conn->query("SELECT COUNT(*) AS c FROM bot_users")->fetch_assoc()['c'];
$items = $conn->query("SELECT * FROM media_items ORDER BY id DESC");
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Admin Panel - <?= e(SITE_NAME) ?></title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }
  body {
    min-height: 100vh;
    background: radial-gradient(circle at top right, #1e1b4b, #06080f 65%);
    color: #f8fafc;
    padding: 18px;
  }
  .wrap { max-width: 960px; margin: 0 auto; }
  .topbar {
    display: flex; flex-wrap: wrap; gap: 10px; justify-content: space-between; align-items: center;
    background: rgba(15, 23, 42, 0.82); backdrop-filter: blur(14px);
    border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 16px; padding: 16px 20px; margin-bottom: 18px;
  }
  .brand { font-weight: 800; font-size: 1.15rem; color: #facc15; }
  .nav a {
    text-decoration: none; font-size: 0.85rem; font-weight: 600; padding: 8px 14px; border-radius: 9px; margin-left: 6px;
  }
  .btn-view { background: rgba(56, 189, 248, 0.18); color: #7dd3fc; border: 1px solid rgba(56, 189, 248, 0.4); }
  .btn-out { background: rgba(244, 63, 94, 0.18); color: #fda4af; border: 1px solid rgba(244, 63, 94, 0.4); }
  .stats { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; margin-bottom: 18px; }
  .stat {
    background: rgba(15, 23, 42, 0.75); border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 14px; padding: 16px;
  }
  .stat span { display: block; color: #94a3b8; font-size: 0.8rem; }
  .stat strong { font-size: 1.5rem; color: #38bdf8; }
  .box {
    background: rgba(15, 23, 42, 0.78); border: 1px solid rgba(56, 189, 248, 0.25);
    border-radius: 16px; padding: 18px; margin-bottom: 18px;
  }
  h2 { font-size: 1rem; margin-bottom: 12px; color: #facc15; }
  input[type="text"], input[type="file"] {
    width: 100%; padding: 10px 12px; border-radius: 10px; margin-bottom: 12px;
    background: rgba(2, 6, 23, 0.8); border: 1px solid rgba(148, 163, 184, 0.25); color: #fff;
  }
  .btn-up {
    background: linear-gradient(90deg, #38bdf8, #3b82f6); color: #fff; font-weight: 700;
    border: none; padding: 11px 18px; border-radius: 10px; cursor: pointer;
  }
  .msg { background: rgba(34, 197, 94, 0.18); border: 1px solid #22c55e; color: #86efac; padding: 10px; border-radius: 10px; margin-bottom: 14px; }
  .err { background: rgba(244, 63, 94, 0.18); border: 1px solid #f43f5e; color: #fda4af; padding: 10px; border-radius: 10px; margin-bottom: 14px; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 14px; }
  .item {
    background: rgba(2, 6, 23, 0.75); border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 14px; overflow: hidden; padding: 10px;
  }
  .item img, .item video { width: 100%; height: 150px; object-fit: cover; border-radius: 10px; background: #000; }
  .item-title { font-size: 0.9rem; font-weight: 600; margin: 8px 0 4px; word-break: break-word; }
  .meta { font-size: 0.75rem; color: #94a3b8; margin-bottom: 8px; }
  .del {
    display: inline-block; text-decoration: none; font-size: 0.8rem; color: #fda4af;
    background: rgba(244, 63, 94, 0.18); border: 1px solid rgba(244, 63, 94, 0.45);
    padding: 5px 10px; border-radius: 8px;
  }
</style>
</head>
<body>
<div class="wrap">
  <div class="topbar">
    <div class="brand">⚡ <?= e(SITE_NAME) ?> — ADMIN</div>
    <div class="nav">
      <a class="btn-view" href="index.php">Browser View</a>
      <a class="btn-out" href="logout.php">Logout</a>
    </div>
  </div>

  <?php if ($msg): ?><div class="msg"><?= e($msg) ?></div><?php endif; ?>
  <?php if ($err): ?><div class="err"><?= e($err) ?></div><?php endif; ?>

  <div class="stats">
    <div class="stat"><span>Total Photos / Videos</span><strong><?= $totalMedia ?></strong></div>
    <div class="stat"><span>Telegram Bot Users</span><strong><?= $totalUsers ?></strong></div>
  </div>

  <div class="box">
    <h2>Upload Photo / Video (into <code>upload/</code>)</h2>
    <form method="POST" enctype="multipart/form-data">
      <input type="text" name="title" placeholder="Title likho (e.g. Highlight Clip / Poster)" required>
      <input type="file" name="media_file" accept="image/*,video/*" required>
      <button class="btn-up" type="submit">Upload Media</button>
    </form>
  </div>

  <div class="box">
    <h2>Uploaded Media Library</h2>
    <div class="grid">
      <?php while ($row = $items->fetch_assoc()): ?>
        <div class="item">
          <?php if ($row['media_type'] === 'video'): ?>
            <video src="<?= e($row['file_path']) ?>" controls preload="metadata"></video>
          <?php else: ?>
            <img src="<?= e($row['file_path']) ?>" alt="<?= e($row['title']) ?>">
          <?php endif; ?>
          <div class="item-title"><?= e($row['title']) ?></div>
          <div class="meta"><?= strtoupper(e($row['media_type'])) ?> • via <?= e($row['source']) ?></div>
          <a class="del" href="?delete=<?= (int)$row['id'] ?>" onclick="return confirm('Delete karna hai?')">Delete</a>
        </div>
      <?php endwhile; ?>
    </div>
  </div>
</div>
</body>
</html>
