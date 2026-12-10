import os
import json
import time
import random
import threading
import secrets
from functools import wraps
from urllib.parse import quote

import requests
import telebot
from telebot import types
from flask import (
    Flask,
    Response,
    request,
    redirect,
    url_for,
    session,
    send_from_directory,
)

BOT_TOKEN = os.getenv("BOT_TOKEN", "9197292396:AAHT6uU8WCNF47Wmxx8POXUE9V1ZqUyGsCQ").strip()
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", "9154278073"))
PORT = int(os.getenv("PORT", "10000"))

ADMIN_USER = os.getenv("ADMIN_USER", "admin").strip()
ADMIN_PASS = os.getenv("ADMIN_PASS", "Admin@123")
SITE_NAME = os.getenv("SITE_NAME", "KUSHAL WEB MEDIA").strip()

PANEL_URL = (
    os.getenv("PANEL_URL", "").strip().rstrip("/")
    or os.getenv("RENDER_EXTERNAL_URL", "").strip().rstrip("/")
    or f"http://localhost:{PORT}"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "upload")
STATE_FILE = os.path.join(BASE_DIR, "panel_state.json")
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_PHOTO_EXT = {"jpg", "jpeg", "png", "webp", "gif"}
ALLOWED_VIDEO_EXT = {"mp4", "webm", "mov", "mkv"}
MAX_FILE_SIZE = 100 * 1024 * 1024

DEFAULT_STATE = {
    "total_users": 882,
    "premium_users": 4,
    "revenue": 286,
    "joined_today": 268,
    "approved_count": 7,
    "pending_payments": 0,
    "rejected_count": 10,
    "broadcasts_sent": 0,
    "demo_videos": 1,
    "upi_id": "",
    "qr_uploaded": False,
    "welcome_media_set": True,
    "categories": ["General", "Videos", "Photos", "Payments", "Support"],
    "media_items": [],
}

state_lock = threading.Lock()


def load_state() -> dict:
    with state_lock:
        if not os.path.exists(STATE_FILE):
            with open(STATE_FILE, "w", encoding="utf-8") as f:
                json.dump(DEFAULT_STATE, f, indent=2)
            return dict(DEFAULT_STATE)
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                data = {}
        except Exception:
            data = {}
        merged = dict(DEFAULT_STATE)
        merged.update(data)
        return merged


def save_state(data: dict) -> None:
    with state_lock:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)


# ---------------- FLASK WEB APP ----------------
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", secrets.token_hex(24))


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login_page"))
        return fn(*args, **kwargs)
    return wrapper


