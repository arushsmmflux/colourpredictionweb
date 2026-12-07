import os
import re
import random
from datetime import datetime, timedelta
from urllib.parse import quote
from flask import Flask, render_template_string, request, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "crimson_vault_live_secret_2026")
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=30)

if os.environ.get("VERCEL"):
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:////tmp/crimson_vault.db"
else:
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///crimson_vault.db")

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# =====================================================================
# EDITABLE IMAGE URL PLACEHOLDERS (REPLACE WITH YOUR HOSTED IMAGE URLS)
# =====================================================================
IMG = {
    "logo": "https://placehold.co/220x220/E50920/FFFFFF?text=CV",
    "auth_bg": "https://placehold.co/900x1500/FFF0F2/E50920?text=CrimsonVault+BG",
    "banner_1": "https://placehold.co/960x440/E50920/FFFFFF?text=Banner+1+(Edit+URL)",
    "banner_2": "https://placehold.co/960x440/B80619/FFFFFF?text=Banner+2+(Edit+URL)",
    "banner_3": "https://placehold.co/960x440/DC2626/FFF0F2?text=Banner+3+(Edit+URL)",
    "banner_4": "https://placehold.co/960x440/991B1B/FFFFFF?text=Banner+4+(Edit+URL)",
    "bonus_banner": "https://placehold.co/960x360/E50920/FFFFFF?text=Daily+Bonus+Gift",
    "normal_plan": "https://placehold.co/420x300/FEE2E2/E50920?text=Normal+Plan",
    "vip_plan": "https://placehold.co/420x300/1E060A/FDE047?text=VIP+Plan",
    "task_icon": "https://placehold.co/200x200/FFF0F2/E50920?text=Task",
    "avatar": "https://placehold.co/200x200/FFF0F2/E50920?text=Member",
    "upi_gpay": "https://placehold.co/120x60/FFFFFF/2563EB?text=GPay",
    "upi_phonepe": "https://placehold.co/120x60/FFFFFF/7C3AED?text=PhonePe",
    "upi_paytm": "https://placehold.co/120x60/FFFFFF/0284C7?text=Paytm",
    "fallback": "https://placehold.co/400x300/FFF0F2/E50920?text=Preview",
}

THEMES = {
    "red_white": {"primary": "#E50920", "primary_dark": "#B50618", "bg": "#FFF0F2", "card": "#FFFFFF", "text": "#1C0508"},
    "red_black": {"primary": "#E50920", "primary_dark": "#991B1B", "bg": "#111115", "card": "#1C1C24", "text": "#FFFFFF"},
    "purple_white": {"primary": "#7C3AED", "primary_dark": "#5B21B6", "bg": "#F5F3FF", "card": "#FFFFFF", "text": "#1C0B36"},
    "purple_black": {"primary": "#8B5CF6", "primary_dark": "#5B21B6", "bg": "#0F0D18", "card": "#191627", "text": "#FFFFFF"},
    "orange_white": {"primary": "#EA580C", "primary_dark": "#9A3412", "bg": "#FFF7ED", "card": "#FFFFFF", "text": "#230E03"},
    "blue_white": {"primary": "#2563EB", "primary_dark": "#1D4ED8", "bg": "#EFF6FF", "card": "#FFFFFF", "text": "#0B192C"},
}


class SiteConfig(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    site_name = db.Column(db.String(100), default="CrimsonVault")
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
    upi_id = db.Column(db.String(120), default="crimsonvault@upi")
    upi_payee_name = db.Column(db.String(120), default="CrimsonVault")
    telegram_support_url = db.Column(db.String(300), default="https://t.me/crimsonvault_support")
    gift_channel_url = db.Column(db.String(300), default="https://t.me/crimsonvault_gifts")
    online_users_count = db.Column(db.Integer, default=1480)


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
    pay_method = db.Column(db.String(20), default="upi")  # upi | bank
    upi_id = db.Column(db.String(120), default="")
    upi_holder = db.Column(db.String(120), default="")
    bank_holder = db.Column(db.String(120), default="")
    bank_account = db.Column(db.String(40), default="")
    bank_ifsc = db.Column(db.String(25), default="")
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
    text = db.Column(db.String(260), nullable=False)
    is_active = db.Column(db.Boolean, default=True)


class Plan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(20), default="normal")  # normal | vip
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
    action_link = db.Column(db.String(300), default="https://t.me")
    image_url = db.Column(db.String(500), default=IMG["task_icon"])
    reward_amount = db.Column(db.Integer, nullable=False)
    is_active = db.Column(db.Boolean, default=True)


class TaskClaim(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    task_id = db.Column(db.Integer, db.ForeignKey("task.id"), nullable=False)
    proof = db.Column(db.String(220), default="")
    status = db.Column(db.String(25), default="Pending")  # Pending | Approved | Rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class RechargeOrder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    method = db.Column(db.String(40), default="QR Code")
    utr = db.Column(db.String(80), nullable=False)
    status = db.Column(db.String(25), default="Approved")  # Pending | Approved | Rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class WithdrawOrder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    payout_summary = db.Column(db.String(220), nullable=False)
    status = db.Column(db.String(25), default="Pending")  # Pending | Approved | Rejected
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
    if not SiteConfig.query.first():
        db.session.add(SiteConfig())

    if Banner.query.count() == 0:
        for i in range(1, 5):
            db.session.add(Banner(title=f"Promo {i}", image_url=IMG[f"banner_{i}"], sort_order=i))

    if Announcement.query.count() == 0:
        db.session.add(Announcement(text="Live Rewards & Plans Active • Instant UTR Recharge • 30% Referral Commission + ₹1000 Milestone on 5 Invites"))

    if Plan.query.count() == 0:
        normals = [
            ("Starter Plan 1", "Limit 0/10", 300, 120, 360, 3),
            ("Daily Boost Plan 2", "Limit 0/10", 600, 250, 1250, 5),
            ("Rapid Return Plan 3", "Limit 0/8", 1000, 420, 2940, 7),
            ("Growth Pack 4", "Limit 0/8", 1500, 580, 5800, 10),
            ("Prime Pack 5", "Limit 0/5", 2200, 820, 11480, 14),
        ]
        vips = [
            ("VIP Gold 1", "VIP 1", 4500, 1400, 28000, 20),
            ("VIP Platinum 2", "VIP 2", 7500, 2400, 60000, 25),
            ("VIP Diamond 3", "VIP 3", 12000, 3900, 117000, 30),
            ("VIP Royal 4", "VIP 4", 18000, 5800, 203000, 35),
            ("VIP Imperial 5", "VIP 5", 25000, 8200, 328000, 40),
        ]
        for title, badge, price, daily, tot, days in normals:
            db.session.add(Plan(category="normal", badge_limit=badge, title=title, image_url=IMG["normal_plan"], price=price, daily_income=daily, total_income=tot, end_days=days))
        for title, badge, price, daily, tot, days in vips:
            db.session.add(Plan(category="vip", badge_limit=badge, title=title, image_url=IMG["vip_plan"], price=price, daily_income=daily, total_income=tot, end_days=days))

    if Task.query.count() == 0:
        db.session.add_all([
            Task(title="Subscribe YouTube Channel", description="Subscribe to our official channel and submit your channel/handle proof.", action_link="https://youtube.com", image_url=IMG["task_icon"], reward_amount=25),
            Task(title="Join Telegram & Send Message", description="Join our Telegram group, post a message, and enter your Telegram username.", action_link="https://t.me", image_url=IMG["task_icon"], reward_amount=30),
            Task(title="Submit Gmail Confirmation", description="Submit your active Gmail address for reward verification.", action_link="https://mail.google.com", image_url=IMG["task_icon"], reward_amount=40),
        ])

    if GiftCode.query.count() == 0:
        db.session.add(GiftCode(code="GIFT50", amount=50, max_users=100))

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


def serialize_user(u: User):
    orders = UserOrder.query.filter_by(user_id=u.id).order_by(UserOrder.created_at.desc()).all()
    claims = TaskClaim.query.filter_by(user_id=u.id).order_by(TaskClaim.created_at.desc()).all()
    recharges = RechargeOrder.query.filter_by(user_id=u.id).order_by(RechargeOrder.created_at.desc()).all()
    withdrawals = WithdrawOrder.query.filter_by(user_id=u.id).order_by(WithdrawOrder.created_at.desc()).all()
    bonuses = BonusLog.query.filter_by(user_id=u.id).order_by(BonusLog.claimed_at.desc()).all()
    gifts = GiftClaim.query.filter_by(user_id=u.id).order_by(GiftClaim.created_at.desc()).all()
    invited = User.query.filter_by(invited_by=u.referral_code).all()

    approved_task_earnings = sum(
        Task.query.get(c.task_id).reward_amount
        for c in claims
        if c.status == "Approved" and Task.query.get(c.task_id)
    )
    approved_tasks_count = sum(1 for c in claims if c.status == "Approved")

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
        "pay_method": u.pay_method,
        "upi_id": u.upi_id,
        "upi_holder": u.upi_holder,
        "bank_holder": u.bank_holder,
        "bank_account": u.bank_account,
        "bank_ifsc": u.bank_ifsc,
        "last_bonus_date": u.last_bonus_date,
        "approved_tasks_count": approved_tasks_count,
        "approved_task_earnings": approved_task_earnings,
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
        "claims": [{"id": c.id, "task_id": c.task_id, "proof": c.proof, "status": c.status} for c in claims],
        "recharges": [{"id": r.id, "amount": r.amount, "method": r.method, "utr": r.utr, "status": r.status, "at": r.created_at.strftime("%Y-%m-%d %H:%M")} for r in recharges],
        "withdrawals": [{"id": w.id, "amount": w.amount, "method": w.payout_summary, "status": w.status, "at": w.created_at.strftime("%Y-%m-%d %H:%M")} for w in withdrawals],
        "bonuses": [{"id": b.id, "amount": b.amount, "at": b.claimed_at.strftime("%Y-%m-%d %H:%M")} for b in bonuses],
        "gifts": [{"id": g.id, "code": g.code, "amount": g.amount, "at": g.created_at.strftime("%Y-%m-%d %H:%M")} for g in gifts],
    }


HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>{{ cfg.site_name }}</title>
  <style>
    :root {
      --primary: {{ th.primary }};
      --primary-dark: {{ th.primary_dark }};
      --bg: {{ th.bg }};
      --card: {{ th.card }};
      --text: {{ th.text }};
      --green: #16A34A;
      --blue: #2563EB;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; }
    body { background: var(--bg); color: var(--text); min-height: 100vh; overflow-x: hidden; }
    .shell { max-width: 440px; margin: 0 auto; min-height: 100vh; background: var(--bg); padding-bottom: 86px; position: relative; box-shadow: 0 0 40px rgba(229,9,32,0.08); }
    .page { display: none; padding: 12px; animation: pageIn .2s ease; }
    .page.active { display: block; }
    @keyframes pageIn { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }

    .card { background: var(--card); border-radius: 18px; padding: 14px; box-shadow: 0 8px 22px rgba(229,9,32,0.06); margin-bottom: 12px; }
    .btn { border: none; border-radius: 999px; padding: 11px 16px; font-weight: 800; font-size: 13px; cursor: pointer; position: relative; overflow: hidden; transition: transform .12s ease; }
    .btn:active { transform: scale(.97); }
    .btn-red { background: linear-gradient(90deg, var(--primary), var(--primary-dark)); color: #fff; box-shadow: 0 6px 16px rgba(229,9,32,0.25); }
    .btn-green { background: linear-gradient(90deg, #16A34A, #15803D); color: #fff; box-shadow: 0 6px 16px rgba(22,163,74,0.22); }
    .btn-blue { background: linear-gradient(90deg, #2563EB, #1D4ED8); color: #fff; box-shadow: 0 6px 16px rgba(37,99,235,0.22); }
    .btn-light { background: #FFF0F2; color: var(--primary); border: 1px solid #FAD2D8; }
    .btn-red::after, .btn-green::after, .btn-blue::after {
      content: ""; position: absolute; top: 0; left: -120%; width: 45%; height: 100%;
      background: linear-gradient(90deg, transparent, rgba(255,255,255,0.45), transparent);
      transform: skewX(-22deg); animation: shineSweep 2.6s infinite;
    }
    @keyframes shineSweep { 0% { left: -120%; } 55% { left: 160%; } 100% { left: 160%; } }

    .inp, .sel { width: 100%; padding: 11px 13px; border-radius: 12px; border: 1px solid rgba(128,128,128,0.25); background: rgba(255,255,255,0.9); color: #1C0508; font-size: 13px; margin-bottom: 10px; outline: none; }
    .inp:focus, .sel:focus { border-color: var(--primary); }

    /* Auth Screen */
    .auth-wrap { min-height: 100vh; background: url('{{ cfg.auth_bg_url }}') center/cover no-repeat; position: relative; display: flex; align-items: center; justify-content: center; padding: 18px; }
    .auth-grad { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(229,9,32,0.88) 0%, rgba(255,240,242,0.94) 55%, rgba(255,255,255,0.98) 100%); }
    .auth-box { position: relative; z-index: 2; width: 100%; background: #fff; border-radius: 24px; padding: 22px 18px; box-shadow: 0 16px 36px rgba(229,9,32,0.16); color: #1C0508; }
    .circle-logo { width: 76px; height: 76px; border-radius: 50%; object-fit: cover; border: 3px solid var(--primary); display: block; margin: 0 auto 8px; background: #FFF0F2; }

    /* Carousel & Shortcuts */
    .banner-box { position: relative; border-radius: 18px; overflow: hidden; height: 180px; background: #fff; box-shadow: 0 8px 20px rgba(229,9,32,0.08); }
    .banner-box img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .dots { position: absolute; bottom: 8px; left: 50%; transform: translateX(-50%); display: flex; gap: 6px; }
    .dot { width: 8px; height: 8px; border-radius: 999px; background: rgba(255,255,255,0.55); cursor: pointer; }
    .dot.active { width: 20px; background: #fff; }

    .grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 9px; margin: 12px 0; }
    .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
    .quick-card { background: var(--card); border-radius: 16px; padding: 13px 6px; text-align: center; cursor: pointer; box-shadow: 0 6px 16px rgba(229,9,32,0.06); }
    .quick-ico { font-size: 20px; font-weight: 900; color: var(--primary); margin-bottom: 4px; }
    .quick-lbl { font-size: 12px; font-weight: 800; }

    .ticker { background: #fff; border-left: 4px solid var(--primary); border-radius: 12px; padding: 8px 10px; font-size: 12px; font-weight: 700; color: #1C0508; overflow: hidden; white-space: nowrap; margin-bottom: 12px; }
    .ticker span { display: inline-block; padding-left: 100%; animation: marquee 16s linear infinite; }
    @keyframes marquee { 0% { transform: translateX(0); } 100% { transform: translateX(-100%); } }

    .tabs-2 { display: grid; grid-template-columns: 1fr 1fr; background: var(--card); border-radius: 14px; padding: 4px; margin-bottom: 12px; }
    .tab-b { border: none; background: transparent; padding: 10px; border-radius: 11px; font-weight: 800; font-size: 13px; color: #777; cursor: pointer; }
    .tab-b.active { background: var(--primary); color: #fff; }

    .plan-card { background: var(--card); border-radius: 20px; padding: 14px; margin-bottom: 12px; box-shadow: 0 8px 20px rgba(229,9,32,0.07); }
    .plan-row { display: grid; grid-template-columns: 1fr 1.15fr; gap: 12px; align-items: center; }
    .plan-img { position: relative; border-radius: 14px; overflow: hidden; height: 106px; background: #FFF0F2; }
    .plan-img img { width: 100%; height: 100%; object-fit: cover; }
    .plan-tag { position: absolute; top: 6px; left: 6px; background: rgba(28,5,8,0.8); color: #fff; font-size: 10px; font-weight: 700; padding: 2px 7px; border-radius: 7px; }
    .p-line { display: flex; justify-content: space-between; font-size: 12px; padding: 4px 0; border-bottom: 1px dashed rgba(128,128,128,0.18); }
    .p-line b { color: var(--primary); }

    .red-head { background: linear-gradient(135deg, var(--primary), var(--primary-dark)); color: #fff; padding: 18px 14px 36px; border-bottom-left-radius: 24px; border-bottom-right-radius: 24px; text-align: center; }
    .overlap-box { margin: -24px 0 12px; background: var(--card); border-radius: 18px; padding: 14px 8px; display: grid; grid-template-columns: repeat(3, 1fr); text-align: center; box-shadow: 0 8px 20px rgba(229,9,32,0.08); }

    .bnav { position: fixed; bottom: 0; left: 50%; transform: translateX(-50%); width: 100%; max-width: 440px; height: 66px; background: #fff; border-top: 1px solid #F5D5DA; display: grid; grid-template-columns: repeat(5, 1fr); align-items: center; z-index: 40; }
    .bnav-btn { background: none; border: none; display: flex; flex-direction: column; align-items: center; gap: 2px; font-size: 11px; font-weight: 700; color: #888; cursor: pointer; }
    .bnav-btn.active { color: var(--primary); }
    .bnav-center { width: 56px; height: 56px; border-radius: 50%; border: 4px solid #fff; background: var(--primary); color: #fff; font-weight: 900; font-size: 11px; margin: -22px auto 0; display: flex; align-items: center; justify-content: center; box-shadow: 0 8px 18px rgba(229,9,32,0.35); cursor: pointer; }

    .modal { position: fixed; inset: 0; background: rgba(0,0,0,0.68); display: none; align-items: center; justify-content: center; padding: 16px; z-index: 60; }
    .modal.show { display: flex; }
    .modal-panel { width: 100%; max-width: 400px; background: #fff; color: #1C0508; border-radius: 22px; padding: 20px; max-height: 88vh; overflow-y: auto; animation: pageIn .2s ease; }
    .admin-panel { max-width: 1060px; margin: 14px auto; padding: 0 14px 40px; display: none; }
    .admin-panel.show { display: block; }
    .list-item { display: flex; justify-content: space-between; align-items: center; padding: 10px 4px; border-bottom: 1px solid rgba(128,128,128,0.16); font-size: 12px; gap: 8px; }
  </style>
</head>
<body>

  <!-- ENTRY REGISTER / LOGIN -->
  <div id="auth-screen" class="auth-wrap">
    <div class="auth-grad"></div>
    <div class="auth-box">
      <img src="{{ cfg.logo_url }}" onerror="this.src='{{ fallback }}'" class="circle-logo" alt="Logo" />
      <h1 style="text-align:center;font-size:21px;font-weight:900;">{{ cfg.site_name }}</h1>
      <p id="auth-sub" style="text-align:center;font-size:12px;color:#666;margin:4px 0 14px;">Register with mobile number</p>
      <div id="auth-err" style="display:none;background:#FFE4E8;color:#B50618;padding:9px 12px;border-radius:10px;font-size:12px;font-weight:700;margin-bottom:10px;"></div>
      <form id="auth-form">
        <input class="inp" id="f-mobile" placeholder="Mobile number (1 per account)" required />
        <input class="inp" type="password" id="f-pass" placeholder="Password (min 8 chars + 1 number)" required />
        <div id="reg-extra">
          <input class="inp" type="password" id="f-cpass" placeholder="Confirm password" />
          <input class="inp" id="f-ref" placeholder="Referral code (optional)" />
        </div>
        <label style="display:flex;align-items:center;gap:6px;font-size:12px;margin-bottom:12px;">
          <input type="checkbox" id="f-rem" checked /> Stay logged in (Remember me)
        </label>
        <button type="submit" class="btn btn-red" style="width:100%;" id="auth-btn">Register & Enter</button>
      </form>
      <div style="margin-top:12px;display:flex;justify-content:space-between;font-size:12px;">
        <button type="button" onclick="toggleAuth()" style="background:none;border:none;color:var(--primary);font-weight:800;cursor:pointer;" id="auth-switch">Already registered? Login</button>
        <button type="button" onclick="openModal('admin-login-modal')" style="background:none;border:none;color:#777;font-weight:700;cursor:pointer;">Admin</button>
      </div>
    </div>
  </div>

  <!-- MAIN USER APP -->
  <div class="shell" id="main-shell" style="display:none;">
    <!-- 1. HOME -->
    <section id="page-home" class="page active">
      <div class="banner-box" id="carousel"></div>

      <div class="grid-3">
        <div class="quick-card" onclick="openWithdraw()">
          <div class="quick-ico">↑</div>
          <div class="quick-lbl">Withdrawal</div>
        </div>
        <div class="quick-card" onclick="openRecharge()">
          <div class="quick-ico" style="color:var(--green);">↓</div>
          <div class="quick-lbl">Deposit</div>
        </div>
        <div class="quick-card" onclick="openModal('online-modal')">
          <div class="quick-ico" style="color:var(--blue);">●</div>
          <div class="quick-lbl">Online</div>
        </div>
      </div>

      <div class="ticker"><span>{{ ann_text }}</span></div>

      <div class="tabs-2">
        <button type="button" class="tab-b active" id="btn-normal" onclick="switchCat('normal')">Normal Product</button>
        <button type="button" class="tab-b" id="btn-vip" onclick="switchCat('vip')">VIP Product</button>
      </div>

      <div id="plans-container"></div>
    </section>

    <!-- 2. INCOME -->
    <section id="page-income" class="page" style="padding:0;">
      <div class="red-head">
        <h2 style="font-size:18px;font-weight:900;">My Income & Orders</h2>
        <div style="margin-top:8px;font-size:12px;background:rgba(0,0,0,0.2);display:inline-block;padding:4px 12px;border-radius:999px;">
          Live Time: <span id="live-clock">00:00:00</span>
        </div>
      </div>
      <div class="grid-2" style="padding:0 12px;margin-top:-22px;">
        <div class="card"><div style="font-size:11px;opacity:.7;">Total Income</div><div id="inc-val" style="font-size:20px;font-weight:900;color:var(--green);">₹0</div></div>
        <div class="card"><div style="font-size:11px;opacity:.7;">Total Investment</div><div id="inv-val" style="font-size:20px;font-weight:900;color:var(--primary);">₹0</div></div>
      </div>
      <div class="card" style="margin:0 12px 12px;">
        <h3 style="font-size:14px;font-weight:800;margin-bottom:8px;">Purchased Plans History</h3>
        <div id="orders-list"></div>
      </div>
    </section>

    <!-- 3. TASK -->
    <section id="page-task" class="page">
      <div class="grid-2">
        <div class="card"><div style="font-size:11px;opacity:.7;">Task Completed</div><div id="task-done-val" style="font-size:20px;font-weight:900;color:var(--blue);">0</div></div>
        <div class="card"><div style="font-size:11px;opacity:.7;">Task Earning</div><div id="task-earn-val" style="font-size:20px;font-weight:900;color:var(--green);">₹0</div></div>
      </div>
      <div id="tasks-container"></div>
    </section>

    <!-- 4. REFER -->
    <section id="page-refer" class="page" style="padding:0;">
      <div class="red-head">
        <h2 style="font-size:18px;font-weight:900;">Refer & Earn</h2>
        <div style="font-size:26px;font-weight:900;margin-top:6px;" id="ref-count-big">0</div>
        <div style="font-size:12px;opacity:.9;">Total Referred Users</div>
      </div>
      <div class="overlap-box" style="margin:-22px 12px 12px;">
        <div><div class="quick-lbl" id="ref-stat-users">0</div><div style="font-size:11px;opacity:.7;">Users Invited</div></div>
        <div><div class="quick-lbl" style="color:var(--green);">{{ cfg.referral_commission_pct }}%</div><div style="font-size:11px;opacity:.7;">Per Recharge</div></div>
        <div><div class="quick-lbl" style="color:var(--primary);">₹{{ cfg.referral_milestone_bonus }}</div><div style="font-size:11px;opacity:.7;">{{ cfg.referral_milestone_count }} Users Bonus</div></div>
      </div>
      <div class="card" style="margin:0 12px 12px;">
        <div style="font-size:13px;font-weight:800;">Referral Code: <span id="ref-code-show" style="color:var(--primary);"></span></div>
        <div style="font-size:11px;opacity:.75;margin:4px 0 10px;" id="ref-link-show"></div>
        <div class="grid-2">
          <button type="button" class="btn btn-red" onclick="copyRef(false)">Copy Code</button>
          <button type="button" class="btn btn-blue" onclick="copyRef(true)">Copy Invite URL</button>
        </div>
      </div>
      <div class="card" style="margin:0 12px 12px;"><h3 style="font-size:14px;font-weight:800;margin-bottom:6px;">Invited Members</h3><div id="ref-members-list"></div></div>
    </section>

    <!-- 5. PROFILE -->
    <section id="page-profile" class="page" style="padding:0;">
      <div class="red-head" style="position:relative;">
        <button type="button" onclick="openModal('settings-modal')" style="position:absolute;top:14px;right:14px;background:rgba(255,255,255,0.22);color:#fff;border:none;border-radius:50%;width:34px;height:34px;font-size:16px;cursor:pointer;">⚙</button>
        <h2 style="font-size:18px;font-weight:900;">Profile</h2>
      </div>
      <div class="card" style="margin:-24px 12px 12px;display:flex;align-items:center;gap:12px;">
        <img id="p-avatar" src="{{ fallback }}" onerror="this.src='{{ fallback }}'" class="circle-logo" style="width:58px;height:58px;margin:0;" />
        <div>
          <div id="p-name" style="font-size:15px;font-weight:900;"></div>
          <div id="p-uid" style="font-size:11px;opacity:.7;"></div>
          <span style="display:inline-block;margin-top:4px;background:var(--primary);color:#fff;font-size:10px;font-weight:800;padding:2px 8px;border-radius:999px;" id="p-vip">VIP0</span>
        </div>
      </div>

      <div class="grid-2" style="padding:0 12px;">
        <div class="card"><div style="font-size:11px;opacity:.7;">Available Fund</div><div id="p-fund" style="font-size:20px;font-weight:900;color:var(--primary);">₹0</div></div>
        <div class="card"><div style="font-size:11px;opacity:.7;">Income</div><div id="p-inc" style="font-size:20px;font-weight:900;color:var(--green);">₹0</div></div>
      </div>

      <div class="grid-2" style="padding:0 12px;margin-bottom:12px;">
        <button type="button" class="btn btn-red" onclick="openWithdraw()">Withdrawal</button>
        <button type="button" class="btn btn-green" onclick="openRecharge()">Recharge</button>
      </div>

      <div class="card" style="margin:0 12px 12px;">
        <div class="list-item" onclick="openModal('rec-hist-modal')"><span>Recharge History</span><span>›</span></div>
        <div class="list-item" onclick="openModal('wd-hist-modal')"><span>Withdrawal History</span><span>›</span></div>
        <div class="list-item" onclick="openModal('support-modal')"><span>Support</span><span>›</span></div>
        <div class="list-item" onclick="openModal('bonus-modal')"><span>Daily Bonus (₹{{ cfg.daily_bonus_amount }}/day)</span><span>›</span></div>
        <div class="list-item" onclick="openModal('gift-modal')"><span>Gift Codes</span><span>›</span></div>
        <div class="list-item" style="color:var(--primary);font-weight:800;" onclick="logoutUser()"><span>Logout</span><span>›</span></div>
      </div>
    </section>

    <!-- 5-ITEM BOTTOM NAV -->
    <nav class="bnav">
      <button type="button" class="bnav-btn active" id="nav-home" onclick="goPage('home')"><span>⌂</span><span>Home</span></button>
      <button type="button" class="bnav-btn" id="nav-income" onclick="goPage('income')"><span>◔</span><span>Income</span></button>
      <button type="button" class="bnav-center" onclick="goPage('task')">TASK</button>
      <button type="button" class="bnav-btn" id="nav-refer" onclick="goPage('refer')"><span>★</span><span>Refer</span></button>
      <button type="button" class="bnav-btn" id="nav-profile" onclick="goPage('profile')"><span>◉</span><span>Profile</span></button>
    </nav>
  </div>

  <!-- ADMIN PANEL -->
  <div class="admin-panel" id="admin-panel">
    <div class="card" style="display:flex;justify-content:space-between;align-items:center;">
      <h2 style="font-size:18px;font-weight:900;color:var(--primary);">Admin Control Panel</h2>
      <button type="button" class="btn btn-light" onclick="exitAdmin()">Exit Admin</button>
    </div>

    <div class="grid-2">
      <div class="card">
        <h3 style="font-size:14px;font-weight:800;margin-bottom:8px;">Site, Theme, UPI & Limits</h3>
        <input class="inp" id="ad-site" value="{{ cfg.site_name }}" placeholder="Site Name" />
        <input class="inp" id="ad-logo" value="{{ cfg.logo_url }}" placeholder="Logo Image URL" />
        <select class="sel" id="ad-theme">
          {% for k in themes.keys() %}
          <option value="{{ k }}" {% if cfg.theme_key == k %}selected{% endif %}>{{ k }}</option>
          {% endfor %}
        </select>
        <input class="inp" id="ad-upi" value="{{ cfg.upi_id }}" placeholder="UPI ID for QR" />
        <input class="inp" id="ad-upi-name" value="{{ cfg.upi_payee_name }}" placeholder="UPI Payee Name" />
        <div class="grid-2">
          <input class="inp" type="number" id="ad-mindep" value="{{ cfg.min_deposit }}" placeholder="Min Deposit" />
          <input class="inp" type="number" id="ad-minwd" value="{{ cfg.min_withdrawal }}" placeholder="Min Withdraw" />
        </div>
        <input class="inp" id="ad-tg" value="{{ cfg.telegram_support_url }}" placeholder="Telegram Support URL" />
        <input class="inp" id="ad-gift-tg" value="{{ cfg.gift_channel_url }}" placeholder="Gift Code Channel URL" />
        <button type="button" class="btn btn-red" style="width:100%;" onclick="adminSaveConfig()">Save All Settings</button>
      </div>

      <div class="card">
        <h3 style="font-size:14px;font-weight:800;margin-bottom:8px;">Add Plan & Gift Code</h3>
        <input class="inp" id="ad-ptitle" placeholder="Plan Title" />
        <input class="inp" id="ad-pimg" value="{{ img.normal_plan }}" placeholder="Plan Image URL" />
        <select class="sel" id="ad-pcat"><option value="normal">Normal Product</option><option value="vip">VIP Product</option></select>
        <div class="grid-2">
          <input class="inp" type="number" id="ad-pprice" value="500" placeholder="Price" />
          <input class="inp" type="number" id="ad-pdaily" value="200" placeholder="Per Day" />
          <input class="inp" type="number" id="ad-ptotal" value="600" placeholder="Total" />
          <input class="inp" type="number" id="ad-pdays" value="3" placeholder="End Day" />
        </div>
        <button type="button" class="btn btn-green" style="width:100%;margin-bottom:14px;" onclick="adminAddPlan()">Add Plan</button>

        <div class="grid-2">
          <input class="inp" id="ad-gcode" placeholder="Gift Code (e.g. WIN100)" />
          <input class="inp" type="number" id="ad-gamt" value="100" placeholder="Amount ₹" />
        </div>
        <button type="button" class="btn btn-blue" style="width:100%;" onclick="adminAddGift()">Generate Gift Code</button>
      </div>
    </div>

    <div class="grid-2">
      <div class="card"><h3 style="font-size:14px;font-weight:800;margin-bottom:8px;">Pending Task Approvals</h3><div id="ad-tasks"></div></div>
      <div class="card"><h3 style="font-size:14px;font-weight:800;margin-bottom:8px;">Withdrawal Requests</h3><div id="ad-withdraws"></div></div>
    </div>
    <div class="card"><h3 style="font-size:14px;font-weight:800;margin-bottom:8px;">Users & Recharge UTRs</h3><div id="ad-users"></div></div>
  </div>

  <!-- WELCOME POPUP (SHOWN ON EVERY WEB ENTRY WHEN LOGGED IN) -->
  <div class="modal" id="welcome-modal">
    <div class="modal-panel" style="text-align:center;">
      <img src="{{ cfg.logo_url }}" onerror="this.src='{{ fallback }}'" class="circle-logo" alt="Logo" />
      <div style="font-size:13px;color:#666;">Welcome to</div>
      <div style="font-size:22px;font-weight:900;color:var(--primary);">{{ cfg.site_name }}</div>
      <div style="background:#FFF0F2;border-radius:14px;padding:12px;margin:12px 0 16px;text-align:left;font-size:13px;line-height:1.7;">
        <div>• Minimum Deposit Amount: <b>₹{{ cfg.min_deposit }}</b></div>
        <div>• Minimum Withdrawal Amount: <b>₹{{ cfg.min_withdrawal }}</b></div>
      </div>
      <button type="button" class="btn btn-red" style="width:100%;" onclick="closeModal('welcome-modal')">Continue</button>
    </div>
  </div>

  <!-- WITHDRAW MODAL -->
  <div class="modal" id="withdraw-modal">
    <div class="modal-panel">
      <h3 style="font-size:17px;font-weight:900;margin-bottom:6px;">Withdrawal</h3>
      <div style="background:#FFF0F2;padding:12px;border-radius:14px;margin-bottom:10px;">
        <div style="font-size:11px;color:#666;">Total Income Balance</div>
        <div id="wd-big-inc" style="font-size:24px;font-weight:900;color:var(--primary);">₹0</div>
        <div style="font-size:11px;color:#666;">Min Withdrawal: ₹{{ cfg.min_withdrawal }}</div>
      </div>
      <select class="sel" id="wd-method-type" onchange="togglePayFields()">
        <option value="upi">UPI ID & Name</option>
        <option value="bank">Bank Account (IFSC, Acc No, Holder)</option>
      </select>
      <div id="upi-fields">
        <input class="inp" id="wd-upi-id" placeholder="Enter UPI ID (e.g. name@upi)" />
        <input class="inp" id="wd-upi-name" placeholder="UPI Holder Name" />
      </div>
      <div id="bank-fields" style="display:none;">
        <input class="inp" id="wd-bank-holder" placeholder="Account Holder Name" />
        <input class="inp" id="wd-bank-acc" placeholder="Account Number" />
        <input class="inp" id="wd-bank-ifsc" placeholder="IFSC Code" />
      </div>
      <button type="button" class="btn btn-light" style="width:100%;margin-bottom:10px;" onclick="savePaymentMethod()">Save Payment Method</button>
      <input class="inp" type="number" id="wd-amount" placeholder="Enter withdrawal amount (min ₹{{ cfg.min_withdrawal }})" />
      <p style="font-size:11px;color:#666;margin-bottom:10px;">Note: Ensure payment details are accurate before submitting.</p>
      <div class="grid-2">
        <button type="button" class="btn btn-red" onclick="submitWithdraw()">Withdraw Now</button>
        <button type="button" class="btn btn-light" onclick="closeModal('withdraw-modal')">Cancel</button>
      </div>
    </div>
  </div>

  <!-- RECHARGE + QR + UTR MODAL -->
  <div class="modal" id="recharge-modal">
    <div class="modal-panel">
      <h3 style="font-size:17px;font-weight:900;margin-bottom:6px;">Recharge</h3>
      <div style="background:#FFF0F2;padding:12px;border-radius:14px;margin-bottom:10px;">
        <div style="font-size:11px;color:#666;">Current Balance</div>
        <div id="rec-big-bal" style="font-size:24px;font-weight:900;color:var(--green);">₹0</div>
        <div style="font-size:11px;color:#666;">Min Deposit: ₹{{ cfg.min_deposit }}</div>
      </div>
      <div class="grid-3" style="margin-bottom:8px;">
        <button type="button" class="btn btn-light" onclick="setRecAmt(200)">₹200</button>
        <button type="button" class="btn btn-light" onclick="setRecAmt(500)">₹500</button>
        <button type="button" class="btn btn-light" onclick="setRecAmt(1000)">₹1000</button>
      </div>
      <input class="inp" type="number" id="rec-amount" placeholder="Custom amount (min ₹{{ cfg.min_deposit }})" />
      <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:10px;text-align:center;">
        <a id="upi-gpay-link" href="#" style="background:#FFF0F2;padding:6px;border-radius:10px;text-decoration:none;font-size:11px;font-weight:800;color:#2563EB;">Google Pay</a>
        <a id="upi-phonepe-link" href="#" style="background:#FFF0F2;padding:6px;border-radius:10px;text-decoration:none;font-size:11px;font-weight:800;color:#7C3AED;">PhonePe</a>
        <a id="upi-paytm-link" href="#" style="background:#FFF0F2;padding:6px;border-radius:10px;text-decoration:none;font-size:11px;font-weight:800;color:#0284C7;">Paytm</a>
      </div>
      <button type="button" class="btn btn-green" style="width:100%;margin-bottom:8px;" onclick="startQrGeneration()">Add Fund (Generate QR)</button>
      <div id="qr-loading" style="display:none;text-align:center;padding:12px;font-size:12px;font-weight:700;color:var(--primary);">Please wait, we are generating QR code for you...</div>
      <div id="qr-box" style="display:none;text-align:center;background:#FFF0F2;padding:12px;border-radius:14px;margin-bottom:8px;">
        <img id="qr-img" src="" alt="QR Code" style="width:170px;height:170px;margin:0 auto 8px;display:block;border-radius:10px;background:#fff;padding:6px;" />
        <input class="inp" id="rec-utr" placeholder="Submit your 12-digit UTR number" />
        <button type="button" class="btn btn-green" style="width:100%;" onclick="submitRechargeUtr()">Submit Payment</button>
      </div>
      <button type="button" class="btn btn-light" style="width:100%;" onclick="closeModal('recharge-modal')">Close</button>
    </div>
  </div>

  <!-- OTHER MODALS -->
  <div class="modal" id="online-modal"><div class="modal-panel" style="text-align:center;"><h3 style="font-weight:900;margin-bottom:6px;">Online Users</h3><p style="font-size:13px;margin-bottom:12px;">Active users online: <b>{{ cfg.online_users_count }}</b></p><button type="button" class="btn btn-red" style="width:100%;" onclick="closeModal('online-modal')">OK</button></div></div>
  <div class="modal" id="bonus-modal"><div class="modal-panel"><img src="{{ cfg.bonus_banner_url }}" onerror="this.src='{{ fallback }}'" style="width:100%;height:130px;object-fit:cover;border-radius:14px;margin-bottom:10px;" /><h3 style="font-weight:900;margin-bottom:4px;">Daily Bonus (₹{{ cfg.daily_bonus_amount }})</h3><p style="font-size:12px;color:#666;margin-bottom:10px;">Claim once every day.</p><button type="button" class="btn btn-green" style="width:100%;margin-bottom:10px;" onclick="claimDailyBonus()">Claim Today Bonus</button><div id="bonus-history" style="font-size:12px;margin-bottom:10px;"></div><button type="button" class="btn btn-light" style="width:100%;" onclick="closeModal('bonus-modal')">Close</button></div></div>
  <div class="modal" id="gift-modal"><div class="modal-panel"><h3 style="font-weight:900;margin-bottom:8px;">Gift Codes</h3><input class="inp" id="gift-code-inp" placeholder="Enter gift code" /><button type="button" class="btn btn-red" style="width:100%;margin-bottom:8px;" onclick="claimGiftCode()">Redeem Gift Code</button><a class="btn btn-blue" style="display:block;text-align:center;text-decoration:none;margin-bottom:8px;" href="{{ cfg.gift_channel_url }}" target="_blank">Join Gift Code Channel</a><div id="gift-history" style="font-size:12px;margin-bottom:8px;"></div><button type="button" class="btn btn-light" style="width:100%;" onclick="closeModal('gift-modal')">Close</button></div></div>
  <div class="modal" id="support-modal"><div class="modal-panel"><h3 style="font-weight:900;margin-bottom:8px;">Support</h3><p style="font-size:12px;color:#666;margin-bottom:10px;">Need help with deposits, withdrawals, or task approval? Chat with support on Telegram.</p><a class="btn btn-blue" style="display:block;text-align:center;text-decoration:none;margin-bottom:8px;" href="{{ cfg.telegram_support_url }}" target="_blank">Chat Support (Telegram)</a><button type="button" class="btn btn-light" style="width:100%;" onclick="closeModal('support-modal')">Close</button></div></div>
  <div class="modal" id="rec-hist-modal"><div class="modal-panel"><h3 style="font-weight:900;margin-bottom:8px;">Recharge History</h3><div id="rec-hist-list" style="font-size:12px;margin-bottom:10px;"></div><button type="button" class="btn btn-light" style="width:100%;" onclick="closeModal('rec-hist-modal')">Close</button></div></div>
  <div class="modal" id="wd-hist-modal"><div class="modal-panel"><h3 style="font-weight:900;margin-bottom:8px;">Withdrawal History</h3><div id="wd-hist-list" style="font-size:12px;margin-bottom:10px;"></div><button type="button" class="btn btn-light" style="width:100%;" onclick="closeModal('wd-hist-modal')">Close</button></div></div>
  <div class="modal" id="settings-modal"><div class="modal-panel"><h3 style="font-weight:900;margin-bottom:8px;">Account Settings</h3><input class="inp" id="st-name" placeholder="Change username" /><input class="inp" type="password" id="st-pass" placeholder="New password (min 8 chars + 1 num)" /><button type="button" class="btn btn-red" style="width:100%;margin-bottom:8px;" onclick="saveSettings()">Save Changes</button><button type="button" class="btn btn-light" style="width:100%;" onclick="closeModal('settings-modal')">Close</button></div></div>
  <div class="modal" id="admin-login-modal"><div class="modal-panel"><h3 style="font-weight:900;margin-bottom:8px;">Admin Login</h3><input class="inp" id="adm-id" placeholder="Admin ID" /><input class="inp" type="password" id="adm-pass" placeholder="Admin Password" /><button type="button" class="btn btn-red" style="width:100%;margin-bottom:8px;" onclick="loginAdmin()">Login Admin</button><button type="button" class="btn btn-light" style="width:100%;" onclick="closeModal('admin-login-modal')">Close</button></div></div>

  <script>
    const S = {
      user: {{ user | tojson | safe }},
      banners: {{ banners | tojson | safe }},
      plans: {{ plans | tojson | safe }},
      tasks: {{ tasks | tojson | safe }},
      upiId: {{ cfg.upi_id | tojson | safe }},
      upiName: {{ cfg.upi_payee_name | tojson | safe }},
      minDep: {{ cfg.min_deposit }},
      minWd: {{ cfg.min_withdrawal }},
      authMode: "register",
      cat: "normal",
      bIdx: 0
    };

    function boot() {
      renderCarousel();
      renderPlans();
      renderTasks();
      setInterval(() => {
        if (S.banners.length > 1) {
          S.bIdx = (S.bIdx + 1) % S.banners.length;
          renderCarousel();
        }
      }, 3200);
      setInterval(() => {
        const el = document.getElementById("live-clock");
        if (el) el.textContent = new Date().toTimeString().slice(0, 8);
      }, 1000);
      if (S.user) {
        enterApp(true);
      }
    }

    function toggleAuth() {
      S.authMode = S.authMode === "register" ? "login" : "register";
      const isReg = S.authMode === "register";
      document.getElementById("auth-sub").textContent = isReg ? "Register with mobile number" : "Login to your account";
      document.getElementById("reg-extra").style.display = isReg ? "block" : "none";
      document.getElementById("auth-btn").textContent = isReg ? "Register & Enter" : "Login & Enter";
      document.getElementById("auth-switch").textContent = isReg ? "Already registered? Login" : "Need an account? Register";
    }

    document.getElementById("auth-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const err = document.getElementById("auth-err");
      err.style.display = "none";
      const url = S.authMode === "register" ? "/api/register" : "/api/login";
      const res = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          mobile: document.getElementById("f-mobile").value,
          password: document.getElementById("f-pass").value,
          confirm_password: document.getElementById("f-cpass").value,
          referral_code: document.getElementById("f-ref").value,
          remember: document.getElementById("f-rem").checked
        })
      });
      const data = await res.json();
      if (!data.ok) { err.textContent = data.error; err.style.display = "block"; return; }
      S.user = data.user;
      enterApp(true);
    });

    function enterApp(showWelcomePopup) {
      document.getElementById("auth-screen").style.display = "none";
      document.getElementById("admin-panel").classList.remove("show");
      document.getElementById("main-shell").style.display = "block";
      goPage("home");
      syncUser();
      if (showWelcomePopup) openModal("welcome-modal");
    }

    function goPage(name) {
      document.querySelectorAll(".page").forEach((p) => p.classList.remove("active"));
      document.getElementById("page-" + name).classList.add("active");
      document.querySelectorAll(".bnav-btn").forEach((b) => b.classList.remove("active"));
      const nb = document.getElementById("nav-" + name);
      if (nb) nb.classList.add("active");
    }

    function renderCarousel() {
      if (!S.banners.length) return;
      const b = S.banners[S.bIdx % S.banners.length];
      document.getElementById("carousel").innerHTML = `
        <img src="${b.image_url}" onerror="this.src='{{ fallback }}'" alt="${b.title}" />
        <div class="dots">${S.banners.map((_, i) => `<span class="dot ${i === S.bIdx ? 'active' : ''}" onclick="S.bIdx=${i};renderCarousel()"></span>`).join("")}</div>
      `;
    }

    function switchCat(cat) {
      S.cat = cat;
      document.getElementById("btn-normal").classList.toggle("active", cat === "normal");
      document.getElementById("btn-vip").classList.toggle("active", cat === "vip");
      renderPlans();
    }

    function renderPlans() {
      const list = S.plans.filter((p) => p.category === S.cat);
      document.getElementById("plans-container").innerHTML = list.map((p) => `
        <div class="plan-card">
          <div style="font-size:15px;font-weight:900;margin-bottom:8px;">${p.title}</div>
          <div class="plan-row">
            <div class="plan-img">
              <img src="${p.image_url}" onerror="this.src='{{ fallback }}'" alt="${p.title}" />
              <span class="plan-tag">${p.badge_limit}</span>
            </div>
            <div>
              <div class="p-line"><span>Price</span><b>₹${p.price}</b></div>
              <div class="p-line"><span>Per day income</span><b>₹${p.daily_income}</b></div>
              <div class="p-line"><span>Total</span><b>₹${p.total_income}</b></div>
              <div class="p-line"><span>End day</span><span>${p.end_days} day</span></div>
            </div>
          </div>
          <button type="button" class="btn btn-red" style="width:100%;margin-top:10px;" onclick="buyPlan(${p.id})">Buy Now</button>
        </div>
      `).join("");
    }

    async function buyPlan(id) {
      const res = await fetch("/api/buy-plan/" + id, { method: "POST" });
      const data = await res.json();
      if (!data.ok) return alert(data.error);
      S.user = data.user;
      syncUser();
      alert("Plan purchased!");
    }

    function renderTasks() {
      document.getElementById("tasks-container").innerHTML = S.tasks.map((t) => {
        const cl = S.user?.claims?.find((c) => c.task_id === t.id);
        const st = cl ? cl.status : "Available";
        return `
          <div class="card">
            <div style="display:flex;gap:10px;align-items:center;">
              <img src="${t.image_url}" onerror="this.src='{{ fallback }}'" style="width:54px;height:54px;border-radius:12px;object-fit:cover;" />
              <div style="flex:1;">
                <div style="font-size:14px;font-weight:800;">${t.title} <span style="color:var(--green);">+₹${t.reward_amount}</span></div>
                <div style="font-size:12px;color:#666;">${t.description}</div>
                <div style="font-size:11px;margin-top:2px;">Status: <b>${st}</b></div>
              </div>
            </div>
            <div style="margin-top:8px;display:flex;gap:8px;">
              <a class="btn btn-light" style="text-decoration:none;text-align:center;" href="${t.action_link}" target="_blank">Open Link</a>
              <input class="inp" id="tproof-${t.id}" placeholder="Enter proof / handle / Gmail" style="margin:0;flex:1;" />
            </div>
            <button type="button" class="btn btn-red" style="width:100%;margin-top:8px;" onclick="submitTask(${t.id})">Submit Task for Approval</button>
          </div>
        `;
      }).join("");
    }

    async function submitTask(tid) {
      const proof = document.getElementById("tproof-" + tid).value;
      const res = await fetch("/api/task-claim/" + tid, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ proof })
      });
      const data = await res.json();
      if (!data.ok) return alert(data.error);
      S.user = data.user;
      syncUser();
      alert("Task submitted for admin approval!");
    }

    function openRecharge() {
      setRecAmt(S.minDep);
      document.getElementById("qr-box").style.display = "none";
      document.getElementById("qr-loading").style.display = "none";
      openModal("recharge-modal");
    }

    function setRecAmt(amt) {
      document.getElementById("rec-amount").value = amt;
      const intent = `upi://pay?pa=${encodeURIComponent(S.upiId)}&pn=${encodeURIComponent(S.upiName)}&am=${amt}&cu=INR`;
      document.getElementById("upi-gpay-link").href = intent;
      document.getElementById("upi-phonepe-link").href = intent;
      document.getElementById("upi-paytm-link").href = intent;
    }

    function startQrGeneration() {
      const amt = Number(document.getElementById("rec-amount").value);
      if (amt < S.minDep) return alert("Minimum deposit amount is ₹" + S.minDep);
      setRecAmt(amt);
      document.getElementById("qr-box").style.display = "none";
      document.getElementById("qr-loading").style.display = "block";
      setTimeout(() => {
        const upiUrl = encodeURIComponent(`upi://pay?pa=${S.upiId}&pn=${S.upiName}&am=${amt}&cu=INR`);
        document.getElementById("qr-img").src = `https://api.qrserver.com/v1/create-qr-code/?size=220x220&data=${upiUrl}`;
        document.getElementById("qr-loading").style.display = "none";
        document.getElementById("qr-box").style.display = "block";
      }, 900);
    }

    async function submitRechargeUtr() {
      const amt = Number(document.getElementById("rec-amount").value);
      const utr = document.getElementById("rec-utr").value.trim();
      if (!utr) return alert("Please enter UTR number.");
      const res = await fetch("/api/recharge-utr", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ amount: amt, utr })
      });
      const data = await res.json();
      if (!data.ok) return alert(data.error);
      S.user = data.user;
      closeModal("recharge-modal");
      syncUser();
      alert("Recharge successfully added!");
    }

    function openWithdraw() {
      if (S.user) {
        document.getElementById("wd-upi-id").value = S.user.upi_id || "";
        document.getElementById("wd-upi-name").value = S.user.upi_holder || "";
        document.getElementById("wd-bank-holder").value = S.user.bank_holder || "";
        document.getElementById("wd-bank-acc").value = S.user.bank_account || "";
        document.getElementById("wd-bank-ifsc").value = S.user.bank_ifsc || "";
      }
      openModal("withdraw-modal");
    }

    function togglePayFields() {
      const t = document.getElementById("wd-method-type").value;
      document.getElementById("upi-fields").style.display = t === "upi" ? "block" : "none";
      document.getElementById("bank-fields").style.display = t === "bank" ? "block" : "none";
    }

    async function savePaymentMethod() {
      const res = await fetch("/api/payment-method", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          pay_method: document.getElementById("wd-method-type").value,
          upi_id: document.getElementById("wd-upi-id").value,
          upi_holder: document.getElementById("wd-upi-name").value,
          bank_holder: document.getElementById("wd-bank-holder").value,
          bank_account: document.getElementById("wd-bank-acc").value,
          bank_ifsc: document.getElementById("wd-bank-ifsc").value
        })
      });
      const data = await res.json();
      if (!data.ok) return alert(data.error);
      S.user = data.user;
      alert("Payment method saved!");
    }

    async function submitWithdraw() {
      const amt = Number(document.getElementById("wd-amount").value);
      const res = await fetch("/api/withdraw", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ amount: amt })
      });
      const data = await res.json();
      if (!data.ok) return alert(data.error);
      S.user = data.user;
      closeModal("withdraw-modal");
      syncUser();
      alert("Withdrawal submitted!");
    }

    async function claimDailyBonus() {
      const res = await fetch("/api/daily-bonus", { method: "POST" });
      const data = await res.json();
      if (!data.ok) return alert(data.error);
      S.user = data.user;
      syncUser();
      alert("Daily bonus claimed!");
    }

    async function claimGiftCode() {
      const code = document.getElementById("gift-code-inp").value;
      const res = await fetch("/api/gift-claim", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code })
      });
      const data = await res.json();
      if (!data.ok) return alert(data.error);
      S.user = data.user;
      syncUser();
      alert("Gift code redeemed!");
    }

    async function saveSettings() {
      const res = await fetch("/api/settings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username: document.getElementById("st-name").value,
          password: document.getElementById("st-pass").value
        })
      });
      const data = await res.json();
      if (!data.ok) return alert(data.error);
      S.user = data.user;
      closeModal("settings-modal");
      syncUser();
      alert("Profile updated!");
    }

    async function loginAdmin() {
      const res = await fetch("/api/admin/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          admin_id: document.getElementById("adm-id").value,
          admin_pass: document.getElementById("adm-pass").value
        })
      });
      const data = await res.json();
      if (!data.ok) return alert(data.error);
      closeModal("admin-login-modal");
      document.getElementById("auth-screen").style.display = "none";
      document.getElementById("main-shell").style.display = "none";
      document.getElementById("admin-panel").classList.add("show");
      loadAdminData();
    }

    async function loadAdminData() {
      const res = await fetch("/api/admin/overview");
      const d = await res.json();
      document.getElementById("ad-tasks").innerHTML = d.task_claims.map((c) => `
        <div class="list-item">
          <div><b>${c.user_mobile}</b> · Task #${c.task_id} · <i>${c.proof}</i> (${c.status})</div>
          <div>
            <button type="button" class="btn btn-green" style="padding:5px 10px;" onclick="decideTask(${c.id},'Approved')">Approve</button>
            <button type="button" class="btn btn-red" style="padding:5px 10px;" onclick="decideTask(${c.id},'Rejected')">Reject</button>
          </div>
        </div>
      `).join("") || "No task claims.";

      document.getElementById("ad-withdraws").innerHTML = d.withdrawals.map((w) => `
        <div class="list-item">
          <div><b>₹${w.amount}</b> · ${w.method} (${w.status})</div>
          <div>
            <button type="button" class="btn btn-green" style="padding:5px 10px;" onclick="decideWithdraw(${w.id},'Approved')">Approve</button>
            <button type="button" class="btn btn-red" style="padding:5px 10px;" onclick="decideWithdraw(${w.id},'Rejected')">Reject</button>
          </div>
        </div>
      `).join("") || "No withdrawals.";

      document.getElementById("ad-users").innerHTML = d.users.map((u) =>
        `<div class="list-item"><div><b>${u.username}</b> (${u.mobile}) · Fund ₹${u.available_fund} · Income ₹${u.income_balance}</div></div>`
      ).join("");
    }

    async function decideTask(id, status) {
      await fetch(`/api/admin/task-claim/${id}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status })
      });
      loadAdminData();
    }

    async function decideWithdraw(id, status) {
      await fetch(`/api/admin/withdraw/${id}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status })
      });
      loadAdminData();
    }

    async function adminSaveConfig() {
      await fetch("/api/admin/config", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          site_name: document.getElementById("ad-site").value,
          logo_url: document.getElementById("ad-logo").value,
          theme_key: document.getElementById("ad-theme").value,
          upi_id: document.getElementById("ad-upi").value,
          upi_payee_name: document.getElementById("ad-upi-name").value,
          min_deposit: Number(document.getElementById("ad-mindep").value),
          min_withdrawal: Number(document.getElementById("ad-minwd").value),
          telegram_support_url: document.getElementById("ad-tg").value,
          gift_channel_url: document.getElementById("ad-gift-tg").value
        })
      });
      window.location.reload();
    }

    async function adminAddPlan() {
      await fetch("/api/admin/plan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: document.getElementById("ad-ptitle").value || "New Plan",
          image_url: document.getElementById("ad-pimg").value,
          category: document.getElementById("ad-pcat").value,
          price: Number(document.getElementById("ad-pprice").value),
          daily_income: Number(document.getElementById("ad-pdaily").value),
          total_income: Number(document.getElementById("ad-ptotal").value),
          end_days: Number(document.getElementById("ad-pdays").value)
        })
      });
      window.location.reload();
    }

    async function adminAddGift() {
      await fetch("/api/admin/gift", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          code: document.getElementById("ad-gcode").value,
          amount: Number(document.getElementById("ad-gamt").value)
        })
      });
      alert("Gift code created!");
    }

    function exitAdmin() {
      document.getElementById("admin-panel").classList.remove("show");
      document.getElementById("auth-screen").style.display = "flex";
    }

    function copyRef(withUrl) {
      if (!S.user) return;
      const val = withUrl ? `${window.location.origin}?ref=${S.user.referral_code}` : S.user.referral_code;
      navigator.clipboard?.writeText(val);
      alert("Copied: " + val);
    }

    async function logoutUser() {
      await fetch("/api/logout", { method: "POST" });
      window.location.reload();
    }

    function openModal(id) { document.getElementById(id).classList.add("show"); }
    function closeModal(id) { document.getElementById(id).classList.remove("show"); }

    function syncUser() {
      const u = S.user;
      if (!u) return;
      renderTasks();
      document.getElementById("inc-val").textContent = "₹" + u.income_balance;
      document.getElementById("inv-val").textContent = "₹" + u.total_invested;
      document.getElementById("orders-list").innerHTML = u.orders.length ? u.orders.map((o) =>
        `<div class="list-item"><div><b>${o.plan_title}</b> (${o.status})<br><span style="color:#666;">Daily ₹${o.daily_income} · Total ₹${o.total_income} · ${o.end_days}d · ${o.bought_at}</span></div><b>₹${o.price}</b></div>`
      ).join("") : `<div style="text-align:center;padding:12px;font-size:12px;color:#666;">No plans purchased yet.</div>`;

      document.getElementById("task-done-val").textContent = u.approved_tasks_count;
      document.getElementById("task-earn-val").textContent = "₹" + u.approved_task_earnings;

      document.getElementById("ref-count-big").textContent = u.refer_count;
      document.getElementById("ref-stat-users").textContent = u.refer_count;
      document.getElementById("ref-code-show").textContent = u.referral_code;
      document.getElementById("ref-link-show").textContent = `${window.location.origin}?ref=${u.referral_code}`;
      document.getElementById("ref-members-list").innerHTML = u.referrals.length ? u.referrals.map((r) =>
        `<div class="list-item"><span>${r.username} (UID ${r.uid})</span><span>${r.mobile}</span></div>`
      ).join("") : `<div style="font-size:12px;color:#666;">No referrals yet.</div>`;

      document.getElementById("p-avatar").src = u.avatar_url;
      document.getElementById("p-name").textContent = u.username;
      document.getElementById("p-uid").textContent = `UID: ${u.uid} · ${u.masked_mobile}`;
      document.getElementById("p-vip").textContent = u.vip_level;
      document.getElementById("p-fund").textContent = "₹" + u.available_fund;
      document.getElementById("p-inc").textContent = "₹" + u.income_balance;
      document.getElementById("wd-big-inc").textContent = "₹" + u.income_balance;
      document.getElementById("rec-big-bal").textContent = "₹" + (u.available_fund + u.recharge_balance);

      document.getElementById("rec-hist-list").innerHTML = u.recharges.map((r) => `<div class="list-item"><span>₹${r.amount} · UTR ${r.utr}</span><span>${r.status}</span></div>`).join("") || "No recharges yet.";
      document.getElementById("wd-hist-list").innerHTML = u.withdrawals.map((w) => `<div class="list-item"><span>₹${w.amount} · ${w.method}</span><span>${w.status}</span></div>`).join("") || "No withdrawals yet.";
      document.getElementById("bonus-history").innerHTML = u.bonuses.map((b) => `<div>+₹${b.amount} on ${b.at}</div>`).join("") || "No bonus claims yet.";
      document.getElementById("gift-history").innerHTML = u.gifts.map((g) => `<div>${g.code}: +₹${g.amount} (${g.at})</div>`).join("") || "No gift codes redeemed yet.";
    }

    boot();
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
        return jsonify({"ok": False, "error": "Enter a valid mobile number."}), 400
    if len(pw) < 8 or not re.search(r"\d", pw):
        return jsonify({"ok": False, "error": "Password must be at least 8 characters and include at least 1 number."}), 400
    if pw != cpw:
        return jsonify({"ok": False, "error": "Password and confirm password must match."}), 400
    if User.query.filter_by(mobile=mobile).first():
        return jsonify({"ok": False, "error": "This mobile number is already registered (1 account per number)."}), 409

    uid = str(random.randint(100000, 999999))
    while User.query.filter_by(uid=uid).first():
        uid = str(random.randint(100000, 999999))

    u = User(
        uid=uid,
        username=f"User{random.randint(1000, 9999)}",
        mobile=mobile,
        password_hash=generate_password_hash(pw),
        referral_code=f"CV{uid}",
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
        return jsonify({"ok": False, "error": "Account is suspended."}), 403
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
        return jsonify({"ok": False, "error": "Insufficient balance. Recharge first."}), 400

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


@app.post("/api/task-claim/<int:tid>")
def api_task_claim(tid):
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    Task.query.get_or_404(tid)
    d = request.get_json(silent=True) or {}
    proof = (str(d.get("proof") or "")).strip()
    if not proof:
        return jsonify({"ok": False, "error": "Please enter proof details."}), 400
    db.session.add(TaskClaim(user_id=u.id, task_id=tid, proof=proof, status="Pending"))
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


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
        return jsonify({"ok": False, "error": "Enter a valid UTR reference."}), 400

    u.recharge_balance += amt
    u.available_fund += amt
    db.session.add(RechargeOrder(user_id=u.id, amount=amt, method="UPI QR", utr=utr, status="Approved"))
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/payment-method")
def api_payment_method():
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    d = request.get_json(silent=True) or {}
    u.pay_method = "bank" if d.get("pay_method") == "bank" else "upi"
    u.upi_id = (str(d.get("upi_id") or "")).strip()
    u.upi_holder = (str(d.get("upi_holder") or "")).strip()
    u.bank_holder = (str(d.get("bank_holder") or "")).strip()
    u.bank_account = (str(d.get("bank_account") or "")).strip()
    u.bank_ifsc = (str(d.get("bank_ifsc") or "")).strip().upper()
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
        return jsonify({"ok": False, "error": "Insufficient income balance."}), 400

    summary = f"UPI: {u.upi_id} ({u.upi_holder})" if u.pay_method == "upi" else f"Bank: {u.bank_account} / {u.bank_ifsc}"
    if (u.pay_method == "upi" and not u.upi_id) or (u.pay_method == "bank" and (not u.bank_account or not u.bank_ifsc)):
        return jsonify({"ok": False, "error": "Save UPI or Bank details first."}), 400

    u.income_balance -= amt
    u.available_fund = max(0, u.available_fund - amt)
    db.session.add(WithdrawOrder(user_id=u.id, amount=amt, payout_summary=summary, status="Pending"))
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
        return jsonify({"ok": False, "error": "Already claimed today's bonus."}), 400
    u.last_bonus_date = today
    u.income_balance += cfg.daily_bonus_amount
    u.available_fund += cfg.daily_bonus_amount
    db.session.add(BonusLog(user_id=u.id, amount=cfg.daily_bonus_amount))
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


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
        return jsonify({"ok": False, "error": "You already claimed this gift code."}), 400
    gc.used_users += 1
    u.income_balance += gc.amount
    u.available_fund += gc.amount
    db.session.add(GiftClaim(user_id=u.id, gift_id=gc.id, code=gc.code, amount=gc.amount))
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/settings")
def api_settings():
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    d = request.get_json(silent=True) or {}
    if d.get("username"):
        u.username = str(d["username"]).strip()
    if d.get("password"):
        pw = str(d["password"])
        if len(pw) < 8 or not re.search(r"\d", pw):
            return jsonify({"ok": False, "error": "Password must be at least 8 chars + 1 number."}), 400
        u.password_hash = generate_password_hash(pw)
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/admin/login")
def api_admin_login():
    d = request.get_json(silent=True) or {}
    if str(d.get("admin_id") or "").strip() == "7987546" and str(d.get("admin_pass") or "") == "arush300":
        session["admin_auth"] = True
        return jsonify({"ok": True})
    return jsonify({"ok": False, "error": "Invalid admin credentials."}), 401


@app.get("/api/admin/overview")
def api_admin_overview():
    if not is_admin_logged():
        return jsonify({"ok": False}), 403
    claims = TaskClaim.query.order_by(TaskClaim.created_at.desc()).limit(30).all()
    wds = WithdrawOrder.query.order_by(WithdrawOrder.created_at.desc()).limit(30).all()
    users = User.query.order_by(User.created_at.desc()).limit(30).all()
    return jsonify({
        "task_claims": [
            {
                "id": c.id,
                "user_mobile": User.query.get(c.user_id).mobile if User.query.get(c.user_id) else "-",
                "task_id": c.task_id,
                "proof": c.proof,
                "status": c.status,
            }
            for c in claims
        ],
        "withdrawals": [{"id": w.id, "amount": w.amount, "method": w.payout_summary, "status": w.status} for w in wds],
        "users": [{"username": u.username, "mobile": u.mobile, "available_fund": u.available_fund, "income_balance": u.income_balance} for u in users],
    })


@app.post("/api/admin/task-claim/<int:cid>")
def api_admin_decide_task(cid):
    if not is_admin_logged():
        return jsonify({"ok": False}), 403
    d = request.get_json(silent=True) or {}
    c = TaskClaim.query.get_or_404(cid)
    status = "Approved" if d.get("status") == "Approved" else "Rejected"
    if c.status != "Approved" and status == "Approved":
        t = Task.query.get(c.task_id)
        u = User.query.get(c.user_id)
        if t and u:
            u.income_balance += t.reward_amount
            u.available_fund += t.reward_amount
    c.status = status
    db.session.commit()
    return jsonify({"ok": True})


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
    cfg.upi_payee_name = (str(d.get("upi_payee_name") or cfg.upi_payee_name)).strip()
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
            image_url=(str(d.get("image_url") or IMG["normal_plan"])).strip(),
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


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
