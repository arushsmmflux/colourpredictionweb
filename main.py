import os
import re
import json
import random
from datetime import datetime, timedelta
from flask import Flask, render_template_string, request, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "crimson_atelier_kitkat_2026")
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=30)

if os.environ.get("VERCEL"):
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:////tmp/crimson_atelier_kitkat.db"
else:
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///crimson_atelier_kitkat.db")

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# =====================================================================
# EDITABLE IMAGE URL PLACEHOLDERS (REPLACE WITH YOUR HOSTED IMAGE URLS)
# =====================================================================
IMG = {
    "logo": "https://images.unsplash.com/photo-1606312619070-d48b4c652a52?auto=format&fit=crop&w=320&q=80",
    "auth_bg": "https://images.unsplash.com/photo-1549007994-cb92caebd54b?auto=format&fit=crop&w=1200&q=80",
    "banner_1": "https://images.unsplash.com/photo-1606312619070-d48b4c652a52?auto=format&fit=crop&w=1000&q=80",
    "banner_2": "https://images.unsplash.com/photo-1511381939415-e44015466834?auto=format&fit=crop&w=1000&q=80",
    "banner_3": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=1000&q=80",
    "banner_4": "https://images.unsplash.com/photo-1481391319762-47dff72954d9?auto=format&fit=crop&w=1000&q=80",
    "bonus_banner": "https://images.unsplash.com/photo-1513885535751-8b9238bd345a?auto=format&fit=crop&w=1000&q=80",
    "normal_plan_1": "https://images.unsplash.com/photo-1587241321921-91a834d6d191?auto=format&fit=crop&w=600&q=80",
    "normal_plan_2": "https://images.unsplash.com/photo-1558961363-fa8fdf82db35?auto=format&fit=crop&w=600&q=80",
    "normal_plan_3": "https://images.unsplash.com/photo-1563729784474-d77dbb933a9e?auto=format&fit=crop&w=600&q=80",
    "normal_plan_4": "https://images.unsplash.com/photo-1511381939415-e44015466834?auto=format&fit=crop&w=600&q=80",
    "normal_plan_5": "https://images.unsplash.com/photo-1606312619070-d48b4c652a52?auto=format&fit=crop&w=600&q=80",
    "vip_plan_1": "https://images.unsplash.com/photo-1549007994-cb92caebd54b?auto=format&fit=crop&w=600&q=80",
    "vip_plan_2": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=600&q=80",
    "vip_plan_3": "https://images.unsplash.com/photo-1481391319762-47dff72954d9?auto=format&fit=crop&w=600&q=80",
    "vip_plan_4": "https://images.unsplash.com/photo-1551024601-bec78aea704b?auto=format&fit=crop&w=600&q=80",
    "vip_plan_5": "https://images.unsplash.com/photo-1514517220017-88ce22ba362d?auto=format&fit=crop&w=600&q=80",
    "avatar": "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=240&q=80",
    "fallback": "https://images.unsplash.com/photo-1606312619070-d48b4c652a52?auto=format&fit=crop&w=600&q=80",
}

THEMES = {
    "red_white": {
        "label": "Red + White (Default)",
        "primary": "#C8102E",
        "primary_dark": "#8F071E",
        "primary_soft": "#FFE6EA",
        "bg": "#FFF6F7",
        "card": "#FFFFFF",
        "text": "#190609",
        "muted": "#6B5357",
        "border": "#F1CFD5",
        "nav_bg": "#FFFFFF",
    },
    "red_black": {
        "label": "Red + Black",
        "primary": "#E11D48",
        "primary_dark": "#9F1239",
        "primary_soft": "#2B1118",
        "bg": "#0D0B0E",
        "card": "#17141B",
        "text": "#FAF5F7",
        "muted": "#A999A0",
        "border": "#2E252B",
        "nav_bg": "#141117",
    },
    "purple_white": {
        "label": "Purple + White",
        "primary": "#6D28D9",
        "primary_dark": "#4C1D95",
        "primary_soft": "#EDE9FE",
        "bg": "#F6F4FF",
        "card": "#FFFFFF",
        "text": "#1A0B36",
        "muted": "#5E5278",
        "border": "#DDD6FE",
        "nav_bg": "#FFFFFF",
    },
    "purple_black": {
        "label": "Purple + Black",
        "primary": "#8B5CF6",
        "primary_dark": "#5B21B6",
        "primary_soft": "#221938",
        "bg": "#0E0C17",
        "card": "#181526",
        "text": "#F7F5FF",
        "muted": "#A39BC2",
        "border": "#2C2642",
        "nav_bg": "#151221",
    },
    "orange_white": {
        "label": "Orange + White",
        "primary": "#EA580C",
        "primary_dark": "#9A3412",
        "primary_soft": "#FFEDD5",
        "bg": "#FFF8F2",
        "card": "#FFFFFF",
        "text": "#220E04",
        "muted": "#725749",
        "border": "#FED7AA",
        "nav_bg": "#FFFFFF",
    },
    "blue_white": {
        "label": "Blue + White",
        "primary": "#1D4ED8",
        "primary_dark": "#1E3A8A",
        "primary_soft": "#DBEAFE",
        "bg": "#F2F7FF",
        "card": "#FFFFFF",
        "text": "#0A1730",
        "muted": "#516382",
        "border": "#BFDBFE",
        "nav_bg": "#FFFFFF",
    },
}


class SiteConfig(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    site_name = db.Column(db.String(100), default="Crimson Atelier")
    logo_url = db.Column(db.String(500), default=IMG["logo"])
    auth_bg_url = db.Column(db.String(500), default=IMG["auth_bg"])
    bonus_banner_url = db.Column(db.String(500), default=IMG["bonus_banner"])
    theme_key = db.Column(db.String(30), default="red_white")
    min_deposit = db.Column(db.Integer, default=200)
    min_withdrawal = db.Column(db.Integer, default=150)
    daily_bonus_amount = db.Column(db.Integer, default=10)
    referral_commission_pct = db.Column(db.Integer, default=30)
    referral_milestone_count = db.Column(db.Integer, default=5)
    referral_milestone_bonus = db.Column(db.Integer, default=1000)
    upi_id = db.Column(db.String(120), default="kitkatpay@upi")
    upi_payee_name = db.Column(db.String(120), default="Kit Kat")
    telegram_support_url = db.Column(db.String(300), default="https://t.me/crimson_support")
    gift_channel_url = db.Column(db.String(300), default="https://t.me/crimson_giftcodes")
    online_users_count = db.Column(db.Integer, default=1640)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    uid = db.Column(db.String(16), unique=True, nullable=False)
    username = db.Column(db.String(60), nullable=False)
    mobile = db.Column(db.String(20), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    avatar_url = db.Column(db.String(500), default=IMG["avatar"])
    vip_level = db.Column(db.String(20), default="VIP0")
    available_fund = db.Column(db.Integer, default=0)
    recharge_balance = db.Column(db.Integer, default=0)
    income_balance = db.Column(db.Integer, default=0)
    total_invested = db.Column(db.Integer, default=0)
    referral_code = db.Column(db.String(20), unique=True, nullable=False)
    invited_by = db.Column(db.String(20), nullable=True)
    saved_methods_json = db.Column(db.Text, default="[]")
    selected_method_id = db.Column(db.String(40), default="")
    last_bonus_date = db.Column(db.String(20), nullable=True)
    is_blocked = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Banner(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    image_url = db.Column(db.String(500), nullable=False)
    sort_order = db.Column(db.Integer, default=0)


class Announcement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(280), nullable=False)
    is_active = db.Column(db.Boolean, default=True)


class Plan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(20), default="normal")
    badge_limit = db.Column(db.String(40), default="Limit 0/10")
    title = db.Column(db.String(140), nullable=False)
    image_url = db.Column(db.String(500), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    daily_income = db.Column(db.Integer, nullable=False)
    total_income = db.Column(db.Integer, nullable=False)
    end_days = db.Column(db.Integer, default=3)


class UserOrder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    plan_id = db.Column(db.Integer, db.ForeignKey("plan.id"), nullable=False)
    plan_title = db.Column(db.String(140), nullable=False)
    plan_image = db.Column(db.String(500), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    daily_income = db.Column(db.Integer, nullable=False)
    total_income = db.Column(db.Integer, nullable=False)
    end_days = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(25), default="Active")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140), nullable=False)
    description = db.Column(db.String(240), nullable=False)
    action_link = db.Column(db.String(300), default="https://youtube.com")
    image_url = db.Column(db.String(500), default=IMG["normal_plan_1"])
    reward_amount = db.Column(db.Integer, nullable=False)
    is_active = db.Column(db.Boolean, default=True)