def render_login_html(error_msg: str = "") -> str:
    err_block = (
        f'<div class="err">{error_msg}</div>'
        if error_msg
        else ""
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Admin Login — {SITE_NAME}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }}
  body {{
    min-height: 100vh;
    background:
      radial-gradient(circle at 15% 20%, rgba(239, 68, 68, 0.25), transparent 35%),
      radial-gradient(circle at 85% 25%, rgba(59, 130, 246, 0.28), transparent 40%),
      radial-gradient(circle at 50% 90%, rgba(250, 204, 21, 0.20), transparent 42%),
      #04060b;
    color: #f8fafc;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
    overflow: hidden;
  }}
  .orb {{
    position: fixed;
    border-radius: 50%;
    filter: blur(60px);
    pointer-events: none;
    z-index: 0;
    animation: floatOrb 7s ease-in-out infinite alternate;
  }}
  .orb.blue {{ width: 220px; height: 220px; background: rgba(56, 189, 248, 0.22); top: 8%; left: 10%; }}
  .orb.red {{ width: 200px; height: 200px; background: rgba(244, 63, 94, 0.22); bottom: 10%; right: 12%; animation-delay: 1.5s; }}
  @keyframes floatOrb {{
    from {{ transform: translateY(0px) scale(1); }}
    to {{ transform: translateY(-16px) scale(1.06); }}
  }}
  .card {{
    position: relative;
    z-index: 1;
    width: 100%;
    max-width: 410px;
    background: rgba(10, 15, 29, 0.75);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid rgba(56, 189, 248, 0.35);
    box-shadow:
      0 0 38px rgba(37, 99, 235, 0.25),
      0 0 18px rgba(244, 63, 94, 0.16),
      inset 0 1px 0 rgba(250, 204, 21, 0.25);
    border-radius: 20px;
    padding: 30px 26px;
  }}
  .badge {{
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
  }}
  h1 {{
    font-size: 1.45rem;
    font-weight: 800;
    margin-bottom: 6px;
    background: linear-gradient(90deg, #38bdf8, #facc15, #fb7185);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }}
  p.sub {{ color: #94a3b8; font-size: 0.86rem; margin-bottom: 22px; }}
  label {{ display: block; font-size: 0.82rem; font-weight: 600; color: #e2e8f0; margin-bottom: 6px; }}
  input {{
    width: 100%;
    padding: 12px 14px;
    border-radius: 11px;
    border: 1px solid rgba(148, 163, 184, 0.25);
    background: rgba(4, 6, 11, 0.82);
    color: #fff;
    margin-bottom: 16px;
    outline: none;
  }}
  input:focus {{
    border-color: #facc15;
    box-shadow: 0 0 14px rgba(56, 189, 248, 0.35), 0 0 6px rgba(250, 204, 21, 0.35);
  }}
  button {{
    width: 100%;
    padding: 12px;
    border: none;
    border-radius: 11px;
    font-weight: 800;
    font-size: 0.96rem;
    cursor: pointer;
    color: #05070e;
    background: linear-gradient(90deg, #38bdf8, #facc15, #fb7185);
  }}
  .err {{
    background: rgba(244, 63, 94, 0.18);
    border: 1px solid rgba(244, 63, 94, 0.6);
    color: #fecdd3;
    padding: 10px 12px;
    border-radius: 10px;
    font-size: 0.84rem;
    margin-bottom: 16px;
    text-align: center;
  }}
  .links {{
    display: flex;
    justify-content: space-between;
    margin-top: 18px;
    font-size: 0.84rem;
  }}
  .links a {{ color: #38bdf8; text-decoration: none; }}
  .links a.warn {{ color: #facc15; }}
</style>
</head>
<body>
  <div class="orb blue"></div>
  <div class="orb red"></div>
  <div class="card">
    <span class="badge">Neon Glass Auth</span>
    <h1>{SITE_NAME}</h1>
    <p class="sub">Python Connected Control Login</p>
    {err_block}
    <form method="POST" action="/login">
      <label>Username</label>
      <input type="text" name="username" required autocomplete="username" value="{ADMIN_USER}" placeholder="admin">
      <label>Password</label>
      <input type="password" name="password" required autocomplete="current-password" placeholder="Enter password">
      <button type="submit">Unlock Dashboard</button>
    </form>
    <div class="links">
      <a href="/feed">Media Feed</a>
      <a class="warn" href="/admin">Admin Panel</a>
    </div>
  </div>
</body>
</html>"""


@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
@app.route("/login.php", methods=["GET", "POST"])
def login_page():
    if session.get("logged_in"):
        return redirect(url_for("admin_page"))

    error_msg = ""
    if request.method == "POST":
        u = (request.form.get("username") or "").strip()
        p = request.form.get("password") or ""
        if u == ADMIN_USER and p == ADMIN_PASS:
            session["logged_in"] = True
            session["admin_user"] = u
            return redirect(url_for("admin_page"))
        error_msg = "Galat username ya password! Dobara try karein."

    return Response(render_login_html(error_msg), status=200, mimetype="text/html")


@app.route("/logout")
@app.route("/logout.php")
def logout_page():
    session.clear()
    return redirect(url_for("login_page"))


@app.route("/admin")
@app.route("/admin.php")
@login_required
def admin_page():
    st = load_state()
    notice = ""
    act = (request.args.get("act") or "").strip()
    if act == "add_cat":
        st["categories"].append(f"Category {len(st['categories']) + 1}")
        notice = "Nayi category add ho gayi."
    elif act == "demo_inc":
        st["demo_videos"] += 1
        notice = "Demo videos count badh gaya."
    elif act == "prem_inc":
        st["premium_users"] += 1
        notice = "Premium users count badh gaya."
    elif act == "broadcast":
        st["broadcasts_sent"] += 1
        notice = "Broadcast count update ho gaya."
    elif act == "approve_pay":
        st["approved_count"] += 1
        st["revenue"] += 35
        notice = "Payment approved aur revenue update ho gaya."
    elif act == "set_upi":
        st["upi_id"] = "admin@upi"
        notice = "UPI ID set ho gayi."

    if act:
        save_state(st)

    cat_count = len(st["categories"])
    upi_badge = (
        f'<span class="ok">Set: {st["upi_id"]}</span>'
        if st.get("upi_id")
        else '<span class="bad">Not Set</span>'
    )
    notice_html = f'<div class="notice">{notice}</div>' if notice else ""
    panel_link = f"{PANEL_URL}/admin"

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Admin Panel — {SITE_NAME}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }}
  body {{ background: #070b14; color: #e2e8f0; display: flex; min-height: 100vh; }}
  .sidebar {{ width: 225px; flex-shrink: 0; background: #0a0f1c; border-right: 1px solid #172033; padding: 16px 12px; }}
  .brand {{ font-weight: 800; font-size: 0.9rem; color: #f8fafc; padding: 6px 10px 14px; border-bottom: 1px solid #172033; margin-bottom: 6px; }}
  .sec {{ font-size: 0.68rem; font-weight: 700; color: #64748b; letter-spacing: 0.8px; padding: 10px 10px 4px; text-transform: uppercase; }}
  .nav-link {{ display: block; padding: 8px 10px; border-radius: 8px; color: #cbd5e1; text-decoration: none; font-size: 0.83rem; margin-bottom: 2px; }}
  .nav-link.active, .nav-link:hover {{ background: #172554; color: #93c5fd; }}
  .main {{ flex: 1; padding: 16px; max-width: 1120px; width: 100%; margin: 0 auto; }}
  .topbar {{ display: flex; flex-wrap: wrap; gap: 10px; justify-content: space-between; align-items: center; background: #0d1424; border: 1px solid #172033; border-radius: 12px; padding: 12px 16px; margin-bottom: 14px; }}
  .url-box {{ font-size: 0.78rem; color: #93c5fd; background: #070b14; border: 1px solid #1e293b; padding: 6px 10px; border-radius: 8px; word-break: break-all; }}
  .banner {{ background: linear-gradient(90deg, #1d4ed8, #4f46e5); border-radius: 12px; padding: 14px 18px; margin-bottom: 14px; }}
  .banner small {{ font-size: 0.75rem; opacity: 0.9; display: block; }}
  .banner strong {{ font-size: 1.3rem; display: block; margin-top: 2px; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin-bottom: 14px; }}
  .kpi {{ background: #0d1424; border: 1px solid #172033; border-radius: 12px; padding: 14px; }}
  .kpi .num {{ font-size: 1.45rem; font-weight: 800; color: #38bdf8; }}
  .kpi .lbl {{ font-size: 0.82rem; font-weight: 600; margin-top: 4px; }}
  .kpi .sub {{ font-size: 0.74rem; color: #94a3b8; margin-top: 4px; }}
  .two-col {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 12px; margin-bottom: 14px; }}
  .panel {{ background: #0d1424; border: 1px solid #172033; border-radius: 12px; padding: 14px; margin-bottom: 14px; }}
  .panel h3 {{ font-size: 0.92rem; margin-bottom: 12px; color: #f1f5f9; }}
  .qa-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }}
  .qa-btn {{ display: block; text-decoration: none; background: #0a0f1c; border: 1px solid #1e293b; border-radius: 10px; padding: 11px; color: #e2e8f0; }}
  .qa-btn b {{ display: block; font-size: 0.83rem; }}
  .qa-btn span {{ font-size: 0.73rem; color: #94a3b8; }}
  .row {{ display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #151f32; font-size: 0.83rem; }}
  .ok {{ color: #4ade80; font-weight: 600; }}
  .bad {{ color: #f87171; font-weight: 600; }}
  .notice {{ background: rgba(59,130,246,0.16); border: 1px solid #3b82f6; color: #bfdbfe; padding: 10px 14px; border-radius: 10px; margin-bottom: 12px; font-size: 0.83rem; }}
  input[type="text"], input[type="file"] {{ width: 100%; padding: 9px 11px; border-radius: 8px; border: 1px solid #243249; background: #070b14; color: #fff; margin-bottom: 10px; }}
  .btn {{ background: #3b82f6; color: #fff; border: none; padding: 9px 14px; border-radius: 8px; font-weight: 700; cursor: pointer; }}
  .logout {{ color: #fda4af; text-decoration: none; font-size: 0.82rem; }}
  @media (max-width: 760px) {{
    body {{ flex-direction: column; }}
    .sidebar {{ width: 100%; border-right: none; border-bottom: 1px solid #172033; }}
  }}
</style>
</head>
<body>
  <aside class="sidebar">
    <div class="brand">CONTROL PANEL</div>
    <div class="sec">Overview</div>
    <a class="nav-link active" href="/admin">Dashboard</a>
    <a class="nav-link" href="/feed">Media Feed</a>
    <div class="sec">Configuration</div>
    <a class="nav-link" href="/admin?act=set_upi">Bot &amp; Payment Settings</a>
    <a class="nav-link" href="/admin?act=add_cat">Categories</a>
    <a class="nav-link" href="/admin?act=demo_inc">Demo Videos</a>
    <div class="sec">Management</div>
    <a class="nav-link" href="/admin?act=approve_pay">Payment Requests</a>
    <a class="nav-link" href="/admin?act=prem_inc">Users &amp; Premium</a>
    <a class="nav-link" href="/admin?act=broadcast">Broadcast</a>
  </aside>

  <main class="main">
    <div class="topbar">
      <div><strong>{SITE_NAME}</strong></div>
      <div class="url-box">Admin Link: {panel_link}</div>
      <div><a class="logout" href="/logout">Logout</a></div>
    </div>

    {notice_html}

    <div class="banner">
      <small>Python Connected Panel • Active</small>
      <strong>Live Bot &amp; Web Control</strong>
    </div>

    <div class="kpi-grid">
      <div class="kpi">
        <div class="num">{int(st['total_users'])}</div>
        <div class="lbl">Total Users Ever</div>
        <div class="sub">Active platform users</div>
      </div>
      <div class="kpi">
        <div class="num" style="color:#a78bfa;">{int(st['premium_users'])}</div>
        <div class="lbl">Premium Users</div>
        <div class="sub">Active members</div>
      </div>
      <div class="kpi">
        <div class="num" style="color:#4ade80;">{int(st['revenue'])}</div>
        <div class="lbl">Total Revenue</div>
        <div class="sub">{int(st['approved_count'])} approved • {int(st['pending_payments'])} pending</div>
      </div>
      <div class="kpi">
        <div class="num" style="color:#fbbf24;">{int(st['joined_today'])}</div>
        <div class="lbl">Joined Today</div>
        <div class="sub">{int(st['demo_videos'])} demo videos • {int(st['broadcasts_sent'])} broadcasts</div>
      </div>
    </div>

    <div class="two-col">
      <div class="panel">
        <h3>Quick Actions</h3>
        <div class="qa-grid">
          <a class="qa-btn" href="/admin?act=approve_pay"><b>Pending Payments</b><span>{int(st['pending_payments'])} waiting</span></a>
          <a class="qa-btn" href="/admin?act=add_cat"><b>Categories</b><span>{cat_count} categories</span></a>
          <a class="qa-btn" href="/admin?act=broadcast"><b>Broadcast</b><span>{int(st['broadcasts_sent'])} sent</span></a>
          <a class="qa-btn" href="/admin?act=prem_inc"><b>Users &amp; Premium</b><span>Manage access</span></a>
          <a class="qa-btn" href="/admin?act=demo_inc"><b>Demo Videos</b><span>{int(st['demo_videos'])} videos</span></a>
          <a class="qa-btn" href="/admin?act=set_upi"><b>Payment Settings</b><span>UPI &amp; QR</span></a>
        </div>
      </div>

      <div class="panel">
        <h3>Bot &amp; Web Status</h3>
        <div class="row"><span>Bot Token</span><span class="ok">Set</span></div>
        <div class="row"><span>Admin Chat ID</span><span class="ok">{ADMIN_CHAT_ID}</span></div>
        <div class="row"><span>Web Engine</span><span class="ok">Python Flask</span></div>
        <div class="row"><span>UPI ID</span>{upi_badge}</div>
        <div class="row"><span>Categories</span><span style="color:#fbbf24;">{cat_count} categories set</span></div>
        <div class="row"><span>Media Feed</span><span><a href="/feed" style="color:#38bdf8;">Open Feed</a></span></div>
      </div>
    </div>

    <div class="panel">
      <h3>Upload Photo / Video (into upload/)</h3>
      <form method="POST" action="/upload" enctype="multipart/form-data">
        <input type="text" name="title" placeholder="Media title" required>
        <input type="file" name="media_file" required>
        <button class="btn" type="submit">Upload File</button>
      </form>
    </div>
  </main>
</body>
</html>"""
    return Response(html_doc, status=200, mimetype="text/html")


@app.route("/upload", methods=["POST"])
@login_required
def upload_media():
    title = (request.form.get("title") or "Uploaded Media").strip()
    file = request.files.get("media_file")
    if file and file.filename:
        ext = os.path.splitext(file.filename)[1].lower().lstrip(".")
        is_photo = ext in ALLOWED_PHOTO_EXT
        is_video = ext in ALLOWED_VIDEO_EXT
        if is_photo or is_video:
            media_type = "video" if is_video else "photo"
            new_name = f"media_{int(time.time())}_{secrets.token_hex(3)}.{ext}"
            dest_path = os.path.join(UPLOAD_DIR, new_name)
            file.save(dest_path)
            if os.path.getsize(dest_path) <= MAX_FILE_SIZE:
                st = load_state()
                st["media_items"].append({
                    "title": title,
                    "filename": new_name,
                    "media_type": media_type,
                })
                if is_video:
                    st["demo_videos"] += 1
                save_state(st)
    return redirect(url_for("feed_page"))


@app.route("/upload/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD_DIR, filename)


@app.route("/feed")
@app.route("/index.php")
def feed_page():
    st = load_state()
    mtype = (request.args.get("type") or "all").strip().lower()
    if mtype not in ("all", "photo", "video"):
        mtype = "all"

    cards = []
    for item in reversed(st.get("media_items", [])):
        itype = item.get("media_type", "photo")
        if mtype != "all" and itype != mtype:
            continue
        fname = item.get("filename", "")
        if not fname:
            continue
        src_url = f"/upload/{quote(fname)}"
        title = item.get("title", "Media")
        if itype == "video":
            media_el = f'<video src="{src_url}" controls preload="metadata"></video>'
        else:
            media_el = f'<img src="{src_url}" alt="{title}" loading="lazy">'
        cards.append(
            f'<div class="card">{media_el}<div class="title">{title}</div>'
            f'<span class="tag">{itype.upper()}</span></div>'
        )

    cards_html = (
        f'<div class="grid">{"".join(cards)}</div>'
        if cards
        else '<div class="empty">Abhi koi media item nahi mila. Admin panel se photo ya video upload karein.</div>'
    )

    html_feed = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{SITE_NAME} — Media Feed</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }}
  body {{
    min-height: 100vh;
    background: radial-gradient(circle at top, #172554, #05070e 65%);
    color: #f8fafc;
    padding: 18px;
  }}
  .wrap {{ max-width: 1040px; margin: 0 auto; }}
  header {{
    display: flex; flex-wrap: wrap; gap: 12px; justify-content: space-between; align-items: center;
    background: rgba(15, 23, 42, 0.78); backdrop-filter: blur(14px);
    border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 16px; padding: 16px 20px; margin-bottom: 18px;
  }}
  h1 {{ font-size: 1.2rem; color: #38bdf8; }}
  .tabs a {{
    text-decoration: none; color: #cbd5e1; padding: 7px 13px; border-radius: 9px;
    border: 1px solid rgba(148, 163, 184, 0.25); font-size: 0.85rem; margin-left: 6px;
  }}
  .tabs a.active {{ background: #facc15; color: #090d16; font-weight: 700; border-color: #facc15; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 16px; }}
  .card {{
    background: rgba(15, 23, 42, 0.78); border: 1px solid rgba(56, 189, 248, 0.22);
    border-radius: 16px; overflow: hidden; padding: 12px;
  }}
  .card img, .card video {{
    width: 100%; height: 190px; object-fit: cover; border-radius: 12px; background: #000; display: block;
  }}
  .title {{ margin-top: 10px; font-weight: 700; font-size: 0.98rem; }}
  .tag {{
    display: inline-block; margin-top: 6px; font-size: 0.72rem; padding: 3px 8px;
    border-radius: 99px; background: rgba(56, 189, 248, 0.16); color: #7dd3fc;
  }}
  .empty {{
    background: rgba(15, 23, 42, 0.72); border: 1px dashed rgba(148, 163, 184, 0.3);
    border-radius: 14px; padding: 26px; text-align: center; color: #94a3b8;
  }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>{SITE_NAME}</h1>
    <div class="tabs">
      <a class="{'active' if mtype == 'all' else ''}" href="/feed?type=all">All</a>
      <a class="{'active' if mtype == 'photo' else ''}" href="/feed?type=photo">Photos</a>
      <a class="{'active' if mtype == 'video' else ''}" href="/feed?type=video">Videos</a>
      <a href="/login">Admin</a>
    </div>
  </header>
  {cards_html}
</div>
</body>
</html>"""
    return Response(html_feed, status=200, mimetype="text/html")


@app.route("/health")
def health():
    return "OK", 200


# ---------------- TELEGRAM BOT ----------------
bot = telebot.TeleBot(BOT_TOKEN)
waiting_complaint = set()

COLOR_MODES = [
    ("🟢", "success"),
    ("🔵", "primary"),
    ("🔴", "danger"),
]

BUTTON_TITLES = {
    "btn_first": "First",
    "btn_second": "Second",
    "btn_third": "Third",
    "btn_fourth": "Fourth",
    "btn_fifth": "Fifth",
    "btn_sixth": "Sixth",
    "btn_seventh": "Seventh",
    "how_to_use": "How to Use",
    "how_to_complain": "How to Complain",
}

button_styles = {
    "btn_first": 0,
    "btn_second": 1,
    "btn_third": 2,
    "btn_fourth": 0,
    "btn_fifth": 1,
    "btn_sixth": 2,
    "btn_seventh": 0,
    "how_to_use": 1,
    "how_to_complain": 2,
}


def cycle_style(cb_key: str) -> tuple[str, str]:
    idx = (button_styles.get(cb_key, 0) + 1) % len(COLOR_MODES)
    button_styles[cb_key] = idx
    return COLOR_MODES[idx]


def make_btn(cb_key: str) -> dict:
    emoji, style_name = COLOR_MODES[button_styles.get(cb_key, 0)]
    label = BUTTON_TITLES[cb_key]
    return {
        "text": f"{emoji} {label}",
        "callback_data": cb_key,
        "style": style_name,
    }


def get_start_markup_dict() -> dict:
    rows = [[make_btn(k)] for k in [
        "btn_first",
        "btn_second",
        "btn_third",
        "btn_fourth",
        "btn_fifth",
        "btn_sixth",
        "btn_seventh",
    ]]
    rows.append([make_btn("how_to_use"), make_btn("how_to_complain")])
    return {"inline_keyboard": rows}


def tg_api(method: str, payload: dict):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/{method}"
    res = requests.post(url, json=payload, timeout=20)
    data = res.json()
    if not data.get("ok") and "reply_markup" in payload:
        cleaned_rows = []
        for row in payload["reply_markup"].get("inline_keyboard", []):
            cleaned_rows.append([
                {"text": b["text"], "callback_data": b["callback_data"]}
                for b in row
            ])
        fallback_payload = dict(payload)
        fallback_payload["reply_markup"] = {"inline_keyboard": cleaned_rows}
        res = requests.post(url, json=fallback_payload, timeout=20)
        data = res.json()
    return data


def safe_send(chat_id: int, text: str, reply_markup_dict=None):
    payload = {"chat_id": chat_id, "text": text}
    if reply_markup_dict is not None:
        payload["reply_markup"] = reply_markup_dict
    return tg_api("sendMessage", payload)


def safe_reply(message, text: str):
    return tg_api("sendMessage", {
        "chat_id": message.chat.id,
        "text": text,
        "reply_to_message_id": message.message_id,
    })


START_TEXT = (
    "👋 Welcome!\n\n"
    "Neeche diye gaye buttons mein se apna option chunein.\n"
    "Button dabane par uska color change hoga."
)

HOW_TO_USE_TEXT = (
    "📌 How to Use\n\n"
    "1. /start bhejein aur First se Seventh tak koi bhi button dabayein.\n"
    "2. Button dabane par color change hoga aur option/link milega.\n"
    "3. Complaint bhejne ke liye How to Complain dabayein."
)

HOW_TO_COMPLAIN_TEXT = (
    "📩 How to Complain\n\n"
    "Apni complaint abhi yahan message, photo, video ya file mein likh kar bhejein.\n"
    "Aapki complaint seedha admin ko bhej di jayegi."
)


@bot.message_handler(commands=["start"])
def cmd_start(message):
    waiting_complaint.discard(message.chat.id)
    st = load_state()
    st["total_users"] += 1
    save_state(st)
    safe_send(message.chat.id, START_TEXT, reply_markup_dict=get_start_markup_dict())


@bot.message_handler(commands=["admin"])
def cmd_admin(message):
    if message.from_user.id != ADMIN_CHAT_ID:
        safe_reply(message, "Ye command sirf admin ke liye hai.")
        return
    safe_send(
        message.chat.id,
        f"Admin Access\n\nLink: {PANEL_URL}/login\nAdmin ID: {ADMIN_CHAT_ID}",
    )


@bot.message_handler(commands=["complain"])
def cmd_complain(message):
    waiting_complaint.add(message.chat.id)
    safe_send(message.chat.id, HOW_TO_COMPLAIN_TEXT)


@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    data = call.data
    chat_id = call.message.chat.id

    new_emoji, new_style = ("🔵", "primary")
    if data in button_styles:
        new_emoji, new_style = cycle_style(data)
        tg_api("editMessageReplyMarkup", {
            "chat_id": chat_id,
            "message_id": call.message.message_id,
            "reply_markup": get_start_markup_dict(),
        })

    try:
        bot.answer_callback_query(call.id, text=f"{new_emoji} {new_style}")
    except Exception:
        pass

    replies = {
        "btn_first": "First button selected.",
        "btn_second": "Second button selected.",
        "btn_third": "Third button selected.",
        "btn_fourth": "Fourth button selected.",
        "btn_fifth": "Fifth button selected.",
        "btn_sixth": "Sixth button selected.",
        "btn_seventh": "Seventh button selected.",
    }

    if data in replies:
        safe_send(chat_id, f"{replies[data]}\nLink: {PANEL_URL}/login")
    elif data == "how_to_use":
        safe_send(chat_id, HOW_TO_USE_TEXT)
    elif data == "how_to_complain":
        waiting_complaint.add(chat_id)
        safe_send(chat_id, HOW_TO_COMPLAIN_TEXT)


@bot.message_handler(func=lambda m: True, content_types=["text", "photo", "video", "document"])
def handle_messages(message):
    chat_id = message.chat.id
    user = message.from_user
    uname = f"@{user.username}" if user.username else "No username"
    full_name = user.first_name or "User"

    if chat_id in waiting_complaint:
        waiting_complaint.discard(chat_id)
        complaint_body = (message.text or message.caption or "[Media Complaint]").strip()

        admin_msg = (
            "New Complaint\n"
            f"Name: {full_name}\n"
            f"User: {uname}\n"
            f"ID: {user.id}\n\n"
            f"Complaint:\n{complaint_body}"
        )
        try:
            safe_send(ADMIN_CHAT_ID, admin_msg)
            if message.content_type in ["photo", "video", "document"]:
                bot.forward_message(ADMIN_CHAT_ID, chat_id, message.message_id)
            safe_reply(message, "Aapki complaint admin ko bhej di gayi hai.")
        except Exception as e:
            safe_reply(message, f"Complaint bhejne mein error aaya: {e}")
        return

    safe_reply(message, "Menu ke liye /start bhejein ya complaint ke liye How to Complain dabayein.")


def run_bot_polling():
    try:
        bot.delete_webhook(drop_pending_updates=False)
    except Exception as e:
        print("Webhook note:", e)

    while True:
        try:
            bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)
        except Exception as e:
            print("Polling retry:", e)
            time.sleep(5)


def keep_alive_loop():
    target = f"{PANEL_URL}/health" if PANEL_URL.startswith("http") else f"http://127.0.0.1:{PORT}/health"
    time.sleep(15)
    while True:
        try:
            requests.get(target, timeout=10)
        except Exception as e:
            print("Keep-alive ping note:", e)
        time.sleep(240)


if __name__ == "__main__":
    threading.Thread(target=run_bot_polling, daemon=True).start()
    threading.Thread(target=keep_alive_loop, daemon=True).start()
    app.run(host="0.0.0.0", port=PORT, debug=False)