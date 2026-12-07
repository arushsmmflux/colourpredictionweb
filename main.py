import os
import re
import random
from datetime import datetime
from flask import Flask, render_template_string, request, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "rewards_platform_secret_2026")

if os.environ.get("VERCEL"):
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:////tmp/rewards_sim.db"
else:
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///rewards_sim.db")

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# =====================================================================
# EDITABLE IMAGE URL PLACEHOLDERS (REPLACE WITH YOUR HOSTED IMAGE URLS)
# =====================================================================
IMAGE_URLS = {
    "logo": "https://placehold.co/200x200/E50920/FFFFFF?text=RB",
    "favicon": "https://placehold.co/64x64/E50920/FFFFFF?text=R",
    "auth_bg": "https://placehold.co/900x1400/18181B/FFFFFF?text=Demo+Background",
    "banner_1": "https://placehold.co/960x420/E50920/FFFFFF?text=Banner+1",
    "banner_2": "https://placehold.co/960x420/18181B/FFFFFF?text=Banner+2",
    "banner_3": "https://placehold.co/960x420/DC2626/FFF0F2?text=Banner+3",
    "banner_4": "https://placehold.co/960x420/991B1B/FFFFFF?text=Banner+4",
    "product_normal": "https://placehold.co/400x300/FEE2E2/991B1B?text=Normal+Item",
    "product_vip": "https://placehold.co/400x300/18181B/FDE047?text=VIP+Item",
    "task_img": "https://placehold.co/320x200/FFF0F2/E50920?text=Task+Card",
    "avatar": "https://placehold.co/200x200/FFF0F2/E50920?text=User",
    "fallback": "https://placehold.co/400x300/F3F4F6/374151?text=Image+Preview",
}

THEMES = {
    "red_white": {"primary": "#E50920", "primary_dark": "#B50618", "bg": "#FFF0F2", "card": "#FFFFFF", "text": "#1C0508"},
    "red_black": {"primary": "#E50920", "primary_dark": "#991B1B", "bg": "#111114", "card": "#1C1C22", "text": "#FFFFFF"},
    "purple_white": {"primary": "#7C3AED", "primary_dark": "#5B21B6", "bg": "#F5F3FF", "card": "#FFFFFF", "text": "#1E1035"},
    "purple_black": {"primary": "#8B5CF6", "primary_dark": "#5B21B6", "bg": "#0F0D18", "card": "#191627", "text": "#FFFFFF"},
    "orange_white": {"primary": "#EA580C", "primary_dark": "#9A3412", "bg": "#FFF7ED", "card": "#FFFFFF", "text": "#230E03"},
    "blue_white": {"primary": "#2563EB", "primary_dark": "#1D4ED8", "bg": "#EFF6FF", "card": "#FFFFFF", "text": "#0B192C"},
}