class TaskClaim(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    task_id = db.Column(db.Integer, db.ForeignKey("task.id"), nullable=False)
    proof = db.Column(db.String(220), default="Completed via URL")
    status = db.Column(db.String(25), default="Approved")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class RechargeOrder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    method = db.Column(db.String(40), default="UPI / QR")
    utr = db.Column(db.String(80), nullable=False)
    status = db.Column(db.String(25), default="Approved")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class WithdrawOrder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    payout_summary = db.Column(db.String(220), nullable=False)
    status = db.Column(db.String(25), default="Pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class BonusLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    claimed_at = db.Column(db.DateTime, default=datetime.utcnow)


class GiftCode(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(40), unique=True, nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    max_users = db.Column(db.Integer, default=20)
    used_users = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)


class GiftClaim(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    gift_id = db.Column(db.Integer, db.ForeignKey("gift_code.id"), nullable=False)
    code = db.Column(db.String(40), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


def seed_initial():
    db.create_all()
    cfg = SiteConfig.query.first()
    if not cfg:
        cfg = SiteConfig()
        db.session.add(cfg)
    else:
        cfg.upi_payee_name = "Kit Kat"

    if Banner.query.count() == 0:
        for i in range(1, 5):
            db.session.add(Banner(title=f"Spotlight {i}", image_url=IMG[f"banner_{i}"], sort_order=i))

    if Announcement.query.count() == 0:
        db.session.add(Announcement(text="Daily Check-In ₹10 Bonus • Pay to Kit Kat via QR or UPI App • 30% Referral Commission + ₹1000 Bonus on 5 Invites"))

    if Plan.query.count() == 0:
        normals = [
            ("Reserve Harvest Box", "Limit 0/10", IMG["normal_plan_1"], 300, 120, 360, 3),
            ("Cocoa Crisp Selection", "Limit 0/10", IMG["normal_plan_2"], 600, 250, 1250, 5),
            ("Velvet Truffle Pack", "Limit 0/8", IMG["normal_plan_3"], 1000, 420, 2940, 7),
            ("Roasted Praline Set", "Limit 0/8", IMG["normal_plan_4"], 1500, 580, 5800, 10),
            ("Grand Atelier Hamper", "Limit 0/5", IMG["normal_plan_5"], 2200, 820, 11480, 14),
        ]
        vips = [
            ("VIP Gold Vault I", "VIP 1", IMG["vip_plan_1"], 4500, 1400, 28000, 20),
            ("VIP Platinum Vault II", "VIP 2", IMG["vip_plan_2"], 7500, 2400, 60000, 25),
            ("VIP Diamond Vault III", "VIP 3", IMG["vip_plan_3"], 12000, 3900, 117000, 30),
            ("VIP Royal Vault IV", "VIP 4", IMG["vip_plan_4"], 18000, 5800, 203000, 35),
            ("VIP Sovereign Vault V", "VIP 5", IMG["vip_plan_5"], 25000, 8200, 328000, 40),
        ]
        for title, badge, pic, price, daily, tot, days in normals:
            db.session.add(Plan(category="normal", badge_limit=badge, title=title, image_url=pic, price=price, daily_income=daily, total_income=tot, end_days=days))
        for title, badge, pic, price, daily, tot, days in vips:
            db.session.add(Plan(category="vip", badge_limit=badge, title=title, image_url=pic, price=price, daily_income=daily, total_income=tot, end_days=days))

    if Task.query.count() == 0:
        db.session.add_all([
            Task(title="Visit Official YouTube Showcase", description="Open the showcase link to complete this daily reward task.", action_link="https://youtube.com", image_url=IMG["normal_plan_1"], reward_amount=25),
            Task(title="Open Official Telegram Channel", description="Visit our Telegram channel link and claim your instant task reward.", action_link="https://t.me", image_url=IMG["normal_plan_2"], reward_amount=30),
            Task(title="Explore Featured Member Guide", description="Open the featured guide URL to finish this task.", action_link="https://t.me", image_url=IMG["normal_plan_3"], reward_amount=40),
        ])

    if GiftCode.query.count() == 0:
        db.session.add(GiftCode(code="WELCOME50", amount=50, max_users=100))

    db.session.commit()


with app.app_context():
    seed_initial()


def mask_mobile(m: str) -> str:
    d = re.sub(r"\D", "", m or "")
    return f"{d[:3]}***{d[-4:]}" if len(d) >= 7 else d


def current_user():
    uid = session.get("user_id")
    return User.query.get(uid) if uid else None


def is_admin_logged():
    return bool(session.get("admin_auth"))


def get_user_methods(u: User):
    try:
        arr = json.loads(u.saved_methods_json or "[]")
        return arr if isinstance(arr, list) else []
    except Exception:
        return []


def serialize_user(u: User):
    orders = UserOrder.query.filter_by(user_id=u.id).order_by(UserOrder.created_at.desc()).all()
    claims = TaskClaim.query.filter_by(user_id=u.id).order_by(TaskClaim.created_at.desc()).all()
    recharges = RechargeOrder.query.filter_by(user_id=u.id).order_by(RechargeOrder.created_at.desc()).all()
    withdrawals = WithdrawOrder.query.filter_by(user_id=u.id).order_by(WithdrawOrder.created_at.desc()).all()
    bonuses = BonusLog.query.filter_by(user_id=u.id).order_by(BonusLog.claimed_at.desc()).all()
    gifts = GiftClaim.query.filter_by(user_id=u.id).order_by(GiftClaim.created_at.desc()).all()
    invited = User.query.filter_by(invited_by=u.referral_code).all()
    methods = get_user_methods(u)

    approved_task_earnings = sum(
        Task.query.get(c.task_id).reward_amount
        for c in claims
        if c.status == "Approved" and Task.query.get(c.task_id)
    )
    approved_tasks_count = sum(1 for c in claims if c.status == "Approved")
    completed_task_ids = [c.task_id for c in claims if c.status == "Approved"]

    return {
        "id": u.id,
        "uid": u.uid,
        "username": u.username,
        "mobile": u.mobile,
        "masked_mobile": mask_mobile(u.mobile),
        "avatar_url": u.avatar_url or IMG["avatar"],
        "vip_level": u.vip_level,
        "available_fund": u.available_fund,
        "recharge_balance": u.recharge_balance,
        "income_balance": u.income_balance,
        "total_invested": u.total_invested,
        "referral_code": u.referral_code,
        "payment_methods": methods,
        "selected_method_id": u.selected_method_id or (methods[0]["id"] if methods else ""),
        "last_bonus_date": u.last_bonus_date,
        "approved_tasks_count": approved_tasks_count,
        "approved_task_earnings": approved_task_earnings,
        "completed_task_ids": completed_task_ids,
        "refer_count": len(invited),
        "referrals": [{"username": x.username, "uid": x.uid, "mobile": mask_mobile(x.mobile)} for x in invited],
        "orders": [
            {
                "id": o.id,
                "plan_title": o.plan_title,
                "plan_image": o.plan_image,
                "price": o.price,
                "daily_income": o.daily_income,
                "total_income": o.total_income,
                "end_days": o.end_days,
                "status": o.status,
                "bought_at": o.created_at.strftime("%Y-%m-%d %H:%M"),
            }
            for o in orders
        ],
        "recharges": [{"id": r.id, "amount": r.amount, "method": r.method, "utr": r.utr, "status": r.status, "at": r.created_at.strftime("%Y-%m-%d %H:%M")} for r in recharges],
        "withdrawals": [{"id": w.id, "amount": w.amount, "method": w.payout_summary, "status": w.status, "at": w.created_at.strftime("%Y-%m-%d %H:%M")} for w in withdrawals],
        "bonuses": [{"id": b.id, "amount": b.amount, "at": b.claimed_at.strftime("%Y-%m-%d %H:%M")} for b in bonuses],
        "gifts": [{"id": g.id, "code": g.code, "amount": g.amount, "at": g.created_at.strftime("%Y-%m-%d %H:%M")} for g in gifts],
    }


HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{{ cfg.site_name }}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <style>
    :root {
      --primary: {{ th.primary }};
      --primary-dark: {{ th.primary_dark }};
      --primary-soft: {{ th.primary_soft }};
      --bg: {{ th.bg }};
      --card: {{ th.card }};
      --text: {{ th.text }};
      --muted: {{ th.muted }};
      --border: {{ th.border }};
      --nav-bg: {{ th.nav_bg }};
      --green: #15803D;
      --green-soft: #DCFCE7;
      --blue: #1D4ED8;
      --blue-soft: #DBEAFE;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: var(--bg);
      color: var(--text);
      font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
      min-height: 100vh;
      overflow-x: hidden;
      -webkit-font-smoothing: antialiased;
    }
    h1, h2, .brand-serif {
      font-family: 'Playfair Display', Georgia, serif;
      letter-spacing: -0.01em;
    }

    /* Top Toast Banners (Green = Claim / Red = Insufficient Balance) */
    .top-toast {
      position: fixed;
      top: 14px;
      left: 50%;
      transform: translateX(-50%) translateY(-150%);
      width: calc(100% - 28px);
      max-width: 412px;
      color: #FFFFFF;
      padding: 13px 16px;
      border-radius: 16px;
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 13px;
      font-weight: 700;
      z-index: 95;
      transition: transform 0.34s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .top-toast.green {
      background: linear-gradient(90deg, #15803D, #16A34A);
      box-shadow: 0 12px 28px rgba(21, 128, 61, 0.34);
    }
    .top-toast.red {
      background: linear-gradient(90deg, #B91C1C, #DC2626);
      box-shadow: 0 12px 28px rgba(185, 28, 28, 0.36);
    }
    .top-toast.show { transform: translateX(-50%) translateY(0); }

    .shell {
      max-width: 440px;
      margin: 0 auto;
      min-height: 100vh;
      background: var(--bg);
      padding-bottom: 96px;
      position: relative;
      box-shadow: 0 0 50px rgba(25, 6, 9, 0.09);
    }
    .page { display: none; padding: 14px; animation: fadeUp 0.24s cubic-bezier(0.22, 1, 0.36, 1); }
    .page.active { display: block; }
    @keyframes fadeUp { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }

    /* Top Red Bar on Homepage */
    .home-top-red-bar {
      background: linear-gradient(135deg, #D91434, #960820);
      color: #FFFFFF;
      border-radius: 18px;
      padding: 11px 14px;
      margin-bottom: 12px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      box-shadow: 0 10px 22px rgba(150, 8, 32, 0.24);
    }
    .home-user-meta { min-width: 0; flex: 1; }
    .home-user-name {
      font-size: 13px;
      font-weight: 800;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .home-user-bal {
      font-size: 12px;
      font-weight: 700;
      opacity: 0.95;
      margin-top: 2px;
    }
    .home-pfp {
      width: 40px;
      height: 40px;
      border-radius: 50%;
      object-fit: cover;
      border: 2px solid rgba(255, 255, 255, 0.9);
      flex-shrink: 0;
      cursor: pointer;
    }

    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 20px;
      padding: 15px;
      box-shadow: 0 8px 22px rgba(25, 6, 9, 0.05);
      margin-bottom: 12px;
    }

    .sub-topbar {
      display: flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 14px;
      padding: 4px 2px;
    }
    .back-btn {
      width: 38px;
      height: 38px;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: var(--card);
      color: var(--text);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      flex-shrink: 0;
    }

    .btn {
      border: none;
      border-radius: 14px;
      padding: 12px 16px;
      font-weight: 700;
      font-size: 13px;
      cursor: pointer;
      position: relative;
      overflow: hidden;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      text-decoration: none;
      transition: transform 0.14s ease, box-shadow 0.18s ease;
    }
    .btn:active { transform: scale(0.97); }
    .btn-red { background: linear-gradient(135deg, var(--primary), var(--primary-dark)); color: #FFFFFF; box-shadow: 0 8px 18px rgba(200, 16, 46, 0.25); }
    .btn-green { background: linear-gradient(135deg, #16A34A, #15803D); color: #FFFFFF; box-shadow: 0 8px 18px rgba(21, 128, 61, 0.24); }
    .btn-blue { background: linear-gradient(135deg, #2563EB, #1D4ED8); color: #FFFFFF; box-shadow: 0 8px 18px rgba(29, 78, 216, 0.24); }
    .btn-soft { background: var(--primary-soft); color: var(--primary); border: 1px solid var(--border); }
    .btn-red::after, .btn-green::after, .btn-blue::after {
      content: "";
      position: absolute;
      top: 0;
      left: -130%;
      width: 55%;
      height: 100%;
      background: linear-gradient(90deg, transparent, rgba(255,255,255,0.36), transparent);
      transform: skewX(-20deg);
      animation: sheenSweep 3.2s infinite;
    }
    @keyframes sheenSweep { 0% { left: -130%; } 55% { left: 170%; } 100% { left: 170%; } }

    .lbl { display: block; font-size: 12px; font-weight: 700; color: var(--muted); margin-bottom: 5px; }
    .inp, .sel {
      width: 100%;
      padding: 11px 13px;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--text);
      font-size: 13px;
      font-family: inherit;
      margin-bottom: 11px;
      outline: none;
    }
    .inp:focus, .sel:focus { border-color: var(--primary); box-shadow: 0 0 0 3px var(--primary-soft); }

    /* Auth Page */
    .auth-page {
      min-height: 100vh;
      background: url('{{ cfg.auth_bg_url }}') center/cover no-repeat;
      position: relative;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 18px;
    }
    .auth-scrim {
      position: absolute;
      inset: 0;
      background: linear-gradient(165deg, rgba(25, 6, 9, 0.8) 0%, rgba(143, 7, 30, 0.72) 52%, rgba(25, 6, 9, 0.88) 100%);
      backdrop-filter: blur(5px);
    }
    .auth-sheet {
      position: relative;
      z-index: 2;
      width: 100%;
      max-width: 410px;
      background: rgba(255, 255, 255, 0.97);
      color: #190609;
      border-radius: 26px;
      padding: 24px 20px;
      box-shadow: 0 24px 50px rgba(0, 0, 0, 0.36);
      animation: fadeUp 0.28s ease;
    }
    .auth-logo {
      width: 74px;
      height: 74px;
      border-radius: 50%;
      object-fit: cover;
      border: 3px solid #C8102E;
      display: block;
      margin: 0 auto 10px;
      box-shadow: 0 8px 20px rgba(200, 16, 46, 0.25);
    }
    .mode-switch {
      display: grid;
      grid-template-columns: 1fr 1fr;
      background: #FFF1F3;
      padding: 4px;
      border-radius: 14px;
      margin-bottom: 16px;
      border: 1px solid #F3D2D7;
    }
    .mode-tab {
      border: none;
      background: transparent;
      padding: 9px;
      border-radius: 11px;
      font-size: 12px;
      font-weight: 800;
      color: #6B5357;
      cursor: pointer;
    }
    .mode-tab.active { background: #C8102E; color: #FFFFFF; }

    /* Carousel & Premium Home Quick Actions */
    .hero-slider { position: relative; border-radius: 20px; overflow: hidden; height: 184px; border: 1px solid var(--border); background: var(--card); box-shadow: 0 10px 24px rgba(25, 6, 9, 0.07); }
    .hero-slider img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .slider-dots { position: absolute; bottom: 10px; left: 50%; transform: translateX(-50%); display: flex; gap: 6px; }
    .s-dot { width: 8px; height: 8px; border-radius: 999px; background: rgba(255,255,255,0.55); cursor: pointer; transition: width 0.2s ease; }
    .s-dot.active { width: 22px; background: #FFFFFF; }

    .grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 9px; margin: 12px 0; }
    .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }

    .premium-tile {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 13px 8px;
      text-align: center;
      cursor: pointer;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 7px;
      box-shadow: 0 8px 18px rgba(25, 6, 9, 0.05);
      transition: transform 0.16s ease, box-shadow 0.18s ease;
    }
    .premium-tile:hover { transform: translateY(-2px); box-shadow: 0 12px 22px rgba(25, 6, 9, 0.08); }
    .premium-tile:active { transform: scale(0.96); }
    .premium-icon-ring {
      width: 46px;
      height: 46px;
      border-radius: 15px;
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: inset 0 1px 0 rgba(255,255,255,0.75), 0 7px 14px rgba(0,0,0,0.07);
    }

    .ann-strip {
      background: var(--card);
      border: 1px solid var(--border);
      border-left: 4px solid var(--primary);
      border-radius: 14px;
      padding: 9px 12px;
      font-size: 12px;
      font-weight: 600;
      overflow: hidden;
      white-space: nowrap;
      margin-bottom: 12px;
    }
    .ann-strip span { display: inline-block; padding-left: 100%; animation: annScroll 17s linear infinite; }
    @keyframes annScroll { 0% { transform: translateX(0); } 100% { transform: translateX(-100%); } }

    .seg-tabs {
      display: grid;
      grid-template-columns: 1fr 1fr;
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 15px;
      padding: 4px;
      margin-bottom: 12px;
    }
    .seg-btn {
      border: none;
      background: transparent;
      padding: 10px;
      border-radius: 12px;
      font-size: 13px;
      font-weight: 800;
      color: var(--muted);
      cursor: pointer;
      transition: background 0.18s ease, color 0.18s ease;
    }
    .seg-btn.active { background: var(--primary); color: #FFFFFF; }

    .plan-item {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 20px;
      padding: 14px;
      margin-bottom: 12px;
      box-shadow: 0 8px 20px rgba(25, 6, 9, 0.05);
      transition: transform 0.18s ease;
    }
    .plan-item:hover { transform: translateY(-2px); }
    .plan-grid { display: grid; grid-template-columns: 118px 1fr; gap: 12px; align-items: center; }
    .plan-thumb { position: relative; border-radius: 14px; overflow: hidden; height: 104px; border: 1px solid var(--border); }
    .plan-thumb img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .plan-limit { position: absolute; top: 6px; left: 6px; background: rgba(25, 6, 9, 0.84); color: #FFFFFF; font-size: 10px; font-weight: 700; padding: 2px 7px; border-radius: 7px; }
    .metric-row { display: flex; justify-content: space-between; align-items: center; font-size: 12px; padding: 4.5px 0; border-bottom: 1px dashed var(--border); }
    .metric-row:last-child { border-bottom: none; }
    .metric-row span:first-child { color: var(--muted); font-weight: 600; }
    .metric-row span:last-child { font-weight: 800; color: var(--primary); }

    /* Non-Overlapping Section Headers */
    .hero-banner-top {
      background: linear-gradient(145deg, var(--primary), var(--primary-dark));
      color: #FFFFFF;
      padding: 20px 16px 24px;
      border-bottom-left-radius: 26px;
      border-bottom-right-radius: 26px;
      text-align: center;
      margin-bottom: 12px;
    }
    .stat-strip {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 14px 8px;
      margin: 0 14px 12px;
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      text-align: center;
      box-shadow: 0 8px 20px rgba(25, 6, 9, 0.05);
    }

    .prog-track {
      width: 100%;
      height: 10px;
      border-radius: 999px;
      background: var(--primary-soft);
      overflow: hidden;
      margin: 8px 0 6px;
    }
    .prog-fill {
      height: 100%;
      border-radius: 999px;
      background: linear-gradient(90deg, var(--primary), var(--primary-dark));
      transition: width 0.35s ease;
    }

    .menu-link {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 13px 6px;
      border-bottom: 1px solid var(--border);
      font-size: 13px;
      font-weight: 700;
      cursor: pointer;
    }
    .menu-link:last-child { border-bottom: none; }

    .pay-app-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 9px; margin-bottom: 12px; }
    .pay-app-btn {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 10px 12px;
      display: flex;
      align-items: center;
      gap: 10px;
      cursor: pointer;
      font-size: 12px;
      font-weight: 800;
      color: var(--text);
      box-shadow: 0 4px 12px rgba(25, 6, 9, 0.04);
      transition: transform 0.14s ease, border-color 0.14s ease;
    }
    .pay-app-btn:hover { border-color: var(--primary); }
    .pay-app-btn:active { transform: scale(0.97); }
    .pay-logo-chip {
      width: 32px;
      height: 32px;
      border-radius: 10px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      background: #FFFFFF;
      border: 1px solid #ECECEC;
      flex-shrink: 0;
    }

    .qr-timer-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: var(--primary-soft);
      color: var(--primary);
      font-size: 12px;
      font-weight: 800;
      padding: 5px 12px;
      border-radius: 999px;
      margin-bottom: 10px;
    }

    .saved-method-card {
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 11px 12px;
      margin-bottom: 8px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      cursor: pointer;
      background: var(--bg);
      transition: border-color 0.15s ease, background 0.15s ease;
    }
    .saved-method-card.selected {
      border-color: var(--primary);
      background: var(--primary-soft);
    }

    /* Polished Bottom Navigation Bar */
    .bottom-bar {
      position: fixed;
      bottom: 0;
      left: 50%;
      transform: translateX(-50%);
      width: 100%;
      max-width: 440px;
      height: 70px;
      background: var(--nav-bg);
      border-top: 1px solid var(--border);
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      align-items: center;
      z-index: 45;
      box-shadow: 0 -8px 24px rgba(25, 6, 9, 0.06);
    }
    .b-tab {
      background: none;
      border: none;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 3px;
      font-size: 10.5px;
      font-weight: 700;
      color: var(--muted);
      cursor: pointer;
      padding: 6px 0;
      transition: color 0.18s ease, transform 0.18s ease;
    }
    .b-tab .icon-pill {
      width: 36px;
      height: 27px;
      border-radius: 11px;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: background 0.18s ease, transform 0.18s ease;
    }
    .b-tab.active { color: var(--primary); }
    .b-tab.active .icon-pill { background: var(--primary-soft); transform: translateY(-1px); }

    .b-center-wrap { display: flex; justify-content: center; }
    .b-center {
      width: 60px;
      height: 60px;
      border-radius: 22px;
      border: 4px solid var(--nav-bg);
      background: linear-gradient(145deg, var(--primary), var(--primary-dark));
      color: #FFFFFF;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 1px;
      margin-top: -26px;
      box-shadow: 0 12px 24px rgba(200, 16, 46, 0.36);
      cursor: pointer;
      font-size: 10px;
      font-weight: 800;
      letter-spacing: 0.02em;
      transition: transform 0.16s ease;
    }
    .b-center:active { transform: scale(0.95); }

    /* Welcome & Admin Popups */
    .popup-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(15, 4, 6, 0.68);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 18px;
      z-index: 80;
    }
    .popup-backdrop.open { display: flex; }
    .popup-card {
      width: 100%;
      max-width: 370px;
      background: #FFFFFF;
      color: #190609;
      border-radius: 24px;
      padding: 22px 18px;
      text-align: center;
      box-shadow: 0 24px 48px rgba(0, 0, 0, 0.32);
      animation: fadeUp 0.22s ease;
    }

    .admin-wrap { max-width: 1080px; margin: 16px auto; padding: 0 14px 40px; display: none; }
    .admin-wrap.open { display: block; }
    .row-line { display: flex; justify-content: space-between; align-items: center; padding: 10px 4px; border-bottom: 1px solid var(--border); font-size: 12px; gap: 8px; }
  </style>
</head>
<body>

  <!-- TOP GREEN CLAIM TOAST -->
  <div id="toast-green" class="top-toast green">
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M20 6L9 17l-5-5"/></svg>
    <span id="toast-green-msg">₹10 claimed!</span>
  </div>

  <!-- TOP RED ALERT TOAST (INSUFFICIENT BALANCE ETC.) -->
  <div id="toast-red" class="top-toast red">
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
    <span id="toast-red-msg">Insufficient Balance</span>
  </div>

  <!-- SVG ICON LIBRARY -->
  <svg style="display:none;" aria-hidden="true">
    <symbol id="ico-home" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      <path d="M3 10.5L12 3l9 7.5V20a1.5 1.5 0 0 1-1.5 1.5H15v-6.5H9v6.5H4.5A1.5 1.5 0 0 1 3 20v-9.5z"/>
    </symbol>
    <symbol id="ico-income" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      <rect x="2" y="5" width="20" height="14" rx="2.5"/>
      <path d="M16 12h6v4h-6a2 2 0 0 1 0-4z"/>
      <circle cx="16" cy="14" r="0.8" fill="currentColor"/>
    </symbol>
    <symbol id="ico-task" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
      <path d="M9 11.5l2.5 2.5L21 4.5"/>
      <path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>
    </symbol>
    <symbol id="ico-refer" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      <circle cx="18" cy="5" r="2.8"/>
      <circle cx="6" cy="12" r="2.8"/>
      <circle cx="18" cy="19" r="2.8"/>
      <path d="M8.5 13.4l7 3.9"/>
      <path d="M15.5 6.6l-7 4"/>
    </symbol>
    <symbol id="ico-profile" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      <circle cx="12" cy="7.5" r="3.8"/>
      <path d="M4.5 20.5a7.5 7.5 0 0 1 15 0"/>
    </symbol>

    <!-- Distinct Premium Home Quick Action Icons -->
    <symbol id="ico-withdraw-distinct" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">
      <rect x="3" y="4" width="18" height="13" rx="3"/>
      <path d="M12 14V7"/>
      <path d="M9 10l3-3 3 3"/>
      <path d="M7 20h10"/>
    </symbol>
    <symbol id="ico-deposit-distinct" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">
      <rect x="3" y="4" width="18" height="13" rx="3"/>
      <path d="M12 7v7"/>
      <path d="M9 11l3 3 3-3"/>
      <path d="M7 20h10"/>
    </symbol>
    <symbol id="ico-online-distinct" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">
      <path d="M4 13a8 8 0 0 1 16 0"/>
      <rect x="2" y="13" width="4" height="6" rx="2"/>
      <rect x="18" y="13" width="4" height="6" rx="2"/>
      <path d="M18 19a4 4 0 0 1-4 2h-2"/>
    </symbol>

    <!-- Payment App Logos (PhonePe, Google Pay, Paytm, BHIM) -->
    <symbol id="logo-phonepe" viewBox="0 0 32 32">
      <rect width="32" height="32" rx="8" fill="#5F259F"/>
      <path d="M19.5 8h-3.8c-1.8 0-3.2 1.4-3.2 3.2V13h-1.8v2.6h1.8V24h3v-8.4h2.5l.6-2.6h-3.1v-1.6c0-.5.4-.9.9-.9h2.3V8z" fill="#FFFFFF"/>
    </symbol>
    <symbol id="logo-gpay" viewBox="0 0 32 32">
      <rect width="32" height="32" rx="8" fill="#FFFFFF"/>
      <path d="M23.6 16.2c0-.6-.1-1.2-.2-1.7H16v3.2h4.3c-.2 1-.7 1.8-1.6 2.4v2h2.6c1.5-1.4 2.3-3.4 2.3-5.1z" fill="#4285F4"/>
      <path d="M16 24c2.2 0 4-.7 5.3-2l-2.6-2c-.7.5-1.6.8-2.7.8-2.1 0-3.8-1.4-4.5-3.3H8.8v2.1C10.1 21.8 12.8 24 16 24z" fill="#34A853"/>
      <path d="M11.5 17.5c-.2-.5-.3-1-.3-1.5s.1-1 .3-1.5v-2.1H8.8C8.3 13.5 8 14.7 8 16s.3 2.5.8 3.6l2.7-2.1z" fill="#FBBC05"/>
      <path d="M16 11.2c1.2 0 2.3.4 3.1 1.2l2.3-2.3C20 8.8 18.2 8 16 8c-3.2 0-5.9 2.2-7.2 5.2l2.7 2.1c.7-1.9 2.4-3.3 4.5-3.3z" fill="#EA4335"/>
    </symbol>
    <symbol id="logo-paytm" viewBox="0 0 32 32">
      <rect width="32" height="32" rx="8" fill="#002970"/>
      <path d="M6 13h8.5c1.9 0 3.2 1.2 3.2 2.9 0 1.8-1.3 3-3.2 3H11v3.1H8.2V15.5h6.1c.6 0 1-.4 1-.9s-.4-.9-1-.9H6V13z" fill="#FFFFFF"/>
      <path d="M19.5 13h2.6v3.2h3.4v2.3h-3.4V22H19.5v-3.5h-1.8v-2.3h1.8V13z" fill="#00BAF2"/>
    </symbol>
    <symbol id="logo-bhim" viewBox="0 0 32 32">
      <rect width="32" height="32" rx="8" fill="#FFF7ED"/>
      <path d="M14 7l9 9-9 9V7z" fill="#FF7900"/>
      <path d="M10 9l7 7-7 7V9z" fill="#138808"/>
    </symbol>

    <symbol id="ico-back" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></symbol>
    <symbol id="ico-gear" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></symbol>
    <symbol id="ico-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 18 15 12 9 6"/></symbol>
  </svg>

  <!-- ADVANCED REGISTER / LOGIN PAGE -->
  <div id="auth-screen" class="auth-page">
    <div class="auth-scrim"></div>
    <div class="auth-sheet">
      <img src="{{ cfg.logo_url }}" onerror="this.src='{{ fallback }}'" class="auth-logo" alt="Logo" />
      <h1 style="text-align:center;font-size:22px;font-weight:800;">{{ cfg.site_name }}</h1>
      <p style="text-align:center;font-size:12px;color:#6B5357;margin:4px 0 14px;">Classic rewards &amp; member access</p>

      <div class="mode-switch">
        <button type="button" class="mode-tab active" id="tab-reg-mode" onclick="setAuthMode('register')">Register</button>
        <button type="button" class="mode-tab" id="tab-log-mode" onclick="setAuthMode('login')">Login</button>
      </div>

      <div id="auth-err" style="display:none;background:#FFE4E8;color:#9E0018;padding:10px 12px;border-radius:12px;font-size:12px;font-weight:700;margin-bottom:10px;"></div>

      <form id="auth-form">
        <label class="lbl">Mobile Number</label>
        <input class="inp" style="background:#FFF8F9;border-color:#F1CFD5;" id="a-mobile" placeholder="10-digit mobile number" required />

        <label class="lbl">Password</label>
        <input class="inp" style="background:#FFF8F9;border-color:#F1CFD5;" type="password" id="a-pass" placeholder="At least 8 characters &amp; 1 number" required />

        <div id="a-reg-fields">
          <label class="lbl">Confirm Password</label>
          <input class="inp" style="background:#FFF8F9;border-color:#F1CFD5;" type="password" id="a-cpass" placeholder="Re-enter password" />

          <label class="lbl">Referral Code (Optional)</label>
          <input class="inp" style="background:#FFF8F9;border-color:#F1CFD5;" id="a-ref" placeholder="Enter invite code if you have one" />
        </div>

        <label style="display:flex;align-items:center;gap:7px;font-size:12px;font-weight:600;color:#4B383C;margin-bottom:14px;">
          <input type="checkbox" id="a-rem" checked /> Keep me signed in
        </label>

        <button type="submit" class="btn btn-red" style="width:100%;" id="a-submit">Create Account</button>
      </form>

      <div style="margin-top:14px;text-align:center;">
        <button type="button" onclick="openAdminScreen()" style="background:none;border:none;font-size:11px;font-weight:700;color:#6B5357;cursor:pointer;text-decoration:underline;">Admin Sign In</button>
      </div>
    </div>
  </div>

  <!-- MAIN USER APP -->
  <div class="shell" id="main-shell" style="display:none;">

    <!-- 1. HOME -->
    <section id="page-home" class="page active">
      <div class="home-top-red-bar">
        <div class="home-user-meta">
          <div class="home-user-name" id="home-bar-name">Member</div>
          <div class="home-user-bal" id="home-bar-bal">Available Fund: ₹0</div>
        </div>
        <img id="home-bar-pfp" src="{{ fallback }}" onerror="this.src='{{ fallback }}'" class="home-pfp" onclick="goTab('profile')" alt="Profile" />
      </div>

      <div class="hero-slider" id="hero-slider"></div>

      <div class="grid-3">
        <div class="premium-tile" onclick="openSubpage('page-withdraw')">
          <div class="premium-icon-ring" style="background:linear-gradient(135deg,var(--primary-soft),#FFD2DA);color:var(--primary);">
            <svg width="22" height="22"><use href="#ico-withdraw-distinct"/></svg>
          </div>
          <span style="font-size:12px;font-weight:800;">Withdrawal</span>
        </div>
        <div class="premium-tile" onclick="openSubpage('page-recharge')">
          <div class="premium-icon-ring" style="background:linear-gradient(135deg,#DCFCE7,#BBF7D0);color:var(--green);">
            <svg width="22" height="22"><use href="#ico-deposit-distinct"/></svg>
          </div>
          <span style="font-size:12px;font-weight:800;">Deposit</span>
        </div>
        <div class="premium-tile" onclick="openSubpage('page-support')">
          <div class="premium-icon-ring" style="background:linear-gradient(135deg,#DBEAFE,#BFDBFE);color:var(--blue);">
            <svg width="22" height="22"><use href="#ico-online-distinct"/></svg>
          </div>
          <span style="font-size:12px;font-weight:800;">Online ({{ cfg.online_users_count }})</span>
        </div>
      </div>

      <div class="ann-strip"><span>{{ ann_text }}</span></div>

      <div class="seg-tabs">
        <button type="button" class="seg-btn active" id="seg-normal" onclick="selectPlanCat('normal')">Normal Product</button>
        <button type="button" class="seg-btn" id="seg-vip" onclick="selectPlanCat('vip')">VIP Product</button>
      </div>

      <div id="plans-list"></div>
    </section>

    <!-- 2. INCOME -->
    <section id="page-income" class="page" style="padding:0;">
      <div class="hero-banner-top">
        <h2 style="font-size:20px;font-weight:800;">Income &amp; Holdings</h2>
        <div style="margin-top:8px;font-size:12px;background:rgba(0,0,0,0.22);display:inline-block;padding:4px 12px;border-radius:999px;">
          Clock: <span id="inc-clock">00:00:00</span>
        </div>
      </div>
      <div class="grid-2" style="padding:0 14px;">
        <div class="card"><div style="font-size:11px;color:var(--muted);font-weight:700;">Total Income</div><div id="inc-total" style="font-size:21px;font-weight:800;color:var(--green);margin-top:2px;">₹0</div></div>
        <div class="card"><div style="font-size:11px;color:var(--muted);font-weight:700;">Total Investment</div><div id="inc-invest" style="font-size:21px;font-weight:800;color:var(--primary);margin-top:2px;">₹0</div></div>
      </div>
      <div class="card" style="margin:0 14px 14px;">
        <h3 style="font-size:15px;font-weight:800;margin-bottom:8px;">Purchased Plans</h3>
        <div id="inc-orders"></div>
      </div>
    </section>

    <!-- 3. TASK (SINGLE COMPLETE TASK BUTTON USING CONFIGURED URL ONLY) -->
    <section id="page-task" class="page">
      <div class="grid-2">
        <div class="card"><div style="font-size:11px;color:var(--muted);font-weight:700;">Task Completed</div><div id="t-done" style="font-size:21px;font-weight:800;color:var(--blue);margin-top:2px;">0</div></div>
        <div class="card"><div style="font-size:11px;color:var(--muted);font-weight:700;">Earning (₹)</div><div id="t-earn" style="font-size:21px;font-weight:800;color:var(--green);margin-top:2px;">₹0</div></div>
      </div>
      <div id="tasks-list"></div>
    </section>

    <!-- 4. REFER -->
    <section id="page-refer" class="page" style="padding:0;">
      <div class="hero-banner-top">
        <h2 style="font-size:20px;font-weight:800;">Refer &amp; Earn</h2>
        <div id="r-total-big" style="font-size:28px;font-weight:800;margin-top:6px;">0</div>
        <div style="font-size:12px;opacity:0.9;">Users Referred</div>
      </div>
      <div class="stat-strip">
        <div><div id="r-stat-cnt" style="font-size:16px;font-weight:800;">0</div><div style="font-size:11px;color:var(--muted);">Referred</div></div>
        <div><div style="font-size:16px;font-weight:800;color:var(--green);">{{ cfg.referral_commission_pct }}%</div><div style="font-size:11px;color:var(--muted);">Per Recharge</div></div>
        <div><div style="font-size:16px;font-weight:800;color:var(--primary);">₹{{ cfg.referral_milestone_bonus }}</div><div style="font-size:11px;color:var(--muted);">{{ cfg.referral_milestone_count }} Invites Bonus</div></div>
      </div>

      <div class="card" style="margin:0 14px 12px;">
        <div style="display:flex;justify-content:space-between;align-items:center;font-size:12px;font-weight:800;">
          <span>Milestone Reward Progress</span>
          <span style="color:var(--primary);" id="r-prog-label">0 / {{ cfg.referral_milestone_count }} Invites</span>
        </div>
        <div class="prog-track"><div class="prog-fill" id="r-prog-bar" style="width:0%;"></div></div>
        <div style="font-size:11px;color:var(--muted);">Earn {{ cfg.referral_commission_pct }}% on every referral recharge plus ₹{{ cfg.referral_milestone_bonus }} at {{ cfg.referral_milestone_count }} referrals.</div>
      </div>

      <div class="card" style="margin:0 14px 12px;">
        <div style="font-size:12px;color:var(--muted);font-weight:700;">Your Referral Code</div>
        <div id="r-code" style="font-size:17px;font-weight:800;color:var(--primary);margin:2px 0 6px;"></div>
        <div id="r-url" style="font-size:11px;color:var(--muted);word-break:break-all;margin-bottom:10px;"></div>
        <div class="grid-2">
          <button type="button" class="btn btn-red" onclick="copyInvite(false)">Copy Code</button>
          <button type="button" class="btn btn-blue" onclick="copyInvite(true)">Copy Link</button>
        </div>
      </div>

      <div class="card" style="margin:0 14px 14px;">
        <h3 style="font-size:14px;font-weight:800;margin-bottom:6px;">Referred Users</h3>
        <div id="r-list"></div>
      </div>
    </section>

    <!-- 5. PROFILE -->
    <section id="page-profile" class="page" style="padding:0;">
      <div class="hero-banner-top" style="position:relative;">
        <button type="button" onclick="openSubpage('page-settings')" aria-label="Settings" style="position:absolute;top:16px;right:14px;width:36px;height:36px;border-radius:12px;border:none;background:rgba(255,255,255,0.22);color:#fff;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;">
          <svg width="18" height="18"><use href="#ico-gear"/></svg>
        </button>
        <h2 style="font-size:20px;font-weight:800;">Profile</h2>
      </div>

      <div class="card" style="margin:0 14px 12px;display:flex;align-items:center;gap:12px;">
        <img id="p-avatar" src="{{ fallback }}" onerror="this.src='{{ fallback }}'" style="width:60px;height:60px;border-radius:50%;object-fit:cover;border:2px solid var(--primary);flex-shrink:0;" />
        <div>
          <div id="p-name" style="font-size:16px;font-weight:800;"></div>
          <div id="p-uid" style="font-size:11px;color:var(--muted);font-weight:600;"></div>
          <span style="display:inline-block;margin-top:5px;background:var(--primary-soft);color:var(--primary);font-size:11px;font-weight:800;padding:2px 9px;border-radius:999px;">Member Active</span>
        </div>
      </div>

      <div class="grid-2" style="padding:0 14px;">
        <div class="card"><div style="font-size:11px;color:var(--muted);font-weight:700;">Available Fund</div><div id="p-fund" style="font-size:21px;font-weight:800;color:var(--primary);margin-top:2px;">₹0</div></div>
        <div class="card"><div style="font-size:11px;color:var(--muted);font-weight:700;">Income</div><div id="p-inc" style="font-size:21px;font-weight:800;color:var(--green);margin-top:2px;">₹0</div></div>
      </div>

      <div class="grid-2" style="padding:0 14px;margin-bottom:12px;">
        <button type="button" class="btn btn-red" onclick="openSubpage('page-withdraw')">Withdrawal</button>
        <button type="button" class="btn btn-green" onclick="openSubpage('page-recharge')">Recharge</button>
      </div>

      <div class="card" style="margin:0 14px 14px;">
        <div class="menu-link" onclick="openSubpage('page-rec-history')"><span>Recharge History</span><svg width="16" height="16"><use href="#ico-chevron"/></svg></div>
        <div class="menu-link" onclick="openSubpage('page-wd-history')"><span>Withdrawal History</span><svg width="16" height="16"><use href="#ico-chevron"/></svg></div>
        <div class="menu-link" onclick="openSubpage('page-support')"><span>Support</span><svg width="16" height="16"><use href="#ico-chevron"/></svg></div>
        <div class="menu-link" onclick="openSubpage('page-bonus')"><span>Daily Bonus (₹{{ cfg.daily_bonus_amount }})</span><svg width="16" height="16"><use href="#ico-chevron"/></svg></div>
        <div class="menu-link" onclick="openSubpage('page-gift')"><span>Gift Codes</span><svg width="16" height="16"><use href="#ico-chevron"/></svg></div>
        <div class="menu-link" style="color:var(--primary);" onclick="logoutNow()"><span>Logout</span><svg width="16" height="16"><use href="#ico-chevron"/></svg></div>
      </div>
    </section>

    <!-- SEPARATE PAGE: RECHARGE (CLEAR UPI APP REDIRECT + SEPARATE QR CODE OPTION WITH 10-MIN TIMER) -->
    <section id="page-recharge" class="page">
      <div class="sub-topbar">
        <button type="button" class="back-btn" onclick="goTab('home')"><svg width="18" height="18"><use href="#ico-back"/></svg></button>
        <h2 style="font-size:19px;font-weight:800;">Recharge Fund</h2>
      </div>

      <div class="card" style="background:linear-gradient(135deg,var(--primary),var(--primary-dark));color:#fff;">
        <div style="font-size:12px;opacity:0.9;">Available Fund Balance</div>
        <div id="rec-page-bal" style="font-size:28px;font-weight:800;margin:4px 0;">₹0</div>
        <div style="font-size:12px;opacity:0.9;">Payee: <b>Kit Kat</b> · Min Deposit: ₹{{ cfg.min_deposit }}</div>
      </div>

      <div class="card">
        <label class="lbl">1. Choose Amount</label>
        <div class="grid-3" style="margin-bottom:10px;">
          <button type="button" class="btn btn-soft" onclick="setRechargeAmount(200)">₹200</button>
          <button type="button" class="btn btn-soft" onclick="setRechargeAmount(500)">₹500</button>
          <button type="button" class="btn btn-soft" onclick="setRechargeAmount(1000)">₹1,000</button>
        </div>

        <label class="lbl">Or Enter Custom Amount</label>
        <input class="inp" type="number" id="rec-amt-inp" placeholder="Minimum ₹{{ cfg.min_deposit }}" />

        <div style="border-top:1px dashed var(--border);padding-top:12px;margin-top:2px;">
          <label class="lbl">2. Pay Directly via UPI App (Instant Redirect)</label>
          <div class="pay-app-grid">
            <button type="button" class="pay-app-btn" onclick="launchUpiApp('PhonePe', 'phonepe')">
              <span class="pay-logo-chip"><svg width="24" height="24"><use href="#logo-phonepe"/></svg></span>
              <span>PhonePe</span>
            </button>
            <button type="button" class="pay-app-btn" onclick="launchUpiApp('Google Pay', 'gpay')">
              <span class="pay-logo-chip"><svg width="24" height="24"><use href="#logo-gpay"/></svg></span>
              <span>Google Pay</span>
            </button>
            <button type="button" class="pay-app-btn" onclick="launchUpiApp('Paytm', 'paytm')">
              <span class="pay-logo-chip"><svg width="24" height="24"><use href="#logo-paytm"/></svg></span>
              <span>Paytm</span>
            </button>
            <button type="button" class="pay-app-btn" onclick="launchUpiApp('BHIM UPI', 'bhim')">
              <span class="pay-logo-chip"><svg width="24" height="24"><use href="#logo-bhim"/></svg></span>
              <span>BHIM UPI</span>
            </button>
          </div>
        </div>

        <div style="border-top:1px dashed var(--border);padding-top:12px;margin-top:4px;">
          <label class="lbl">3. Or Add Fund by QR Code</label>
          <button type="button" class="btn btn-green" style="width:100%;" onclick="generateQrStep()">Add Fund by QR Code</button>
        </div>
      </div>

      <div id="qr-wait-card" class="card" style="display:none;text-align:center;">
        <div style="font-size:14px;font-weight:800;color:var(--primary);">Generating QR Code for Kit Kat...</div>
      </div>

      <div id="qr-ready-card" class="card" style="display:none;text-align:center;">
        <div class="qr-timer-pill">Valid for: <span id="qr-countdown">10:00</span></div>
        <div style="font-size:13px;font-weight:800;margin-bottom:2px;">Payee: Kit Kat</div>
        <div style="font-size:11px;color:var(--muted);margin-bottom:10px;">UPI ID: {{ cfg.upi_id }} · Amount: ₹<span id="qr-display-amt">0</span></div>

        <img id="qr-code-image" src="" alt="Payment QR" style="width:184px;height:184px;margin:0 auto 12px;display:block;border-radius:14px;border:1px solid var(--border);padding:8px;background:#fff;" />

        <button type="button" class="btn btn-soft" style="width:100%;margin-bottom:14px;" onclick="generateQrStep()">Generate Another QR Code</button>

        <label class="lbl" style="text-align:left;">Submit Your UTR Number After Payment</label>
        <input class="inp" id="rec-utr-inp" placeholder="Enter 12-digit UTR / Reference ID" />
        <button type="button" class="btn btn-green" style="width:100%;" onclick="submitPaymentUtr()">Submit Payment</button>
      </div>
    </section>

    <!-- SEPARATE PAGE: REFINED WITHDRAWAL -->
    <section id="page-withdraw" class="page">
      <div class="sub-topbar">
        <button type="button" class="back-btn" onclick="goTab('home')"><svg width="18" height="18"><use href="#ico-back"/></svg></button>
        <h2 style="font-size:19px;font-weight:800;">Withdrawal</h2>
      </div>

      <div class="card" style="background:linear-gradient(135deg,var(--primary),var(--primary-dark));color:#fff;">
        <div style="font-size:12px;opacity:0.9;">Available Income Balance</div>
        <div id="wd-page-inc" style="font-size:28px;font-weight:800;margin:4px 0;">₹0</div>
        <div style="font-size:12px;opacity:0.9;">Minimum Withdrawal: ₹{{ cfg.min_withdrawal }}</div>
      </div>

      <div class="card">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
          <h3 style="font-size:14px;font-weight:800;">Saved Payment Methods</h3>
          <span style="font-size:11px;color:var(--muted);font-weight:700;">Tap to select</span>
        </div>
        <div id="saved-methods-list"></div>
      </div>

      <div class="card">
        <h3 style="font-size:14px;font-weight:800;margin-bottom:8px;">Add New Payment Method</h3>
        <label class="lbl">Method Type</label>
        <select class="sel" id="pm-type" onchange="switchPayMethodInputs()">
          <option value="upi">UPI ID &amp; Holder Name</option>
          <option value="bank">Bank Account (IFSC, Account No, Holder Name)</option>
        </select>

        <div id="pm-upi-box">
          <label class="lbl">UPI ID</label>
          <input class="inp" id="pm-upi-id" placeholder="yourname@upi" />
          <label class="lbl">Account Holder Name</label>
          <input class="inp" id="pm-upi-name" placeholder="Full name as on UPI" />
        </div>

        <div id="pm-bank-box" style="display:none;">
          <label class="lbl">Account Holder Name</label>
          <input class="inp" id="pm-bank-name" placeholder="Account holder name" />
          <label class="lbl">Account Number</label>
          <input class="inp" id="pm-bank-acc" placeholder="Bank account number" />
          <label class="lbl">IFSC Code</label>
          <input class="inp" id="pm-bank-ifsc" placeholder="e.g. HDFC0001234" />
        </div>

        <button type="button" class="btn btn-soft" style="width:100%;" onclick="addPaymentMethod()">Save Payment Method</button>
      </div>

      <div class="card">
        <h3 style="font-size:14px;font-weight:800;margin-bottom:8px;">Request Payout</h3>
        <label class="lbl">Withdrawal Amount (₹)</label>
        <input class="inp" type="number" id="wd-amt-inp" placeholder="Minimum ₹{{ cfg.min_withdrawal }}" />
        <button type="button" class="btn btn-red" style="width:100%;" onclick="confirmWithdraw()">Withdraw Now</button>
      </div>
    </section>

    <!-- SEPARATE PAGE: DAILY BONUS -->
    <section id="page-bonus" class="page">
      <div class="sub-topbar">
        <button type="button" class="back-btn" onclick="goTab('profile')"><svg width="18" height="18"><use href="#ico-back"/></svg></button>
        <h2 style="font-size:19px;font-weight:800;">Daily Bonus</h2>
      </div>
      <div class="card" style="padding:0;overflow:hidden;">
        <img src="{{ cfg.bonus_banner_url }}" onerror="this.src='{{ fallback }}'" style="width:100%;height:155px;object-fit:cover;display:block;" />
        <div style="padding:15px;">
          <div style="font-size:16px;font-weight:800;">Daily Reward: ₹{{ cfg.daily_bonus_amount }}</div>
          <p style="font-size:12px;color:var(--muted);margin:4px 0 12px;">Claim your daily reward once every 24 hours.</p>
          <button type="button" class="btn btn-green" style="width:100%;" onclick="doDailyClaim()">Claim Today Bonus</button>
        </div>
      </div>
      <div class="card">
        <h3 style="font-size:14px;font-weight:800;margin-bottom:6px;">Claim History</h3>
        <div id="bonus-log-list"></div>
      </div>
    </section>

    <!-- SEPARATE PAGE: GIFT CODES -->
    <section id="page-gift" class="page">
      <div class="sub-topbar">
        <button type="button" class="back-btn" onclick="goTab('profile')"><svg width="18" height="18"><use href="#ico-back"/></svg></button>
        <h2 style="font-size:19px;font-weight:800;">Gift Codes</h2>
      </div>
      <div class="card">
        <label class="lbl">Enter Gift Code</label>
        <input class="inp" id="gift-code-field" placeholder="Enter gift code" />
        <button type="button" class="btn btn-red" style="width:100%;margin-bottom:10px;" onclick="doGiftClaim()">Submit Gift Code</button>
        <a class="btn btn-blue" style="width:100%;" href="{{ cfg.gift_channel_url }}" target="_blank">Join Gift Code Channel</a>
      </div>
      <div class="card">
        <h3 style="font-size:14px;font-weight:800;margin-bottom:6px;">Redeemed History</h3>
        <div id="gift-log-list"></div>
      </div>
    </section>

    <!-- SEPARATE PAGE: SUPPORT -->
    <section id="page-support" class="page">
      <div class="sub-topbar">
        <button type="button" class="back-btn" onclick="goTab('home')"><svg width="18" height="18"><use href="#ico-back"/></svg></button>
        <h2 style="font-size:19px;font-weight:800;">Support</h2>
      </div>
      <div class="card">
        <h3 style="font-size:16px;font-weight:800;margin-bottom:6px;">Need Assistance?</h3>
        <p style="font-size:13px;color:var(--muted);margin-bottom:14px;">Connect directly with our official Telegram chat support for recharge, withdrawal, or account help.</p>
        <a class="btn btn-blue" style="width:100%;" href="{{ cfg.telegram_support_url }}" target="_blank">Chat Support</a>
      </div>
    </section>

    <!-- SEPARATE PAGE: RECHARGE HISTORY -->
    <section id="page-rec-history" class="page">
      <div class="sub-topbar">
        <button type="button" class="back-btn" onclick="goTab('profile')"><svg width="18" height="18"><use href="#ico-back"/></svg></button>
        <h2 style="font-size:19px;font-weight:800;">Recharge History</h2>
      </div>
      <div class="card" id="rec-history-box"></div>
    </section>

    <!-- SEPARATE PAGE: WITHDRAWAL HISTORY -->
    <section id="page-wd-history" class="page">
      <div class="sub-topbar">
        <button type="button" class="back-btn" onclick="goTab('profile')"><svg width="18" height="18"><use href="#ico-back"/></svg></button>
        <h2 style="font-size:19px;font-weight:800;">Withdrawal History</h2>
      </div>
      <div class="card" id="wd-history-box"></div>
    </section>

    <!-- SEPARATE PAGE: ACCOUNT SETTINGS -->
    <section id="page-settings" class="page">
      <div class="sub-topbar">
        <button type="button" class="back-btn" onclick="goTab('profile')"><svg width="18" height="18"><use href="#ico-back"/></svg></button>
        <h2 style="font-size:19px;font-weight:800;">Account Settings</h2>
      </div>

      <div class="card">
        <h3 style="font-size:15px;font-weight:800;margin-bottom:10px;">Profile Details</h3>
        <label class="lbl">Display Username</label>
        <input class="inp" id="cfg-username" placeholder="Your display name" />
        <button type="button" class="btn btn-red" style="width:100%;" onclick="saveUsernameOnly()">Save Profile Name</button>
      </div>

      <div class="card">
        <h3 style="font-size:15px;font-weight:800;margin-bottom:4px;">Change Password</h3>
        <p style="font-size:11px;color:var(--muted);margin-bottom:10px;">Enter your current old password first, then set your new password (min 8 chars + 1 number).</p>
        <label class="lbl">Old Password</label>
        <input class="inp" type="password" id="cfg-old-pass" placeholder="Enter current password" />
        <label class="lbl">New Password</label>
        <input class="inp" type="password" id="cfg-new-pass" placeholder="Enter new password" />
        <button type="button" class="btn btn-blue" style="width:100%;" onclick="changePasswordFlow()">Update Password</button>
      </div>
    </section>

    <!-- POLISHED 5-SECTION BOTTOM BAR -->
    <nav class="bottom-bar">
      <button type="button" class="b-tab active" id="tab-home" onclick="goTab('home')">
        <span class="icon-pill"><svg width="19" height="19"><use href="#ico-home"/></svg></span>
        <span>Home</span>
      </button>
      <button type="button" class="b-tab" id="tab-income" onclick="goTab('income')">
        <span class="icon-pill"><svg width="19" height="19"><use href="#ico-income"/></svg></span>
        <span>Income</span>
      </button>
      <div class="b-center-wrap">
        <button type="button" class="b-center" onclick="goTab('task')">
          <svg width="21" height="21"><use href="#ico-task"/></svg>
          <span>Task</span>
        </button>
      </div>
      <button type="button" class="b-tab" id="tab-refer" onclick="goTab('refer')">
        <span class="icon-pill"><svg width="19" height="19"><use href="#ico-refer"/></svg></span>
        <span>Refer</span>
      </button>
      <button type="button" class="b-tab" id="tab-profile" onclick="goTab('profile')">
        <span class="icon-pill"><svg width="19" height="19"><use href="#ico-profile"/></svg></span>
        <span>Profile</span>
      </button>
    </nav>
  </div>

  <!-- WELCOME POPUP (SHOWN ON EVERY WEB ENTRY WHEN LOGGED IN) -->
  <div class="popup-backdrop" id="welcome-popup">
    <div class="popup-card">
      <img src="{{ cfg.logo_url }}" onerror="this.src='{{ fallback }}'" class="auth-logo" alt="Logo" />
      <div style="font-size:12px;color:#6B5357;font-weight:600;">Welcome to</div>
      <div style="font-size:22px;font-weight:800;color:#C8102E;margin-top:2px;">{{ cfg.site_name }}</div>
      <div style="background:#FFF2F4;border:1px solid #F3D2D7;border-radius:16px;padding:13px;margin:14px 0 18px;text-align:left;font-size:13px;line-height:1.75;">
        <div>• Minimum Deposit Amount: <b>₹{{ cfg.min_deposit }}</b></div>
        <div>• Minimum Withdrawal Amount: <b>₹{{ cfg.min_withdrawal }}</b></div>
      </div>
      <button type="button" class="btn btn-red" style="width:100%;" onclick="dismissWelcome()">Continue</button>
    </div>
  </div>

  <!-- ADMIN LOGIN POPUP -->
  <div class="popup-backdrop" id="admin-auth-popup">
    <div class="popup-card" style="text-align:left;">
      <h3 style="font-size:18px;font-weight:800;margin-bottom:10px;">Admin Sign In</h3>
      <label class="lbl">Admin ID</label>
      <input class="inp" id="adm-login-id" placeholder="Enter Admin ID" />
      <label class="lbl">Password</label>
      <input class="inp" type="password" id="adm-login-pw" placeholder="Enter Admin Password" />
      <div class="grid-2">
        <button type="button" class="btn btn-red" onclick="submitAdminLogin()">Sign In</button>
        <button type="button" class="btn btn-soft" onclick="closePopup('admin-auth-popup')">Cancel</button>
      </div>
    </div>
  </div>

  <!-- ADMIN FULL PANEL -->
  <div class="admin-wrap" id="admin-panel">
    <div class="card" style="display:flex;justify-content:space-between;align-items:center;">
      <h2 style="font-size:20px;font-weight:800;color:var(--primary);">Admin Panel — Live Control</h2>
      <button type="button" class="btn btn-soft" onclick="closeAdminPanel()">Back</button>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3 style="font-size:15px;font-weight:800;margin-bottom:10px;">Theme, Site &amp; Payment Settings</h3>
        <label class="lbl">Website Name</label>
        <input class="inp" id="ad-site-name" value="{{ cfg.site_name }}" />
        <label class="lbl">Logo Image URL</label>
        <input class="inp" id="ad-logo-url" value="{{ cfg.logo_url }}" />
        <label class="lbl">Theme</label>
        <select class="sel" id="ad-theme-key">
          {% for k, v in themes.items() %}
          <option value="{{ k }}" {% if cfg.theme_key == k %}selected{% endif %}>{{ v.label }}</option>
          {% endfor %}
        </select>
        <label class="lbl">UPI ID &amp; Payee Name</label>
        <div class="grid-2">
          <input class="inp" id="ad-upi-id" value="{{ cfg.upi_id }}" />
          <input class="inp" id="ad-upi-name" value="Kit Kat" />
        </div>
        <label class="lbl">Min Deposit &amp; Min Withdrawal</label>
        <div class="grid-2">
          <input class="inp" type="number" id="ad-min-dep" value="{{ cfg.min_deposit }}" />
          <input class="inp" type="number" id="ad-min-wd" value="{{ cfg.min_withdrawal }}" />
        </div>
        <label class="lbl">Telegram Support &amp; Gift Channel URLs</label>
        <input class="inp" id="ad-tg-sup" value="{{ cfg.telegram_support_url }}" />
        <input class="inp" id="ad-tg-gift" value="{{ cfg.gift_channel_url }}" />
        <button type="button" class="btn btn-red" style="width:100%;" onclick="adminSaveAll()">Apply Changes Live</button>
      </div>

      <div class="card">
        <h3 style="font-size:15px;font-weight:800;margin-bottom:10px;">Add Plan, Task &amp; Gift Code</h3>
        <input class="inp" id="ad-p-title" placeholder="Plan Name" />
        <input class="inp" id="ad-p-img" value="{{ img.normal_plan_1 }}" placeholder="Plan Image URL" />
        <select class="sel" id="ad-p-cat"><option value="normal">Normal Product</option><option value="vip">VIP Product</option></select>
        <div class="grid-2">
          <input class="inp" type="number" id="ad-p-price" value="500" placeholder="Price" />
          <input class="inp" type="number" id="ad-p-daily" value="200" placeholder="Per day income" />
          <input class="inp" type="number" id="ad-p-total" value="600" placeholder="Total" />
          <input class="inp" type="number" id="ad-p-days" value="3" placeholder="End day" />
        </div>
        <button type="button" class="btn btn-green" style="width:100%;margin-bottom:14px;" onclick="adminCreatePlan()">Add Plan</button>

        <div class="grid-2">
          <input class="inp" id="ad-g-code" placeholder="Gift Code" />
          <input class="inp" type="number" id="ad-g-amt" value="50" placeholder="Amount ₹" />
        </div>
        <button type="button" class="btn btn-blue" style="width:100%;margin-bottom:14px;" onclick="adminCreateGift()">Generate Gift Code</button>

        <input class="inp" id="ad-t-title" placeholder="New Task Title" />
        <div class="grid-2">
          <input class="inp" id="ad-t-link" value="https://youtube.com" placeholder="Task URL" />
          <input class="inp" type="number" id="ad-t-rew" value="25" placeholder="Reward ₹" />
        </div>
        <button type="button" class="btn btn-red" style="width:100%;" onclick="adminCreateTask()">Add Task</button>
      </div>
    </div>

    <div class="grid-2">
      <div class="card"><h3 style="font-size:14px;font-weight:800;margin-bottom:8px;">Withdrawal Requests</h3><div id="ad-wd-rows"></div></div>
      <div class="card"><h3 style="font-size:14px;font-weight:800;margin-bottom:8px;">Registered Users</h3><div id="ad-user-rows"></div></div>
    </div>
  </div>

  <script>
    const APP = {
      user: {{ user | tojson | safe }},
      banners: {{ banners | tojson | safe }},
      plans: {{ plans | tojson | safe }},
      tasks: {{ tasks | tojson | safe }},
      upiId: {{ cfg.upi_id | tojson | safe }},
      upiName: "Kit Kat",
      minDep: {{ cfg.min_deposit }},
      minWd: {{ cfg.min_withdrawal }},
      milestoneTarget: {{ cfg.referral_milestone_count }},
      authMode: "register",
      planCat: "normal",
      slideIdx: 0,
      qrTimerInterval: null,
      qrSecondsLeft: 600
    };

    function showGreenToast(msg) {
      const el = document.getElementById("toast-green");
      document.getElementById("toast-green-msg").textContent = msg;
      el.classList.add("show");
      setTimeout(() => el.classList.remove("show"), 3200);
    }

    function showRedToast(msg) {
      const el = document.getElementById("toast-red");
      document.getElementById("toast-red-msg").textContent = msg;
      el.classList.add("show");
      setTimeout(() => el.classList.remove("show"), 3200);
    }

    function init() {
      renderSlider();
      renderPlans();
      renderTasks();
      setInterval(() => {
        if (APP.banners.length > 1) {
          APP.slideIdx = (APP.slideIdx + 1) % APP.banners.length;
          renderSlider();
        }
      }, 3400);
      setInterval(() => {
        const c = document.getElementById("inc-clock");
        if (c) c.textContent = new Date().toTimeString().slice(0, 8);
      }, 1000);
      if (APP.user) {
        openMainShell(true);
      }
    }

    function setAuthMode(mode) {
      APP.authMode = mode;
      const isReg = mode === "register";
      document.getElementById("tab-reg-mode").classList.toggle("active", isReg);
      document.getElementById("tab-log-mode").classList.toggle("active", !isReg);
      document.getElementById("a-reg-fields").style.display = isReg ? "block" : "none";
      document.getElementById("a-submit").textContent = isReg ? "Create Account" : "Sign In";
    }

    document.getElementById("auth-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const err = document.getElementById("auth-err");
      err.style.display = "none";
      const url = APP.authMode === "register" ? "/api/register" : "/api/login";
      const res = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          mobile: document.getElementById("a-mobile").value,
          password: document.getElementById("a-pass").value,
          confirm_password: document.getElementById("a-cpass").value,
          referral_code: document.getElementById("a-ref").value,
          remember: document.getElementById("a-rem").checked
        })
      });
      const data = await res.json();
      if (!data.ok) {
        err.textContent = data.error;
        err.style.display = "block";
        return;
      }
      APP.user = data.user;
      openMainShell(true);
    });

    function openMainShell(showWelcome) {
      document.getElementById("auth-screen").style.display = "none";
      document.getElementById("admin-panel").classList.remove("open");
      document.getElementById("main-shell").style.display = "block";
      goTab("home");
      syncUI();
      if (showWelcome) {
        document.getElementById("welcome-popup").classList.add("open");
      }
    }

    function dismissWelcome() {
      document.getElementById("welcome-popup").classList.remove("open");
    }

    function goTab(tabName) {
      document.querySelectorAll(".page").forEach((p) => p.classList.remove("active"));
      document.getElementById("page-" + tabName).classList.add("active");
      document.querySelectorAll(".b-tab").forEach((b) => b.classList.remove("active"));
      const activeNav = document.getElementById("tab-" + tabName);
      if (activeNav) activeNav.classList.add("active");
    }

    function openSubpage(pageId) {
      if (pageId === "page-recharge") {
        setRechargeAmount(APP.minDep);
        document.getElementById("qr-wait-card").style.display = "none";
        document.getElementById("qr-ready-card").style.display = "none";
      }
      if (pageId === "page-withdraw") {
        switchPayMethodInputs();
      }
      document.querySelectorAll(".page").forEach((p) => p.classList.remove("active"));
      document.getElementById(pageId).classList.add("active");
    }

    function renderSlider() {
      if (!APP.banners.length) return;
      const b = APP.banners[APP.slideIdx % APP.banners.length];
      document.getElementById("hero-slider").innerHTML = `
        <img src="${b.image_url}" onerror="this.src='{{ fallback }}'" alt="${b.title}" />
        <div class="slider-dots">
          ${APP.banners.map((_, i) => `<span class="s-dot ${i === APP.slideIdx ? 'active' : ''}" onclick="APP.slideIdx=${i};renderSlider()"></span>`).join("")}
        </div>
      `;
    }

    function selectPlanCat(cat) {
      APP.planCat = cat;
      document.getElementById("seg-normal").classList.toggle("active", cat === "normal");
      document.getElementById("seg-vip").classList.toggle("active", cat === "vip");
      renderPlans();
    }

    function renderPlans() {
      const items = APP.plans.filter((p) => p.category === APP.planCat);
      document.getElementById("plans-list").innerHTML = items.map((p) => `
        <div class="plan-item">
          <div style="font-size:15px;font-weight:800;margin-bottom:9px;">${p.title}</div>
          <div class="plan-grid">
            <div class="plan-thumb">
              <img src="${p.image_url}" onerror="this.src='{{ fallback }}'" alt="${p.title}" />
              <span class="plan-limit">${p.badge_limit}</span>
            </div>
            <div>
              <div class="metric-row"><span>Price</span><span>₹${p.price}</span></div>
              <div class="metric-row"><span>Per day income</span><span>₹${p.daily_income}</span></div>
              <div class="metric-row"><span>Total</span><span>₹${p.total_income}</span></div>
              <div class="metric-row"><span>End day</span><span style="color:var(--text);">${p.end_days} day</span></div>
            </div>
          </div>
          <button type="button" class="btn btn-red" style="width:100%;margin-top:11px;" onclick="buyPlan(${p.id})">Buy Now</button>
        </div>
      `).join("");
    }

    async function buyPlan(id) {
      const res = await fetch("/api/buy-plan/" + id, { method: "POST" });
      const data = await res.json();
      if (!data.ok) {
        showRedToast("Insufficient Balance");
        return;
      }
      APP.user = data.user;
      syncUI();
      showGreenToast("Plan purchased & daily income credited!");
    }

    function renderTasks() {
      const doneIds = APP.user?.completed_task_ids || [];
      document.getElementById("tasks-list").innerHTML = APP.tasks.map((t) => {
        const done = doneIds.includes(t.id);
        return `
          <div class="card">
            <div style="display:flex;gap:11px;align-items:center;margin-bottom:12px;">
              <img src="${t.image_url}" onerror="this.src='{{ fallback }}'" style="width:56px;height:56px;border-radius:14px;object-fit:cover;flex-shrink:0;" />
              <div style="flex:1;">
                <div style="font-size:14px;font-weight:800;">${t.title}</div>
                <div style="font-size:12px;color:var(--muted);margin-top:2px;">${t.description}</div>
                <div style="font-size:12px;font-weight:800;color:var(--green);margin-top:4px;">Reward: +₹${t.reward_amount}</div>
              </div>
            </div>
            <button type="button" class="btn ${done ? 'btn-soft' : 'btn-green'}" style="width:100%;" onclick="completeTaskUrl(${t.id}, '${t.action_link.replace(/'/g, "\\'")}')">
              Complete Task
            </button>
          </div>
        `;
      }).join("");
    }

    async function completeTaskUrl(tid, url) {
      if (url) window.open(url, "_blank", "noopener,noreferrer");
      const res = await fetch("/api/task-complete/" + tid, { method: "POST" });
      const data = await res.json();
      if (!data.ok) {
        showRedToast(data.error || "Task already completed.");
        return;
      }
      APP.user = data.user;
      syncUI();
      showGreenToast(`₹${data.reward_amount} claimed!`);
    }

    function setRechargeAmount(amt) {
      document.getElementById("rec-amt-inp").value = amt;
    }

    function launchUpiApp(appName, schemeKey) {
      const amt = Number(document.getElementById("rec-amt-inp").value);
      if (amt < APP.minDep) {
        showRedToast("Minimum deposit amount is ₹" + APP.minDep);
        return;
      }
      const query = `pa=${encodeURIComponent(APP.upiId)}&pn=${encodeURIComponent(APP.upiName)}&am=${amt}&cu=INR`;
      const schemes = {
        phonepe: `phonepe://pay?${query}`,
        gpay: `tez://upi/pay?${query}`,
        paytm: `paytmmp://pay?${query}`,
        bhim: `bhim://pay?${query}`,
      };
      const started = Date.now();
      window.location.href = schemes[schemeKey] || `upi://pay?${query}`;
      setTimeout(() => {
        if (!document.hidden && Date.now() - started < 2200) {
          showRedToast(`${appName} app not found — try another method.`);
        }
      }, 1300);
    }

    function startQrCountdown() {
      if (APP.qrTimerInterval) clearInterval(APP.qrTimerInterval);
      APP.qrSecondsLeft = 600;
      updateQrCountdownText();
      APP.qrTimerInterval = setInterval(() => {
        APP.qrSecondsLeft -= 1;
        if (APP.qrSecondsLeft <= 0) {
          clearInterval(APP.qrTimerInterval);
          APP.qrSecondsLeft = 0;
        }
        updateQrCountdownText();
      }, 1000);
    }

    function updateQrCountdownText() {
      const mins = String(Math.floor(APP.qrSecondsLeft / 60)).padStart(2, "0");
      const secs = String(APP.qrSecondsLeft % 60).padStart(2, "0");
      const el = document.getElementById("qr-countdown");
      if (el) el.textContent = `${mins}:${secs}`;
    }

    function generateQrStep() {
      const amt = Number(document.getElementById("rec-amt-inp").value);
      if (amt < APP.minDep) {
        showRedToast("Minimum deposit amount is ₹" + APP.minDep);
        return;
      }
      document.getElementById("qr-ready-card").style.display = "none";
      document.getElementById("qr-wait-card").style.display = "block";
      setTimeout(() => {
        const nonce = Math.floor(1000 + Math.random() * 9000);
        const upiPayload = encodeURIComponent(`upi://pay?pa=${APP.upiId}&pn=${APP.upiName}&am=${amt}&cu=INR&tn=KitKat${nonce}`);
        document.getElementById("qr-display-amt").textContent = amt;
        document.getElementById("qr-code-image").src = `https://api.qrserver.com/v1/create-qr-code/?size=220x220&data=${upiPayload}`;
        document.getElementById("qr-wait-card").style.display = "none";
        document.getElementById("qr-ready-card").style.display = "block";
        startQrCountdown();
      }, 650);
    }

    async function submitPaymentUtr() {
      const amt = Number(document.getElementById("rec-amt-inp").value);
      const utr = document.getElementById("rec-utr-inp").value.trim();
      const res = await fetch("/api/recharge-utr", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ amount: amt, utr })
      });
      const data = await res.json();
      if (!data.ok) {
        showRedToast(data.error);
        return;
      }
      APP.user = data.user;
      document.getElementById("rec-utr-inp").value = "";
      syncUI();
      showGreenToast(`₹${amt} recharge added!`);
      goTab("home");
    }

    function switchPayMethodInputs() {
      const m = document.getElementById("pm-type").value;
      document.getElementById("pm-upi-box").style.display = m === "upi" ? "block" : "none";
      document.getElementById("pm-bank-box").style.display = m === "bank" ? "block" : "none";
    }

    async function addPaymentMethod() {
      const res = await fetch("/api/payment-method", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          pay_method: document.getElementById("pm-type").value,
          upi_id: document.getElementById("pm-upi-id").value,
          upi_holder: document.getElementById("pm-upi-name").value,
          bank_holder: document.getElementById("pm-bank-name").value,
          bank_account: document.getElementById("pm-bank-acc").value,
          bank_ifsc: document.getElementById("pm-bank-ifsc").value
        })
      });
      const data = await res.json();
      if (!data.ok) {
        showRedToast(data.error);
        return;
      }
      APP.user = data.user;
      document.getElementById("pm-upi-id").value = "";
      document.getElementById("pm-upi-name").value = "";
      document.getElementById("pm-bank-name").value = "";
      document.getElementById("pm-bank-acc").value = "";
      document.getElementById("pm-bank-ifsc").value = "";
      syncUI();
      showGreenToast("Payment method saved!");
    }

    async function pickPaymentMethod(methodId) {
      const res = await fetch("/api/payment-method/select", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ method_id: methodId })
      });
      const data = await res.json();
      if (data.ok) {
        APP.user = data.user;
        renderSavedMethods();
      }
    }

    function renderSavedMethods() {
      const methods = APP.user?.payment_methods || [];
      const selId = APP.user?.selected_method_id || "";
      document.getElementById("saved-methods-list").innerHTML = methods.length ? methods.map((m) => {
        const active = m.id === selId;
        return `
          <div class="saved-method-card ${active ? 'selected' : ''}" onclick="pickPaymentMethod('${m.id}')">
            <div>
              <div style="font-size:12px;font-weight:800;">${m.label}</div>
              <div style="font-size:11px;color:var(--muted);">${m.detail}</div>
            </div>
            <span style="font-size:11px;font-weight:800;color:${active ? 'var(--primary)' : 'var(--muted)'};">${active ? 'Selected' : 'Use'}</span>
          </div>
        `;
      }).join("") : `<div style="font-size:12px;color:var(--muted);">No saved payment methods yet. Add one below.</div>`;
    }

    async function confirmWithdraw() {
      const amt = Number(document.getElementById("wd-amt-inp").value);
      const res = await fetch("/api/withdraw", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ amount: amt })
      });
      const data = await res.json();
      if (!data.ok) {
        showRedToast(data.error);
        return;
      }
      APP.user = data.user;
      document.getElementById("wd-amt-inp").value = "";
      syncUI();
      showGreenToast("Withdrawal request submitted!");
      goTab("home");
    }

    async function doDailyClaim() {
      const res = await fetch("/api/daily-bonus", { method: "POST" });
      const data = await res.json();
      if (!data.ok) {
        showRedToast(data.error);
        return;
      }
      APP.user = data.user;
      syncUI();
      showGreenToast(`₹${data.claimed_amount} claimed!`);
    }

    async function doGiftClaim() {
      const code = document.getElementById("gift-code-field").value;
      const res = await fetch("/api/gift-claim", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code })
      });
      const data = await res.json();
      if (!data.ok) {
        showRedToast(data.error);
        return;
      }
      APP.user = data.user;
      document.getElementById("gift-code-field").value = "";
      syncUI();
      showGreenToast(`₹${data.claimed_amount} claimed!`);
    }

    async function saveUsernameOnly() {
      const res = await fetch("/api/settings/profile", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: document.getElementById("cfg-username").value })
      });
      const data = await res.json();
      if (!data.ok) {
        showRedToast(data.error);
        return;
      }
      APP.user = data.user;
      syncUI();
      showGreenToast("Profile name updated!");
    }

    async function changePasswordFlow() {
      const res = await fetch("/api/settings/password", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          old_password: document.getElementById("cfg-old-pass").value,
          new_password: document.getElementById("cfg-new-pass").value
        })
      });
      const data = await res.json();
      if (!data.ok) {
        showRedToast(data.error);
        return;
      }
      document.getElementById("cfg-old-pass").value = "";
      document.getElementById("cfg-new-pass").value = "";
      showGreenToast("Password changed successfully!");
    }

    function openAdminScreen() { document.getElementById("admin-auth-popup").classList.add("open"); }
    function closePopup(id) { document.getElementById(id).classList.remove("open"); }

    async function submitAdminLogin() {
      const res = await fetch("/api/admin/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          admin_id: document.getElementById("adm-login-id").value,
          admin_pass: document.getElementById("adm-login-pw").value
        })
      });
      const data = await res.json();
      if (!data.ok) {
        showRedToast(data.error);
        return;
      }
      closePopup("admin-auth-popup");
      document.getElementById("auth-screen").style.display = "none";
      document.getElementById("main-shell").style.display = "none";
      document.getElementById("admin-panel").classList.add("open");
      loadAdminPanel();
    }

    async function loadAdminPanel() {
      const res = await fetch("/api/admin/overview");
      const d = await res.json();
      document.getElementById("ad-wd-rows").innerHTML = d.withdrawals.map((w) => `
        <div class="row-line">
          <div><b>₹${w.amount}</b> · ${w.method} (${w.status})</div>
          <div style="display:flex;gap:5px;">
            <button type="button" class="btn btn-green" style="padding:6px 10px;" onclick="decideWd(${w.id},'Approved')">Approve</button>
            <button type="button" class="btn btn-red" style="padding:6px 10px;" onclick="decideWd(${w.id},'Rejected')">Reject</button>
          </div>
        </div>
      `).join("") || "No withdrawal requests.";

      document.getElementById("ad-user-rows").innerHTML = d.users.map((u) =>
        `<div class="row-line"><div><b>${u.username}</b> (${u.mobile})</div><div>Fund <b>₹${u.available_fund}</b> · Income <b>₹${u.income_balance}</b></div></div>`
      ).join("");
    }

    async function decideWd(id, status) {
      await fetch(`/api/admin/withdraw/${id}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status })
      });
      loadAdminPanel();
    }

    async function adminSaveAll() {
      await fetch("/api/admin/config", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          site_name: document.getElementById("ad-site-name").value,
          logo_url: document.getElementById("ad-logo-url").value,
          theme_key: document.getElementById("ad-theme-key").value,
          upi_id: document.getElementById("ad-upi-id").value,
          upi_payee_name: document.getElementById("ad-upi-name").value || "Kit Kat",
          min_deposit: Number(document.getElementById("ad-min-dep").value),
          min_withdrawal: Number(document.getElementById("ad-min-wd").value),
          telegram_support_url: document.getElementById("ad-tg-sup").value,
          gift_channel_url: document.getElementById("ad-tg-gift").value
        })
      });
      window.location.reload();
    }

    async function adminCreatePlan() {
      await fetch("/api/admin/plan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: document.getElementById("ad-p-title").value || "New Plan",
          image_url: document.getElementById("ad-p-img").value,
          category: document.getElementById("ad-p-cat").value,
          price: Number(document.getElementById("ad-p-price").value),
          daily_income: Number(document.getElementById("ad-p-daily").value),
          total_income: Number(document.getElementById("ad-p-total").value),
          end_days: Number(document.getElementById("ad-p-days").value)
        })
      });
      window.location.reload();
    }

    async function adminCreateGift() {
      await fetch("/api/admin/gift", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          code: document.getElementById("ad-g-code").value,
          amount: Number(document.getElementById("ad-g-amt").value)
        })
      });
      showGreenToast("Gift code created!");
    }

    async function adminCreateTask() {
      await fetch("/api/admin/task", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: document.getElementById("ad-t-title").value || "New Task",
          action_link: document.getElementById("ad-t-link").value,
          reward_amount: Number(document.getElementById("ad-t-rew").value)
        })
      });
      window.location.reload();
    }

    function closeAdminPanel() {
      document.getElementById("admin-panel").classList.remove("open");
      document.getElementById("auth-screen").style.display = "flex";
    }

    function copyInvite(withLink) {
      if (!APP.user) return;
      const val = withLink ? `${window.location.origin}?ref=${APP.user.referral_code}` : APP.user.referral_code;
      navigator.clipboard?.writeText(val);
      showGreenToast("Copied: " + val);
    }

    async function logoutNow() {
      await fetch("/api/logout", { method: "POST" });
      window.location.reload();
    }

    function syncUI() {
      const u = APP.user;
      if (!u) return;
      renderTasks();
      renderSavedMethods();

      document.getElementById("home-bar-name").textContent = u.username;
      document.getElementById("home-bar-bal").textContent = `Available Fund: ₹${u.available_fund}`;
      document.getElementById("home-bar-pfp").src = u.avatar_url;

      document.getElementById("inc-total").textContent = "₹" + u.income_balance;
      document.getElementById("inc-invest").textContent = "₹" + u.total_invested;
      document.getElementById("inc-orders").innerHTML = u.orders.length ? u.orders.map((o) => `
        <div class="row-line">
          <div style="display:flex;gap:10px;align-items:center;">
            <img src="${o.plan_image}" onerror="this.src='{{ fallback }}'" style="width:44px;height:44px;border-radius:10px;object-fit:cover;" />
            <div><b>${o.plan_title}</b> (${o.status})<br><span style="color:var(--muted);">Daily ₹${o.daily_income} · Total ₹${o.total_income} · ${o.end_days}d · ${o.bought_at}</span></div>
          </div>
          <b>₹${o.price}</b>
        </div>
      `).join("") : `<div style="text-align:center;padding:12px;color:var(--muted);font-size:12px;">No plans purchased yet.</div>`;

      document.getElementById("t-done").textContent = u.approved_tasks_count;
      document.getElementById("t-earn").textContent = "₹" + u.approved_task_earnings;

      const pct = Math.min(100, Math.round((u.refer_count / Math.max(1, APP.milestoneTarget)) * 100));
      document.getElementById("r-total-big").textContent = u.refer_count;
      document.getElementById("r-stat-cnt").textContent = u.refer_count;
      document.getElementById("r-prog-label").textContent = `${u.refer_count} / ${APP.milestoneTarget} Invites`;
      document.getElementById("r-prog-bar").style.width = pct + "%";
      document.getElementById("r-code").textContent = u.referral_code;
      document.getElementById("r-url").textContent = `${window.location.origin}?ref=${u.referral_code}`;
      document.getElementById("r-list").innerHTML = u.referrals.length ? u.referrals.map((r) =>
        `<div class="row-line"><span>${r.username} (UID ${r.uid})</span><span>${r.mobile}</span></div>`
      ).join("") : `<div style="font-size:12px;color:var(--muted);">No referrals yet.</div>`;

      document.getElementById("p-avatar").src = u.avatar_url;
      document.getElementById("p-name").textContent = u.username;
      document.getElementById("p-uid").textContent = `UID: ${u.uid} · ${u.masked_mobile}`;
      document.getElementById("p-fund").textContent = "₹" + u.available_fund;
      document.getElementById("p-inc").textContent = "₹" + u.income_balance;
      document.getElementById("rec-page-bal").textContent = "₹" + u.available_fund;
      document.getElementById("wd-page-inc").textContent = "₹" + u.income_balance;
      document.getElementById("cfg-username").value = u.username;

      document.getElementById("rec-history-box").innerHTML = u.recharges.map((r) =>
        `<div class="row-line"><div><b>₹${r.amount}</b> · UTR: ${r.utr}<br><span style="color:var(--muted);">${r.at}</span></div><span style="color:var(--green);font-weight:800;">${r.status}</span></div>`
      ).join("") || `<div style="font-size:12px;color:var(--muted);">No recharge history yet.</div>`;

      document.getElementById("wd-history-box").innerHTML = u.withdrawals.map((w) =>
        `<div class="row-line"><div><b>₹${w.amount}</b> · ${w.method}<br><span style="color:var(--muted);">${w.at}</span></div><b>${w.status}</b></div>`
      ).join("") || `<div style="font-size:12px;color:var(--muted);">No withdrawal history yet.</div>`;

      document.getElementById("bonus-log-list").innerHTML = u.bonuses.map((b) =>
        `<div class="row-line"><span style="color:var(--green);font-weight:800;">+₹${b.amount}</span><span>${b.at}</span></div>`
      ).join("") || `<div style="font-size:12px;color:var(--muted);">No daily claims yet.</div>`;

      document.getElementById("gift-log-list").innerHTML = u.gifts.map((g) =>
        `<div class="row-line"><span><b>${g.code}</b> (+₹${g.amount})</span><span>${g.at}</span></div>`
      ).join("") || `<div style="font-size:12px;color:var(--muted);">No gift codes claimed yet.</div>`;
    }

    init();
  </script>
</body>
</html>
"""


@app.route("/")
def index():
    cfg = SiteConfig.query.first()
    ann = Announcement.query.filter_by(is_active=True).first()
    banners = Banner.query.order_by(Banner.sort_order.asc(), Banner.id.asc()).all()
    plans = Plan.query.order_by(Plan.id.asc()).all()
    tasks = Task.query.filter_by(is_active=True).order_by(Task.id.asc()).all()
    user = current_user()

    return render_template_string(
        HTML,
        cfg=cfg,
        th=THEMES.get(cfg.theme_key, THEMES["red_white"]),
        themes=THEMES,
        img=IMG,
        fallback=IMG["fallback"],
        ann_text=ann.text if ann else "Welcome!",
        banners=[{"id": b.id, "title": b.title, "image_url": b.image_url} for b in banners],
        plans=[
            {
                "id": p.id,
                "category": p.category,
                "badge_limit": p.badge_limit,
                "title": p.title,
                "image_url": p.image_url,
                "price": p.price,
                "daily_income": p.daily_income,
                "total_income": p.total_income,
                "end_days": p.end_days,
            }
            for p in plans
        ],
        tasks=[
            {
                "id": t.id,
                "title": t.title,
                "description": t.description,
                "action_link": t.action_link,
                "image_url": t.image_url,
                "reward_amount": t.reward_amount,
            }
            for t in tasks
        ],
        user=serialize_user(user) if user else None,
    )


@app.post("/api/register")
def api_register():
    d = request.get_json(silent=True) or {}
    mobile = re.sub(r"\D", "", str(d.get("mobile") or ""))
    pw = str(d.get("password") or "")
    cpw = str(d.get("confirm_password") or "")
    ref = (str(d.get("referral_code") or "")).strip().upper() or None

    if len(mobile) < 10:
        return jsonify({"ok": False, "error": "Enter a valid 10-digit mobile number."}), 400
    if len(pw) < 8 or not re.search(r"\d", pw):
        return jsonify({"ok": False, "error": "Password must be at least 8 characters and include at least 1 number."}), 400
    if pw != cpw:
        return jsonify({"ok": False, "error": "Passwords do not match."}), 400
    if User.query.filter_by(mobile=mobile).first():
        return jsonify({"ok": False, "error": "An account with this mobile number already exists."}), 409

    uid = str(random.randint(100000, 999999))
    while User.query.filter_by(uid=uid).first():
        uid = str(random.randint(100000, 999999))

    u = User(
        uid=uid,
        username=f"Member{random.randint(1000, 9999)}",
        mobile=mobile,
        password_hash=generate_password_hash(pw),
        referral_code=f"CA{uid}",
        invited_by=ref,
    )
    db.session.add(u)
    db.session.commit()

    if ref:
        inviter = User.query.filter_by(referral_code=ref).first()
        if inviter and inviter.id != u.id:
            cfg = SiteConfig.query.first()
            total_inv = User.query.filter_by(invited_by=inviter.referral_code).count()
            if total_inv >= cfg.referral_milestone_count:
                inviter.income_balance += cfg.referral_milestone_bonus
                inviter.available_fund += cfg.referral_milestone_bonus
                db.session.commit()

    session["user_id"] = u.id
    session.permanent = bool(d.get("remember", True))
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/login")
def api_login():
    d = request.get_json(silent=True) or {}
    mobile = re.sub(r"\D", "", str(d.get("mobile") or ""))
    pw = str(d.get("password") or "")
    u = User.query.filter_by(mobile=mobile).first()
    if not u or not check_password_hash(u.password_hash, pw):
        return jsonify({"ok": False, "error": "Invalid mobile number or password."}), 401
    if u.is_blocked:
        return jsonify({"ok": False, "error": "Account suspended."}), 403
    session["user_id"] = u.id
    session.permanent = bool(d.get("remember", True))
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/logout")
def api_logout():
    session.pop("user_id", None)
    return jsonify({"ok": True})


@app.post("/api/buy-plan/<int:pid>")
def api_buy_plan(pid):
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "Please login first."}), 401
    p = Plan.query.get_or_404(pid)
    spendable = u.recharge_balance + u.available_fund
    if spendable < p.price:
        return jsonify({"ok": False, "error": "Insufficient Balance"}), 400

    if u.recharge_balance >= p.price:
        u.recharge_balance -= p.price
    else:
        rem = p.price - u.recharge_balance
        u.recharge_balance = 0
        u.available_fund = max(0, u.available_fund - rem)

    u.total_invested += p.price
    u.income_balance += p.daily_income
    u.available_fund += p.daily_income

    if u.invited_by:
        inviter = User.query.filter_by(referral_code=u.invited_by).first()
        cfg = SiteConfig.query.first()
        if inviter:
            comm = (p.price * cfg.referral_commission_pct) // 100
            inviter.income_balance += comm
            inviter.available_fund += comm

    db.session.add(
        UserOrder(
            user_id=u.id,
            plan_id=p.id,
            plan_title=p.title,
            plan_image=p.image_url,
            price=p.price,
            daily_income=p.daily_income,
            total_income=p.total_income,
            end_days=p.end_days,
        )
    )
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/task-complete/<int:tid>")
def api_task_complete(tid):
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    t = Task.query.get_or_404(tid)
    already = TaskClaim.query.filter_by(user_id=u.id, task_id=tid, status="Approved").first()
    if already:
        return jsonify({"ok": False, "error": "This task is already completed."}), 400

    db.session.add(TaskClaim(user_id=u.id, task_id=tid, proof=t.action_link, status="Approved"))
    u.income_balance += t.reward_amount
    u.available_fund += t.reward_amount
    db.session.commit()
    return jsonify({"ok": True, "reward_amount": t.reward_amount, "user": serialize_user(u)})


@app.post("/api/recharge-utr")
def api_recharge_utr():
    u = current_user()
    cfg = SiteConfig.query.first()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    d = request.get_json(silent=True) or {}
    amt = int(d.get("amount") or 0)
    utr = (str(d.get("utr") or "")).strip()
    if amt < cfg.min_deposit:
        return jsonify({"ok": False, "error": f"Minimum deposit is ₹{cfg.min_deposit}."}), 400
    if len(utr) < 6:
        return jsonify({"ok": False, "error": "Please enter a valid UTR number."}), 400

    u.recharge_balance += amt
    u.available_fund += amt
    db.session.add(RechargeOrder(user_id=u.id, amount=amt, method="Kit Kat QR / UPI", utr=utr, status="Approved"))
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/payment-method")
def api_add_payment_method():
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    d = request.get_json(silent=True) or {}
    mtype = "bank" if d.get("pay_method") == "bank" else "upi"
    methods = get_user_methods(u)

    if mtype == "upi":
        upi_id = (str(d.get("upi_id") or "")).strip()
        holder = (str(d.get("upi_holder") or "")).strip()
        if not upi_id or "@" not in upi_id:
            return jsonify({"ok": False, "error": "Enter a valid UPI ID."}), 400
        entry = {
            "id": f"upi_{random.randint(10000,99999)}",
            "type": "upi",
            "label": f"UPI · {upi_id}",
            "detail": f"Holder: {holder or u.username}",
            "summary": f"UPI: {upi_id} ({holder or u.username})",
        }
    else:
        holder = (str(d.get("bank_holder") or "")).strip()
        acc = (str(d.get("bank_account") or "")).strip()
        ifsc = (str(d.get("bank_ifsc") or "")).strip().upper()
        if not acc or not ifsc:
            return jsonify({"ok": False, "error": "Enter Account Number and IFSC code."}), 400
        entry = {
            "id": f"bank_{random.randint(10000,99999)}",
            "type": "bank",
            "label": f"Bank · {acc[-4:] if len(acc) >= 4 else acc} ({ifsc})",
            "detail": f"Holder: {holder or u.username} · Acc: {acc}",
            "summary": f"Bank: {acc} / {ifsc} ({holder or u.username})",
        }

    methods.append(entry)
    u.saved_methods_json = json.dumps(methods)
    u.selected_method_id = entry["id"]
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/payment-method/select")
def api_select_payment_method():
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    d = request.get_json(silent=True) or {}
    mid = str(d.get("method_id") or "")
    if any(m.get("id") == mid for m in get_user_methods(u)):
        u.selected_method_id = mid
        db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/withdraw")
def api_withdraw():
    u = current_user()
    cfg = SiteConfig.query.first()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    d = request.get_json(silent=True) or {}
    amt = int(d.get("amount") or 0)
    if amt < cfg.min_withdrawal:
        return jsonify({"ok": False, "error": f"Minimum withdrawal is ₹{cfg.min_withdrawal}."}), 400
    if u.income_balance < amt:
        return jsonify({"ok": False, "error": "Insufficient Balance"}), 400

    methods = get_user_methods(u)
    chosen = next((m for m in methods if m.get("id") == u.selected_method_id), None) or (methods[0] if methods else None)
    if not chosen:
        return jsonify({"ok": False, "error": "Please add and select a payment method first."}), 400

    u.income_balance -= amt
    u.available_fund = max(0, u.available_fund - amt)
    db.session.add(WithdrawOrder(user_id=u.id, amount=amt, payout_summary=chosen["summary"], status="Pending"))
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/daily-bonus")
def api_daily_bonus():
    u = current_user()
    cfg = SiteConfig.query.first()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    today = datetime.utcnow().strftime("%Y-%m-%d")
    if u.last_bonus_date == today:
        return jsonify({"ok": False, "error": "Today's bonus is already claimed."}), 400
    u.last_bonus_date = today
    u.income_balance += cfg.daily_bonus_amount
    u.available_fund += cfg.daily_bonus_amount
    db.session.add(BonusLog(user_id=u.id, amount=cfg.daily_bonus_amount))
    db.session.commit()
    return jsonify({"ok": True, "claimed_amount": cfg.daily_bonus_amount, "user": serialize_user(u)})


@app.post("/api/gift-claim")
def api_gift_claim():
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    d = request.get_json(silent=True) or {}
    code = (str(d.get("code") or "")).strip().upper()
    gc = GiftCode.query.filter_by(code=code, is_active=True).first()
    if not gc or gc.used_users >= gc.max_users:
        return jsonify({"ok": False, "error": "Invalid or expired gift code."}), 400
    if GiftClaim.query.filter_by(user_id=u.id, gift_id=gc.id).first():
        return jsonify({"ok": False, "error": "Gift code already claimed."}), 400
    gc.used_users += 1
    u.income_balance += gc.amount
    u.available_fund += gc.amount
    db.session.add(GiftClaim(user_id=u.id, gift_id=gc.id, code=gc.code, amount=gc.amount))
    db.session.commit()
    return jsonify({"ok": True, "claimed_amount": gc.amount, "user": serialize_user(u)})


@app.post("/api/settings/profile")
def api_settings_profile():
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    d = request.get_json(silent=True) or {}
    name = (str(d.get("username") or "")).strip()
    if len(name) < 2:
        return jsonify({"ok": False, "error": "Enter a valid display name."}), 400
    u.username = name
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/settings/password")
def api_settings_password():
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    d = request.get_json(silent=True) or {}
    old_pw = str(d.get("old_password") or "")
    new_pw = str(d.get("new_password") or "")

    if not check_password_hash(u.password_hash, old_pw):
        return jsonify({"ok": False, "error": "Old password is incorrect."}), 400
    if len(new_pw) < 8 or not re.search(r"\d", new_pw):
        return jsonify({"ok": False, "error": "New password must be at least 8 characters and include 1 number."}), 400

    u.password_hash = generate_password_hash(new_pw)
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/admin/login")
def api_admin_login():
    d = request.get_json(silent=True) or {}
    if str(d.get("admin_id") or "").strip() == "7987546" and str(d.get("admin_pass") or "") == "arush300":
        session["admin_auth"] = True
        return jsonify({"ok": True})
    return jsonify({"ok": False, "error": "Invalid Admin ID or Password."}), 401


@app.get("/api/admin/overview")
def api_admin_overview():
    if not is_admin_logged():
        return jsonify({"ok": False}), 403
    wds = WithdrawOrder.query.order_by(WithdrawOrder.created_at.desc()).limit(30).all()
    users = User.query.order_by(User.created_at.desc()).limit(30).all()
    return jsonify({
        "withdrawals": [{"id": w.id, "amount": w.amount, "method": w.payout_summary, "status": w.status} for w in wds],
        "users": [{"username": u.username, "mobile": u.mobile, "available_fund": u.available_fund, "income_balance": u.income_balance} for u in users],
    })


@app.post("/api/admin/withdraw/<int:wid>")
def api_admin_decide_withdraw(wid):
    if not is_admin_logged():
        return jsonify({"ok": False}), 403
    d = request.get_json(silent=True) or {}
    w = WithdrawOrder.query.get_or_404(wid)
    status = "Approved" if d.get("status") == "Approved" else "Rejected"
    if w.status == "Pending" and status == "Rejected":
        u = User.query.get(w.user_id)
        if u:
            u.income_balance += w.amount
            u.available_fund += w.amount
    w.status = status
    db.session.commit()
    return jsonify({"ok": True})


@app.post("/api/admin/config")
def api_admin_config():
    if not is_admin_logged():
        return jsonify({"ok": False}), 403
    d = request.get_json(silent=True) or {}
    cfg = SiteConfig.query.first()
    cfg.site_name = (str(d.get("site_name") or cfg.site_name)).strip()
    cfg.logo_url = (str(d.get("logo_url") or cfg.logo_url)).strip()
    if d.get("theme_key") in THEMES:
        cfg.theme_key = d["theme_key"]
    cfg.upi_id = (str(d.get("upi_id") or cfg.upi_id)).strip()
    cfg.upi_payee_name = (str(d.get("upi_payee_name") or "Kit Kat")).strip()
    cfg.min_deposit = int(d.get("min_deposit") or cfg.min_deposit)
    cfg.min_withdrawal = int(d.get("min_withdrawal") or cfg.min_withdrawal)
    cfg.telegram_support_url = (str(d.get("telegram_support_url") or cfg.telegram_support_url)).strip()
    cfg.gift_channel_url = (str(d.get("gift_channel_url") or cfg.gift_channel_url)).strip()
    db.session.commit()
    return jsonify({"ok": True})


@app.post("/api/admin/plan")
def api_admin_plan():
    if not is_admin_logged():
        return jsonify({"ok": False}), 403
    d = request.get_json(silent=True) or {}
    cat = "vip" if d.get("category") == "vip" else "normal"
    db.session.add(
        Plan(
            category=cat,
            badge_limit="VIP" if cat == "vip" else "Limit 0/10",
            title=(str(d.get("title") or "New Plan")).strip(),
            image_url=(str(d.get("image_url") or IMG["normal_plan_1"])).strip(),
            price=int(d.get("price") or 500),
            daily_income=int(d.get("daily_income") or 200),
            total_income=int(d.get("total_income") or 600),
            end_days=int(d.get("end_days") or 3),
        )
    )
    db.session.commit()
    return jsonify({"ok": True})


@app.post("/api/admin/gift")
def api_admin_gift():
    if not is_admin_logged():
        return jsonify({"ok": False}), 403
    d = request.get_json(silent=True) or {}
    code = (str(d.get("code") or "")).strip().upper()
    amt = int(d.get("amount") or 50)
    if code:
        db.session.add(GiftCode(code=code, amount=amt, max_users=100))
        db.session.commit()
    return jsonify({"ok": True})


@app.post("/api/admin/task")
def api_admin_task():
    if not is_admin_logged():
        return jsonify({"ok": False}), 403
    d = request.get_json(silent=True) or {}
    db.session.add(
        Task(
            title=(str(d.get("title") or "New Task")).strip(),
            description="Open the task link to finish and claim your reward.",
            action_link=(str(d.get("action_link") or "https://t.me")).strip(),
            image_url=IMG["normal_plan_1"],
            reward_amount=int(d.get("reward_amount") or 25),
        )
    )
    db.session.commit()
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