class SiteSettings(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    site_name = db.Column(db.String(100), default="PointPulse Demo")
    homepage_title = db.Column(db.String(140), default="PointPulse Demo — Virtual Rewards")
    logo_url = db.Column(db.String(500), default=IMAGE_URLS["logo"])
    favicon_url = db.Column(db.String(500), default=IMAGE_URLS["favicon"])
    auth_bg_url = db.Column(db.String(500), default=IMAGE_URLS["auth_bg"])
    theme_key = db.Column(db.String(30), default="red_white")
    welcome_title = db.Column(db.String(120), default="Welcome to PointPulse Demo")
    welcome_message = db.Column(db.String(260), default="Simulated demo points only — no real money or cash withdrawals.")
    min_demo_recharge = db.Column(db.Integer, default=200)
    min_demo_withdrawal = db.Column(db.Integer, default=150)
    daily_bonus_points = db.Column(db.Integer, default=10)
    daily_bonus_enabled = db.Column(db.Boolean, default=True)
    referral_percent = db.Column(db.Integer, default=30)
    milestone_target = db.Column(db.Integer, default=5)
    milestone_bonus = db.Column(db.Integer, default=1000)
    telegram_support_url = db.Column(db.String(300), default="https://t.me/demo_support")


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    uid_code = db.Column(db.String(16), unique=True, nullable=False)
    username = db.Column(db.String(60), nullable=False)
    mobile_number = db.Column(db.String(20), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    avatar_url = db.Column(db.String(500), default=IMAGE_URLS["avatar"])
    status = db.Column(db.String(20), default="active")
    is_admin = db.Column(db.Boolean, default=False)
    referral_code = db.Column(db.String(20), unique=True, nullable=False)
    referred_by = db.Column(db.String(20), nullable=True)
    available_points = db.Column(db.Integer, default=500)
    total_virtual_income = db.Column(db.Integer, default=0)
    points_used = db.Column(db.Integer, default=0)
    last_bonus_date = db.Column(db.String(20), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Banner(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    image_url = db.Column(db.String(500), nullable=False)
    link_url = db.Column(db.String(250), default="")
    sort_order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)


class Announcement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    message = db.Column(db.String(240), nullable=False)
    bg_color = db.Column(db.String(25), default="#E50920")
    text_color = db.Column(db.String(25), default="#FFFFFF")
    scrolling = db.Column(db.Boolean, default=True)
    is_active = db.Column(db.Boolean, default=True)


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(20), default="normal")  # normal | vip
    name = db.Column(db.String(120), nullable=False)
    image_url = db.Column(db.String(500), nullable=False)
    price_points = db.Column(db.Integer, nullable=False)
    daily_points = db.Column(db.Integer, nullable=False)
    total_points = db.Column(db.Integer, nullable=False)
    duration_days = db.Column(db.Integer, nullable=False)
    sort_order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)


class UserProduct(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"), nullable=False)
    product_name = db.Column(db.String(120), nullable=False)
    product_image = db.Column(db.String(500), nullable=False)
    points_spent = db.Column(db.Integer, nullable=False)
    daily_points = db.Column(db.Integer, nullable=False)
    total_points = db.Column(db.Integer, nullable=False)
    duration_days = db.Column(db.Integer, nullable=False)
    completed_days = db.Column(db.Integer, default=1)
    status = db.Column(db.String(20), default="Active")  # Active | Completed | Pending
    purchased_at = db.Column(db.DateTime, default=datetime.utcnow)


class TaskItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(240), nullable=False)
    requirement_text = db.Column(db.String(160), nullable=False)
    image_url = db.Column(db.String(500), default=IMAGE_URLS["task_img"])
    reward_points = db.Column(db.Integer, nullable=False)
    is_active = db.Column(db.Boolean, default=True)


class TaskSubmission(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey("task_item.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    note = db.Column(db.String(200), default="")
    status = db.Column(db.String(25), default="Submitted")  # Available | Submitted | Under Review | Approved | Rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class GiftCode(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(40), unique=True, nullable=False)
    reward_points = db.Column(db.Integer, nullable=False)
    max_uses = db.Column(db.Integer, default=50)
    used_count = db.Column(db.Integer, default=0)
    expires_at = db.Column(db.String(30), default="2027-12-31")
    is_active = db.Column(db.Boolean, default=True)


class GiftRedemption(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    gift_code_id = db.Column(db.Integer, db.ForeignKey("gift_code.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    code = db.Column(db.String(40), nullable=False)
    points_awarded = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class DemoRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    kind = db.Column(db.String(20), nullable=False)  # recharge | withdraw
    points_amount = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default="Pending")  # Pending | Approved | Rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class AdminLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(120), nullable=False)
    details = db.Column(db.String(240), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


def seed_data():
    db.create_all()
    if not SiteSettings.query.first():
        db.session.add(SiteSettings())

    if Banner.query.count() == 0:
        for idx, key in enumerate(["banner_1", "banner_2", "banner_3", "banner_4"], start=1):
            db.session.add(Banner(title=f"Demo Banner {idx}", image_url=IMAGE_URLS[key], link_url="", sort_order=idx))

    if Announcement.query.count() == 0:
        db.session.add(Announcement(message="DEMO MODE: Virtual points only. No real money, UPI, bank details, or cash withdrawals."))

    if Product.query.count() == 0:
        normals = [
            ("Starter Pack 1", 500, 25, 75, 3),
            ("Starter Pack 2", 800, 40, 200, 5),
            ("Starter Pack 3", 1200, 60, 420, 7),
            ("Starter Pack 4", 1500, 75, 750, 10),
            ("Starter Pack 5", 2000, 100, 1400, 14),
        ]
        vips = [
            ("VIP Pass I", 4000, 180, 3600, 20),
            ("VIP Pass II", 6500, 290, 7250, 25),
            ("VIP Pass III", 9000, 400, 12000, 30),
            ("VIP Pass IV", 12000, 520, 18200, 35),
            ("VIP Pass V", 16000, 700, 28000, 40),
        ]
        for idx, (name, price, daily, total, days) in enumerate(normals, start=1):
            db.session.add(Product(category="normal", name=name, image_url=IMAGE_URLS["product_normal"], price_points=price, daily_points=daily, total_points=total, duration_days=days, sort_order=idx))
        for idx, (name, price, daily, total, days) in enumerate(vips, start=1):
            db.session.add(Product(category="vip", name=name, image_url=IMAGE_URLS["product_vip"], price_points=price, daily_points=daily, total_points=total, duration_days=days, sort_order=idx))

    if TaskItem.query.count() == 0:
        db.session.add_all([
            TaskItem(title="Watch Demo Walkthrough", description="Review the simulated platform overview.", requirement_text="Confirm walkthrough note", image_url=IMAGE_URLS["task_img"], reward_points=50),
            TaskItem(title="Visit Demo Guide", description="Check the virtual rules & point mechanics.", requirement_text="Submit quick note", image_url=IMAGE_URLS["task_img"], reward_points=75),
            TaskItem(title="Share Feedback Note", description="Leave a short demo experience note.", requirement_text="Enter at least 8 characters", image_url=IMAGE_URLS["task_img"], reward_points=100),
        ])

    if GiftCode.query.count() == 0:
        db.session.add_all([
            GiftCode(code="DEMO100", reward_points=100, max_uses=100, expires_at="2027-12-31"),
            GiftCode(code="VIP250", reward_points=250, max_uses=50, expires_at="2027-12-31"),
        ])

    if not User.query.filter_by(mobile_number="9999999999").first():
        admin_pw = os.environ.get("ADMIN_DEMO_PASSWORD", "AdminDemo#123")
        db.session.add(
            User(
                uid_code="800001",
                username="DemoAdmin",
                mobile_number="9999999999",
                password_hash=generate_password_hash(admin_pw),
                avatar_url=IMAGE_URLS["avatar"],
                is_admin=True,
                referral_code="REF800001",
                available_points=2500,
            )
        )

    db.session.commit()


with app.app_context():
    seed_data()


def mask_mobile(m: str) -> str:
    d = re.sub(r"\D", "", m or "")
    return f"{d[:3]}***{d[-4:]}" if len(d) >= 7 else d


def current_user():
    uid = session.get("user_id")
    return User.query.get(uid) if uid else None


def log_admin(action: str, details: str):
    db.session.add(AdminLog(action=action, details=details))
    db.session.commit()


def serialize_user(u: User):
    orders = UserProduct.query.filter_by(user_id=u.id).order_by(UserProduct.purchased_at.desc()).all()
    subs = TaskSubmission.query.filter_by(user_id=u.id).order_by(TaskSubmission.created_at.desc()).all()
    reqs = DemoRequest.query.filter_by(user_id=u.id).order_by(DemoRequest.created_at.desc()).all()
    redemptions = GiftRedemption.query.filter_by(user_id=u.id).order_by(GiftRedemption.created_at.desc()).all()
    referred_users = User.query.filter_by(referred_by=u.referral_code).all()

    return {
        "id": u.id,
        "uid_code": u.uid_code,
        "username": u.username,
        "mobile_number": u.mobile_number,
        "masked_mobile": mask_mobile(u.mobile_number),
        "avatar_url": u.avatar_url or IMAGE_URLS["avatar"],
        "status": u.status,
        "is_admin": u.is_admin,
        "referral_code": u.referral_code,
        "available_points": u.available_points,
        "total_virtual_income": u.total_virtual_income,
        "points_used": u.points_used,
        "last_bonus_date": u.last_bonus_date,
        "active_count": sum(1 for o in orders if o.status == "Active"),
        "completed_count": sum(1 for o in orders if o.status == "Completed"),
        "pending_count": sum(1 for o in orders if o.status == "Pending"),
        "orders": [
            {
                "id": o.id,
                "product_name": o.product_name,
                "product_image": o.product_image,
                "points_spent": o.points_spent,
                "daily_points": o.daily_points,
                "total_points": o.total_points,
                "duration_days": o.duration_days,
                "completed_days": o.completed_days,
                "remaining_days": max(0, o.duration_days - o.completed_days),
                "status": o.status,
                "purchased_at": o.purchased_at.strftime("%Y-%m-%d %H:%M"),
            }
            for o in orders
        ],
        "submissions": [{"id": s.id, "task_id": s.task_id, "note": s.note, "status": s.status} for s in subs],
        "requests": [
            {
                "id": r.id,
                "kind": r.kind,
                "points_amount": r.points_amount,
                "status": r.status,
                "created_at": r.created_at.strftime("%Y-%m-%d %H:%M"),
            }
            for r in reqs
        ],
        "redemptions": [{"code": x.code, "points": x.points_awarded, "date": x.created_at.strftime("%Y-%m-%d")} for x in redemptions],
        "referrals": [{"username": ru.username, "uid": ru.uid_code, "status": ru.status} for ru in referred_users],
    }


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{{ settings.homepage_title }}</title>
  <link rel="icon" href="{{ settings.favicon_url }}" />
  <style>
    :root {
      --primary: {{ theme.primary }};
      --primary-dark: {{ theme.primary_dark }};
      --bg: {{ theme.bg }};
      --card: {{ theme.card }};
      --text: {{ theme.text }};
      --green: #16A34A;
      --blue: #2563EB;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }
    body { background: var(--bg); color: var(--text); min-height: 100vh; }
    .sim-banner { background: #111827; color: #F9FAFB; font-size: 11px; text-align: center; padding: 6px 10px; font-weight: 600; }
    .mobile-shell { max-width: 460px; margin: 0 auto; min-height: 100vh; padding-bottom: 84px; position: relative; }
    .card { background: var(--card); border-radius: 18px; padding: 14px; box-shadow: 0 8px 24px rgba(0,0,0,0.06); margin-bottom: 12px; }
    .btn { border: none; border-radius: 12px; padding: 11px 14px; font-weight: 700; font-size: 13px; cursor: pointer; position: relative; overflow: hidden; transition: transform .15s ease; }
    .btn:active { transform: scale(.98); }
    .btn-primary { background: var(--primary); color: #fff; }
    .btn-primary::after { content: ""; position: absolute; top: 0; left: -120%; width: 50%; height: 100%; background: rgba(255,255,255,0.28); transform: skewX(-20deg); animation: shine 3s infinite; }
    @keyframes shine { 0% { left: -120%; } 60% { left: 160%; } 100% { left: 160%; } }
    .btn-green { background: var(--green); color: #fff; }
    .btn-blue { background: var(--blue); color: #fff; }
    .btn-ghost { background: rgba(128,128,128,0.14); color: var(--text); }
    .input, .select { width: 100%; padding: 10px 12px; border-radius: 11px; border: 1px solid rgba(128,128,128,0.28); background: transparent; color: var(--text); font-size: 13px; margin-bottom: 10px; }
    .section { display: none; padding: 12px; animation: fadeIn .22s ease; }
    .section.active { display: block; }
    @keyframes fadeIn { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }
    .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
    .grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
    .pill { display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; }
    .pill-green { background: #DCFCE7; color: #166534; }
    .pill-blue { background: #DBEAFE; color: #1E40AF; }
    .pill-red { background: #FEE2E2; color: #991B1B; }
    .marquee { overflow: hidden; white-space: nowrap; border-radius: 12px; padding: 9px 12px; font-size: 12px; font-weight: 700; margin-bottom: 12px; }
    .marquee.scroll span { display: inline-block; padding-left: 100%; animation: scrollText 14s linear infinite; }
    @keyframes scrollText { 0% { transform: translateX(0); } 100% { transform: translateX(-100%); } }
    .bottom-nav { position: fixed; bottom: 0; left: 50%; transform: translateX(-50%); width: 100%; max-width: 460px; height: 66px; background: var(--card); border-top: 1px solid rgba(128,128,128,0.16); display: grid; grid-template-columns: repeat(5, 1fr); align-items: center; z-index: 30; }
    .nav-item { background: none; border: none; color: #737373; font-size: 11px; font-weight: 700; display: flex; flex-direction: column; align-items: center; gap: 2px; cursor: pointer; }
    .nav-item.active { color: var(--primary); }
    .nav-task-btn { width: 54px; height: 54px; border-radius: 50%; border: 3px solid var(--card); background: var(--primary); color: #fff; font-weight: 900; font-size: 12px; margin: -22px auto 0; display: flex; align-items: center; justify-content: center; box-shadow: 0 8px 18px rgba(0,0,0,0.22); cursor: pointer; }
    .modal-bg { position: fixed; inset: 0; background: rgba(0,0,0,0.68); display: none; align-items: center; justify-content: center; padding: 16px; z-index: 50; }
    .modal-bg.open { display: flex; }
    .modal-card { width: 100%; max-width: 400px; background: var(--card); color: var(--text); border-radius: 20px; padding: 20px; max-height: 86vh; overflow-y: auto; }
    .admin-wrap { max-width: 1040px; margin: 16px auto; padding: 0 14px 40px; display: none; }
    .admin-wrap.open { display: block; }
  </style>
</head>
<body>
  <div class="sim-banner">DEMO SIMULATION ONLY — Virtual points have no real-world monetary value. No real payments, UPI, or bank details.</div>

  <!-- AUTH SCREEN -->
  <div id="auth-view" style="min-height:100vh;background:url('{{ settings.auth_bg_url }}') center/cover no-repeat;position:relative;display:flex;align-items:center;justify-content:center;padding:18px;">
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,15,20,0.75),rgba(15,15,20,0.88));backdrop-filter:blur(4px);"></div>
    <div class="card" style="position:relative;z-index:2;width:100%;max-width:410px;padding:22px;">
      <img src="{{ settings.logo_url }}" onerror="this.src='{{ fallback }}'" alt="Logo" style="width:72px;height:72px;border-radius:50%;object-fit:cover;display:block;margin:0 auto 8px;border:3px solid var(--primary);" />
      <h1 style="text-align:center;font-size:20px;font-weight:900;">{{ settings.site_name }}</h1>
      <p id="auth-subtitle" style="text-align:center;font-size:12px;opacity:.75;margin:4px 0 14px;">Create your demo account</p>
      <div id="auth-err" class="pill pill-red" style="display:none;width:100%;border-radius:10px;padding:8px 10px;margin-bottom:10px;"></div>
      <form id="auth-form">
        <div id="reg-username-wrap"><input class="input" id="inp-username" placeholder="Username" /></div>
        <input class="input" id="inp-mobile" placeholder="Mobile number (unique)" required />
        <input class="input" type="password" id="inp-password" placeholder="Password (min 8 chars + 1 number)" required />
        <div id="reg-confirm-wrap"><input class="input" type="password" id="inp-confirm" placeholder="Confirm password" /></div>
        <div id="reg-ref-wrap"><input class="input" id="inp-ref" placeholder="Referral code (optional)" /></div>
        <label style="display:flex;align-items:center;gap:6px;font-size:12px;margin-bottom:12px;">
          <input type="checkbox" id="inp-remember" checked /> Remember me
        </label>
        <button type="submit" class="btn btn-primary" style="width:100%;" id="auth-submit">Register</button>
      </form>
      <div style="margin-top:12px;display:flex;justify-content:space-between;font-size:12px;">
        <button type="button" onclick="toggleAuthMode()" style="background:none;border:none;color:var(--primary);font-weight:700;cursor:pointer;" id="auth-toggle-btn">Already have an account? Login</button>
        <button type="button" onclick="openAdminLogin()" style="background:none;border:none;opacity:.7;font-weight:700;cursor:pointer;">Admin Login</button>
      </div>
    </div>
  </div>

  <!-- USER MOBILE APP -->
  <div class="mobile-shell" id="user-shell" style="display:none;">
    <!-- HOME -->
    <section id="sec-home" class="section active">
      <div class="card" style="padding:0;overflow:hidden;position:relative;">
        <img id="banner-img" src="{{ fallback }}" onerror="this.src='{{ fallback }}'" alt="Banner" style="width:100%;height:175px;object-fit:cover;display:block;" />
        <div id="banner-dots" style="position:absolute;bottom:8px;left:50%;transform:translateX(-50%);display:flex;gap:6px;"></div>
      </div>

      <div class="grid-3" style="margin-bottom:12px;">
        <div class="card" style="margin:0;text-align:center;cursor:pointer;" onclick="openModal('recharge-modal')">
          <div style="font-size:18px;font-weight:900;color:var(--green);">+PT</div>
          <div style="font-size:12px;font-weight:800;">Demo Recharge</div>
          <div style="font-size:10px;opacity:.65;">Demo data</div>
        </div>
        <div class="card" style="margin:0;text-align:center;cursor:pointer;" onclick="openModal('withdraw-modal')">
          <div style="font-size:18px;font-weight:900;color:var(--primary);">-PT</div>
          <div style="font-size:12px;font-weight:800;">Demo Withdrawal</div>
          <div style="font-size:10px;opacity:.65;">Demo data</div>
        </div>
        <div class="card" style="margin:0;text-align:center;cursor:pointer;" onclick="openModal('online-modal')">
          <div style="font-size:18px;font-weight:900;color:var(--blue);">1,240</div>
          <div style="font-size:12px;font-weight:800;">Online Users</div>
          <div style="font-size:10px;opacity:.65;">Demo count</div>
        </div>
      </div>

      <div id="ann-bar" class="marquee" style="background:{{ ann.bg_color }};color:{{ ann.text_color }};">
        <span>{{ ann.message }}</span>
      </div>

      <div class="grid-2" style="margin-bottom:12px;">
        <button type="button" class="btn btn-primary" id="tab-normal" onclick="setCategory('normal')">Normal Products</button>
        <button type="button" class="btn btn-ghost" id="tab-vip" onclick="setCategory('vip')">VIP Products</button>
      </div>

      <div id="product-list"></div>
    </section>

    <!-- INCOME -->
    <section id="sec-income" class="section">
      <div class="grid-2">
        <div class="card"><div style="font-size:11px;opacity:.7;">Total Virtual Income</div><div id="inc-total" style="font-size:20px;font-weight:900;color:var(--green);">0 pts</div></div>
        <div class="card"><div style="font-size:11px;opacity:.7;">Total Virtual Points Used</div><div id="inc-used" style="font-size:20px;font-weight:900;color:var(--primary);">0 pts</div></div>
      </div>
      <div class="grid-2">
        <div class="card"><div style="font-size:11px;opacity:.7;">Active / Completed</div><div id="inc-counts" style="font-size:15px;font-weight:800;">0 Active · 0 Done</div></div>
        <div class="card"><div style="font-size:11px;opacity:.7;">Pending / Lifetime</div><div id="inc-extra" style="font-size:15px;font-weight:800;">0 Pending · 0 pts</div></div>
      </div>
      <div class="card">
        <h3 style="font-size:15px;font-weight:800;margin-bottom:10px;">Product History (Demo Points)</h3>
        <div id="orders-list"></div>
      </div>
    </section>

    <!-- TASK -->
    <section id="sec-task" class="section">
      <div class="grid-2">
        <div class="card"><div style="font-size:11px;opacity:.7;">Tasks Completed</div><div id="task-done-count" style="font-size:20px;font-weight:900;color:var(--blue);">0</div></div>
        <div class="card"><div style="font-size:11px;opacity:.7;">Virtual Points Earned</div><div id="task-pts-count" style="font-size:20px;font-weight:900;color:var(--green);">0 pts</div></div>
      </div>
      <div id="tasks-list"></div>
    </section>

    <!-- REFER -->
    <section id="sec-refer" class="section">
      <div class="grid-3">
        <div class="card" style="margin:0;"><div style="font-size:10px;opacity:.7;">Total Referred</div><div id="ref-total" style="font-size:17px;font-weight:900;">0</div></div>
        <div class="card" style="margin:0;"><div style="font-size:10px;opacity:.7;">Successful</div><div id="ref-success" style="font-size:17px;font-weight:900;color:var(--green);">0</div></div>
        <div class="card" style="margin:0;"><div style="font-size:10px;opacity:.7;">Demo Rewards</div><div id="ref-rate" style="font-size:17px;font-weight:900;color:var(--blue);">{{ settings.referral_percent }}%</div></div>
      </div>
      <div class="card" style="margin-top:12px;">
        <div style="font-size:13px;font-weight:800;">Your Referral Code: <span id="ref-code-val" style="color:var(--primary);"></span></div>
        <div style="font-size:11px;opacity:.75;margin:4px 0 10px;">Milestone: Refer {{ settings.milestone_target }} users for {{ settings.milestone_bonus }} demo points.</div>
        <div class="grid-2">
          <button type="button" class="btn btn-primary" onclick="copyText(STATE.user.referral_code)">Copy Code</button>
          <button type="button" class="btn btn-blue" onclick="copyText(window.location.origin + '?ref=' + STATE.user.referral_code)">Copy Link</button>
        </div>
      </div>
      <div class="card"><h3 style="font-size:14px;font-weight:800;margin-bottom:8px;">Referral History</h3><div id="ref-list"></div></div>
    </section>

    <!-- PROFILE -->
    <section id="sec-profile" class="section">
      <div class="card" style="display:flex;align-items:center;gap:12px;">
        <img id="prof-avatar" src="{{ fallback }}" onerror="this.src='{{ fallback }}'" alt="Avatar" style="width:62px;height:62px;border-radius:50%;object-fit:cover;border:2px solid var(--primary);" />
        <div style="flex:1;">
          <div id="prof-name" style="font-size:16px;font-weight:900;"></div>
          <div id="prof-meta" style="font-size:11px;opacity:.75;"></div>
          <span class="pill pill-green" style="margin-top:4px;">Active · Demo</span>
        </div>
        <button type="button" class="btn btn-ghost" onclick="openModal('settings-modal')">⚙</button>
      </div>

      <div class="grid-2">
        <div class="card"><div style="font-size:11px;opacity:.7;">Available Virtual Points</div><div id="prof-avail" style="font-size:20px;font-weight:900;color:var(--primary);">0 pts</div></div>
        <div class="card"><div style="font-size:11px;opacity:.7;">Total Virtual Income</div><div id="prof-inc" style="font-size:20px;font-weight:900;color:var(--green);">0 pts</div></div>
      </div>

      <div class="grid-2" style="margin-bottom:12px;">
        <button type="button" class="btn btn-green" onclick="openModal('recharge-modal')">Demo Recharge</button>
        <button type="button" class="btn btn-primary" onclick="openModal('withdraw-modal')">Demo Withdrawal</button>
      </div>

      <div class="card">
        <div style="font-weight:800;font-size:14px;margin-bottom:8px;">More Sections</div>
        <button type="button" class="btn btn-ghost" style="width:100%;text-align:left;margin-bottom:8px;" onclick="openModal('history-modal')">1 & 2. Recharge & Withdrawal History</button>
        <button type="button" class="btn btn-ghost" style="width:100%;text-align:left;margin-bottom:8px;" onclick="openModal('support-modal')">3. Support & FAQ</button>
        <button type="button" class="btn btn-ghost" style="width:100%;text-align:left;margin-bottom:8px;" onclick="openModal('bonus-modal')">4. Daily Bonus ({{ settings.daily_bonus_points }} pts)</button>
        <button type="button" class="btn btn-ghost" style="width:100%;text-align:left;margin-bottom:8px;" onclick="openModal('gift-modal')">5. Gift Codes</button>
        <button type="button" id="btn-open-admin" class="btn btn-blue" style="width:100%;display:none;margin-bottom:8px;" onclick="showAdminPanel()">Open Admin Dashboard</button>
        <button type="button" class="btn btn-primary" style="width:100%;" onclick="logout()">Logout</button>
      </div>
    </section>

    <nav class="bottom-nav">
      <button type="button" class="nav-item active" id="nav-home" onclick="switchSec('home')"><span>⌂</span><span>Home</span></button>
      <button type="button" class="nav-item" id="nav-income" onclick="switchSec('income')"><span>◔</span><span>Income</span></button>
      <button type="button" class="nav-task-btn" onclick="switchSec('task')">TASK</button>
      <button type="button" class="nav-item" id="nav-refer" onclick="switchSec('refer')"><span>★</span><span>Refer</span></button>
      <button type="button" class="nav-item" id="nav-profile" onclick="switchSec('profile')"><span>◉</span><span>Profile</span></button>
    </nav>
  </div>

  <!-- ADMIN DASHBOARD -->
  <div class="admin-wrap" id="admin-view">
    <div class="card" style="display:flex;justify-content:space-between;align-items:center;">
      <h2 style="font-size:18px;font-weight:900;">Admin Dashboard (Demo Simulation)</h2>
      <button type="button" class="btn btn-ghost" onclick="exitAdminPanel()">Back to App</button>
    </div>
    <div class="grid-2">
      <div class="card">
        <h3 style="font-size:14px;font-weight:800;margin-bottom:8px;">Website & Theme Settings</h3>
        <input class="input" id="adm-name" value="{{ settings.site_name }}" placeholder="Site Name" />
        <input class="input" id="adm-logo" value="{{ settings.logo_url }}" placeholder="Logo Image URL" />
        <select class="select" id="adm-theme">
          {% for k in themes.keys() %}
          <option value="{{ k }}" {% if settings.theme_key == k %}selected{% endif %}>{{ k }}</option>
          {% endfor %}
        </select>
        <button type="button" class="btn btn-primary" onclick="saveAdminSettings()">Save Settings</button>
      </div>
      <div class="card">
        <h3 style="font-size:14px;font-weight:800;margin-bottom:8px;">Add / Update Demo Product</h3>
        <input class="input" id="adm-prod-name" placeholder="Product Name" />
        <input class="input" id="adm-prod-img" value="{{ image_urls.product_normal }}" placeholder="Product Image URL" />
        <select class="select" id="adm-prod-cat"><option value="normal">Normal</option><option value="vip">VIP</option></select>
        <div class="grid-2">
          <input class="input" type="number" id="adm-prod-price" placeholder="Price pts" value="600" />
          <input class="input" type="number" id="adm-prod-daily" placeholder="Daily pts" value="30" />
          <input class="input" type="number" id="adm-prod-total" placeholder="Total pts" value="150" />
          <input class="input" type="number" id="adm-prod-days" placeholder="Days" value="5" />
        </div>
        <button type="button" class="btn btn-green" onclick="saveAdminProduct()">Save Product</button>
      </div>
    </div>
    <div class="card">
      <h3 style="font-size:14px;font-weight:800;margin-bottom:8px;">Admin Activity Logs</h3>
      <div id="admin-logs" style="font-size:12px;"></div>
    </div>
  </div>

  <!-- MODALS -->
  <div class="modal-bg" id="welcome-modal">
    <div class="modal-card" style="text-align:center;">
      <img src="{{ settings.logo_url }}" onerror="this.src='{{ fallback }}'" style="width:68px;height:68px;border-radius:50%;object-fit:cover;margin:0 auto 8px;display:block;border:2px solid var(--primary);" />
      <h3 style="font-size:18px;font-weight:900;">{{ settings.welcome_title }}</h3>
      <p style="font-size:12px;opacity:.8;margin:6px 0 12px;">{{ settings.welcome_message }}</p>
      <div style="background:rgba(128,128,128,0.1);border-radius:12px;padding:10px;font-size:12px;text-align:left;margin-bottom:14px;">
        <div>• Min demo recharge: {{ settings.min_demo_recharge }} points</div>
        <div>• Min demo withdrawal: {{ settings.min_demo_withdrawal }} points</div>
      </div>
      <button type="button" class="btn btn-primary" style="width:100%;" onclick="closeWelcome()">Continue</button>
    </div>
  </div>

  <div class="modal-bg" id="recharge-modal">
    <div class="modal-card">
      <h3 style="font-size:16px;font-weight:900;margin-bottom:8px;">Demo Recharge (Virtual Points)</h3>
      <div class="grid-3" style="margin-bottom:10px;">
        <button type="button" class="btn btn-ghost" onclick="setAmt('rec-amt',200)">200</button>
        <button type="button" class="btn btn-ghost" onclick="setAmt('rec-amt',500)">500</button>
        <button type="button" class="btn btn-ghost" onclick="setAmt('rec-amt',1000)">1000</button>
      </div>
      <input class="input" type="number" id="rec-amt" placeholder="Min {{ settings.min_demo_recharge }} points" />
      <div class="grid-2"><button type="button" class="btn btn-green" onclick="submitDemoReq('recharge')">Demo Add Points</button><button type="button" class="btn btn-ghost" onclick="closeModal('recharge-modal')">Close</button></div>
    </div>
  </div>

  <div class="modal-bg" id="withdraw-modal">
    <div class="modal-card">
      <h3 style="font-size:16px;font-weight:900;margin-bottom:8px;">Demo Withdrawal Request</h3>
      <p style="font-size:11px;opacity:.75;margin-bottom:8px;">Minimum: {{ settings.min_demo_withdrawal }} demo points (simulation only).</p>
      <input class="input" type="number" id="wd-amt" placeholder="Enter demo points" />
      <div class="grid-2"><button type="button" class="btn btn-primary" onclick="submitDemoReq('withdraw')">Submit Request</button><button type="button" class="btn btn-ghost" onclick="closeModal('withdraw-modal')">Close</button></div>
    </div>
  </div>

  <div class="modal-bg" id="online-modal"><div class="modal-card"><h3 style="font-weight:900;margin-bottom:6px;">Online Demo Users</h3><p style="font-size:12px;margin-bottom:12px;">Simulated active count: 1,240 demo users online.</p><button type="button" class="btn btn-primary" style="width:100%;" onclick="closeModal('online-modal')">OK</button></div></div>
  <div class="modal-bg" id="bonus-modal"><div class="modal-card"><h3 style="font-weight:900;margin-bottom:6px;">Daily Demo Bonus</h3><p style="font-size:12px;margin-bottom:12px;">Claim {{ settings.daily_bonus_points }} virtual points once per day.</p><button type="button" class="btn btn-green" style="width:100%;margin-bottom:8px;" onclick="claimBonus()">Claim Today's Bonus</button><button type="button" class="btn btn-ghost" style="width:100%;" onclick="closeModal('bonus-modal')">Close</button></div></div>
  <div class="modal-bg" id="gift-modal"><div class="modal-card"><h3 style="font-weight:900;margin-bottom:8px;">Redeem Gift Code</h3><input class="input" id="gift-input" placeholder="Try DEMO100 or VIP250" /><button type="button" class="btn btn-primary" style="width:100%;margin-bottom:8px;" onclick="redeemGift()">Redeem</button><button type="button" class="btn btn-ghost" style="width:100%;" onclick="closeModal('gift-modal')">Close</button></div></div>
  <div class="modal-bg" id="history-modal"><div class="modal-card"><h3 style="font-weight:900;margin-bottom:8px;">Demo Request History</h3><div id="req-history-list" style="font-size:12px;margin-bottom:12px;"></div><button type="button" class="btn btn-ghost" style="width:100%;" onclick="closeModal('history-modal')">Close</button></div></div>
  <div class="modal-bg" id="support-modal"><div class="modal-card"><h3 style="font-weight:900;margin-bottom:8px;">Support & FAQ</h3><p style="font-size:12px;margin-bottom:10px;">All points are virtual demo points. No real money or payment collection is performed.</p><a class="btn btn-blue" style="display:block;text-align:center;text-decoration:none;margin-bottom:8px;" href="{{ settings.telegram_support_url }}" target="_blank">Telegram Support</a><button type="button" class="btn btn-ghost" style="width:100%;" onclick="closeModal('support-modal')">Close</button></div></div>
  <div class="modal-bg" id="settings-modal"><div class="modal-card"><h3 style="font-weight:900;margin-bottom:8px;">Profile Settings</h3><input class="input" id="set-username" placeholder="New username" /><input class="input" id="set-avatar" placeholder="Avatar image URL" /><button type="button" class="btn btn-primary" style="width:100%;margin-bottom:8px;" onclick="saveProfileSettings()">Save</button><button type="button" class="btn btn-ghost" style="width:100%;" onclick="closeModal('settings-modal')">Close</button></div></div>

  <script>
    const STATE = {
      user: {{ user | tojson | safe }},
      banners: {{ banners | tojson | safe }},
      products: {{ products | tojson | safe }},
      tasks: {{ tasks | tojson | safe }},
      logs: {{ logs | tojson | safe }},
      authMode: "register",
      category: "normal",
      bannerIndex: 0
    };

    function initApp() {
      renderBanner();
      renderProducts();
      renderTasks();
      renderLogs();
      setInterval(() => {
        if (STATE.banners.length > 1) {
          STATE.bannerIndex = (STATE.bannerIndex + 1) % STATE.banners.length;
          renderBanner();
        }
      }, 3500);
      if (STATE.user) enterUserApp(sessionStorage.getItem("welcome_shown") !== "1");
    }

    function toggleAuthMode() {
      STATE.authMode = STATE.authMode === "register" ? "login" : "register";
      const isReg = STATE.authMode === "register";
      document.getElementById("auth-subtitle").textContent = isReg ? "Create your demo account" : "Sign in to your account";
      document.getElementById("reg-username-wrap").style.display = isReg ? "block" : "none";
      document.getElementById("reg-confirm-wrap").style.display = isReg ? "block" : "none";
      document.getElementById("reg-ref-wrap").style.display = isReg ? "block" : "none";
      document.getElementById("auth-submit").textContent = isReg ? "Register" : "Login";
      document.getElementById("auth-toggle-btn").textContent = isReg ? "Already have an account? Login" : "Need an account? Register";
    }

    document.getElementById("auth-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const err = document.getElementById("auth-err");
      err.style.display = "none";
      const url = STATE.authMode === "register" ? "/api/register" : "/api/login";
      const res = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username: document.getElementById("inp-username").value,
          mobile_number: document.getElementById("inp-mobile").value,
          password: document.getElementById("inp-password").value,
          confirm_password: document.getElementById("inp-confirm").value,
          referral_code: document.getElementById("inp-ref").value,
          remember: document.getElementById("inp-remember").checked
        })
      });
      const data = await res.json();
      if (!data.ok) { err.textContent = data.error; err.style.display = "block"; return; }
      STATE.user = data.user;
      enterUserApp(true);
    });

    function openAdminLogin() {
      STATE.authMode = "login";
      toggleAuthMode();
      STATE.authMode = "login";
      document.getElementById("inp-mobile").value = "9999999999";
      document.getElementById("inp-mobile").focus();
    }

    function enterUserApp(showWelcome) {
      document.getElementById("auth-view").style.display = "none";
      document.getElementById("user-shell").style.display = "block";
      syncUser();
      if (showWelcome) openModal("welcome-modal");
    }

    function closeWelcome() {
      sessionStorage.setItem("welcome_shown", "1");
      closeModal("welcome-modal");
    }

    function switchSec(name) {
      document.querySelectorAll(".section").forEach((s) => s.classList.remove("active"));
      document.getElementById("sec-" + name).classList.add("active");
      document.querySelectorAll(".nav-item").forEach((b) => b.classList.remove("active"));
      const nav = document.getElementById("nav-" + name);
      if (nav) nav.classList.add("active");
    }

    function renderBanner() {
      if (!STATE.banners.length) return;
      const b = STATE.banners[STATE.bannerIndex % STATE.banners.length];
      document.getElementById("banner-img").src = b.image_url;
      document.getElementById("banner-dots").innerHTML = STATE.banners.map((_, i) =>
        `<span onclick="STATE.bannerIndex=${i};renderBanner()" style="width:8px;height:8px;border-radius:999px;background:${i === STATE.bannerIndex ? '#fff' : 'rgba(255,255,255,0.45)'};cursor:pointer;"></span>`
      ).join("");
    }

    function setCategory(cat) {
      STATE.category = cat;
      document.getElementById("tab-normal").className = "btn " + (cat === "normal" ? "btn-primary" : "btn-ghost");
      document.getElementById("tab-vip").className = "btn " + (cat === "vip" ? "btn-primary" : "btn-ghost");
      renderProducts();
    }

    function renderProducts() {
      const items = STATE.products.filter((p) => p.category === STATE.category && p.is_active);
      document.getElementById("product-list").innerHTML = items.map((p) => `
        <div class="card">
          <div style="display:flex;gap:12px;align-items:center;">
            <img src="${p.image_url}" onerror="this.src='{{ fallback }}'" style="width:96px;height:84px;border-radius:12px;object-fit:cover;" />
            <div style="flex:1;font-size:12px;">
              <div style="font-size:14px;font-weight:900;margin-bottom:4px;">${p.name}</div>
              <div>Product Price: <b>${p.price_points} points</b></div>
              <div>Daily Virtual Reward: <b>${p.daily_points} points</b></div>
              <div>Total Virtual Reward: <b>${p.total_points} points</b></div>
              <div>Duration: <b>${p.duration_days} Days</b></div>
            </div>
          </div>
          <button type="button" class="btn btn-primary" style="width:100%;margin-top:10px;" onclick="buyProduct(${p.id})">BUY NOW</button>
        </div>
      `).join("") || `<div class="card" style="text-align:center;">No demo products in this tab.</div>`;
    }

    async function buyProduct(id) {
      const res = await fetch("/api/products/buy/" + id, { method: "POST" });
      const data = await res.json();
      if (!data.ok) return alert(data.error);
      STATE.user = data.user;
      syncUser();
      alert("Demo product activated!");
    }

    function renderTasks() {
      document.getElementById("tasks-list").innerHTML = STATE.tasks.map((t) => {
        const sub = STATE.user?.submissions?.find((s) => s.task_id === t.id);
        const status = sub ? sub.status : "Available";
        return `
          <div class="card">
            <div style="display:flex;gap:10px;align-items:center;">
              <img src="${t.image_url}" onerror="this.src='{{ fallback }}'" style="width:64px;height:64px;border-radius:12px;object-fit:cover;" />
              <div style="flex:1;">
                <div style="font-weight:800;font-size:14px;">${t.title} <span class="pill pill-blue">${t.reward_points} pts</span></div>
                <div style="font-size:12px;opacity:.75;">${t.description}</div>
                <div style="font-size:11px;margin-top:3px;">Status: <b>${status}</b></div>
              </div>
            </div>
            <input class="input" id="task-note-${t.id}" placeholder="${t.requirement_text}" style="margin-top:8px;" />
            <button type="button" class="btn btn-primary" style="width:100%;" onclick="submitTask(${t.id})">Submit Task</button>
          </div>
        `;
      }).join("");
    }

    async function submitTask(id) {
      const note = document.getElementById("task-note-" + id).value;
      const res = await fetch("/api/tasks/submit/" + id, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ note })
      });
      const data = await res.json();
      if (!data.ok) return alert(data.error);
      STATE.user = data.user;
      syncUser();
      alert("Task submitted for demo review!");
    }

    function setAmt(id, v) { document.getElementById(id).value = v; }

    async function submitDemoReq(kind) {
      const amt = Number(document.getElementById(kind === "recharge" ? "rec-amt" : "wd-amt").value);
      const res = await fetch("/api/demo-request", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ kind, points_amount: amt })
      });
      const data = await res.json();
      if (!data.ok) return alert(data.error);
      STATE.user = data.user;
      closeModal(kind === "recharge" ? "recharge-modal" : "withdraw-modal");
      syncUser();
      alert("Demo request recorded!");
    }

    async function claimBonus() {
      const res = await fetch("/api/daily-bonus", { method: "POST" });
      const data = await res.json();
      if (!data.ok) return alert(data.error);
      STATE.user = data.user;
      closeModal("bonus-modal");
      syncUser();
      alert("Daily demo bonus claimed!");
    }

    async function redeemGift() {
      const code = document.getElementById("gift-input").value;
      const res = await fetch("/api/gift-code", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code })
      });
      const data = await res.json();
      if (!data.ok) return alert(data.error);
      STATE.user = data.user;
      closeModal("gift-modal");
      syncUser();
      alert("Gift code redeemed!");
    }

    async function saveProfileSettings() {
      const res = await fetch("/api/profile/update", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username: document.getElementById("set-username").value,
          avatar_url: document.getElementById("set-avatar").value
        })
      });
      const data = await res.json();
      if (data.ok) { STATE.user = data.user; closeModal("settings-modal"); syncUser(); }
    }

    function showAdminPanel() {
      if (!STATE.user?.is_admin) return alert("Admin only");
      document.getElementById("user-shell").style.display = "none";
      document.getElementById("admin-view").classList.add("open");
    }

    function exitAdminPanel() {
      document.getElementById("admin-view").classList.remove("open");
      document.getElementById("user-shell").style.display = "block";
    }

    async function saveAdminSettings() {
      await fetch("/api/admin/settings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          site_name: document.getElementById("adm-name").value,
          logo_url: document.getElementById("adm-logo").value,
          theme_key: document.getElementById("adm-theme").value
        })
      });
      window.location.reload();
    }

    async function saveAdminProduct() {
      await fetch("/api/admin/product", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: document.getElementById("adm-prod-name").value || "New Demo Pack",
          image_url: document.getElementById("adm-prod-img").value,
          category: document.getElementById("adm-prod-cat").value,
          price_points: Number(document.getElementById("adm-prod-price").value),
          daily_points: Number(document.getElementById("adm-prod-daily").value),
          total_points: Number(document.getElementById("adm-prod-total").value),
          duration_days: Number(document.getElementById("adm-prod-days").value)
        })
      });
      window.location.reload();
    }

    function renderLogs() {
      document.getElementById("admin-logs").innerHTML = STATE.logs.map((l) =>
        `<div style="padding:6px 0;border-bottom:1px solid rgba(128,128,128,0.15);"><b>${l.action}</b> — ${l.details}</div>`
      ).join("") || "No logs yet.";
    }

    function openModal(id) { document.getElementById(id).classList.add("open"); }
    function closeModal(id) { document.getElementById(id).classList.remove("open"); }
    function copyText(t) { navigator.clipboard?.writeText(t); alert("Copied: " + t); }

    async function logout() {
      await fetch("/api/logout", { method: "POST" });
      sessionStorage.removeItem("welcome_shown");
      window.location.reload();
    }

    function syncUser() {
      const u = STATE.user;
      if (!u) return;
      document.getElementById("inc-total").textContent = u.total_virtual_income + " pts";
      document.getElementById("inc-used").textContent = u.points_used + " pts";
      document.getElementById("inc-counts").textContent = `${u.active_count} Active · ${u.completed_count} Done`;
      document.getElementById("inc-extra").textContent = `${u.pending_count} Pending · ${u.total_virtual_income} pts`;

      document.getElementById("orders-list").innerHTML = u.orders.length ? u.orders.map((o) => `
        <div style="border-bottom:1px solid rgba(128,128,128,0.15);padding:8px 0;font-size:12px;">
          <div style="display:flex;justify-content:space-between;"><b>${o.product_name}</b><span class="pill pill-green">${o.status}</span></div>
          <div>Spent: ${o.points_spent} pts · Daily: ${o.daily_points} pts · Total: ${o.total_points} pts</div>
          <div>Days: ${o.completed_days}/${o.duration_days} completed (${o.remaining_days} left) · ${o.purchased_at}</div>
        </div>
      `).join("") : `<div style="text-align:center;padding:12px;font-size:12px;opacity:.75;">No demo products purchased yet.</div>`;

      const approvedTasks = u.submissions.filter((s) => s.status === "Approved").length;
      document.getElementById("task-done-count").textContent = u.submissions.length;
      document.getElementById("task-pts-count").textContent = u.total_virtual_income + " pts";
      renderTasks();

      document.getElementById("ref-total").textContent = u.referrals.length;
      document.getElementById("ref-success").textContent = u.referrals.length;
      document.getElementById("ref-code-val").textContent = u.referral_code;
      document.getElementById("ref-list").innerHTML = u.referrals.length ? u.referrals.map((r) => `<div style="font-size:12px;">${r.username} (UID ${r.uid}) — ${r.status}</div>`).join("") : `<div style="font-size:12px;opacity:.7;">No referrals yet.</div>`;

      document.getElementById("prof-avatar").src = u.avatar_url;
      document.getElementById("prof-name").textContent = u.username;
      document.getElementById("prof-meta").textContent = `UID: ${u.uid_code} · ${u.masked_mobile}`;
      document.getElementById("prof-avail").textContent = u.available_points + " pts";
      document.getElementById("prof-inc").textContent = u.total_virtual_income + " pts";
      document.getElementById("btn-open-admin").style.display = u.is_admin ? "block" : "none";

      document.getElementById("req-history-list").innerHTML = u.requests.length ? u.requests.map((r) =>
        `<div>${r.kind.toUpperCase()} · ${r.points_amount} pts · <b>${r.status}</b> (${r.created_at})</div>`
      ).join("") : "No demo requests yet.";
    }

    initApp();
  </script>
</body>
</html>
"""


@app.route("/")
def index():
    settings = SiteSettings.query.first()
    ann = Announcement.query.filter_by(is_active=True).first() or Announcement(message="Demo points only.")
    banners = Banner.query.filter_by(is_active=True).order_by(Banner.sort_order.asc()).all()
    products = Product.query.filter_by(is_active=True).order_by(Product.sort_order.asc()).all()
    tasks = TaskItem.query.filter_by(is_active=True).all()
    logs = AdminLog.query.order_by(AdminLog.created_at.desc()).limit(25).all()
    user = current_user()

    return render_template_string(
        HTML_TEMPLATE,
        settings=settings,
        theme=THEMES.get(settings.theme_key, THEMES["red_white"]),
        themes=THEMES,
        image_urls=IMAGE_URLS,
        fallback=IMAGE_URLS["fallback"],
        ann=ann,
        banners=[{"id": b.id, "title": b.title, "image_url": b.image_url, "link_url": b.link_url} for b in banners],
        products=[
            {
                "id": p.id,
                "category": p.category,
                "name": p.name,
                "image_url": p.image_url,
                "price_points": p.price_points,
                "daily_points": p.daily_points,
                "total_points": p.total_points,
                "duration_days": p.duration_days,
                "is_active": p.is_active,
            }
            for p in products
        ],
        tasks=[
            {
                "id": t.id,
                "title": t.title,
                "description": t.description,
                "requirement_text": t.requirement_text,
                "image_url": t.image_url,
                "reward_points": t.reward_points,
            }
            for t in tasks
        ],
        logs=[{"action": l.action, "details": l.details} for l in logs],
        user=serialize_user(user) if user else None,
    )


@app.post("/api/register")
def api_register():
    d = request.get_json(silent=True) or {}
    username = (str(d.get("username") or "DemoUser")).strip() or "DemoUser"
    mobile = re.sub(r"\D", "", str(d.get("mobile_number") or ""))
    pw = str(d.get("password") or "")
    cpw = str(d.get("confirm_password") or "")
    ref = (str(d.get("referral_code") or "")).strip().upper() or None

    if len(mobile) < 10:
        return jsonify({"ok": False, "error": "Enter a valid mobile number."}), 400
    if len(pw) < 8 or not re.search(r"\d", pw):
        return jsonify({"ok": False, "error": "Password must be at least 8 characters and include at least 1 number."}), 400
    if pw != cpw:
        return jsonify({"ok": False, "error": "Passwords do not match."}), 400
    if User.query.filter_by(mobile_number=mobile).first():
        return jsonify({"ok": False, "error": "Mobile number already registered."}), 409

    uid_code = str(random.randint(100000, 999999))
    u = User(
        uid_code=uid_code,
        username=username,
        mobile_number=mobile,
        password_hash=generate_password_hash(pw),
        referral_code=f"REF{uid_code}",
        referred_by=ref,
        available_points=500,
    )
    db.session.add(u)
    db.session.commit()
    session["user_id"] = u.id
    session.permanent = bool(d.get("remember", True))
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/login")
def api_login():
    d = request.get_json(silent=True) or {}
    mobile = re.sub(r"\D", "", str(d.get("mobile_number") or ""))
    pw = str(d.get("password") or "")
    u = User.query.filter_by(mobile_number=mobile).first()
    if not u or not check_password_hash(u.password_hash, pw):
        return jsonify({"ok": False, "error": "Invalid mobile number or password."}), 401
    if u.status != "active":
        return jsonify({"ok": False, "error": "Account suspended."}), 403
    session["user_id"] = u.id
    session.permanent = bool(d.get("remember", True))
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/logout")
def api_logout():
    session.pop("user_id", None)
    return jsonify({"ok": True})


@app.post("/api/products/buy/<int:pid>")
def api_buy_product(pid):
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    p = Product.query.get_or_404(pid)
    if u.available_points < p.price_points:
        return jsonify({"ok": False, "error": "Not enough demo points."}), 400
    u.available_points -= p.price_points
    u.points_used += p.price_points
    u.available_points += p.daily_points
    u.total_virtual_income += p.daily_points
    db.session.add(
        UserProduct(
            user_id=u.id,
            product_id=p.id,
            product_name=p.name,
            product_image=p.image_url,
            points_spent=p.price_points,
            daily_points=p.daily_points,
            total_points=p.total_points,
            duration_days=p.duration_days,
            completed_days=1,
            status="Active",
        )
    )
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/tasks/submit/<int:tid>")
def api_submit_task(tid):
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    t = TaskItem.query.get_or_404(tid)
    d = request.get_json(silent=True) or {}
    if TaskSubmission.query.filter_by(user_id=u.id, task_id=t.id).first():
        return jsonify({"ok": False, "error": "Task already submitted."}), 400
    db.session.add(TaskSubmission(task_id=t.id, user_id=u.id, note=(str(d.get("note") or "")).strip(), status="Approved"))
    u.available_points += t.reward_points
    u.total_virtual_income += t.reward_points
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/demo-request")
def api_demo_request():
    u = current_user()
    s = SiteSettings.query.first()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    d = request.get_json(silent=True) or {}
    kind = d.get("kind")
    pts = int(d.get("points_amount") or 0)
    if kind == "recharge":
        if pts < s.min_demo_recharge:
            return jsonify({"ok": False, "error": f"Minimum demo recharge is {s.min_demo_recharge} points."}), 400
        u.available_points += pts
        db.session.add(DemoRequest(user_id=u.id, kind="recharge", points_amount=pts, status="Approved"))
    elif kind == "withdraw":
        if pts < s.min_demo_withdrawal:
            return jsonify({"ok": False, "error": f"Minimum demo withdrawal is {s.min_demo_withdrawal} points."}), 400
        if u.available_points < pts:
            return jsonify({"ok": False, "error": "Insufficient demo points."}), 400
        u.available_points -= pts
        db.session.add(DemoRequest(user_id=u.id, kind="withdraw", points_amount=pts, status="Pending"))
    else:
        return jsonify({"ok": False, "error": "Invalid request."}), 400
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/daily-bonus")
def api_daily_bonus():
    u = current_user()
    s = SiteSettings.query.first()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    today = datetime.utcnow().strftime("%Y-%m-%d")
    if u.last_bonus_date == today:
        return jsonify({"ok": False, "error": "Already claimed today's demo bonus."}), 400
    u.last_bonus_date = today
    u.available_points += s.daily_bonus_points
    u.total_virtual_income += s.daily_bonus_points
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/gift-code")
def api_gift_code():
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    d = request.get_json(silent=True) or {}
    code = (str(d.get("code") or "")).strip().upper()
    gc = GiftCode.query.filter_by(code=code, is_active=True).first()
    if not gc or gc.used_count >= gc.max_uses:
        return jsonify({"ok": False, "error": "Invalid or expired demo gift code."}), 400
    if GiftRedemption.query.filter_by(user_id=u.id, gift_code_id=gc.id).first():
        return jsonify({"ok": False, "error": "Gift code already redeemed."}), 400
    gc.used_count += 1
    u.available_points += gc.reward_points
    u.total_virtual_income += gc.reward_points
    db.session.add(GiftRedemption(gift_code_id=gc.id, user_id=u.id, code=gc.code, points_awarded=gc.reward_points))
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/profile/update")
def api_profile_update():
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    d = request.get_json(silent=True) or {}
    if d.get("username"):
        u.username = str(d["username"]).strip()
    if d.get("avatar_url"):
        u.avatar_url = str(d["avatar_url"]).strip()
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/admin/settings")
def api_admin_settings():
    u = current_user()
    if not u or not u.is_admin:
        return jsonify({"ok": False, "error": "Admin only."}), 403
    d = request.get_json(silent=True) or {}
    s = SiteSettings.query.first()
    s.site_name = (str(d.get("site_name") or s.site_name)).strip()
    s.logo_url = (str(d.get("logo_url") or s.logo_url)).strip()
    if d.get("theme_key") in THEMES:
        s.theme_key = d["theme_key"]
    db.session.commit()
    log_admin("Settings Updated", f"Site: {s.site_name}, Theme: {s.theme_key}")
    return jsonify({"ok": True})


@app.post("/api/admin/product")
def api_admin_product():
    u = current_user()
    if not u or not u.is_admin:
        return jsonify({"ok": False, "error": "Admin only."}), 403
    d = request.get_json(silent=True) or {}
    p = Product(
        category="vip" if d.get("category") == "vip" else "normal",
        name=(str(d.get("name") or "Demo Pack")).strip(),
        image_url=(str(d.get("image_url") or IMAGE_URLS["product_normal"])).strip(),
        price_points=int(d.get("price_points") or 500),
        daily_points=int(d.get("daily_points") or 25),
        total_points=int(d.get("total_points") or 75),
        duration_days=int(d.get("duration_days") or 3),
    )
    db.session.add(p)
    db.session.commit()
    log_admin("Product Added", f"{p.name} ({p.price_points} pts)")
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
