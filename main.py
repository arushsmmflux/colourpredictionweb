import json
import os
import random
import string
import urllib.parse
import urllib.request
import re
from datetime import datetime, date

from flask import Flask, Response, jsonify, make_response, render_template_string, request
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

# ==============================================================================
# 1. TOP-LEVEL EDITABLE CONFIGURATION BLOCK
# ==============================================================================
CONFIG = {
    "SITE_NAME": "Kit Kat Rewards",
    "CURRENCY": "₹",
    "MIN_INVESTMENT": 220,
    "MIN_DEPOSIT": 220,
    "MIN_WITHDRAWAL": 150,
    "SIGNUP_BONUS": 20,
    "DAILY_BONUS": 15,
    "REFERRAL_COMMISSION_PCT": 5,
    "REFERRAL_MILESTONE_COUNT": 10,
    "REFERRAL_MILESTONE_BONUS": 100,
    "ADMIN_ID": os.environ.get("ADMIN_ID", "7987546"),
    "ADMIN_PASS": os.environ.get("ADMIN_PASS", "arush300"),
    "UPI_ID": "kitkat.pay@upi",
    "UPI_PAYEE_NAME": "Kit Kat Rewards",
    "RANDOM_POPUP_DELAY_MS": 120000,
    "ACTIVITY_BADGE_TEXT": "LIVE PURCHASES",
    "DEFAULT_LOGO_URL": "https://ibb.co/Nd1c6KdN",
    "DEFAULT_AUTH_BG_URL": "https://ibb.co/DggJRs03",
    "DEFAULT_BONUS_BANNER_URL": "https://ibb.co/3mRr9kRb",
    "DEFAULT_SUPPORT_URL": "https://t.me",
    "DEFAULT_GIFT_CHANNEL_URL": "https://t.me",
    "ACTIVITY_BUYER_NAMES": [
        "Aarav Sharma", "Vihaan Verma", "Aditya Patel", "Sai Krishnan", "Arjun Nair",
        "Reyansh Gupta", "Ayaan Khan", "Krishna Joshi", "Ishaan Kulkarni", "Rohan Mehta",
        "Kabir Malhotra", "Ananya Iyer", "Diya Reddy", "Aadhya Chatterjee", "Saanvi Deshmukh",
        "Kiara Banerjee", "Myra Kapoor", "Riya Choudhury", "Ira Sengupta", "Anvi Agarwal",
        "Pranav Tiwari", "Siddharth Yadav", "Karthik Menon", "Harshvardhan Rao", "Raghavendra Hegde",
        "Nikhil Pandey", "Varun Dubey", "Aakash Mishra", "Samarth Bhosale", "Yashwant Sawant",
        "Devansh Chaturvedi", "Shivansh Trivedi", "Manav Saxena", "Dhruv Rathore", "Kunal Solanki",
        "Tushar Chauhan", "Aryan Tomar", "Lakshya Thakur", "Shaurya Sisodia", "Darshan Gowda",
        "Chandan Shetty", "Pavan Kamath", "Tejas Pai", "Prateek Sen", "Sourav Das",
        "Subham Ghosh", "Debashish Roy", "Abhishek Mukherjee", "Ritwik Bose", "Sayan Dutta",
        "Pooja Nair", "Shruti Menon", "Neha Kulkarni", "Sneha Patil", "Swati Deshpande",
        "Kavita Joshi", "Meera Iyer", "Divya Krishnan", "Nandini Rao", "Pallavi Hegde",
        "Bhavana Shetty", "Anjali Verma", "Priyanka Sharma", "Sakshi Gupta", "Tanvi Mehta",
        "Aditi Kapoor", "Niharika Malhotra", "Vaishali Tiwari", "Shreya Pandey", "Komal Yadav",
        "Rashmi Mishra", "Preeti Dubey", "Simran Kaur", "Harpreet Gill", "Jasleen Sandhu",
        "Gurpreet Sidhu", "Amanpreet Brar", "Farhan Sheikh", "Zoya Siddiqui", "Amina Ansari",
        "Rohan Deshpande", "Omkar Jadhav", "Sanket Shinde", "Rushikesh More", "Akshay Pawar",
        "Suraj Gaikwad", "Prasad Kadam", "Amol Chavan", "Sandeep Nikam", "Yogesh Kale",
        "Vikramaditya Singh", "Rajveer Rathore", "Yuvraj Shekhawat", "Mahavir Choudhary", "Mahesh Bishnoi",
        "Suresh Jangid", "Ramesh Suthar", "Dinesh Mali", "Naresh Kumawat", "Mukesh Gehlot",
        "Deepak Bhargava", "Gaurav Mathur", "Ankit Vijay", "Mayank Jain", "Piyush Khandelwal",
        "Harshil Shah", "Jay Patel", "Meet Desai", "Kevan Parikh", "Dhaval Modi",
        "Chirag Trivedi", "Bhargav Bhatt", "Hardik Vyas", "Jigar Mehta", "Nimit Panchal",
        "Riddhi Shah", "Kruti Patel", "Janki Desai", "Bhumi Parekh", "Kinjal Modi",
        "Hiral Trivedi", "Falguni Bhatt", "Payal Vyas", "Mansi Joshi", "Urvi Dave",
        "Srinivas Murthy", "Venkatesh Prasad", "Ramesh Babu", "Prakash Naidu", "Kiran Kumar",
        "Madhukar Reddy", "Sudheer Raju", "Phani Kumar", "Srikanth Varma", "Bharath Simha",
        "Lavanya Reddy", "Spandana Rao", "Keerthana Nair", "Meghana Hegde", "Harshitha Gowda",
        "Aishwarya Iyer", "Poornima Menon", "Shweta Kulkarni", "Chaitra Shetty", "Deepika Nair",
        "Madhuri Dixit", "Rekha Sharma", "Sunita Verma", "Geeta Kapoor", "Suman Tiwari",
        "Rita Pandey", "Anita Yadav", "Seema Mishra", "Babita Dubey", "Kiran Rajput",
        "Arvind Kejri", "Rakesh Rawat", "Pankaj Negi", "Mohit Bisht", "Sanjay Bhatt",
        "Vinod Joshi", "Ashok Pant", "Rajesh Kandpal", "Hemant Pande", "Dheeraj Upreti",
        "Bipin Rawat", "Tarun Chauhan", "Nitin Verma", "Chetan Sharma", "Kapil Gupta",
        "Sumit Malhotra", "Vivek Kapoor", "Alok Tiwari", "Atul Pandey", "Prashant Yadav",
        "Sudhir Mishra", "Naveen Dubey", "Ajay Singh", "Vijay Rathore", "Sanjeev Thakur",
        "Manoj Kumar", "Pradeep Nair", "Satish Menon", "Umesh Kulkarni", "Rakesh Patil",
        "Dharmendra Sawant", "Shailendra Jadhav", "Ravindra Shinde", "Mahendra More", "Jagdish Pawar",
        "Kailash Gaikwad", "Babulal Kadam", "Gopal Chavan", "Mohan Nikam", "Ramakrishna Kale",
        "Lakshminarayana Rao", "Narayana Murthy", "Suryanarayana Raju", "Satyanarayana Reddy", "Subrahmanyam Iyer",
        "Chandrashekhar Joshi", "Purushottam Kulkarni", "Balakrishna Naidu", "Radhakrishnan Nair", "Janardhan Menon",
        "Satyajit Ray", "Rabindranath Tagore", "Subhas Bose", "Arindam Chatterjee", "Kaushik Banerjee",
        "Anirban Sen", "Indranil Das", "Rajarshi Ghosh", "Swarnava Roy", "Dipanjan Mukherjee",
        "Moumita Bose", "Tiyasa Dutta", "Sohini Sarkar", "Rituparna Sen", "Aparajita Das",
        "Anwesha Ghosh", "Bidisha Roy", "Chandrayee Mukherjee", "Debolina Chatterjee", "Esha Banerjee",
    ],
    "BANNERS": [
        "https://ibb.co/Nd1c6KdN",
        "https://ibb.co/DggJRs03",
        "https://ibb.co/3mRr9kRb",
        "https://ibb.co/MkCxWC28",
    ],
    "PRODUCTS": [
        {
            "category": "normal",
            "badge_limit": "Daily ROI • Normal",
            "title": "Kit Kat Starter Pack",
            "description": "Entry daily-return plan with steady automated accrual.",
            "image_url": "https://ibb.co/vCQqPgxp",
            "price": 220.0,
            "daily_income": 22.0,
            "total_income": 660.0,
            "end_days": 30,
        },
        {
            "category": "normal",
            "badge_limit": "Daily ROI • Normal",
            "title": "Kit Kat Crunch Boost",
            "description": "Balanced growth pack designed for consistent daily payouts.",
            "image_url": "https://ibb.co/FLydCTt1",
            "price": 550.0,
            "daily_income": 58.0,
            "total_income": 1740.0,
            "end_days": 30,
        },
        {
            "category": "normal",
            "badge_limit": "Daily ROI • Normal",
            "title": "Kit Kat Wafer Pro",
            "description": "Higher daily yield tier with priority settlement speed.",
            "image_url": "https://ibb.co/5XsDdQhs",
            "price": 1200.0,
            "daily_income": 135.0,
            "total_income": 4050.0,
            "end_days": 30,
        },
        {
            "category": "normal",
            "badge_limit": "Daily ROI • Normal",
            "title": "Kit Kat Gold Reserve",
            "description": "Expanded daily return allocation for active members.",
            "image_url": "https://ibb.co/6GsDrBP",
            "price": 2500.0,
            "daily_income": 295.0,
            "total_income": 8850.0,
            "end_days": 30,
        },
        {
            "category": "vip",
            "badge_limit": "VIP Tier • High Yield",
            "title": "Kit Kat VIP Royale",
            "description": "Exclusive VIP daily-return plan with enhanced multiplier.",
            "image_url": "https://ibb.co/5hW1NQq7",
            "price": 5000.0,
            "daily_income": 625.0,
            "total_income": 18750.0,
            "end_days": 30,
        },
        {
            "category": "vip",
            "badge_limit": "VIP Tier • Diamond",
            "title": "Kit Kat VIP Imperial",
            "description": "Flagship VIP daily-return pool with maximum return rate.",
            "image_url": "https://ibb.co/9974jTnr",
            "price": 10000.0,
            "daily_income": 1350.0,
            "total_income": 40500.0,
            "end_days": 30,
        },
    ],
    "TASKS": [
        {
            "title": "Join Official Telegram Bot #1",
            "description": "Open the official Telegram bot and complete the quick start prompt.",
            "action_link": "https://t.me",
            "image_url": "https://ibb.co/Nd1c6KdN",
            "reward_amount": 10.0,
        },
        {
            "title": "Join Official Telegram Bot #2",
            "description": "Launch the partner Telegram bot and verify your session.",
            "action_link": "https://t.me",
            "image_url": "https://ibb.co/DggJRs03",
            "reward_amount": 10.0,
        },
        {
            "title": "Complete Reward Bot Mission #3",
            "description": "Open the Telegram rewards bot and follow the bot instructions.",
            "action_link": "https://t.me",
            "image_url": "https://ibb.co/3mRr9kRb",
            "reward_amount": 45.0,
        },
        {
            "title": "Complete Reward Bot Mission #4",
            "description": "Visit the Telegram task bot and claim your bot check-in.",
            "action_link": "https://t.me",
            "image_url": "https://ibb.co/MkCxWC28",
            "reward_amount": 45.0,
        },
        {
            "title": "Daily Telegram Bot Check-In #5",
            "description": "Open the Telegram alert bot to activate daily reward updates.",
            "action_link": "https://t.me",
            "image_url": "https://ibb.co/vCQqPgxp",
            "reward_amount": 20.0,
        },
    ],
}

# ==============================================================================
# FLASK & DATABASE SETUP
# ==============================================================================
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "kitkat-rewards-secret-key-2026")
db_path = os.environ.get("DATABASE_URL", "sqlite:///kitkat_rewards.db")
if db_path.startswith("postgres://"):
    db_path = db_path.replace("postgres://", "postgresql://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = db_path
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

_IMG_CACHE = {}


def _fallback_svg_bytes(label="Kit Kat Rewards"):
    safe_label = re.sub(r"[^A-Za-z0-9 &₹.-]", "", label)[:24] or "Kit Kat Rewards"
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="480" height="240" viewBox="0 0 480 240">'
        f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#e60023"/><stop offset="100%" stop-color="#990016"/>'
        f'</linearGradient></defs>'
        f'<rect width="480" height="240" rx="20" fill="url(#g)"/>'
        f'<rect x="18" y="18" width="444" height="204" rx="14" fill="none" stroke="rgba(255,255,255,0.35)" stroke-width="2"/>'
        f'<text x="240" y="112" text-anchor="middle" fill="#ffffff" font-family="Arial,sans-serif" font-size="28" font-weight="bold">{safe_label}</text>'
        f'<text x="240" y="146" text-anchor="middle" fill="rgba(255,255,255,0.85)" font-family="Arial,sans-serif" font-size="14">Daily Rewards &amp; Investment</text>'
        f'</svg>'
    ).encode("utf-8")
    return svg, "image/svg+xml"


@app.route("/api/img-proxy")
def api_img_proxy():
    target_url = (request.args.get("url") or "").strip()
    if not target_url.startswith(("http://", "https://")):
        data, mime = _fallback_svg_bytes("Kit Kat Rewards")
        return Response(data, mimetype=mime)

    if target_url in _IMG_CACHE:
        data, mime = _IMG_CACHE[target_url]
        return Response(data, mimetype=mime, headers={"Cache-Control": "public, max-age=3600"})

    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        }
        req = urllib.request.Request(target_url, headers=headers)
        with urllib.request.urlopen(req, timeout=8) as resp:
            ctype = (resp.headers.get("Content-Type") or "").lower()
            raw = resp.read()

            if ctype.startswith("image/"):
                _IMG_CACHE[target_url] = (raw, ctype.split(";")[0].strip())
                return Response(raw, mimetype=ctype.split(";")[0].strip(), headers={"Cache-Control": "public, max-age=3600"})

            html_text = raw.decode("utf-8", errors="ignore")
            m_og = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']', html_text, re.I)
            if not m_og:
                m_og = re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']', html_text, re.I)
            if not m_og:
                m_og = re.search(r'https://i\.ibb\.co/[A-Za-z0-9_-]+/[^\s"\'<>]+', html_text)

            direct_img = ""
            if m_og:
                direct_img = m_og.group(1) if m_og.lastindex else m_og.group(0)

            if direct_img and direct_img.startswith(("http://", "https://")):
                req2 = urllib.request.Request(direct_img, headers=headers)
                with urllib.request.urlopen(req2, timeout=8) as resp2:
                    ctype2 = (resp2.headers.get("Content-Type") or "image/jpeg").split(";")[0].strip()
                    raw2 = resp2.read()
                    if raw2:
                        _IMG_CACHE[target_url] = (raw2, ctype2)
                        return Response(raw2, mimetype=ctype2, headers={"Cache-Control": "public, max-age=3600"})
    except Exception:
        pass

    data, mime = _fallback_svg_bytes("Kit Kat Rewards")
    return Response(data, mimetype=mime, headers={"Cache-Control": "public, max-age=300"})


# ==============================================================================
# 2. DATABASE SCHEMA (SQLITE / SQLALCHEMY)
# ==============================================================================
class SiteConfig(db.Model):
    __tablename__ = "site_config"
    id = db.Column(db.Integer, primary_key=True)
    site_name = db.Column(db.String(120), default=CONFIG["SITE_NAME"])
    logo_url = db.Column(db.String(500), default=CONFIG["DEFAULT_LOGO_URL"])
    auth_bg_url = db.Column(db.String(500), default=CONFIG["DEFAULT_AUTH_BG_URL"])
    bonus_banner_url = db.Column(db.String(500), default=CONFIG["DEFAULT_BONUS_BANNER_URL"])
    theme_key = db.Column(db.String(40), default="red_white")
    upi_id = db.Column(db.String(120), default=CONFIG["UPI_ID"])
    upi_payee_name = db.Column(db.String(120), default=CONFIG["UPI_PAYEE_NAME"])
    min_deposit = db.Column(db.Float, default=float(CONFIG["MIN_DEPOSIT"]))
    min_withdrawal = db.Column(db.Float, default=float(CONFIG["MIN_WITHDRAWAL"]))
    daily_bonus_amount = db.Column(db.Float, default=float(CONFIG["DAILY_BONUS"]))
    online_users_count = db.Column(db.Integer, default=1482)
    referral_commission_pct = db.Column(db.Float, default=float(CONFIG["REFERRAL_COMMISSION_PCT"]))
    referral_milestone_count = db.Column(db.Integer, default=int(CONFIG["REFERRAL_MILESTONE_COUNT"]))
    referral_milestone_bonus = db.Column(db.Float, default=float(CONFIG["REFERRAL_MILESTONE_BONUS"]))
    telegram_support_url = db.Column(db.String(500), default=CONFIG["DEFAULT_SUPPORT_URL"])
    gift_channel_url = db.Column(db.String(500), default=CONFIG["DEFAULT_GIFT_CHANNEL_URL"])

    def to_dict(self):
        return {
            "id": self.id,
            "site_name": self.site_name,
            "logo_url": self.logo_url,
            "auth_bg_url": self.auth_bg_url,
            "bonus_banner_url": self.bonus_banner_url,
            "theme_key": self.theme_key,
            "upi_id": self.upi_id,
            "upi_payee_name": self.upi_payee_name,
            "min_deposit": self.min_deposit,
            "min_withdrawal": self.min_withdrawal,
            "min_investment": float(CONFIG["MIN_INVESTMENT"]),
            "daily_bonus_amount": self.daily_bonus_amount,
            "online_users_count": self.online_users_count,
            "referral_commission_pct": self.referral_commission_pct,
            "referral_milestone_count": self.referral_milestone_count,
            "referral_milestone_bonus": self.referral_milestone_bonus,
            "telegram_support_url": self.telegram_support_url,
            "gift_channel_url": self.gift_channel_url,
            "currency": CONFIG["CURRENCY"],
            "random_popup_delay_ms": CONFIG["RANDOM_POPUP_DELAY_MS"],
            "activity_badge_text": CONFIG["ACTIVITY_BADGE_TEXT"],
            "activity_buyer_names": CONFIG["ACTIVITY_BUYER_NAMES"],
        }


class Announcement(db.Model):
    __tablename__ = "announcements"
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(500), nullable=False)
    is_active = db.Column(db.Boolean, default=True)


class Banner(db.Model):
    __tablename__ = "banners"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), default="Promo Banner")
    image_url = db.Column(db.String(500), nullable=False)
    sort_order = db.Column(db.Integer, default=1)


class Plan(db.Model):
    __tablename__ = "plans"
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(20), default="normal")
    badge_limit = db.Column(db.String(80), default="Daily ROI")
    title = db.Column(db.String(140), nullable=False)
    description = db.Column(db.String(400), default="")
    image_url = db.Column(db.String(500), nullable=False)
    price = db.Column(db.Float, nullable=False)
    daily_income = db.Column(db.Float, nullable=False)
    total_income = db.Column(db.Float, nullable=False)
    end_days = db.Column(db.Integer, default=30)
    is_active = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            "id": self.id,
            "category": self.category,
            "badge_limit": self.badge_limit,
            "title": self.title,
            "description": self.description,
            "image_url": self.image_url,
            "price": self.price,
            "daily_income": self.daily_income,
            "total_income": self.total_income,
            "end_days": self.end_days,
            "is_active": self.is_active,
        }


class Task(db.Model):
    __tablename__ = "tasks"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.String(400), default="")
    action_link = db.Column(db.String(500), default="https://t.me")
    image_url = db.Column(db.String(500), default="https://ibb.co/Nd1c6KdN")
    reward_amount = db.Column(db.Float, nullable=False)
    is_active = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "action_link": self.action_link,
            "image_url": self.image_url,
            "reward_amount": self.reward_amount,
            "is_active": self.is_active,
        }


class GiftCode(db.Model):
    __tablename__ = "gift_codes"
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(60), unique=True, nullable=False)
    amount = db.Column(db.Float, nullable=False)
    max_users = db.Column(db.Integer, default=100)
    used_users = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    uid = db.Column(db.String(6), unique=True, nullable=False)
    username = db.Column(db.String(100), nullable=False)
    mobile = db.Column(db.String(25), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    avatar_url = db.Column(db.String(500), default="")
    referral_code = db.Column(db.String(16), unique=True, nullable=False)
    invited_by = db.Column(db.String(16), nullable=True)
    recharge_balance = db.Column(db.Float, default=0.0)
    income_balance = db.Column(db.Float, default=0.0)
    available_fund = db.Column(db.Float, default=0.0)
    total_invested = db.Column(db.Float, default=0.0)
    saved_methods_json = db.Column(db.Text, default="[]")
    selected_method_id = db.Column(db.String(40), default="")
    last_bonus_date = db.Column(db.String(20), default="")
    is_blocked = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def get_methods(self):
        try:
            data = json.loads(self.saved_methods_json or "[]")
            return data if isinstance(data, list) else []
        except Exception:
            return []

    def set_methods(self, methods):
        self.saved_methods_json = json.dumps(methods)

    def to_dict(self):
        referrals = User.query.filter_by(invited_by=self.referral_code).order_by(User.id.desc()).all()
        ref_list = [
            {
                "uid": r.uid,
                "username": r.username,
                "mobile_masked": (r.mobile[:2] + "******" + r.mobile[-2:]) if len(r.mobile) >= 4 else r.mobile,
                "joined_at": r.created_at.strftime("%Y-%m-%d"),
            }
            for r in referrals
        ]
        return {
            "id": self.id,
            "uid": self.uid,
            "username": self.username,
            "mobile": self.mobile,
            "avatar_url": self.avatar_url,
            "referral_code": self.referral_code,
            "invited_by": self.invited_by or "",
            "recharge_balance": round(self.recharge_balance, 2),
            "income_balance": round(self.income_balance, 2),
            "available_fund": round(self.available_fund, 2),
            "total_invested": round(self.total_invested, 2),
            "saved_methods": self.get_methods(),
            "selected_method_id": self.selected_method_id or "",
            "last_bonus_date": self.last_bonus_date or "",
            "is_blocked": self.is_blocked,
            "referrals_count": len(ref_list),
            "referrals": ref_list,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M"),
        }


class UserOrder(db.Model):
    __tablename__ = "user_orders"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    plan_id = db.Column(db.Integer, db.ForeignKey("plans.id"), nullable=False)
    plan_title = db.Column(db.String(140), nullable=False)
    price = db.Column(db.Float, nullable=False)
    daily_income = db.Column(db.Float, nullable=False)
    total_income = db.Column(db.Float, nullable=False)
    end_days = db.Column(db.Integer, default=30)
    status = db.Column(db.String(30), default="Active")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "plan_id": self.plan_id,
            "plan_title": self.plan_title,
            "price": self.price,
            "daily_income": self.daily_income,
            "total_income": self.total_income,
            "end_days": self.end_days,
            "status": self.status,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M"),
        }


class TaskClaim(db.Model):
    __tablename__ = "task_claims"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    task_id = db.Column(db.Integer, db.ForeignKey("tasks.id"), nullable=False)
    reward_amount = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class RechargeOrder(db.Model):
    __tablename__ = "recharge_orders"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    method = db.Column(db.String(80), default="UPI QR")
    utr = db.Column(db.String(80), unique=True, nullable=False)
    status = db.Column(db.String(30), default="Pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self, user=None):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "user_uid": user.uid if user else "",
            "user_mobile": user.mobile if user else "",
            "username": user.username if user else "",
            "amount": self.amount,
            "method": self.method,
            "utr": self.utr,
            "status": self.status,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M"),
        }


class WithdrawOrder(db.Model):
    __tablename__ = "withdraw_orders"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    method_type = db.Column(db.String(40), default="UPI")
    method_details = db.Column(db.String(260), nullable=False)
    status = db.Column(db.String(30), default="Pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self, user=None):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "user_uid": user.uid if user else "",
            "user_mobile": user.mobile if user else "",
            "username": user.username if user else "",
            "amount": self.amount,
            "method_type": self.method_type,
            "method_details": self.method_details,
            "status": self.status,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M"),
        }


class BonusLog(db.Model):
    __tablename__ = "bonus_logs"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "amount": self.amount,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M"),
        }


class GiftClaim(db.Model):
    __tablename__ = "gift_claims"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    code = db.Column(db.String(60), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "code": self.code,
            "amount": self.amount,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M"),
        }


# ==============================================================================
# SEEDING HELPERS
# ==============================================================================
def _gen_uid():
    for _ in range(50):
        cand = "".join(random.choices(string.digits, k=6))
        if not User.query.filter_by(uid=cand).first():
            return cand
    return str(random.randint(100000, 999999))


def _gen_ref_code():
    for _ in range(50):
        cand = "KKR" + "".join(random.choices(string.ascii_uppercase + string.digits, k=5))
        if not User.query.filter_by(referral_code=cand).first():
            return cand
    return "KKR" + str(random.randint(10000, 99999))


def seed_database():
    db.create_all()

    if not SiteConfig.query.first():
        cfg = SiteConfig(
            id=1,
            site_name=CONFIG["SITE_NAME"],
            logo_url=CONFIG["DEFAULT_LOGO_URL"],
            auth_bg_url=CONFIG["DEFAULT_AUTH_BG_URL"],
            bonus_banner_url=CONFIG["DEFAULT_BONUS_BANNER_URL"],
            theme_key="red_white",
            upi_id=CONFIG["UPI_ID"],
            upi_payee_name=CONFIG["UPI_PAYEE_NAME"],
            min_deposit=float(CONFIG["MIN_DEPOSIT"]),
            min_withdrawal=float(CONFIG["MIN_WITHDRAWAL"]),
            daily_bonus_amount=float(CONFIG["DAILY_BONUS"]),
            online_users_count=1482,
            referral_commission_pct=float(CONFIG["REFERRAL_COMMISSION_PCT"]),
            referral_milestone_count=int(CONFIG["REFERRAL_MILESTONE_COUNT"]),
            referral_milestone_bonus=float(CONFIG["REFERRAL_MILESTONE_BONUS"]),
            telegram_support_url=CONFIG["DEFAULT_SUPPORT_URL"],
            gift_channel_url=CONFIG["DEFAULT_GIFT_CHANNEL_URL"],
        )
        db.session.add(cfg)

    if Announcement.query.count() == 0:
        db.session.add(
            Announcement(
                text=f"Welcome to {CONFIG['SITE_NAME']}! Min Deposit ₹{CONFIG['MIN_DEPOSIT']} • Min Withdrawal ₹{CONFIG['MIN_WITHDRAWAL']} • Daily rewards & tasks active.",
                is_active=True,
            )
        )

    if Banner.query.count() == 0:
        for idx, url in enumerate(CONFIG["BANNERS"], start=1):
            db.session.add(Banner(title=f"Featured Banner {idx}", image_url=url, sort_order=idx))

    if Plan.query.count() == 0:
        for p in CONFIG["PRODUCTS"]:
            db.session.add(
                Plan(
                    category=p["category"],
                    badge_limit=p["badge_limit"],
                    title=p["title"],
                    description=p["description"],
                    image_url=p["image_url"],
                    price=float(p["price"]),
                    daily_income=float(p["daily_income"]),
                    total_income=float(p["total_income"]),
                    end_days=int(p["end_days"]),
                    is_active=True,
                )
            )

    if Task.query.count() == 0:
        for t in CONFIG["TASKS"]:
            db.session.add(
                Task(
                    title=t["title"],
                    description=t["description"],
                    action_link=t["action_link"],
                    image_url=t["image_url"],
                    reward_amount=float(t["reward_amount"]),
                    is_active=True,
                )
            )

    if GiftCode.query.count() == 0:
        db.session.add(GiftCode(code="KITKAT20", amount=20.0, max_users=500, used_users=0, is_active=True))
        db.session.add(GiftCode(code="REWARD50", amount=50.0, max_users=250, used_users=0, is_active=True))

    db.session.commit()


with app.app_context():
    seed_database()


def get_current_user():
    uid_cookie = request.cookies.get("kkr_user_uid")
    if not uid_cookie:
        return None
    return User.query.filter_by(uid=uid_cookie).first()


def is_admin_authenticated():
    adm_cookie = request.cookies.get("kkr_admin_auth")
    expected = f"{CONFIG['ADMIN_ID']}:{CONFIG['ADMIN_PASS']}"
    return adm_cookie == expected


# ==============================================================================
# API ROUTES
# ==============================================================================
@app.route("/api/bootstrap")
def api_bootstrap():
    cfg = SiteConfig.query.first()
    ann = Announcement.query.filter_by(is_active=True).order_by(Announcement.id.desc()).first()
    banners = Banner.query.order_by(Banner.sort_order.asc(), Banner.id.asc()).all()
    plans = Plan.query.filter_by(is_active=True).order_by(Plan.id.asc()).all()
    tasks = Task.query.order_by(Task.id.asc()).limit(5).all()

    user = get_current_user()
    claimed_task_ids = []
    orders = []
    recharges = []
    withdrawals = []
    bonuses = []
    gifts = []

    if user:
        claimed_task_ids = [c.task_id for c in TaskClaim.query.filter_by(user_id=user.id).all()]
        orders = [o.to_dict() for o in UserOrder.query.filter_by(user_id=user.id).order_by(UserOrder.id.desc()).all()]
        recharges = [r.to_dict(user) for r in RechargeOrder.query.filter_by(user_id=user.id).order_by(RechargeOrder.id.desc()).all()]
        withdrawals = [w.to_dict(user) for w in WithdrawOrder.query.filter_by(user_id=user.id).order_by(WithdrawOrder.id.desc()).all()]
        bonuses = [b.to_dict() for b in BonusLog.query.filter_by(user_id=user.id).order_by(BonusLog.id.desc()).all()]
        gifts = [g.to_dict() for g in GiftClaim.query.filter_by(user_id=user.id).order_by(GiftClaim.id.desc()).all()]

    return jsonify(
        {
            "ok": True,
            "config": cfg.to_dict(),
            "announcement": ann.text if ann else "",
            "banners": [{"id": b.id, "title": b.title, "image_url": b.image_url, "sort_order": b.sort_order} for b in banners],
            "plans": [p.to_dict() for p in plans],
            "tasks": [t.to_dict() for t in tasks],
            "claimed_task_ids": claimed_task_ids,
            "user": user.to_dict() if user else None,
            "orders": orders,
            "recharges": recharges,
            "withdrawals": withdrawals,
            "bonuses": bonuses,
            "gifts": gifts,
            "is_admin": is_admin_authenticated(),
        }
    )


@app.route("/api/register", methods=["POST"])
def api_register():
    data = request.get_json(silent=True) or {}
    mobile = str(data.get("mobile", "")).strip()
    password = str(data.get("password", ""))
    confirm = str(data.get("confirm_password", ""))
    ref_code = str(data.get("referral_code", "")).strip().upper()
    keep_signed_in = bool(data.get("keep_signed_in", True))

    if len(mobile) < 6:
        return jsonify({"ok": False, "error": "Please enter a valid mobile number."}), 400
    if len(password) < 8 or not any(ch.isdigit() for ch in password):
        return jsonify({"ok": False, "error": "Password must be at least 8 characters and include a number."}), 400
    if password != confirm:
        return jsonify({"ok": False, "error": "Passwords do not match."}), 400
    if User.query.filter_by(mobile=mobile).first():
        return jsonify({"ok": False, "error": "Mobile number is already registered."}), 400

    inviter = None
    if ref_code:
        inviter = User.query.filter_by(referral_code=ref_code).first()
        if not inviter:
            return jsonify({"ok": False, "error": "Invalid referral code."}), 400

    cfg = SiteConfig.query.first()
    signup_bonus = float(CONFIG["SIGNUP_BONUS"])

    username = "Member_" + mobile[-4:]
    new_user = User(
        uid=_gen_uid(),
        username=username,
        mobile=mobile,
        password_hash=generate_password_hash(password),
        referral_code=_gen_ref_code(),
        invited_by=inviter.referral_code if inviter else None,
        recharge_balance=signup_bonus,
        income_balance=0.0,
        available_fund=signup_bonus,
        total_invested=0.0,
    )
    db.session.add(new_user)
    db.session.flush()

    if inviter:
        ref_count = User.query.filter_by(invited_by=inviter.referral_code).count()
        milestone_cnt = int(cfg.referral_milestone_count or CONFIG["REFERRAL_MILESTONE_COUNT"])
        milestone_bonus = float(cfg.referral_milestone_bonus or CONFIG["REFERRAL_MILESTONE_BONUS"])
        if milestone_cnt > 0 and ref_count > 0 and ref_count % milestone_cnt == 0:
            inviter.income_balance = round(inviter.income_balance + milestone_bonus, 2)
            inviter.available_fund = round(inviter.available_fund + milestone_bonus, 2)

    db.session.commit()

    resp = make_response(jsonify({"ok": True, "user": new_user.to_dict(), "message": "Registration successful!"}))
    max_age = 30 * 24 * 3600 if keep_signed_in else None
    resp.set_cookie("kkr_user_uid", new_user.uid, max_age=max_age, httponly=True, samesite="Lax")
    return resp


@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or {}
    mobile = str(data.get("mobile", "")).strip()
    password = str(data.get("password", ""))
    keep_signed_in = bool(data.get("keep_signed_in", True))

    user = User.query.filter_by(mobile=mobile).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"ok": False, "error": "Invalid mobile number or password."}), 401
    if user.is_blocked:
        return jsonify({"ok": False, "error": "Your account has been suspended. Contact support."}), 403

    resp = make_response(jsonify({"ok": True, "user": user.to_dict(), "message": "Logged in successfully!"}))
    max_age = 30 * 24 * 3600 if keep_signed_in else None
    resp.set_cookie("kkr_user_uid", user.uid, max_age=max_age, httponly=True, samesite="Lax")
    return resp


@app.route("/api/logout", methods=["POST"])
def api_logout():
    resp = make_response(jsonify({"ok": True, "message": "Logged out."}))
    resp.delete_cookie("kkr_user_uid")
    return resp


@app.route("/api/invest", methods=["POST"])
def api_invest():
    user = get_current_user()
    if not user:
        return jsonify({"ok": False, "error": "Please sign in first."}), 401
    if user.is_blocked:
        return jsonify({"ok": False, "error": "Account is blocked."}), 403

    data = request.get_json(silent=True) or {}
    plan_id = data.get("plan_id")
    plan = Plan.query.get(plan_id)
    if not plan or not plan.is_active:
        return jsonify({"ok": False, "error": "Selected product is unavailable."}), 404

    price = float(plan.price)
    if price < float(CONFIG["MIN_INVESTMENT"]):
        return jsonify({"ok": False, "error": f"Minimum investment is {CONFIG['CURRENCY']}{CONFIG['MIN_INVESTMENT']}."}), 400

    if user.available_fund < price:
        return jsonify({"ok": False, "error": "Insufficient Available Fund. Please deposit first."}), 400

    user.available_fund = round(user.available_fund - price, 2)
    user.recharge_balance = round(max(0.0, user.recharge_balance - price), 2)
    user.total_invested = round(user.total_invested + price, 2)

    order = UserOrder(
        user_id=user.id,
        plan_id=plan.id,
        plan_title=plan.title,
        price=price,
        daily_income=float(plan.daily_income),
        total_income=float(plan.total_income),
        end_days=int(plan.end_days),
        status="Active",
    )
    db.session.add(order)
    db.session.commit()

    return jsonify(
        {
            "ok": True,
            "message": "Investment confirmed!",
            "user": user.to_dict(),
            "order": order.to_dict(),
        }
    )


@app.route("/api/task-complete/<int:task_id>", methods=["POST"])
def api_task_complete(task_id):
    user = get_current_user()
    if not user:
        return jsonify({"ok": False, "error": "Please sign in first."}), 401
    if user.is_blocked:
        return jsonify({"ok": False, "error": "Account is blocked."}), 403

    task = Task.query.get(task_id)
    if not task or not task.is_active:
        return jsonify({"ok": False, "error": "Task not found."}), 404

    existing = TaskClaim.query.filter_by(user_id=user.id, task_id=task.id).first()
    if existing:
        return jsonify({"ok": False, "error": "You have already claimed this task reward."}), 400

    reward = float(task.reward_amount)
    user.income_balance = round(user.income_balance + reward, 2)
    user.available_fund = round(user.available_fund + reward, 2)

    claim = TaskClaim(user_id=user.id, task_id=task.id, reward_amount=reward)
    db.session.add(claim)
    db.session.commit()

    claimed_ids = [c.task_id for c in TaskClaim.query.filter_by(user_id=user.id).all()]
    return jsonify(
        {
            "ok": True,
            "message": f"Task completed! +{CONFIG['CURRENCY']}{reward:g} credited.",
            "user": user.to_dict(),
            "claimed_task_ids": claimed_ids,
        }
    )


@app.route("/api/recharge-submit", methods=["POST"])
def api_recharge_submit():
    user = get_current_user()
    if not user:
        return jsonify({"ok": False, "error": "Please sign in first."}), 401
    if user.is_blocked:
        return jsonify({"ok": False, "error": "Account is blocked."}), 403

    cfg = SiteConfig.query.first()
    min_dep = float(cfg.min_deposit if cfg else CONFIG["MIN_DEPOSIT"])

    data = request.get_json(silent=True) or {}
    try:
        amount = float(data.get("amount", 0))
    except (TypeError, ValueError):
        amount = 0.0
    method = str(data.get("method", "UPI QR")).strip() or "UPI QR"
    utr = str(data.get("utr", "")).strip()

    if amount < min_dep:
        return jsonify({"ok": False, "error": f"Minimum deposit amount is {CONFIG['CURRENCY']}{min_dep:g}."}), 400
    if len(utr) < 6:
        return jsonify({"ok": False, "error": "Please enter a valid 12-digit UTR / Reference ID."}), 400
    if RechargeOrder.query.filter_by(utr=utr).first():
        return jsonify({"ok": False, "error": "This UTR number has already been submitted."}), 400

    rec = RechargeOrder(user_id=user.id, amount=amount, method=method, utr=utr, status="Pending")
    db.session.add(rec)
    db.session.commit()

    recharges = [r.to_dict(user) for r in RechargeOrder.query.filter_by(user_id=user.id).order_by(RechargeOrder.id.desc()).all()]
    return jsonify({"ok": True, "message": "UTR submitted for verification!", "recharges": recharges})


@app.route("/api/payment-methods", methods=["POST"])
def api_save_payment_method():
    user = get_current_user()
    if not user:
        return jsonify({"ok": False, "error": "Please sign in first."}), 401

    data = request.get_json(silent=True) or {}
    pm_type = str(data.get("type", "UPI")).strip().upper()
    edit_id = str(data.get("id", "")).strip()
    methods = user.get_methods()

    if pm_type == "UPI":
        upi_id = str(data.get("upi_id", "")).strip()
        holder = str(data.get("holder_name", "")).strip()
        if "@" not in upi_id or not holder:
            return jsonify({"ok": False, "error": "Enter a valid UPI ID and Account Holder Name."}), 400
        item = {
            "id": edit_id or ("pm_" + "".join(random.choices(string.ascii_lowercase + string.digits, k=8))),
            "type": "UPI",
            "upi_id": upi_id,
            "holder_name": holder,
            "summary": f"UPI • {upi_id} ({holder})",
        }
    else:
        holder = str(data.get("holder_name", "")).strip()
        acc_no = str(data.get("account_number", "")).strip()
        ifsc = str(data.get("ifsc_code", "")).strip().upper()
        if not holder or len(acc_no) < 6 or len(ifsc) < 6:
            return jsonify({"ok": False, "error": "Enter valid Account Holder Name, Account Number, and IFSC."}), 400
        masked = ("XXXX" + acc_no[-4:]) if len(acc_no) >= 4 else acc_no
        item = {
            "id": edit_id or ("pm_" + "".join(random.choices(string.ascii_lowercase + string.digits, k=8))),
            "type": "BANK",
            "holder_name": holder,
            "account_number": acc_no,
            "ifsc_code": ifsc,
            "summary": f"Bank • {masked} • {ifsc} ({holder})",
        }

    replaced = False
    for idx, m in enumerate(methods):
        if m.get("id") == item["id"]:
            methods[idx] = item
            replaced = True
            break
    if not replaced:
        methods.append(item)

    user.set_methods(methods)
    user.selected_method_id = item["id"]
    db.session.commit()

    return jsonify({"ok": True, "message": "Payment method saved!", "user": user.to_dict()})


@app.route("/api/payment-methods/select", methods=["POST"])
def api_select_payment_method():
    user = get_current_user()
    if not user:
        return jsonify({"ok": False, "error": "Please sign in first."}), 401
    data = request.get_json(silent=True) or {}
    method_id = str(data.get("id", "")).strip()
    user.selected_method_id = method_id
    db.session.commit()
    return jsonify({"ok": True, "user": user.to_dict()})


@app.route("/api/withdraw", methods=["POST"])
def api_withdraw():
    user = get_current_user()
    if not user:
        return jsonify({"ok": False, "error": "Please sign in first."}), 401
    if user.is_blocked:
        return jsonify({"ok": False, "error": "Account is blocked."}), 403

    cfg = SiteConfig.query.first()
    min_wd = float(cfg.min_withdrawal if cfg else CONFIG["MIN_WITHDRAWAL"])

    data = request.get_json(silent=True) or {}
    try:
        amount = float(data.get("amount", 0))
    except (TypeError, ValueError):
        amount = 0.0

    if amount < min_wd:
        return jsonify({"ok": False, "error": f"Minimum withdrawal is {CONFIG['CURRENCY']}{min_wd:g}."}), 400
    if user.income_balance < amount or user.available_fund < amount:
        return jsonify({"ok": False, "error": "Insufficient Income Balance for withdrawal."}), 400

    methods = user.get_methods()
    selected = None
    for m in methods:
        if m.get("id") == user.selected_method_id:
            selected = m
            break
    if not selected and methods:
        selected = methods[0]
    if not selected:
        return jsonify({"ok": False, "error": "Please add a UPI or Bank payment method first."}), 400

    user.income_balance = round(user.income_balance - amount, 2)
    user.available_fund = round(user.available_fund - amount, 2)

    wd = WithdrawOrder(
        user_id=user.id,
        amount=amount,
        method_type=selected.get("type", "UPI"),
        method_details=selected.get("summary", ""),
        status="Pending",
    )
    db.session.add(wd)
    db.session.commit()

    withdrawals = [w.to_dict(user) for w in WithdrawOrder.query.filter_by(user_id=user.id).order_by(WithdrawOrder.id.desc()).all()]
    return jsonify({"ok": True, "message": "Withdrawal request submitted!", "user": user.to_dict(), "withdrawals": withdrawals})


@app.route("/api/daily-bonus", methods=["POST"])
def api_daily_bonus():
    user = get_current_user()
    if not user:
        return jsonify({"ok": False, "error": "Please sign in first."}), 401
    if user.is_blocked:
        return jsonify({"ok": False, "error": "Account is blocked."}), 403

    today_str = date.today().isoformat()
    if user.last_bonus_date == today_str:
        return jsonify({"ok": False, "error": "You have already claimed today's bonus."}), 400

    cfg = SiteConfig.query.first()
    bonus_amt = float(cfg.daily_bonus_amount if cfg else CONFIG["DAILY_BONUS"])

    user.last_bonus_date = today_str
    user.income_balance = round(user.income_balance + bonus_amt, 2)
    user.available_fund = round(user.available_fund + bonus_amt, 2)

    log = BonusLog(user_id=user.id, amount=bonus_amt)
    db.session.add(log)
    db.session.commit()

    bonuses = [b.to_dict() for b in BonusLog.query.filter_by(user_id=user.id).order_by(BonusLog.id.desc()).all()]
    return jsonify(
        {
            "ok": True,
            "message": f"Daily bonus +{CONFIG['CURRENCY']}{bonus_amt:g} claimed!",
            "user": user.to_dict(),
            "bonuses": bonuses,
        }
    )


@app.route("/api/gift-claim", methods=["POST"])
def api_gift_claim():
    user = get_current_user()
    if not user:
        return jsonify({"ok": False, "error": "Please sign in first."}), 401
    if user.is_blocked:
        return jsonify({"ok": False, "error": "Account is blocked."}), 403

    data = request.get_json(silent=True) or {}
    code_str = str(data.get("code", "")).strip().upper()
    if not code_str:
        return jsonify({"ok": False, "error": "Please enter a gift code."}), 400

    gift = GiftCode.query.filter_by(code=code_str, is_active=True).first()
    if not gift:
        return jsonify({"ok": False, "error": "Invalid or expired gift code."}), 404
    if gift.used_users >= gift.max_users:
        return jsonify({"ok": False, "error": "Gift code usage limit reached."}), 400
    if GiftClaim.query.filter_by(user_id=user.id, code=gift.code).first():
        return jsonify({"ok": False, "error": "You have already redeemed this gift code."}), 400

    amt = float(gift.amount)
    gift.used_users += 1
    user.income_balance = round(user.income_balance + amt, 2)
    user.available_fund = round(user.available_fund + amt, 2)

    claim = GiftClaim(user_id=user.id, code=gift.code, amount=amt)
    db.session.add(claim)
    db.session.commit()

    gifts = [g.to_dict() for g in GiftClaim.query.filter_by(user_id=user.id).order_by(GiftClaim.id.desc()).all()]
    return jsonify(
        {
            "ok": True,
            "message": f"Gift code redeemed! +{CONFIG['CURRENCY']}{amt:g} credited.",
            "user": user.to_dict(),
            "gifts": gifts,
        }
    )


@app.route("/api/profile/username", methods=["POST"])
def api_update_username():
    user = get_current_user()
    if not user:
        return jsonify({"ok": False, "error": "Please sign in first."}), 401
    data = request.get_json(silent=True) or {}
    new_name = str(data.get("username", "")).strip()
    if len(new_name) < 2:
        return jsonify({"ok": False, "error": "Username must be at least 2 characters."}), 400
    user.username = new_name[:80]
    db.session.commit()
    return jsonify({"ok": True, "message": "Username updated!", "user": user.to_dict()})


@app.route("/api/profile/password", methods=["POST"])
def api_change_password():
    user = get_current_user()
    if not user:
        return jsonify({"ok": False, "error": "Please sign in first."}), 401
    data = request.get_json(silent=True) or {}
    old_pw = str(data.get("old_password", ""))
    new_pw = str(data.get("new_password", ""))

    if not check_password_hash(user.password_hash, old_pw):
        return jsonify({"ok": False, "error": "Current password is incorrect."}), 400
    if len(new_pw) < 8 or not any(ch.isdigit() for ch in new_pw):
        return jsonify({"ok": False, "error": "New password must be 8+ characters with a number."}), 400

    user.password_hash = generate_password_hash(new_pw)
    db.session.commit()
    return jsonify({"ok": True, "message": "Password changed successfully!"})


# ==============================================================================
# ADMIN API ROUTES
# ==============================================================================
@app.route("/api/admin/login", methods=["POST"])
def api_admin_login():
    data = request.get_json(silent=True) or {}
    admin_id = str(data.get("admin_id", "")).strip()
    password = str(data.get("password", ""))

    if admin_id == str(CONFIG["ADMIN_ID"]) and password == str(CONFIG["ADMIN_PASS"]):
        resp = make_response(jsonify({"ok": True, "message": "Admin authenticated!"}))
        resp.set_cookie("kkr_admin_auth", f"{admin_id}:{password}", max_age=7 * 24 * 3600, httponly=True, samesite="Lax")
        return resp
    return jsonify({"ok": False, "error": "Invalid Admin ID or Password."}), 401


@app.route("/api/admin/data")
def api_admin_data():
    if not is_admin_authenticated():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401

    cfg = SiteConfig.query.first()
    tasks = Task.query.order_by(Task.id.asc()).limit(5).all()
    plans = Plan.query.order_by(Plan.id.asc()).all()
    gifts = GiftCode.query.order_by(GiftCode.id.desc()).all()
    users = User.query.order_by(User.id.desc()).all()
    user_map = {u.id: u for u in users}

    recharges = [r.to_dict(user_map.get(r.user_id)) for r in RechargeOrder.query.order_by(RechargeOrder.id.desc()).all()]
    withdrawals = [w.to_dict(user_map.get(w.user_id)) for w in WithdrawOrder.query.order_by(WithdrawOrder.id.desc()).all()]

    return jsonify(
        {
            "ok": True,
            "config": cfg.to_dict(),
            "tasks": [t.to_dict() for t in tasks],
            "plans": [p.to_dict() for p in plans],
            "gifts": [
                {
                    "id": g.id,
                    "code": g.code,
                    "amount": g.amount,
                    "max_users": g.max_users,
                    "used_users": g.used_users,
                    "is_active": g.is_active,
                }
                for g in gifts
            ],
            "recharges": recharges,
            "withdrawals": withdrawals,
            "users": [u.to_dict() for u in users],
        }
    )


@app.route("/api/admin/settings", methods=["POST"])
def api_admin_settings():
    if not is_admin_authenticated():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401

    cfg = SiteConfig.query.first()
    data = request.get_json(silent=True) or {}

    if data.get("site_name"):
        cfg.site_name = str(data["site_name"]).strip()
    if data.get("logo_url"):
        cfg.logo_url = str(data["logo_url"]).strip()
    if data.get("theme_key"):
        cfg.theme_key = str(data["theme_key"]).strip()
    if data.get("upi_id"):
        cfg.upi_id = str(data["upi_id"]).strip()
    if data.get("upi_payee_name"):
        cfg.upi_payee_name = str(data["upi_payee_name"]).strip()
    if "min_deposit" in data:
        try:
            cfg.min_deposit = float(data["min_deposit"])
        except (TypeError, ValueError):
            pass
    if "min_withdrawal" in data:
        try:
            cfg.min_withdrawal = float(data["min_withdrawal"])
        except (TypeError, ValueError):
            pass
    if "telegram_support_url" in data:
        cfg.telegram_support_url = str(data["telegram_support_url"]).strip()
    if "gift_channel_url" in data:
        cfg.gift_channel_url = str(data["gift_channel_url"]).strip()

    db.session.commit()
    return jsonify({"ok": True, "message": "Settings saved!", "config": cfg.to_dict()})


@app.route("/api/admin/task/<int:task_id>", methods=["POST"])
def api_admin_update_task(task_id):
    if not is_admin_authenticated():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401

    task = Task.query.get(task_id)
    if not task:
        return jsonify({"ok": False, "error": "Task not found."}), 404

    data = request.get_json(silent=True) or {}
    if data.get("title"):
        task.title = str(data["title"]).strip()
    if "reward_amount" in data:
        try:
            task.reward_amount = float(data["reward_amount"])
        except (TypeError, ValueError):
            pass
    if "action_link" in data and str(data["action_link"]).strip():
        task.action_link = str(data["action_link"]).strip()

    db.session.commit()
    return jsonify({"ok": True, "message": f"Task #{task.id} saved!", "task": task.to_dict()})


@app.route("/api/admin/plan", methods=["POST"])
def api_admin_create_plan():
    if not is_admin_authenticated():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}
    plan_id = data.get("id")
    title = str(data.get("title", "")).strip()
    desc = str(data.get("description", "")).strip()
    img = str(data.get("image_url", "")).strip() or "https://ibb.co/vCQqPgxp"
    cat = str(data.get("category", "normal")).strip().lower()
    if cat not in ("normal", "vip"):
        cat = "normal"

    try:
        price = float(data.get("price", CONFIG["MIN_INVESTMENT"]))
        daily = float(data.get("daily_income", 25))
        total = float(data.get("total_income", 750))
        days = int(data.get("end_days", 30))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Invalid numeric values for product."}), 400

    if not title:
        return jsonify({"ok": False, "error": "Product title is required."}), 400
    if price < float(CONFIG["MIN_INVESTMENT"]):
        return jsonify({"ok": False, "error": f"Minimum product price is {CONFIG['CURRENCY']}{CONFIG['MIN_INVESTMENT']}."}), 400

    if plan_id:
        plan = Plan.query.get(int(plan_id))
        if plan:
            plan.title = title
            plan.description = desc
            plan.image_url = img
            plan.category = cat
            plan.badge_limit = "VIP Tier • High Yield" if cat == "vip" else "Daily ROI • Normal"
            plan.price = price
            plan.daily_income = daily
            plan.total_income = total
            plan.end_days = days
            db.session.commit()
            return jsonify({"ok": True, "message": "Product updated!", "plan": plan.to_dict()})

    new_plan = Plan(
        category=cat,
        badge_limit="VIP Tier • High Yield" if cat == "vip" else "Daily ROI • Normal",
        title=title,
        description=desc,
        image_url=img,
        price=price,
        daily_income=daily,
        total_income=total,
        end_days=days,
        is_active=True,
    )
    db.session.add(new_plan)
    db.session.commit()
    return jsonify({"ok": True, "message": "Product created!", "plan": new_plan.to_dict()})


@app.route("/api/admin/gift", methods=["POST"])
def api_admin_create_gift():
    if not is_admin_authenticated():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}
    code = str(data.get("code", "")).strip().upper()
    try:
        amount = float(data.get("amount", 0))
    except (TypeError, ValueError):
        amount = 0.0

    if not code or amount <= 0:
        return jsonify({"ok": False, "error": "Enter a valid Gift Code and positive Amount."}), 400

    existing = GiftCode.query.filter_by(code=code).first()
    if existing:
        existing.amount = amount
        existing.is_active = True
    else:
        db.session.add(GiftCode(code=code, amount=amount, max_users=500, used_users=0, is_active=True))

    db.session.commit()
    return jsonify({"ok": True, "message": f"Gift code {code} saved!"})


@app.route("/api/admin/recharge/<int:rec_id>/decide", methods=["POST"])
def api_admin_decide_recharge(rec_id):
    if not is_admin_authenticated():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401

    rec = RechargeOrder.query.get(rec_id)
    if not rec:
        return jsonify({"ok": False, "error": "Recharge record not found."}), 404
    if rec.status != "Pending":
        return jsonify({"ok": False, "error": f"Already marked as {rec.status}."}), 400

    data = request.get_json(silent=True) or {}
    decision = str(data.get("decision", "")).strip()
    if decision not in ("Approved", "Rejected"):
        return jsonify({"ok": False, "error": "Invalid decision."}), 400

    rec.status = decision
    user = User.query.get(rec.user_id)
    cfg = SiteConfig.query.first()

    if decision == "Approved" and user:
        amt = float(rec.amount)
        user.recharge_balance = round(user.recharge_balance + amt, 2)
        user.available_fund = round(user.available_fund + amt, 2)

        if user.invited_by:
            inviter = User.query.filter_by(referral_code=user.invited_by).first()
            comm_pct = float(cfg.referral_commission_pct if cfg else CONFIG["REFERRAL_COMMISSION_PCT"])
            comm_amt = round(amt * (comm_pct / 100.0), 2)
            if inviter and comm_amt > 0:
                inviter.income_balance = round(inviter.income_balance + comm_amt, 2)
                inviter.available_fund = round(inviter.available_fund + comm_amt, 2)

    db.session.commit()
    return jsonify({"ok": True, "message": f"Recharge {decision}!"})


@app.route("/api/admin/withdraw/<int:wd_id>/decide", methods=["POST"])
def api_admin_decide_withdraw(wd_id):
    if not is_admin_authenticated():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401

    wd = WithdrawOrder.query.get(wd_id)
    if not wd:
        return jsonify({"ok": False, "error": "Withdrawal record not found."}), 404
    if wd.status != "Pending":
        return jsonify({"ok": False, "error": f"Already marked as {wd.status}."}), 400

    data = request.get_json(silent=True) or {}
    decision = str(data.get("decision", "")).strip()
    if decision not in ("Approved", "Rejected"):
        return jsonify({"ok": False, "error": "Invalid decision."}), 400

    wd.status = decision
    user = User.query.get(wd.user_id)
    if decision == "Rejected" and user:
        refund = float(wd.amount)
        user.income_balance = round(user.income_balance + refund, 2)
        user.available_fund = round(user.available_fund + refund, 2)

    db.session.commit()
    return jsonify({"ok": True, "message": f"Withdrawal {decision}!"})


# ==============================================================================
# EMBEDDED SINGLE-FILE FRONTEND (HTML + CSS + JS)
# ==============================================================================
HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en" data-theme="red_white">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Kit Kat Rewards</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@500;600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <style>
    /* =========================================================================
       3. TYPOGRAPHY, 9 COLOR THEMES & ANIMATIONS
       ========================================================================= */
    :root,
    [data-theme="red_white"] {
      --primary: #e60023;
      --primary-dark: #b3001b;
      --primary-soft: rgba(230, 0, 35, 0.14);
      --primary-glow: rgba(230, 0, 35, 0.36);
      --bg: #f4f6fb;
      --card: #ffffff;
      --text: #0f172a;
      --muted: #526075;
      --border: #e2e8f0;
      --green: #059669;
      --green-dark: #047857;
      --blue: #2563eb;
      --blue-dark: #1d4ed8;
      --nav-bg: rgba(255, 255, 255, 0.96);
    }

    [data-theme="blue_white"] {
      --primary: #2563eb;
      --primary-dark: #1d4ed8;
      --primary-soft: rgba(37, 99, 235, 0.14);
      --primary-glow: rgba(37, 99, 235, 0.36);
      --bg: #f4f7fc;
      --card: #ffffff;
      --text: #0f172a;
      --muted: #526075;
      --border: #dbeafe;
      --green: #059669;
      --green-dark: #047857;
      --blue: #2563eb;
      --blue-dark: #1d4ed8;
      --nav-bg: rgba(255, 255, 255, 0.96);
    }

    [data-theme="blue_black"] {
      --primary: #3b82f6;
      --primary-dark: #2563eb;
      --primary-soft: rgba(59, 130, 246, 0.20);
      --primary-glow: rgba(59, 130, 246, 0.42);
      --bg: #080c14;
      --card: #111827;
      --text: #f8fafc;
      --muted: #94a3b8;
      --border: #1e293b;
      --green: #10b981;
      --green-dark: #059669;
      --blue: #3b82f6;
      --blue-dark: #2563eb;
      --nav-bg: rgba(17, 24, 39, 0.96);
    }

    [data-theme="orange_white"] {
      --primary: #ea580c;
      --primary-dark: #c2410c;
      --primary-soft: rgba(234, 88, 12, 0.14);
      --primary-glow: rgba(234, 88, 12, 0.36);
      --bg: #fffaf5;
      --card: #ffffff;
      --text: #1c1917;
      --muted: #78716c;
      --border: #fed7aa;
      --green: #059669;
      --green-dark: #047857;
      --blue: #2563eb;
      --blue-dark: #1d4ed8;
      --nav-bg: rgba(255, 255, 255, 0.96);
    }

    [data-theme="orange_black"] {
      --primary: #f97316;
      --primary-dark: #ea580c;
      --primary-soft: rgba(249, 115, 22, 0.20);
      --primary-glow: rgba(249, 115, 22, 0.42);
      --bg: #0c0a09;
      --card: #1c1917;
      --text: #fafaf9;
      --muted: #a8a29e;
      --border: #292524;
      --green: #10b981;
      --green-dark: #059669;
      --blue: #3b82f6;
      --blue-dark: #2563eb;
      --nav-bg: rgba(28, 25, 23, 0.96);
    }

    [data-theme="green_white"] {
      --primary: #16a34a;
      --primary-dark: #15803d;
      --primary-soft: rgba(22, 163, 74, 0.14);
      --primary-glow: rgba(22, 163, 74, 0.36);
      --bg: #f4fdf7;
      --card: #ffffff;
      --text: #052e16;
      --muted: #4b5563;
      --border: #bbf7d0;
      --green: #059669;
      --green-dark: #047857;
      --blue: #2563eb;
      --blue-dark: #1d4ed8;
      --nav-bg: rgba(255, 255, 255, 0.96);
    }

    [data-theme="green_black"] {
      --primary: #22c55e;
      --primary-dark: #16a34a;
      --primary-soft: rgba(34, 197, 94, 0.20);
      --primary-glow: rgba(34, 197, 94, 0.42);
      --bg: #051109;
      --card: #0c1f13;
      --text: #f0fdf4;
      --muted: #86efac;
      --border: #14532d;
      --green: #22c55e;
      --green-dark: #16a34a;
      --blue: #3b82f6;
      --blue-dark: #2563eb;
      --nav-bg: rgba(12, 31, 19, 0.96);
    }

    [data-theme="yellow_white"] {
      --primary: #eab308;
      --primary-dark: #ca8a04;
      --primary-soft: rgba(234, 179, 8, 0.16);
      --primary-glow: rgba(234, 179, 8, 0.36);
      --bg: #fefce8;
      --card: #ffffff;
      --text: #1e293b;
      --muted: #64748b;
      --border: #fef08a;
      --green: #059669;
      --green-dark: #047857;
      --blue: #2563eb;
      --blue-dark: #1d4ed8;
      --nav-bg: rgba(255, 255, 255, 0.96);
    }

    [data-theme="yellow_black"] {
      --primary: #facc15;
      --primary-dark: #eab308;
      --primary-soft: rgba(250, 204, 21, 0.20);
      --primary-glow: rgba(250, 204, 21, 0.42);
      --bg: #0f0d05;
      --card: #1a170a;
      --text: #fefce8;
      --muted: #fde047;
      --border: #3f3611;
      --green: #22c55e;
      --green-dark: #16a34a;
      --blue: #3b82f6;
      --blue-dark: #2563eb;
      --nav-bg: rgba(26, 23, 10, 0.96);
    }

    * {
      box-sizing: border-box;
      -webkit-tap-highlight-color: transparent;
    }

    html, body {
      margin: 0;
      padding: 0;
      background: var(--bg);
      color: var(--text);
      font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
      min-height: 100vh;
      overflow-x: hidden;
      transition: background 0.25s ease, color 0.25s ease;
    }

    h1, h2, h3, h4, .brand-font, .num-font {
      font-family: 'Outfit', sans-serif;
    }

    button, .btn, .premium-tile, .b-tab {
      transition: transform 0.14s cubic-bezier(0.22, 1, 0.36, 1), background 0.2s ease, box-shadow 0.2s ease, opacity 0.2s ease;
      cursor: pointer;
    }

    button:active, .btn:active, .premium-tile:active, .b-tab:active {
      transform: scale(0.96);
    }

    /* Keyframes */
    @keyframes pageFadeIn {
      from { opacity: 0; transform: translateY(6px); }
      to { opacity: 1; transform: translateY(0); }
    }

    @keyframes popIn {
      from { opacity: 0; transform: scale(0.95); }
      to { opacity: 1; transform: scale(1); }
    }

    @keyframes slideUpItem {
      from { opacity: 0; transform: translateY(10px); }
      to { opacity: 1; transform: translateY(0); }
    }

    @keyframes tickerSmoothGlide {
      0% { transform: translate3d(0, 0, 0); }
      100% { transform: translate3d(-50%, 0, 0); }
    }

    @keyframes spin360 {
      to { transform: rotate(360deg); }
    }

    @keyframes pulseGlow {
      0%, 100% { box-shadow: 0 6px 20px var(--primary-glow); }
      50% { box-shadow: 0 8px 28px var(--primary-glow); }
    }

    @keyframes floatOrb {
      0%, 100% { transform: translate(0, 0) scale(1); }
      50% { transform: translate(16px, -18px) scale(1.08); }
    }

    .page-view {
      animation: pageFadeIn 0.22s ease-out;
    }

    .slide-item {
      animation: slideUpItem 0.28s ease-out;
    }

    /* Container */
    .app-wrap {
      max-width: 540px;
      margin: 0 auto;
      min-height: 100vh;
      padding-bottom: 100px;
      position: relative;
    }

    /* =========================================================================
       TOP TOAST NOTIFICATIONS
       ========================================================================= */
    .toast-banner {
      position: fixed;
      top: 14px;
      left: 50%;
      transform: translate(-50%, -140%);
      z-index: 120;
      width: calc(100% - 28px);
      max-width: 500px;
      padding: 13px 16px;
      border-radius: 16px;
      color: #ffffff;
      font-weight: 700;
      font-size: 14px;
      display: flex;
      align-items: center;
      gap: 10px;
      box-shadow: 0 14px 32px rgba(0, 0, 0, 0.25);
      transition: transform 0.32s cubic-bezier(0.22, 1, 0.36, 1);
      pointer-events: none;
    }
    .toast-banner.show {
      transform: translate(-50%, 0);
      pointer-events: auto;
    }
    .toast-green { background: linear-gradient(135deg, #059669, #047857); }
    .toast-red { background: linear-gradient(135deg, #e60023, #b3001b); }

    /* =========================================================================
       AUTH SCREEN (#auth-screen)
       ========================================================================= */
    #auth-screen {
      position: relative;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 20px;
      overflow: hidden;
      background-size: cover;
      background-position: center;
    }

    .auth-scrim {
      position: fixed;
      inset: 0;
      background: linear-gradient(160deg, rgba(10, 15, 28, 0.82), rgba(20, 12, 24, 0.68));
      backdrop-filter: blur(8px);
      -webkit-backdrop-filter: blur(8px);
      z-index: 1;
    }

    .orb {
      position: fixed;
      border-radius: 50%;
      filter: blur(55px);
      opacity: 0.45;
      z-index: 2;
      pointer-events: none;
      animation: floatOrb 7s ease-in-out infinite;
    }
    .orb-1 { width: 220px; height: 220px; background: var(--primary); top: 8%; left: 6%; }
    .orb-2 { width: 260px; height: 260px; background: #2563eb; bottom: 10%; right: 5%; animation-delay: 2.5s; }

    .auth-card {
      position: relative;
      z-index: 5;
      width: 100%;
      max-width: 420px;
      background: var(--card);
      border: 1.5px solid var(--border);
      border-radius: 26px;
      padding: 26px 22px;
      box-shadow: 0 24px 54px rgba(0, 0, 0, 0.38);
      animation: popIn 0.22s ease-out;
    }

    .auth-brand {
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
      margin-bottom: 18px;
    }
    .auth-logo {
      width: 72px;
      height: 72px;
      border-radius: 20px;
      object-fit: contain;
      background: var(--bg);
      border: 2px solid var(--primary);
      padding: 6px;
      margin-bottom: 10px;
      box-shadow: 0 8px 20px var(--primary-soft);
    }
    .auth-tabs {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 6px;
      background: var(--bg);
      padding: 5px;
      border-radius: 14px;
      border: 1px solid var(--border);
      margin-bottom: 18px;
    }
    .auth-tab-btn {
      border: none;
      background: transparent;
      color: var(--muted);
      font-weight: 800;
      font-size: 14px;
      padding: 10px;
      border-radius: 10px;
    }
    .auth-tab-btn.active {
      background: linear-gradient(135deg, var(--primary), var(--primary-dark));
      color: #ffffff;
      box-shadow: 0 4px 14px var(--primary-glow);
    }

    .field-group { margin-bottom: 13px; }
    .field-label {
      display: block;
      font-size: 11.5px;
      font-weight: 800;
      color: var(--muted);
      margin-bottom: 6px;
      text-transform: uppercase;
      letter-spacing: 0.45px;
    }
    .inp {
      width: 100%;
      padding: 12px 14px;
      border-radius: 13px;
      border: 1.5px solid var(--border);
      background: var(--bg);
      color: var(--text);
      font-size: 14px;
      font-family: inherit;
      outline: none;
    }
    .inp:focus {
      border-color: var(--primary);
      box-shadow: 0 0 0 3px var(--primary-soft);
    }

    .btn-primary {
      width: 100%;
      border: none;
      border-radius: 14px;
      padding: 13px 16px;
      background: linear-gradient(135deg, var(--primary), var(--primary-dark));
      color: #ffffff;
      font-family: 'Outfit', sans-serif;
      font-weight: 800;
      font-size: 15px;
      letter-spacing: 0.3px;
      box-shadow: 0 6px 18px var(--primary-glow);
    }
    .btn-primary:hover { filter: brightness(1.06); }
    .btn-glow { animation: pulseGlow 2.2s infinite; }

    .btn-green {
      width: 100%;
      border: none;
      border-radius: 14px;
      padding: 13px 16px;
      background: linear-gradient(135deg, var(--green), var(--green-dark));
      color: #ffffff;
      font-family: 'Outfit', sans-serif;
      font-weight: 800;
      font-size: 14.5px;
      box-shadow: 0 6px 16px rgba(5, 150, 105, 0.3);
    }
    .btn-green:hover { filter: brightness(1.06); }

    .btn-blue {
      width: 100%;
      border: none;
      border-radius: 14px;
      padding: 13px 16px;
      background: linear-gradient(135deg, var(--blue), var(--blue-dark));
      color: #ffffff;
      font-family: 'Outfit', sans-serif;
      font-weight: 800;
      font-size: 14.5px;
      box-shadow: 0 6px 16px rgba(37, 99, 235, 0.3);
    }
    .btn-blue:hover { filter: brightness(1.06); }

    .btn-secondary {
      width: 100%;
      border: 1.5px solid var(--border);
      border-radius: 14px;
      padding: 12px 16px;
      background: var(--bg);
      color: var(--text);
      font-weight: 800;
      font-size: 14px;
    }

    /* =========================================================================
       HOME & APP SHELL
       ========================================================================= */
    .top-brand-banner {
      padding: 16px 16px 8px;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    .top-brand-left {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .top-brand-mini-logo {
      width: 36px;
      height: 36px;
      border-radius: 11px;
      object-fit: contain;
      background: var(--card);
      border: 1.5px solid var(--primary);
      padding: 3px;
    }
    .top-brand-title {
      font-size: 25px;
      font-weight: 900;
      margin: 0;
      letter-spacing: -0.4px;
      color: var(--primary);
    }
    .live-pill-chip {
      background: rgba(5, 150, 105, 0.14);
      color: var(--green);
      font-size: 11px;
      font-weight: 800;
      padding: 5px 10px;
      border-radius: 999px;
      border: 1px solid rgba(5, 150, 105, 0.28);
    }

    .user-hero-card {
      margin: 6px 16px 12px;
      padding: 18px;
      border-radius: 22px;
      background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
      color: #ffffff;
      display: flex;
      align-items: center;
      justify-content: space-between;
      box-shadow: 0 14px 28px var(--primary-glow);
      border: 1px solid rgba(255, 255, 255, 0.18);
    }
    .user-avatar-btn {
      width: 52px;
      height: 52px;
      border-radius: 50%;
      border: 2.5px solid #ffffff;
      background: var(--card);
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
      box-shadow: 0 6px 16px rgba(0, 0, 0, 0.25);
      padding: 0;
    }
    .user-avatar-btn img { width: 100%; height: 100%; object-fit: cover; display: block; }

    /* Banner Slider */
    .slider-box {
      margin: 0 16px 12px;
      border-radius: 20px;
      overflow: hidden;
      background: var(--card);
      border: 1.5px solid var(--border);
      position: relative;
      box-shadow: 0 8px 20px rgba(15, 23, 42, 0.05);
    }
    .slider-track {
      display: flex;
      transition: transform 0.35s ease;
      width: 100%;
    }
    .slide-frame {
      min-width: 100%;
      height: 174px;
      display: flex;
      align-items: center;
      justify-content: center;
      background: var(--bg);
      padding: 8px;
    }
    .slide-frame img {
      max-width: 100%;
      max-height: 100%;
      object-fit: contain;
      border-radius: 12px;
    }
    .slider-dots {
      display: flex;
      justify-content: center;
      gap: 7px;
      padding: 8px 0 10px;
      background: var(--card);
    }
    .s-dot {
      width: 8px;
      height: 8px;
      border-radius: 999px;
      border: none;
      background: var(--border);
      padding: 0;
    }
    .s-dot.active { width: 22px; background: var(--primary); }

    /* Live Purchase Activity Ticker */
    .activity-ticker {
      margin: 0 16px 12px;
      background: var(--card);
      border: 1.5px solid var(--border);
      border-radius: 15px;
      padding: 8px 10px;
      display: flex;
      align-items: center;
      gap: 10px;
      overflow: hidden;
      box-shadow: 0 6px 16px rgba(15, 23, 42, 0.04);
    }
    .ticker-badge {
      background: linear-gradient(135deg, var(--primary), var(--primary-dark));
      color: #ffffff;
      font-size: 10px;
      font-weight: 800;
      padding: 5px 10px;
      border-radius: 999px;
      white-space: nowrap;
      letter-spacing: 0.45px;
      flex-shrink: 0;
    }
    .ticker-viewport {
      overflow: hidden;
      flex: 1;
      white-space: nowrap;
    }
    .ticker-track {
      display: inline-flex;
      gap: 24px;
      animation: tickerSmoothGlide 480s linear infinite;
    }
    .activity-ticker:hover .ticker-track {
      animation-play-state: paused;
    }
    .ticker-item {
      font-size: 12.5px;
      font-weight: 700;
      color: var(--text);
    }

    /* 3 Quick Action Tiles */
    .quick-tiles {
      margin: 0 16px 12px;
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 10px;
    }
    .premium-tile {
      background: var(--card);
      border: 1.5px solid var(--border);
      border-radius: 18px;
      padding: 13px 10px;
      text-align: center;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 6px;
      box-shadow: 0 6px 16px rgba(15, 23, 42, 0.04);
    }
    .tile-icon-circle {
      width: 40px;
      height: 40px;
      border-radius: 13px;
      color: #ffffff;
      display: flex;
      align-items: center;
      justify-content: center;
    }
    .tile-icon-red { background: linear-gradient(135deg, var(--primary), var(--primary-dark)); box-shadow: 0 6px 14px var(--primary-glow); }
    .tile-icon-green { background: linear-gradient(135deg, var(--green), var(--green-dark)); box-shadow: 0 6px 14px rgba(5, 150, 105, 0.28); }
    .tile-icon-blue { background: linear-gradient(135deg, var(--blue), var(--blue-dark)); box-shadow: 0 6px 14px rgba(37, 99, 235, 0.28); }
    .tile-title { font-size: 13px; font-weight: 800; color: var(--text); }
    .tile-sub { font-size: 11px; color: var(--muted); font-weight: 700; }

    /* Announcement Strip */
    .announce-box {
      margin: 0 16px 14px;
      background: var(--card);
      border: 1.5px solid var(--border);
      border-left: 4px solid var(--primary);
      border-radius: 14px;
      padding: 11px 14px;
      font-size: 12.5px;
      font-weight: 700;
      color: var(--text);
      display: flex;
      align-items: center;
      gap: 9px;
      box-shadow: 0 4px 12px rgba(15, 23, 42, 0.03);
    }

    /* Category Switcher */
    .cat-switch {
      margin: 0 16px 14px;
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
      background: var(--card);
      padding: 6px;
      border-radius: 16px;
      border: 1.5px solid var(--border);
    }
    .cat-btn {
      padding: 11px;
      border-radius: 12px;
      border: none;
      background: transparent;
      color: var(--muted);
      font-family: 'Outfit', sans-serif;
      font-weight: 800;
      font-size: 14px;
    }
    .cat-btn.active {
      background: linear-gradient(135deg, var(--primary), var(--primary-dark));
      color: #ffffff;
      box-shadow: 0 4px 12px var(--primary-glow);
    }

    /* Product Cards */
    .plans-list {
      margin: 0 16px;
      display: flex;
      flex-direction: column;
      gap: 16px;
    }
    .plan-card {
      background: var(--card);
      border: 1.5px solid var(--border);
      border-radius: 22px;
      padding: 16px;
      box-shadow: 0 10px 26px rgba(15, 23, 42, 0.06);
    }
    .plan-top-row {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 10px;
      margin-bottom: 12px;
    }
    .plan-badge {
      font-size: 11px;
      font-weight: 800;
      padding: 5px 11px;
      border-radius: 999px;
      background: var(--primary-soft);
      color: var(--primary);
      white-space: nowrap;
    }
    .plan-img-box {
      width: 100%;
      height: 168px;
      border-radius: 16px;
      background: var(--bg);
      border: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 10px;
      margin-bottom: 12px;
    }
    .plan-img-box img {
      max-width: 100%;
      max-height: 100%;
      object-fit: contain;
    }
    .plan-stats {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 8px;
      margin-bottom: 14px;
    }
    .stat-pill {
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 13px;
      padding: 10px 12px;
    }
    .stat-pill .k { font-size: 11px; color: var(--muted); font-weight: 700; }
    .stat-pill .v { font-size: 15.5px; font-weight: 800; color: var(--text); margin-top: 2px; }

    /* =========================================================================
       SUBPAGES & SECTIONS
       ========================================================================= */
    .sub-header {
      padding: 14px 16px;
      display: flex;
      align-items: center;
      gap: 12px;
      position: sticky;
      top: 0;
      z-index: 20;
      background: var(--nav-bg);
      backdrop-filter: blur(12px);
      border-bottom: 1.5px solid var(--border);
    }
    .back-btn {
      border: 1.5px solid var(--border);
      background: var(--card);
      color: var(--text);
      border-radius: 11px;
      padding: 8px 12px;
      font-weight: 800;
      font-size: 13px;
      display: inline-flex;
      align-items: center;
      gap: 5px;
    }
    .section-pad { padding: 14px 16px; }
    .card {
      background: var(--card);
      border: 1.5px solid var(--border);
      border-radius: 20px;
      padding: 16px;
      margin-bottom: 12px;
      box-shadow: 0 6px 18px rgba(15, 23, 42, 0.04);
    }
    .preset-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 8px;
      margin: 10px 0 14px;
    }
    .preset-btn {
      padding: 10px 6px;
      border-radius: 12px;
      border: 1.5px solid var(--border);
      background: var(--bg);
      color: var(--text);
      font-weight: 800;
      font-size: 13px;
    }
    .preset-btn.active {
      background: linear-gradient(135deg, var(--primary), var(--primary-dark));
      color: #ffffff;
      border-color: var(--primary);
      box-shadow: 0 4px 12px var(--primary-glow);
    }
    .upi-apps-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 10px;
      margin-top: 10px;
    }
    .upi-app-btn {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 12px;
      border-radius: 14px;
      border: 1.5px solid var(--border);
      background: var(--bg);
      color: var(--text);
      font-weight: 800;
      font-size: 13px;
    }
    .upi-app-btn:hover {
      border-color: var(--blue);
    }

    .qr-loader-box {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 24px 16px;
      gap: 12px;
    }
    .spinner-ring {
      width: 40px;
      height: 40px;
      border-radius: 50%;
      border: 4px solid var(--primary-soft);
      border-top-color: var(--primary);
      animation: spin360 0.75s linear infinite;
    }

    .menu-row {
      width: 100%;
      background: var(--card);
      border: 1.5px solid var(--border);
      border-radius: 16px;
      padding: 14px 16px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      color: var(--text);
      font-weight: 800;
      font-size: 14px;
      margin-bottom: 9px;
      box-shadow: 0 4px 12px rgba(15, 23, 42, 0.03);
    }
    .menu-row-left {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .menu-icon-pill {
      width: 32px;
      height: 32px;
      border-radius: 10px;
      background: var(--primary-soft);
      color: var(--primary);
      display: flex;
      align-items: center;
      justify-content: center;
    }

    .status-badge {
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 800;
    }
    .st-Pending { background: rgba(245, 158, 11, 0.16); color: #d97706; }
    .st-Approved, .st-Active { background: rgba(5, 150, 105, 0.16); color: #059669; }
    .st-Rejected { background: rgba(230, 0, 35, 0.16); color: #e60023; }

    /* =========================================================================
       FIXED 5-BUTTON BOTTOM NAVIGATION BAR WITH MODERN SVG ICONS
       ========================================================================= */
    .bottom-nav {
      position: fixed;
      bottom: 0;
      left: 50%;
      transform: translateX(-50%);
      width: 100%;
      max-width: 540px;
      height: 74px;
      background: var(--nav-bg);
      backdrop-filter: blur(14px);
      border-top: 1.5px solid var(--border);
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      align-items: center;
      z-index: 40;
      padding: 0 6px;
      box-shadow: 0 -6px 24px rgba(15, 23, 42, 0.06);
    }
    .b-tab {
      border: none;
      background: transparent;
      color: var(--muted);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 4px;
      font-size: 11px;
      font-weight: 800;
      height: 100%;
    }
    .b-tab svg {
      width: 22px;
      height: 22px;
      stroke: currentColor;
      fill: none;
      stroke-width: 2.1;
      stroke-linecap: round;
      stroke-linejoin: round;
    }
    .b-tab.active {
      color: var(--primary);
    }
    .b-tab-center {
      position: relative;
      top: -15px;
      width: 60px;
      height: 60px;
      margin: 0 auto;
      border-radius: 50%;
      background: linear-gradient(135deg, var(--primary), var(--primary-dark)) !important;
      color: #ffffff !important;
      box-shadow: 0 10px 22px var(--primary-glow);
      border: 3.5px solid var(--card) !important;
    }
    .b-tab-center svg {
      width: 22px;
      height: 22px;
      stroke: #ffffff;
    }

    /* =========================================================================
       MODALS & POPUPS
       ========================================================================= */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(10, 14, 26, 0.72);
      backdrop-filter: blur(6px);
      z-index: 80;
      display: none;
      align-items: center;
      justify-content: center;
      padding: 18px;
    }
    .modal-backdrop.open { display: flex; }

    .modal-box {
      width: 100%;
      max-width: 420px;
      background: var(--card);
      border: 1.5px solid var(--border);
      border-radius: 24px;
      padding: 20px;
      max-height: 88vh;
      overflow-y: auto;
      position: relative;
      animation: popIn 0.22s ease-out;
      box-shadow: 0 24px 50px rgba(0, 0, 0, 0.35);
    }

    .modal-close-x {
      position: absolute;
      top: 14px;
      right: 14px;
      width: 34px;
      height: 34px;
      border-radius: 50%;
      border: 1.5px solid var(--border);
      background: var(--bg);
      color: var(--text);
      font-weight: 800;
      font-size: 16px;
      display: flex;
      align-items: center;
      justify-content: center;
    }

    .promo-banner-tag {
      display: inline-block;
      background: linear-gradient(135deg, var(--primary), var(--primary-dark));
      color: #ffffff;
      font-weight: 800;
      font-size: 12px;
      padding: 6px 14px;
      border-radius: 999px;
      margin-bottom: 10px;
    }

    .modal-prod-img {
      width: 100%;
      height: 155px;
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 10px;
      display: flex;
      align-items: center;
      justify-content: center;
      margin-bottom: 12px;
    }
    .modal-prod-img img { max-width: 100%; max-height: 100%; object-fit: contain; }

    .done-check-circle {
      width: 58px;
      height: 58px;
      border-radius: 50%;
      background: rgba(5, 150, 105, 0.16);
      color: #059669;
      font-size: 28px;
      font-weight: 800;
      display: flex;
      align-items: center;
      justify-content: center;
      animation: popIn 0.22s ease-out;
    }

    .pm-type-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
      margin-bottom: 14px;
    }
    .pm-type-card {
      border: 2px solid var(--border);
      background: var(--bg);
      border-radius: 16px;
      padding: 14px 10px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 8px;
      font-weight: 800;
      font-size: 13px;
      color: var(--text);
    }
    .pm-type-card.active {
      border-color: var(--primary);
      background: var(--primary-soft);
      color: var(--primary);
      box-shadow: 0 6px 16px var(--primary-soft);
    }

    /* Admin Panel */
    #admin-panel {
      display: none;
      max-width: 920px;
      margin: 0 auto;
      padding: 16px 16px 80px;
    }
    .admin-table-wrap {
      overflow-x: auto;
      border: 1.5px solid var(--border);
      border-radius: 14px;
      margin-top: 8px;
    }
    table.adm-tbl {
      width: 100%;
      border-collapse: collapse;
      font-size: 12.5px;
    }
    table.adm-tbl th, table.adm-tbl td {
      padding: 10px;
      border-bottom: 1px solid var(--border);
      text-align: left;
      white-space: nowrap;
    }
    table.adm-tbl th {
      background: var(--bg);
      color: var(--muted);
      font-weight: 800;
    }
    .btn-sm {
      padding: 6px 10px;
      border-radius: 8px;
      border: none;
      font-weight: 800;
      font-size: 11.5px;
    }
    .btn-approve { background: #059669; color: #fff; }
    .btn-reject { background: #e60023; color: #fff; }
  </style>
</head>
<body>

  <!-- =======================================================================
       4.1 TOP SLIDING TOAST NOTIFICATIONS
       ======================================================================= -->
  <div id="toast-green" class="toast-banner toast-green" onclick="hideToasts()">
    <span>✓</span>
    <span id="toast-green-msg">Success</span>
  </div>
  <div id="toast-red" class="toast-banner toast-red" onclick="hideToasts()">
    <span>!</span>
    <span id="toast-red-msg">Error</span>
  </div>

  <!-- =======================================================================
       4.2 GLOBAL ACTION LOADING & CONFIRMATION POPUP (#submit-popup)
       ======================================================================= -->
  <div id="submit-popup" class="modal-backdrop" style="z-index: 110;">
    <div class="modal-box" style="max-width: 320px; text-align: center;">
      <div id="submit-spinner-box" class="qr-loader-box" style="padding: 12px;">
        <div class="spinner-ring"></div>
        <div id="submit-status-text" style="font-weight: 800; font-size: 14px;">Processing...</div>
      </div>
      <div id="submit-done-box" style="display: none; flex-direction: column; align-items: center; gap: 10px; padding: 12px;">
        <div class="done-check-circle">✓</div>
        <div id="submit-done-text" style="font-weight: 800; font-size: 15px; color: #059669;">Done!</div>
      </div>
    </div>
  </div>

  <!-- =======================================================================
       4.3 WELCOME POPUP (#welcome-popup)
       ======================================================================= -->
  <div id="welcome-popup" class="modal-backdrop" style="z-index: 95;">
    <div class="modal-box" style="text-align: center;">
      <img id="welcome-logo" src="/api/img-proxy?url=https%3A%2F%2Fibb.co%2FNd1c6KdN" alt="Logo" class="auth-logo" style="margin: 0 auto 10px;" />
      <h2 id="welcome-title" style="margin: 0 0 10px; font-size: 21px;">Welcome to Kit Kat Rewards</h2>
      <div style="text-align: left; background: var(--bg); border: 1.5px solid var(--border); border-radius: 14px; padding: 12px 14px; margin-bottom: 16px; font-size: 13.5px;">
        <div style="margin-bottom: 6px;">• <strong>Minimum Investment:</strong> ₹220</div>
        <div>• <strong>Minimum Withdrawal:</strong> ₹150</div>
      </div>
      <button class="btn-primary btn-glow" onclick="dismissWelcome()">Continue</button>
    </div>
  </div>

  <!-- =======================================================================
       4.4 "INVEST NOW" PRODUCT POPUP MODAL (#product-modal)
       ======================================================================= -->
  <div id="product-modal" class="modal-backdrop">
    <div class="modal-box">
      <button class="modal-close-x" onclick="closeProductModal()">✕</button>
      <div class="promo-banner-tag">Best Product of Today</div>
      <div class="modal-prod-img">
        <img id="pm-img" src="" alt="Product" />
      </div>
      <h3 id="pm-title" style="margin: 0 0 6px; font-size: 19px;"></h3>
      <p id="pm-desc" style="margin: 0 0 12px; font-size: 13px; color: var(--muted);"></p>
      <div class="plan-stats" style="margin-bottom: 12px;">
        <div class="stat-pill"><div class="k">Investment Price</div><div id="pm-price" class="v"></div></div>
        <div class="stat-pill"><div class="k">Daily Return</div><div id="pm-daily" class="v" style="color: var(--green);"></div></div>
        <div class="stat-pill"><div class="k">Total Return</div><div id="pm-total" class="v"></div></div>
        <div class="stat-pill"><div class="k">Duration</div><div id="pm-days" class="v"></div></div>
      </div>
      <div style="background: var(--primary-soft); border-radius: 12px; padding: 10px 12px; margin-bottom: 14px; font-size: 13px; font-weight: 800; display: flex; justify-content: space-between;">
        <span>Available Fund</span>
        <span id="pm-avail" style="color: var(--primary);">₹0</span>
      </div>
      <button class="btn-green" onclick="confirmInvestment()">Confirm Investment</button>
    </div>
  </div>

  <!-- =======================================================================
       4.5 AUTOMATIC 2-MINUTE RANDOM PRODUCT SPOTLIGHT POPUP
       ======================================================================= -->
  <div id="random-product-popup" class="modal-backdrop">
    <div class="modal-box">
      <button class="modal-close-x" onclick="closePopup('random-product-popup')">✕</button>
      <div class="promo-banner-tag">Best Product of Today</div>
      <div class="modal-prod-img">
        <img id="rpm-img" src="" alt="Spotlight Product" />
      </div>
      <h3 id="rpm-title" style="margin: 0 0 6px; font-size: 19px;"></h3>
      <p id="rpm-desc" style="margin: 0 0 12px; font-size: 13px; color: var(--muted);"></p>
      <div class="plan-stats" style="margin-bottom: 14px;">
        <div class="stat-pill"><div class="k">Investment Price</div><div id="rpm-price" class="v"></div></div>
        <div class="stat-pill"><div class="k">Daily Return</div><div id="rpm-daily" class="v" style="color: var(--green);"></div></div>
        <div class="stat-pill"><div class="k">Total Return</div><div id="rpm-total" class="v"></div></div>
        <div class="stat-pill"><div class="k">Duration</div><div id="rpm-days" class="v"></div></div>
      </div>
      <button class="btn-primary btn-glow" onclick="investRandomSpotlight()">Invest Now</button>
    </div>
  </div>

  <!-- =======================================================================
       4.6 ADD / EDIT PAYMENT METHOD POPUP (#add-pm-popup) WITH CRISP UPI & BANK LOGOS
       ======================================================================= -->
  <div id="add-pm-popup" class="modal-backdrop">
    <div class="modal-box">
      <button class="modal-close-x" onclick="closePopup('add-pm-popup')">×</button>
      <h3 style="margin: 0 0 14px; font-size: 18px;">Add Payment Method</h3>
      <input type="hidden" id="pm-edit-id" value="" />

      <div class="pm-type-grid">
        <button type="button" id="pm-card-upi" class="pm-type-card active" onclick="selectPmType('UPI')">
          <svg width="56" height="28" viewBox="0 0 120 56" fill="none">
            <rect x="2" y="2" width="116" height="52" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="2"/>
            <path d="M22 15h8l-4 17c-.8 3.4 1.1 5.5 4.4 5.5 3.3 0 5.7-2.1 6.5-5.5l4-17h8l-4.2 17.5C43.2 39.2 37.8 43 30.2 43c-7.5 0-11.8-3.8-10.3-10.5L22 15z" fill="#1e293b"/>
            <path d="M54 15h14.5c6.5 0 10.2 3.5 9 9.2-1.3 5.8-6.4 9.3-13 9.3h-6.6L55.8 42h-7.8L54 15zm7.6 12.4h5.4c2.5 0 4.3-1.2 4.8-3.3.5-2.1-.8-3.2-3.3-3.2h-5.4l-1.5 6.5z" fill="#1e293b"/>
            <path d="M84 15h8l-6.1 27h-8L84 15z" fill="#1e293b"/>
            <polygon points="99,14 111,28 96,42" fill="#f97316"/>
            <polygon points="93,14 105,28 90,42" fill="#16a34a"/>
          </svg>
          <span>Add UPI</span>
        </button>

        <button type="button" id="pm-card-bank" class="pm-type-card" onclick="selectPmType('BANK')">
          <svg width="56" height="28" viewBox="0 0 120 56" fill="none">
            <rect x="2" y="2" width="116" height="52" rx="12" fill="#eff6ff" stroke="#bfdbfe" stroke-width="2"/>
            <path d="M60 11L36 23h48L60 11z" fill="#2563eb"/>
            <rect x="42" y="25" width="5" height="14" rx="1.5" fill="#1d4ed8"/>
            <rect x="52" y="25" width="5" height="14" rx="1.5" fill="#1d4ed8"/>
            <rect x="63" y="25" width="5" height="14" rx="1.5" fill="#1d4ed8"/>
            <rect x="73" y="25" width="5" height="14" rx="1.5" fill="#1d4ed8"/>
            <rect x="34" y="40" width="52" height="4" rx="2" fill="#1e3a8a"/>
          </svg>
          <span>Add Bank Account</span>
        </button>
      </div>

      <div id="pm-upi-fields">
        <div class="field-group">
          <label class="field-label">UPI ID</label>
          <input id="pm-upi-id" class="inp" placeholder="example@okaxis" />
        </div>
        <div class="field-group">
          <label class="field-label">Account Holder Name</label>
          <input id="pm-upi-holder" class="inp" placeholder="Full Name" />
        </div>
      </div>

      <div id="pm-bank-fields" style="display: none;">
        <div class="field-group">
          <label class="field-label">Account Holder Name</label>
          <input id="pm-bank-holder" class="inp" placeholder="Full Name" />
        </div>
        <div class="field-group">
          <label class="field-label">Account Number</label>
          <input id="pm-bank-acc" class="inp" placeholder="Bank Account Number" />
        </div>
        <div class="field-group">
          <label class="field-label">IFSC Code</label>
          <input id="pm-bank-ifsc" class="inp" placeholder="SBIN0001234" />
        </div>
      </div>

      <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 8px;">
        <button type="button" class="btn-secondary" onclick="closePopup('add-pm-popup')">Cancel</button>
        <button type="button" class="btn-green" onclick="savePaymentMethodForm()">Submit</button>
      </div>
    </div>
  </div>

  <!-- =======================================================================
       4.7 ADMIN SIGN IN POPUP (#admin-auth-popup)
       ======================================================================= -->
  <div id="admin-auth-popup" class="modal-backdrop">
    <div class="modal-box" style="max-width: 360px;">
      <button class="modal-close-x" onclick="closePopup('admin-auth-popup')">✕</button>
      <h3 style="margin: 0 0 12px; font-size: 18px;">Admin Sign In</h3>
      <div class="field-group">
        <label class="field-label">Admin ID</label>
        <input id="adm-id-inp" class="inp" placeholder="Enter Admin ID" />
      </div>
      <div class="field-group">
        <label class="field-label">Password</label>
        <input id="adm-pass-inp" type="password" class="inp" placeholder="Enter Password" />
      </div>
      <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 8px;">
        <button type="button" class="btn-secondary" onclick="closePopup('admin-auth-popup')">Cancel</button>
        <button type="button" class="btn-blue" onclick="submitAdminLogin()">Login</button>
      </div>
    </div>
  </div>

  <!-- =======================================================================
       5A. AUTHENTICATION SCREEN (#auth-screen)
       ======================================================================= -->
  <div id="auth-screen" style="background-image: url('/api/img-proxy?url=https%3A%2F%2Fibb.co%2FDggJRs03');">
    <div class="auth-scrim"></div>
    <div class="orb orb-1"></div>
    <div class="orb orb-2"></div>

    <div class="auth-card">
      <div class="auth-brand">
        <img id="auth-logo" src="/api/img-proxy?url=https%3A%2F%2Fibb.co%2FNd1c6KdN" alt="Kit Kat Rewards" class="auth-logo" />
        <h1 id="auth-brand-title" style="margin: 0; font-size: 25px; font-weight: 900;">Kit Kat Rewards</h1>
      </div>

      <div class="auth-tabs">
        <button type="button" id="tab-register" class="auth-tab-btn active" onclick="setAuthMode('register')">Register</button>
        <button type="button" id="tab-login" class="auth-tab-btn" onclick="setAuthMode('login')">Login</button>
      </div>

      <div id="auth-register-form">
        <div class="field-group">
          <label class="field-label">Mobile Number</label>
          <input id="reg-mobile" class="inp" placeholder="Enter Mobile Number" />
        </div>
        <div class="field-group">
          <label class="field-label">Password</label>
          <input id="reg-pass" type="password" class="inp" placeholder="Min 8 chars + 1 number" />
        </div>
        <div class="field-group">
          <label class="field-label">Confirm Password</label>
          <input id="reg-confirm" type="password" class="inp" placeholder="Re-enter Password" />
        </div>
        <div class="field-group">
          <label class="field-label">Referral Code (Optional)</label>
          <input id="reg-ref" class="inp" placeholder="Invite Code" />
        </div>
        <label style="display: flex; align-items: center; gap: 8px; font-size: 13px; margin-bottom: 14px; color: var(--muted);">
          <input type="checkbox" id="reg-keep" checked />
          <span>Keep me signed in</span>
        </label>
        <button type="button" class="btn-primary btn-glow" onclick="submitRegister()">Register</button>
      </div>

      <div id="auth-login-form" style="display: none;">
        <div class="field-group">
          <label class="field-label">Mobile Number</label>
          <input id="login-mobile" class="inp" placeholder="Enter Mobile Number" />
        </div>
        <div class="field-group">
          <label class="field-label">Password</label>
          <input id="login-pass" type="password" class="inp" placeholder="Enter Password" />
        </div>
        <label style="display: flex; align-items: center; gap: 8px; font-size: 13px; margin-bottom: 14px; color: var(--muted);">
          <input type="checkbox" id="login-keep" checked />
          <span>Keep me signed in</span>
        </label>
        <button type="button" class="btn-primary btn-glow" onclick="submitLogin()">Login</button>
      </div>

      <div style="margin-top: 16px; text-align: center;">
        <button type="button" style="background: none; border: none; color: var(--blue); font-weight: 800; font-size: 13px;" onclick="openPopup('admin-auth-popup')">
          Admin Sign In
        </button>
      </div>
    </div>
  </div>

  <!-- =======================================================================
       5B-5G. MAIN USER SHELL (#main-shell)
       ======================================================================= -->
  <div id="main-shell" class="app-wrap" style="display: none;">

    <!-- ================= HOME TAB (#page-home) ================= -->
    <div id="page-home" class="page-view">
      <div class="top-brand-banner">
        <div class="top-brand-left">
          <img id="home-top-logo" src="/api/img-proxy?url=https%3A%2F%2Fibb.co%2FNd1c6KdN" alt="Logo" class="top-brand-mini-logo" />
          <h1 id="home-brand-title" class="top-brand-title">Kit Kat Rewards</h1>
        </div>
        <span class="live-pill-chip">● LIVE</span>
      </div>

      <div class="user-hero-card">
        <div>
          <div id="home-username" style="font-size: 18px; font-weight: 800;">Member</div>
          <div style="font-size: 12px; opacity: 0.9; margin-top: 4px;">Available Fund</div>
          <div id="home-avail-fund" style="font-size: 25px; font-weight: 900; margin-top: 1px;">₹0</div>
        </div>
        <button type="button" class="user-avatar-btn" onclick="goTab('profile')" title="Profile">
          <img id="home-avatar-img" src="" alt="Avatar" />
        </button>
      </div>

      <div class="slider-box">
        <div id="hero-slider-track" class="slider-track"></div>
        <div id="hero-slider-dots" class="slider-dots"></div>
      </div>

      <div class="activity-ticker">
        <span id="ticker-badge" class="ticker-badge">LIVE PURCHASES</span>
        <div class="ticker-viewport">
          <div id="ticker-track" class="ticker-track"></div>
        </div>
      </div>

      <div class="quick-tiles">
        <button type="button" class="premium-tile" onclick="openSubpage('page-withdraw')">
          <div class="tile-icon-circle tile-icon-red">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
              <path d="M12 19V5M5 12l7-7 7 7"/>
            </svg>
          </div>
          <div class="tile-title">Withdrawal</div>
          <div class="tile-sub">Min ₹150</div>
        </button>
        <button type="button" class="premium-tile" onclick="openSubpage('page-recharge')">
          <div class="tile-icon-circle tile-icon-green">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
              <path d="M12 5v14M5 12h14"/>
            </svg>
          </div>
          <div class="tile-title">Deposit</div>
          <div class="tile-sub">Min ₹220</div>
        </button>
        <button type="button" class="premium-tile" onclick="openSubpage('page-support')">
          <div class="tile-icon-circle tile-icon-blue">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
              <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
            </svg>
          </div>
          <div class="tile-title">Online (<span id="tile-online-count">1482</span>)</div>
          <div class="tile-sub">Support</div>
        </button>
      </div>

      <div class="announce-box">
        <span style="color: var(--primary); font-size: 16px;">⚡</span>
        <span id="home-announcement">Welcome to Kit Kat Rewards!</span>
      </div>

      <div class="cat-switch">
        <button type="button" id="cat-btn-normal" class="cat-btn active" onclick="selectPlanCat('normal')">Normal Product</button>
        <button type="button" id="cat-btn-vip" class="cat-btn" onclick="selectPlanCat('vip')">VIP Product</button>
      </div>

      <div id="plans-container" class="plans-list"></div>
    </div>

    <!-- ================= INCOME TAB (#page-income) ================= -->
    <div id="page-income" class="page-view" style="display: none;">
      <div class="sub-header">
        <h2 style="margin: 0; font-size: 19px;">Income & Active Plans</h2>
      </div>
      <div class="section-pad">
        <div class="card" style="display: flex; justify-content: space-between; align-items: center;">
          <div>
            <div style="font-size: 11.5px; color: var(--muted); font-weight: 800;">LIVE SYSTEM CLOCK</div>
            <div id="live-clock" style="font-size: 21px; font-weight: 900; margin-top: 2px;">00:00:00</div>
          </div>
          <span class="status-badge st-Active">● Accrual Active</span>
        </div>

        <div class="plan-stats" style="margin-bottom: 14px;">
          <div class="stat-pill">
            <div class="k">Total Income</div>
            <div id="inc-total-income" class="v" style="color: var(--green);">₹0</div>
          </div>
          <div class="stat-pill">
            <div class="k">Total Investment</div>
            <div id="inc-total-invested" class="v" style="color: var(--blue);">₹0</div>
          </div>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 14px;">
          <button type="button" class="btn-green" onclick="openSubpage('page-recharge')">+ Deposit Funds</button>
          <button type="button" class="btn-blue" onclick="openSubpage('page-withdraw')">Withdraw Income</button>
        </div>

        <h3 style="margin: 0 0 10px; font-size: 16px;">Purchased Plans</h3>
        <div id="orders-container"></div>
      </div>
    </div>

    <!-- ================= TASKS TAB (#page-task) ================= -->
    <div id="page-task" class="page-view" style="display: none;">
      <div class="sub-header">
        <h2 style="margin: 0; font-size: 19px;">Reward Tasks</h2>
      </div>
      <div class="section-pad">
        <div class="plan-stats" style="margin-bottom: 14px;">
          <div class="stat-pill">
            <div class="k">Task Completed</div>
            <div id="task-done-count" class="v" style="color: var(--blue);">0 / 5</div>
          </div>
          <div class="stat-pill">
            <div class="k">Earning (₹)</div>
            <div id="task-earning-sum" class="v" style="color: var(--green);">₹0</div>
          </div>
        </div>
        <div id="tasks-container"></div>
      </div>
    </div>

    <!-- ================= DEDICATED TASK DETAIL (#page-task-detail) ================= -->
    <div id="page-task-detail" class="page-view" style="display: none;">
      <div class="sub-header">
        <button type="button" class="back-btn" onclick="goBackOrHome()">← Back</button>
        <h2 id="td-title" style="margin: 0; font-size: 17px;">Task Details</h2>
      </div>
      <div class="section-pad">
        <div class="card" style="text-align: center;">
          <div id="td-reward-badge" class="promo-banner-tag" style="font-size: 15px; background: linear-gradient(135deg, var(--green), var(--green-dark));">+₹10</div>
          <p id="td-desc" style="color: var(--muted); font-size: 13.5px; margin: 6px 0 18px;"></p>
          <h3 style="margin: 0 0 16px; font-size: 20px; font-weight: 800;">Click on the Complete Task button.</h3>
          <button type="button" id="td-complete-btn" class="btn-green" onclick="completeCurrentTask()">Complete Task</button>
        </div>
      </div>
    </div>

    <!-- ================= REFER TAB (#page-refer) ================= -->
    <div id="page-refer" class="page-view" style="display: none;">
      <div class="sub-header">
        <h2 style="margin: 0; font-size: 19px;">Invite & Earn</h2>
      </div>
      <div class="section-pad">
        <div class="card">
          <div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
            <div>
              <div style="font-size: 11.5px; color: var(--muted); font-weight: 800;">REFERRED USERS</div>
              <div id="ref-count" style="font-size: 23px; font-weight: 900; color: var(--blue);">0</div>
            </div>
            <div style="text-align: right;">
              <div style="font-size: 11.5px; color: var(--muted); font-weight: 800;">COMMISSION</div>
              <div id="ref-comm-pct" style="font-size: 23px; font-weight: 900; color: var(--green);">5%</div>
            </div>
          </div>

          <div style="font-size: 12.5px; font-weight: 700; margin-bottom: 6px;">
            Milestone Progress: <span id="ref-milestone-text">0 / 10</span> (Bonus ₹100)
          </div>
          <div style="height: 11px; background: var(--bg); border-radius: 999px; overflow: hidden; border: 1px solid var(--border); margin-bottom: 14px;">
            <div id="ref-milestone-bar" style="height: 100%; width: 0%; background: linear-gradient(90deg, var(--primary), var(--green)); transition: width 0.3s ease;"></div>
          </div>

          <div class="field-group">
            <label class="field-label">Your Referral Code</label>
            <input id="ref-code-box" class="inp" readonly />
          </div>
          <div class="field-group">
            <label class="field-label">Your Invite Link</label>
            <input id="ref-link-box" class="inp" readonly />
          </div>

          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
            <button type="button" class="btn-blue" onclick="copyInvite(false)">Copy Code</button>
            <button type="button" class="btn-green" onclick="copyInvite(true)">Copy Link</button>
          </div>
        </div>

        <div class="card">
          <h3 style="margin: 0 0 10px; font-size: 16px;">Referred Users</h3>
          <div id="ref-list-box" style="font-size: 13px; color: var(--muted);">No referrals yet.</div>
        </div>
      </div>
    </div>

    <!-- ================= PROFILE TAB (#page-profile) ================= -->
    <div id="page-profile" class="page-view" style="display: none;">
      <div class="sub-header" style="justify-content: space-between;">
        <h2 style="margin: 0; font-size: 19px;">Profile</h2>
        <button type="button" class="back-btn" onclick="openSubpage('page-settings')">⚙ Settings</button>
      </div>
      <div class="section-pad">
        <div class="card" style="display: flex; align-items: center; justify-content: space-between;">
          <div style="display: flex; align-items: center; gap: 12px;">
            <div class="user-avatar-btn" style="border-color: var(--primary);">
              <img id="prof-avatar-img" src="" alt="User Avatar" />
            </div>
            <div>
              <div id="prof-username" style="font-size: 17px; font-weight: 800;">Member</div>
              <div style="font-size: 12px; color: var(--muted);">UID: <span id="prof-uid">000000</span> • <span id="prof-mobile"></span></div>
            </div>
          </div>
          <span class="status-badge st-Active">Member Active</span>
        </div>

        <div class="plan-stats" style="margin-bottom: 10px;">
          <div class="stat-pill">
            <div class="k">Available Fund</div>
            <div id="prof-avail" class="v" style="color: var(--blue);">₹0</div>
          </div>
          <div class="stat-pill">
            <div class="k">Income</div>
            <div id="prof-income" class="v" style="color: var(--green);">₹0</div>
          </div>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 14px;">
          <button type="button" class="btn-blue" onclick="openSubpage('page-withdraw')">Withdrawal</button>
          <button type="button" class="btn-green" onclick="openSubpage('page-recharge')">Recharge</button>
        </div>

        <button type="button" class="menu-row" onclick="openSubpage('page-rec-history')">
          <span class="menu-row-left">
            <span class="menu-icon-pill" style="background: rgba(5,150,105,0.14); color: var(--green);">↓</span>
            <span>Recharge History</span>
          </span>
          <span>›</span>
        </button>
        <button type="button" class="menu-row" onclick="openSubpage('page-wd-history')">
          <span class="menu-row-left">
            <span class="menu-icon-pill" style="background: rgba(37,99,235,0.14); color: var(--blue);">↑</span>
            <span>Withdrawal History</span>
          </span>
          <span>›</span>
        </button>
        <button type="button" class="menu-row" onclick="openSubpage('page-support')">
          <span class="menu-row-left">
            <span class="menu-icon-pill">💬</span>
            <span>Support</span>
          </span>
          <span>›</span>
        </button>
        <button type="button" class="menu-row" onclick="openSubpage('page-bonus')">
          <span class="menu-row-left">
            <span class="menu-icon-pill" style="background: rgba(245,158,11,0.16); color: #d97706;">★</span>
            <span>Daily Bonus</span>
          </span>
          <span>›</span>
        </button>
        <button type="button" class="menu-row" onclick="openSubpage('page-gift')">
          <span class="menu-row-left">
            <span class="menu-icon-pill">🎁</span>
            <span>Gift Codes</span>
          </span>
          <span>›</span>
        </button>
        <button type="button" class="menu-row" style="color: var(--primary);" onclick="logoutNow()">
          <span class="menu-row-left">
            <span class="menu-icon-pill">⎋</span>
            <span>Logout</span>
          </span>
          <span>›</span>
        </button>
      </div>
    </div>

    <!-- ================= DEPOSIT / RECHARGE SUBPAGE (#page-recharge) ================= -->
    <div id="page-recharge" class="page-view" style="display: none;">
      <div class="sub-header">
        <button type="button" class="back-btn" onclick="goBackOrHome()">← Back</button>
        <h2 style="margin: 0; font-size: 18px;">Recharge Fund</h2>
      </div>
      <div class="section-pad">
        <div class="user-hero-card" style="margin: 0 0 12px;">
          <div>
            <div style="font-size: 12px; opacity: 0.9;">Available Fund Balance</div>
            <div id="rec-avail-bal" style="font-size: 24px; font-weight: 900;">₹0</div>
            <div style="font-size: 11.5px; opacity: 0.9; margin-top: 4px;">Payee: <span id="rec-payee-name">Kit Kat Rewards</span> • Min Deposit: ₹<span id="rec-min-dep">220</span></div>
          </div>
        </div>

        <div class="card">
          <label class="field-label">Select or Enter Deposit Amount (₹)</label>
          <div class="preset-grid">
            <button type="button" class="preset-btn active" onclick="setRechargeAmount(220, this)">₹220</button>
            <button type="button" class="preset-btn" onclick="setRechargeAmount(500, this)">₹500</button>
            <button type="button" class="preset-btn" onclick="setRechargeAmount(1000, this)">₹1,000</button>
            <button type="button" class="preset-btn" onclick="setRechargeAmount(2000, this)">₹2,000</button>
          </div>
          <input id="rec-amt-inp" type="number" min="220" class="inp" value="220" placeholder="Min ₹220" />

          <div style="margin-top: 14px;">
            <div class="field-label">Pay Directly via UPI App</div>
            <div class="upi-apps-grid">
              <button type="button" class="upi-app-btn" onclick="launchUpiApp('Google Pay')">
                <svg width="24" height="24" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" fill="#4285F4"/><path d="M16.5 12.2h-4.3v2.1h2.4c-.2 1-1.1 1.7-2.4 1.7a3.8 3.8 0 0 1 0-7.6c1 0 1.8.4 2.4.9l1.5-1.5A5.9 5.9 0 1 0 12.2 18c3.3 0 5.5-2.3 5.5-5.8z" fill="#fff"/></svg>
                <span>Google Pay</span>
              </button>
              <button type="button" class="upi-app-btn" onclick="launchUpiApp('PhonePe')">
                <svg width="24" height="24" viewBox="0 0 24 24"><rect width="24" height="24" rx="6" fill="#5f259f"/><path d="M14.5 7h-3a2.5 2.5 0 0 0-2.5 2.5V17h2v-3.5h2.5A2.5 2.5 0 0 0 17 11V9.5A2.5 2.5 0 0 0 14.5 7zm.5 4a.5.5 0 0 1-.5.5H11v-2h3.5a.5.5 0 0 1 .5.5V11z" fill="#fff"/></svg>
                <span>PhonePe</span>
              </button>
              <button type="button" class="upi-app-btn" onclick="launchUpiApp('Paytm')">
                <svg width="24" height="24" viewBox="0 0 24 24"><rect width="24" height="24" rx="6" fill="#002970"/><path d="M5 10h6v2H8v5H6v-5H5v-2zm8 0h6v2h-2v5h-2v-5h-2v-2z" fill="#00baf2"/></svg>
                <span>Paytm</span>
              </button>
              <button type="button" class="upi-app-btn" onclick="launchUpiApp('BHIM UPI')">
                <svg width="24" height="24" viewBox="0 0 24 24"><rect width="24" height="24" rx="6" fill="#f97316"/><path d="M7 6l6 6-6 6V6zm6 0l6 6-6 6V6z" fill="#16a34a"/></svg>
                <span>BHIM UPI</span>
              </button>
            </div>
          </div>

          <button type="button" class="btn-green" style="margin-top: 14px;" onclick="generateQrStep()">
            Add Fund by QR Code
          </button>
        </div>

        <div id="qr-wait-card" class="card" style="display: none;">
          <div class="qr-loader-box">
            <div class="spinner-ring"></div>
            <div style="font-weight: 800; font-size: 15px;">Generating QR...</div>
            <div style="font-size: 12.5px; color: var(--muted);">Preparing encrypted UPI payment request</div>
          </div>
        </div>

        <div id="qr-ready-card" class="card" style="display: none; text-align: center;">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
            <span style="font-weight: 800; font-size: 15px;">Scan & Pay UPI QR</span>
            <span class="status-badge st-Pending" id="qr-timer-badge">10:00</span>
          </div>
          <div style="font-size: 13px; color: var(--muted); margin-bottom: 10px;">
            Payee: <strong id="qr-payee-lbl">Kit Kat Rewards</strong> • UPI: <strong id="qr-upi-lbl">kitkat.pay@upi</strong> • Amount: <strong id="qr-amt-lbl" style="color: var(--primary);">₹220</strong>
          </div>
          <img id="qr-img-el" src="" alt="Payment QR Code" style="width: 195px; height: 195px; border-radius: 14px; border: 1.5px solid var(--border); padding: 6px; background: #fff;" />
          <div style="margin: 10px 0 14px;">
            <button type="button" class="btn-blue" style="width: auto; padding: 9px 16px; font-size: 12.5px;" onclick="generateQrStep()">
              Generate Another QR Code
            </button>
          </div>

          <div style="text-align: left;">
            <label class="field-label">12-digit UTR / Reference ID</label>
            <input id="rec-utr-inp" class="inp" placeholder="Enter 12-digit UTR Number" style="margin-bottom: 10px;" />
            <button type="button" class="btn-green" onclick="submitPaymentUtr()">Submit</button>
          </div>
        </div>
      </div>
    </div>

    <!-- ================= WITHDRAWAL SUBPAGE (#page-withdraw) ================= -->
    <div id="page-withdraw" class="page-view" style="display: none;">
      <div class="sub-header">
        <button type="button" class="back-btn" onclick="goBackOrHome()">← Back</button>
        <h2 style="margin: 0; font-size: 18px;">Withdrawal</h2>
      </div>
      <div class="section-pad">
        <div class="user-hero-card" style="margin: 0 0 12px;">
          <div>
            <div style="font-size: 12px; opacity: 0.9;">Available Income Balance</div>
            <div id="wd-inc-bal" style="font-size: 24px; font-weight: 900;">₹0</div>
            <div style="font-size: 11.5px; opacity: 0.9; margin-top: 4px;">Minimum Withdrawal: ₹<span id="wd-min-lbl">150</span></div>
          </div>
        </div>

        <div class="card">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
            <span style="font-weight: 800; font-size: 15px;">Payment Method</span>
            <button type="button" class="btn-blue" style="width: auto; padding: 7px 12px; font-size: 12px; border-radius: 10px;" onclick="openAddPaymentPopup()">+ Add Payment Method</button>
          </div>
          <div id="wd-methods-list"></div>
        </div>

        <div class="card">
          <label class="field-label">Withdrawal Amount (₹)</label>
          <input id="wd-amt-inp" type="number" min="150" class="inp" placeholder="Enter amount (min ₹150)" />
          <div class="preset-grid">
            <button type="button" class="preset-btn" onclick="setWithdrawPreset(200, this)">₹200</button>
            <button type="button" class="preset-btn" onclick="setWithdrawPreset(400, this)">₹400</button>
            <button type="button" class="preset-btn" onclick="setWithdrawPreset(500, this)">₹500</button>
            <button type="button" class="preset-btn" onclick="setWithdrawPreset(1000, this)">₹1,000</button>
          </div>
          <button type="button" class="btn-primary btn-glow" onclick="confirmWithdraw()">Submit</button>
        </div>

        <div class="card">
          <h4 style="margin: 0 0 8px; font-size: 15px;">Withdrawal Instructions</h4>
          <ul style="margin: 0; padding-left: 18px; font-size: 12.5px; color: var(--muted); line-height: 1.65;">
            <li>Minimum withdrawal amount is ₹150 from your Income Balance.</li>
            <li>Ensure your UPI ID or Bank Account IFSC details are accurate.</li>
            <li>Rejected requests automatically refund your Income Balance.</li>
          </ul>
        </div>
      </div>
    </div>

    <!-- ================= RECHARGE HISTORY (#page-rec-history) ================= -->
    <div id="page-rec-history" class="page-view" style="display: none;">
      <div class="sub-header">
        <button type="button" class="back-btn" onclick="goBackOrHome()">← Back</button>
        <h2 style="margin: 0; font-size: 18px;">Recharge History</h2>
      </div>
      <div class="section-pad">
        <div class="plan-stats" style="margin-bottom: 12px;">
          <div class="stat-pill"><div class="k">Total Approved</div><div id="rech-approved-sum" class="v" style="color: var(--green);">₹0</div></div>
          <div class="stat-pill"><div class="k">Total Requests</div><div id="rech-req-count" class="v" style="color: var(--blue);">0</div></div>
        </div>
        <div id="rech-list-box"></div>
      </div>
    </div>

    <!-- ================= WITHDRAWAL HISTORY (#page-wd-history) ================= -->
    <div id="page-wd-history" class="page-view" style="display: none;">
      <div class="sub-header">
        <button type="button" class="back-btn" onclick="goBackOrHome()">← Back</button>
        <h2 style="margin: 0; font-size: 18px;">Withdrawal History</h2>
      </div>
      <div class="section-pad">
        <div class="plan-stats" style="margin-bottom: 12px;">
          <div class="stat-pill"><div class="k">Total Withdrawn</div><div id="wdh-approved-sum" class="v" style="color: var(--green);">₹0</div></div>
          <div class="stat-pill"><div class="k">Total Requests</div><div id="wdh-req-count" class="v" style="color: var(--blue);">0</div></div>
        </div>
        <div id="wdh-list-box"></div>
      </div>
    </div>

    <!-- ================= SUPPORT SUBPAGE (#page-support) ================= -->
    <div id="page-support" class="page-view" style="display: none;">
      <div class="sub-header">
        <button type="button" class="back-btn" onclick="goBackOrHome()">← Back</button>
        <h2 style="margin: 0; font-size: 18px;">Support</h2>
      </div>
      <div class="section-pad">
        <div class="card" style="text-align: center;">
          <h3 style="margin: 0 0 8px;">Need Assistance?</h3>
          <p style="font-size: 13px; color: var(--muted); margin: 0 0 16px;">Connect with our official Telegram support desk for deposit or withdrawal help.</p>
          <a id="support-tg-link" href="https://t.me" target="_blank" rel="noopener" class="btn-blue" style="display: block; text-decoration: none;">Chat Support</a>
        </div>
      </div>
    </div>

    <!-- ================= DAILY BONUS SUBPAGE (#page-bonus) ================= -->
    <div id="page-bonus" class="page-view" style="display: none;">
      <div class="sub-header">
        <button type="button" class="back-btn" onclick="goBackOrHome()">← Back</button>
        <h2 style="margin: 0; font-size: 18px;">Daily Bonus</h2>
      </div>
      <div class="section-pad">
        <div class="card" style="text-align: center;">
          <img id="bonus-banner-img" src="/api/img-proxy?url=https%3A%2F%2Fibb.co%2F3mRr9kRb" alt="Daily Bonus" style="width: 100%; max-height: 150px; object-fit: contain; border-radius: 14px; margin-bottom: 12px;" />
          <h3 id="bonus-amt-heading" style="margin: 0 0 12px;">Claim Daily Bonus (+₹15)</h3>
          <button type="button" class="btn-green" onclick="doDailyClaim()">Claim Today Bonus</button>
        </div>
        <div class="card">
          <h4 style="margin: 0 0 10px;">Claim History</h4>
          <div id="bonus-history-box"></div>
        </div>
      </div>
    </div>

    <!-- ================= GIFT CODES SUBPAGE (#page-gift) ================= -->
    <div id="page-gift" class="page-view" style="display: none;">
      <div class="sub-header">
        <button type="button" class="back-btn" onclick="goBackOrHome()">← Back</button>
        <h2 style="margin: 0; font-size: 18px;">Gift Codes</h2>
      </div>
      <div class="section-pad">
        <div class="card">
          <label class="field-label">Enter Gift Code</label>
          <input id="gift-code-inp" class="inp" placeholder="e.g. KITKAT20" style="margin-bottom: 10px;" />
          <button type="button" class="btn-green" onclick="doGiftClaim()">Submit</button>
          <a id="gift-channel-link" href="https://t.me" target="_blank" rel="noopener" class="btn-blue" style="display: block; text-align: center; text-decoration: none; margin-top: 10px;">
            Join Gift Code Channel
          </a>
        </div>
        <div class="card">
          <h4 style="margin: 0 0 10px;">Redeemed History</h4>
          <div id="gift-history-box"></div>
        </div>
      </div>
    </div>

    <!-- ================= ACCOUNT SETTINGS SUBPAGE (#page-settings) ================= -->
    <div id="page-settings" class="page-view" style="display: none;">
      <div class="sub-header">
        <button type="button" class="back-btn" onclick="goBackOrHome()">← Back</button>
        <h2 style="margin: 0; font-size: 18px;">Account Settings</h2>
      </div>
      <div class="section-pad">
        <div class="card">
          <h4 style="margin: 0 0 10px;">Update Display Username</h4>
          <div class="field-group">
            <label class="field-label">Display Username</label>
            <input id="set-username-inp" class="inp" placeholder="New Username" />
          </div>
          <button type="button" class="btn-blue" onclick="saveUsernameOnly()">Save Username</button>
        </div>

        <div class="card">
          <h4 style="margin: 0 0 10px;">Change Password</h4>
          <div class="field-group">
            <label class="field-label">Old Password</label>
            <input id="set-old-pw" type="password" class="inp" placeholder="Current Password" />
          </div>
          <div class="field-group">
            <label class="field-label">New Password</label>
            <input id="set-new-pw" type="password" class="inp" placeholder="Min 8 chars + 1 number" />
          </div>
          <button type="button" class="btn-primary" onclick="changePasswordFlow()">Update Password</button>
        </div>
      </div>
    </div>

    <!-- Fixed 5-Button Bottom Navigation Bar with Crisp SVG Icons -->
    <nav class="bottom-nav">
      <button type="button" id="bnav-home" class="b-tab active" onclick="goTab('home')">
        <svg viewBox="0 0 24 24"><path d="M3 10.5L12 3l9 7.5"/><path d="M5 9.5V20h14V9.5"/></svg>
        <span>Home</span>
      </button>
      <button type="button" id="bnav-income" class="b-tab" onclick="goTab('income')">
        <svg viewBox="0 0 24 24"><polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/></svg>
        <span>Income</span>
      </button>
      <button type="button" id="bnav-task" class="b-tab b-tab-center" onclick="goTab('task')">
        <svg viewBox="0 0 24 24"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
        <span style="font-size: 10px;">Task</span>
      </button>
      <button type="button" id="bnav-refer" class="b-tab" onclick="goTab('refer')">
        <svg viewBox="0 0 24 24"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>
        <span>Refer</span>
      </button>
      <button type="button" id="bnav-profile" class="b-tab" onclick="goTab('profile')">
        <svg viewBox="0 0 24 24"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
        <span>Profile</span>
      </button>
    </nav>
  </div>

  <!-- =======================================================================
       6. COMPLETE ADMIN CONTROL PANEL (#admin-panel)
       ======================================================================= -->
  <div id="admin-panel">
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
      <h2 style="margin: 0; font-size: 22px;">Admin Control Panel</h2>
      <button type="button" class="back-btn" onclick="closeAdminPanel()">← Back to App</button>
    </div>

    <div class="card">
      <h3 style="margin: 0 0 12px;">Theme, Site & Payment Settings</h3>
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px;">
        <div class="field-group">
          <label class="field-label">Website Name</label>
          <input id="adm-site-name" class="inp" />
        </div>
        <div class="field-group">
          <label class="field-label">Logo URL</label>
          <input id="adm-logo-url" class="inp" />
        </div>
        <div class="field-group">
          <label class="field-label">Color Theme</label>
          <select id="adm-theme-key" class="inp">
            <option value="red_white">Red and White</option>
            <option value="blue_white">Blue and White</option>
            <option value="blue_black">Blue and Black</option>
            <option value="orange_white">Orange and White</option>
            <option value="orange_black">Orange and Black</option>
            <option value="green_white">Green and White</option>
            <option value="green_black">Green and Black</option>
            <option value="yellow_white">Yellow and White</option>
            <option value="yellow_black">Yellow and Black</option>
          </select>
        </div>
        <div class="field-group">
          <label class="field-label">UPI ID</label>
          <input id="adm-upi-id" class="inp" />
        </div>
        <div class="field-group">
          <label class="field-label">Payee Name</label>
          <input id="adm-payee-name" class="inp" />
        </div>
        <div class="field-group">
          <label class="field-label">Min Deposit (₹)</label>
          <input id="adm-min-dep" type="number" class="inp" />
        </div>
        <div class="field-group">
          <label class="field-label">Min Withdrawal (₹)</label>
          <input id="adm-min-wd" type="number" class="inp" />
        </div>
        <div class="field-group">
          <label class="field-label">Telegram Support URL</label>
          <input id="adm-support-url" class="inp" />
        </div>
        <div class="field-group">
          <label class="field-label">Gift Channel URL</label>
          <input id="adm-gift-url" class="inp" />
        </div>
      </div>
      <button type="button" class="btn-green" style="max-width: 220px;" onclick="adminSaveAll()">Submit</button>
    </div>

    <div class="card">
      <h3 style="margin: 0 0 12px;">5-Task Telegram Bot & Reward Manager</h3>
      <div id="adm-tasks-list"></div>
    </div>

    <div class="card">
      <h3 style="margin: 0 0 12px;">Product / Plan Manager</h3>
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 10px;">
        <div class="field-group">
          <label class="field-label">Title</label>
          <input id="adm-plan-title" class="inp" placeholder="Plan Title" />
        </div>
        <div class="field-group">
          <label class="field-label">Description</label>
          <input id="adm-plan-desc" class="inp" placeholder="Short description" />
        </div>
        <div class="field-group">
          <label class="field-label">Image URL</label>
          <input id="adm-plan-img" class="inp" placeholder="https://..." />
        </div>
        <div class="field-group">
          <label class="field-label">Category</label>
          <select id="adm-plan-cat" class="inp">
            <option value="normal">Normal</option>
            <option value="vip">VIP</option>
          </select>
        </div>
        <div class="field-group">
          <label class="field-label">Price (min ₹220)</label>
          <input id="adm-plan-price" type="number" class="inp" value="220" />
        </div>
        <div class="field-group">
          <label class="field-label">Daily Return (₹)</label>
          <input id="adm-plan-daily" type="number" class="inp" value="25" />
        </div>
        <div class="field-group">
          <label class="field-label">Total Return (₹)</label>
          <input id="adm-plan-total" type="number" class="inp" value="750" />
        </div>
        <div class="field-group">
          <label class="field-label">Days</label>
          <input id="adm-plan-days" type="number" class="inp" value="30" />
        </div>
      </div>
      <button type="button" class="btn-blue" style="max-width: 220px;" onclick="adminCreatePlan()">Submit</button>
    </div>

    <div class="card">
      <h3 style="margin: 0 0 12px;">Gift Code Manager</h3>
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 10px; align-items: end;">
        <div class="field-group" style="margin-bottom: 0;">
          <label class="field-label">Gift Code</label>
          <input id="adm-gift-code" class="inp" placeholder="e.g. BONUS100" />
        </div>
        <div class="field-group" style="margin-bottom: 0;">
          <label class="field-label">Amount ₹</label>
          <input id="adm-gift-amt" type="number" class="inp" placeholder="100" />
        </div>
        <button type="button" class="btn-green" onclick="adminCreateGift()">Submit</button>
      </div>
    </div>

    <div class="card">
      <h3 style="margin: 0 0 8px;">Recharge Approval Table</h3>
      <div class="admin-table-wrap">
        <table class="adm-tbl">
          <thead>
            <tr><th>ID</th><th>User</th><th>Amount</th><th>Method</th><th>UTR</th><th>Status</th><th>Action</th></tr>
          </thead>
          <tbody id="adm-rec-tbody"></tbody>
        </table>
      </div>
    </div>

    <div class="card">
      <h3 style="margin: 0 0 8px;">Withdrawal Approval Table</h3>
      <div class="admin-table-wrap">
        <table class="adm-tbl">
          <thead>
            <tr><th>ID</th><th>User</th><th>Amount</th><th>Details</th><th>Status</th><th>Action</th></tr>
          </thead>
          <tbody id="adm-wd-tbody"></tbody>
        </table>
      </div>
    </div>

    <div class="card">
      <h3 style="margin: 0 0 8px;">Registered Users Table</h3>
      <div class="admin-table-wrap">
        <table class="adm-tbl">
          <thead>
            <tr><th>UID</th><th>Username</th><th>Mobile</th><th>Available</th><th>Income</th><th>Invested</th><th>Status</th></tr>
          </thead>
          <tbody id="adm-users-tbody"></tbody>
        </table>
      </div>
    </div>
  </div>

  <!-- =======================================================================
       JAVASCRIPT APPLICATION LOGIC
       ======================================================================= -->
  <script>
    const APP_STATE = {
      config: null,
      announcement: "",
      banners: [],
      plans: [],
      tasks: [],
      claimedTaskIds: [],
      user: null,
      orders: [],
      recharges: [],
      withdrawals: [],
      bonuses: [],
      gifts: [],
      activeTab: "home",
      activeSubpage: null,
      activePlanCat: "normal",
      selectedPlan: null,
      activeTask: null,
      sliderIndex: 0,
      qrSecondsLeft: 600,
      qrInterval: null,
      randomPopupTimer: null,
      welcomeShownThisSession: false,
    };

    function resolveImgUrl(url) {
      const u = (url || "").trim();
      if (!u) return "";
      if (u.includes("ibb.co/") && !u.includes("i.ibb.co/")) {
        return "/api/img-proxy?url=" + encodeURIComponent(u);
      }
      return u;
    }

    function generateUserAvatarDataUri(seedStr) {
      const str = String(seedStr || "KKR");
      let hash = 0;
      for (let i = 0; i < str.length; i++) {
        hash = str.charCodeAt(i) + ((hash << 5) - hash);
      }
      const palettes = [
        ["#e60023", "#ff758f", "#ffe5ec"],
        ["#2563eb", "#60a5fa", "#dbeafe"],
        ["#059669", "#34d399", "#d1fae5"],
        ["#7c3aed", "#a78bfa", "#ede9fe"],
        ["#ea580c", "#fb923c", "#ffedd5"],
        ["#0891b2", "#22d3ee", "#cffafe"],
      ];
      const pal = palettes[Math.abs(hash) % palettes.length];
      const hairStyle = Math.abs(hash >> 2) % 3;
      const glasses = Math.abs(hash >> 4) % 2 === 1;
      const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
        <defs>
          <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="${pal[0]}"/>
            <stop offset="100%" stop-color="${pal[1]}"/>
          </linearGradient>
        </defs>
        <rect width="100" height="100" rx="50" fill="url(#bg)"/>
        <circle cx="50" cy="86" r="28" fill="${pal[2]}"/>
        <circle cx="50" cy="43" r="19" fill="#fde68a"/>
        ${
          hairStyle === 0
            ? '<path d="M31 41c0-13 8-21 19-21s19 8 19 21c-5-6-12-8-19-8s-14 2-19 8z" fill="#1e293b"/>'
            : hairStyle === 1
            ? '<circle cx="50" cy="24" r="10" fill="#1e293b"/><path d="M31 40c0-12 8-19 19-19s19 7 19 19z" fill="#1e293b"/>'
            : '<path d="M30 43c0-14 9-23 20-23s20 9 20 23l-4-6c-4-4-10-6-16-6s-12 2-16 6l-4 6z" fill="#0f172a"/>'
        }
        <circle cx="43" cy="43" r="2.4" fill="#0f172a"/>
        <circle cx="57" cy="43" r="2.4" fill="#0f172a"/>
        ${
          glasses
            ? '<rect x="37" y="39" width="11" height="8" rx="2" fill="none" stroke="#0f172a" stroke-width="1.8"/><rect x="52" y="39" width="11" height="8" rx="2" fill="none" stroke="#0f172a" stroke-width="1.8"/><line x1="48" y1="43" x2="52" y2="43" stroke="#0f172a" stroke-width="1.8"/>'
            : ""
        }
        <path d="M44 51c2.2 2.5 9.8 2.5 12 0" fill="none" stroke="#b45309" stroke-width="2.2" stroke-linecap="round"/>
      </svg>`;
      return "data:image/svg+xml;utf8," + encodeURIComponent(svg);
    }

    function fmtMoney(val) {
      const cur = (APP_STATE.config && APP_STATE.config.currency) || "₹";
      const n = Number(val || 0);
      return cur + (Number.isInteger(n) ? n : n.toFixed(2));
    }

    function hideToasts() {
      document.getElementById("toast-green").classList.remove("show");
      document.getElementById("toast-red").classList.remove("show");
    }

    let toastTimer = null;
    function showGreenToast(msg) {
      clearTimeout(toastTimer);
      hideToasts();
      document.getElementById("toast-green-msg").textContent = msg;
      const el = document.getElementById("toast-green");
      el.classList.add("show");
      toastTimer = setTimeout(() => el.classList.remove("show"), 3200);
    }

    function showRedToast(msg) {
      clearTimeout(toastTimer);
      hideToasts();
      document.getElementById("toast-red-msg").textContent = msg;
      const el = document.getElementById("toast-red");
      el.classList.add("show");
      toastTimer = setTimeout(() => el.classList.remove("show"), 3200);
    }

    function openPopup(id) {
      document.getElementById(id).classList.add("open");
    }

    function closePopup(id) {
      document.getElementById(id).classList.remove("open");
    }

    async function runWithActionPopup(statusText, doneText, asyncFn) {
      const popup = document.getElementById("submit-popup");
      const spinBox = document.getElementById("submit-spinner-box");
      const doneBox = document.getElementById("submit-done-box");
      document.getElementById("submit-status-text").textContent = statusText || "Processing...";
      document.getElementById("submit-done-text").textContent = doneText || "Success!";
      spinBox.style.display = "flex";
      doneBox.style.display = "none";
      popup.classList.add("open");

      try {
        const res = await asyncFn();
        spinBox.style.display = "none";
        doneBox.style.display = "flex";
        await new Promise((r) => setTimeout(r, 700));
        popup.classList.remove("open");
        return res;
      } catch (err) {
        popup.classList.remove("open");
        throw err;
      }
    }

    function applyTheme(themeKey) {
      const valid = [
        "red_white", "blue_white", "blue_black",
        "orange_white", "orange_black", "green_white",
        "green_black", "yellow_white", "yellow_black"
      ];
      document.documentElement.setAttribute("data-theme", valid.includes(themeKey) ? themeKey : "red_white");
    }

    function setAuthMode(mode) {
      const isReg = mode === "register";
      document.getElementById("tab-register").classList.toggle("active", isReg);
      document.getElementById("tab-login").classList.toggle("active", !isReg);
      document.getElementById("auth-register-form").style.display = isReg ? "block" : "none";
      document.getElementById("auth-login-form").style.display = !isReg ? "block" : "none";
    }

    async function submitRegister() {
      const mobile = document.getElementById("reg-mobile").value.trim();
      const password = document.getElementById("reg-pass").value;
      const confirm_password = document.getElementById("reg-confirm").value;
      const referral_code = document.getElementById("reg-ref").value.trim();
      const keep_signed_in = document.getElementById("reg-keep").checked;

      try {
        const data = await runWithActionPopup("Registering...", "Account Created!", async () => {
          const r = await fetch("/api/register", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ mobile, password, confirm_password, referral_code, keep_signed_in }),
          });
          const j = await r.json();
          if (!j.ok) throw new Error(j.error || "Registration failed");
          return j;
        });
        showGreenToast(data.message || "Registration successful!");
        await refreshBootstrap(true);
      } catch (e) {
        showRedToast(e.message);
      }
    }

    async function submitLogin() {
      const mobile = document.getElementById("login-mobile").value.trim();
      const password = document.getElementById("login-pass").value;
      const keep_signed_in = document.getElementById("login-keep").checked;

      try {
        const data = await runWithActionPopup("Logging in...", "Welcome Back!", async () => {
          const r = await fetch("/api/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ mobile, password, keep_signed_in }),
          });
          const j = await r.json();
          if (!j.ok) throw new Error(j.error || "Login failed");
          return j;
        });
        showGreenToast(data.message || "Logged in!");
        await refreshBootstrap(true);
      } catch (e) {
        showRedToast(e.message);
      }
    }

    async function logoutNow() {
      await fetch("/api/logout", { method: "POST" });
      APP_STATE.user = null;
      APP_STATE.welcomeShownThisSession = false;
      showGreenToast("Logged out");
      renderAll();
    }

    function dismissWelcome() {
      APP_STATE.welcomeShownThisSession = true;
      closePopup("welcome-popup");
      scheduleRandomProductPopup();
    }

    function scheduleRandomProductPopup() {
      if (APP_STATE.randomPopupTimer) clearTimeout(APP_STATE.randomPopupTimer);
      const delay = (APP_STATE.config && APP_STATE.config.random_popup_delay_ms) || 120000;
      APP_STATE.randomPopupTimer = setTimeout(() => {
        if (!APP_STATE.user || !APP_STATE.plans.length) return;
        const pick = APP_STATE.plans[Math.floor(Math.random() * APP_STATE.plans.length)];
        APP_STATE.selectedPlan = pick;
        document.getElementById("rpm-img").src = resolveImgUrl(pick.image_url);
        document.getElementById("rpm-title").textContent = pick.title;
        document.getElementById("rpm-desc").textContent = pick.description || "";
        document.getElementById("rpm-price").textContent = fmtMoney(pick.price);
        document.getElementById("rpm-daily").textContent = fmtMoney(pick.daily_income) + "/day";
        document.getElementById("rpm-total").textContent = fmtMoney(pick.total_income);
        document.getElementById("rpm-days").textContent = pick.end_days + " Days";
        openPopup("random-product-popup");
      }, delay);
    }

    function investRandomSpotlight() {
      closePopup("random-product-popup");
      if (APP_STATE.selectedPlan) {
        openProductModal(APP_STATE.selectedPlan.id);
      }
    }

    function openProductModal(planId) {
      const plan = APP_STATE.plans.find((p) => p.id === planId);
      if (!plan) return;
      APP_STATE.selectedPlan = plan;
      document.getElementById("pm-img").src = resolveImgUrl(plan.image_url);
      document.getElementById("pm-title").textContent = plan.title;
      document.getElementById("pm-desc").textContent = plan.description || "";
      document.getElementById("pm-price").textContent = fmtMoney(plan.price);
      document.getElementById("pm-daily").textContent = fmtMoney(plan.daily_income) + "/day";
      document.getElementById("pm-total").textContent = fmtMoney(plan.total_income);
      document.getElementById("pm-days").textContent = plan.end_days + " Days";
      document.getElementById("pm-avail").textContent = fmtMoney(APP_STATE.user ? APP_STATE.user.available_fund : 0);
      openPopup("product-modal");
    }

    function closeProductModal() {
      closePopup("product-modal");
    }

    async function confirmInvestment() {
      if (!APP_STATE.selectedPlan) return;
      const planId = APP_STATE.selectedPlan.id;
      try {
        const res = await runWithActionPopup("Processing Purchase...", "Purchase Successful!", async () => {
          const r = await fetch("/api/invest", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ plan_id: planId }),
          });
          const j = await r.json();
          if (!j.ok) throw new Error(j.error || "Investment failed");
          return j;
        });
        closeProductModal();
        showGreenToast(res.message || "Investment successful!");
        await refreshBootstrap(false);
      } catch (e) {
        showRedToast(e.message);
      }
    }

    function goTab(tabName) {
      APP_STATE.activeTab = tabName;
      APP_STATE.activeSubpage = null;
      try {
        history.pushState({ tab: tabName }, "", "#tab-" + tabName);
      } catch (_) {}
      renderViews();
    }

    function openSubpage(pageId) {
      APP_STATE.activeSubpage = pageId;
      try {
        history.pushState({ subpage: pageId }, "", "#" + pageId);
      } catch (_) {}
      renderViews();
    }

    function goBackOrHome() {
      if (APP_STATE.activeSubpage) {
        APP_STATE.activeSubpage = null;
        renderViews();
        return;
      }
      if (APP_STATE.activeTab !== "home") {
        APP_STATE.activeTab = "home";
        renderViews();
      }
    }

    window.onpopstate = function () {
      if (APP_STATE.activeSubpage) {
        APP_STATE.activeSubpage = null;
      } else {
        APP_STATE.activeTab = "home";
      }
      renderViews();
    };

    function renderViews() {
      const pages = [
        "page-home", "page-income", "page-task", "page-task-detail",
        "page-refer", "page-profile", "page-recharge", "page-withdraw",
        "page-rec-history", "page-wd-history", "page-support",
        "page-bonus", "page-gift", "page-settings"
      ];
      pages.forEach((id) => {
        const el = document.getElementById(id);
        if (el) el.style.display = "none";
      });

      const targetId = APP_STATE.activeSubpage || ("page-" + APP_STATE.activeTab);
      const targetEl = document.getElementById(targetId);
      if (targetEl) {
        targetEl.style.display = "block";
        targetEl.classList.remove("page-view");
        void targetEl.offsetWidth;
        targetEl.classList.add("page-view");
      }

      ["home", "income", "task", "refer", "profile"].forEach((t) => {
        const btn = document.getElementById("bnav-" + t);
        if (btn) btn.classList.toggle("active", APP_STATE.activeTab === t && !APP_STATE.activeSubpage);
      });
    }

    function selectPlanCat(cat) {
      APP_STATE.activePlanCat = cat;
      document.getElementById("cat-btn-normal").classList.toggle("active", cat === "normal");
      document.getElementById("cat-btn-vip").classList.toggle("active", cat === "vip");
      renderPlans();
    }

    function renderSlider() {
      const track = document.getElementById("hero-slider-track");
      const dots = document.getElementById("hero-slider-dots");
      const list = APP_STATE.banners.length ? APP_STATE.banners : [
        { image_url: "https://ibb.co/Nd1c6KdN" },
        { image_url: "https://ibb.co/DggJRs03" },
        { image_url: "https://ibb.co/3mRr9kRb" },
        { image_url: "https://ibb.co/MkCxWC28" },
      ];
      track.innerHTML = list.map((b) => `<div class="slide-frame"><img src="${resolveImgUrl(b.image_url)}" alt="Banner" /></div>`).join("");
      track.style.transform = `translateX(-${APP_STATE.sliderIndex * 100}%)`;
      dots.innerHTML = list
        .map((_, i) => `<button type="button" class="s-dot ${i === APP_STATE.sliderIndex ? "active" : ""}" onclick="setSlider(${i})"></button>`)
        .join("");
    }

    function setSlider(idx) {
      APP_STATE.sliderIndex = idx;
      renderSlider();
    }

    setInterval(() => {
      const count = (APP_STATE.banners && APP_STATE.banners.length) || 4;
      APP_STATE.sliderIndex = (APP_STATE.sliderIndex + 1) % count;
      renderSlider();
    }, 3800);

    function renderTicker() {
      const cfg = APP_STATE.config || {};
      document.getElementById("ticker-badge").textContent = cfg.activity_badge_text || "LIVE PURCHASES";
      const names = cfg.activity_buyer_names || ["Aarav Sharma", "Diya Reddy", "Rohan Mehta"];
      const amounts = ["₹220", "₹550", "₹1,200", "₹2,500", "₹5,000"];
      const items = [];
      for (let i = 0; i < 60; i++) {
        const name = names[i % names.length];
        const amt = amounts[i % amounts.length];
        items.push(`<span class="ticker-item"><span style="color:var(--green);">●</span> ${name} invested <strong style="color:var(--primary);">${amt}</strong></span>`);
      }
      const joined = items.join("");
      document.getElementById("ticker-track").innerHTML = joined + joined;
    }

    function renderPlans() {
      const container = document.getElementById("plans-container");
      const filtered = APP_STATE.plans.filter((p) => p.category === APP_STATE.activePlanCat);
      if (!filtered.length) {
        container.innerHTML = `<div class="card" style="text-align:center;color:var(--muted);">No products in this category right now.</div>`;
        return;
      }
      container.innerHTML = filtered
        .map(
          (p) => `
          <div class="plan-card slide-item">
            <div class="plan-top-row">
              <div>
                <h3 style="margin:0;font-size:17.5px;font-weight:800;">${p.title}</h3>
                <div style="font-size:12.5px;color:var(--muted);margin-top:3px;">${p.description || ""}</div>
              </div>
              <span class="plan-badge">${p.badge_limit || ""}</span>
            </div>
            <div class="plan-img-box">
              <img src="${resolveImgUrl(p.image_url)}" alt="${p.title}" />
            </div>
            <div class="plan-stats">
              <div class="stat-pill"><div class="k">Investment Price</div><div class="v">${fmtMoney(p.price)}</div></div>
              <div class="stat-pill"><div class="k">Daily Return</div><div class="v" style="color:var(--green);">${fmtMoney(p.daily_income)}</div></div>
              <div class="stat-pill"><div class="k">Total Return</div><div class="v" style="color:var(--blue);">${fmtMoney(p.total_income)}</div></div>
              <div class="stat-pill"><div class="k">Duration</div><div class="v">${p.end_days} Days</div></div>
            </div>
            <button type="button" class="btn-primary btn-glow" onclick="openProductModal(${p.id})">Invest Now</button>
          </div>
        `
        )
        .join("");
    }

    function renderTasks() {
      const tasks = APP_STATE.tasks.slice(0, 5);
      const claimed = new Set(APP_STATE.claimedTaskIds || []);
      let earned = 0;
      tasks.forEach((t) => {
        if (claimed.has(t.id)) earned += Number(t.reward_amount || 0);
      });
      document.getElementById("task-done-count").textContent = `${claimed.size} / ${tasks.length}`;
      document.getElementById("task-earning-sum").textContent = fmtMoney(earned);

      document.getElementById("tasks-container").innerHTML = tasks
        .map((t) => {
          const isDone = claimed.has(t.id);
          return `
            <div class="card slide-item" style="display:flex;align-items:center;justify-content:space-between;gap:12px;">
              <div>
                <div style="font-weight:800;font-size:15px;">${t.title}</div>
                <div style="font-size:13px;color:var(--green);font-weight:800;margin-top:3px;">Reward: +${fmtMoney(t.reward_amount)}</div>
              </div>
              <button type="button" class="${isDone ? "btn-green" : "btn-blue"}" style="width:auto;padding:10px 15px;font-size:13px;" onclick="openTaskDetail(${t.id})">
                ${isDone ? "✓ Completed" : "View Task"}
              </button>
            </div>
          `;
        })
        .join("");
    }

    function openTaskDetail(taskId) {
      const task = APP_STATE.tasks.find((t) => t.id === taskId);
      if (!task) return;
      APP_STATE.activeTask = task;
      document.getElementById("td-title").textContent = task.title;
      document.getElementById("td-reward-badge").textContent = "+" + fmtMoney(task.reward_amount);
      document.getElementById("td-desc").textContent = task.description || "";
      const isDone = (APP_STATE.claimedTaskIds || []).includes(task.id);
      const btn = document.getElementById("td-complete-btn");
      btn.textContent = isDone ? "Task Completed" : "Complete Task";
      openSubpage("page-task-detail");
    }

    async function completeCurrentTask() {
      if (!APP_STATE.activeTask) return;
      const task = APP_STATE.activeTask;
      if (task.action_link) {
        window.open(task.action_link, "_blank", "noopener");
      }
      try {
        const res = await runWithActionPopup("Verifying Task...", "Task Completed!", async () => {
          const r = await fetch(`/api/task-complete/${task.id}`, { method: "POST" });
          const j = await r.json();
          if (!j.ok) throw new Error(j.error || "Could not complete task");
          return j;
        });
        showGreenToast(res.message || "Task completed!");
        await refreshBootstrap(false);
        renderTasks();
        document.getElementById("td-complete-btn").textContent = "Task Completed";
      } catch (e) {
        showRedToast(e.message);
      }
    }

    function setRechargeAmount(amt, btnEl) {
      document.getElementById("rec-amt-inp").value = amt;
      document.querySelectorAll("#page-recharge .preset-btn").forEach((b) => b.classList.remove("active"));
      if (btnEl) btnEl.classList.add("active");
    }

    function launchUpiApp(appName) {
      const amt = Number(document.getElementById("rec-amt-inp").value || 0);
      const minDep = Number((APP_STATE.config && APP_STATE.config.min_deposit) || 220);
      if (amt < minDep) {
        showRedToast(`Minimum deposit is ${fmtMoney(minDep)}`);
        return;
      }
      const upiId = (APP_STATE.config && APP_STATE.config.upi_id) || "kitkat.pay@upi";
      const payee = (APP_STATE.config && APP_STATE.config.upi_payee_name) || "Kit Kat Rewards";
      const uri = `upi://pay?pa=${encodeURIComponent(upiId)}&pn=${encodeURIComponent(payee)}&am=${encodeURIComponent(amt)}&cu=INR`;
      showGreenToast(`Opening ${appName} for ${fmtMoney(amt)}...`);
      window.location.href = uri;
    }

    function generateQrStep() {
      const amt = Number(document.getElementById("rec-amt-inp").value || 0);
      const minDep = Number((APP_STATE.config && APP_STATE.config.min_deposit) || 220);
      if (amt < minDep) {
        showRedToast(`Minimum deposit amount is ${fmtMoney(minDep)}`);
        return;
      }
      document.getElementById("qr-ready-card").style.display = "none";
      document.getElementById("qr-wait-card").style.display = "block";

      setTimeout(() => {
        document.getElementById("qr-wait-card").style.display = "none";
        const upiId = (APP_STATE.config && APP_STATE.config.upi_id) || "kitkat.pay@upi";
        const payee = (APP_STATE.config && APP_STATE.config.upi_payee_name) || "Kit Kat Rewards";
        const upiUri = `upi://pay?pa=${encodeURIComponent(upiId)}&pn=${encodeURIComponent(payee)}&am=${encodeURIComponent(amt)}&cu=INR`;
        const qrUrl = "https://api.qrserver.com/v1/create-qr-code/?size=220x220&data=" + encodeURIComponent(upiUri);

        document.getElementById("qr-payee-lbl").textContent = payee;
        document.getElementById("qr-upi-lbl").textContent = upiId;
        document.getElementById("qr-amt-lbl").textContent = fmtMoney(amt);
        document.getElementById("qr-img-el").src = qrUrl;
        document.getElementById("qr-ready-card").style.display = "block";
        startQrCountdown();
      }, 900);
    }

    function startQrCountdown() {
      if (APP_STATE.qrInterval) clearInterval(APP_STATE.qrInterval);
      APP_STATE.qrSecondsLeft = 600;
      const updateBadge = () => {
        const m = String(Math.floor(APP_STATE.qrSecondsLeft / 60)).padStart(2, "0");
        const s = String(APP_STATE.qrSecondsLeft % 60).padStart(2, "0");
        const badge = document.getElementById("qr-timer-badge");
        if (badge) badge.textContent = `${m}:${s}`;
        if (APP_STATE.qrSecondsLeft > 0) APP_STATE.qrSecondsLeft -= 1;
      };
      updateBadge();
      APP_STATE.qrInterval = setInterval(updateBadge, 1000);
    }

    async function submitPaymentUtr() {
      const amount = Number(document.getElementById("rec-amt-inp").value || 0);
      const utr = document.getElementById("rec-utr-inp").value.trim();
      try {
        const res = await runWithActionPopup("Submitting...", "UTR Submitted!", async () => {
          const r = await fetch("/api/recharge-submit", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ amount, method: "UPI QR", utr }),
          });
          const j = await r.json();
          if (!j.ok) throw new Error(j.error || "UTR submission failed");
          return j;
        });
        document.getElementById("rec-utr-inp").value = "";
        showGreenToast(res.message || "UTR submitted!");
        await refreshBootstrap(false);
      } catch (e) {
        showRedToast(e.message);
      }
    }

    function openAddPaymentPopup(editObj = null) {
      document.getElementById("pm-edit-id").value = editObj ? editObj.id : "";
      const type = editObj ? editObj.type : "UPI";
      selectPmType(type);
      if (editObj && type === "UPI") {
        document.getElementById("pm-upi-id").value = editObj.upi_id || "";
        document.getElementById("pm-upi-holder").value = editObj.holder_name || "";
      } else if (editObj && type === "BANK") {
        document.getElementById("pm-bank-holder").value = editObj.holder_name || "";
        document.getElementById("pm-bank-acc").value = editObj.account_number || "";
        document.getElementById("pm-bank-ifsc").value = editObj.ifsc_code || "";
      } else {
        document.getElementById("pm-upi-id").value = "";
        document.getElementById("pm-upi-holder").value = "";
        document.getElementById("pm-bank-holder").value = "";
        document.getElementById("pm-bank-acc").value = "";
        document.getElementById("pm-bank-ifsc").value = "";
      }
      openPopup("add-pm-popup");
    }

    let currentPmType = "UPI";
    function selectPmType(t) {
      currentPmType = t;
      document.getElementById("pm-card-upi").classList.toggle("active", t === "UPI");
      document.getElementById("pm-card-bank").classList.toggle("active", t === "BANK");
      document.getElementById("pm-upi-fields").style.display = t === "UPI" ? "block" : "none";
      document.getElementById("pm-bank-fields").style.display = t === "BANK" ? "block" : "none";
    }

    async function savePaymentMethodForm() {
      const id = document.getElementById("pm-edit-id").value;
      const payload =
        currentPmType === "UPI"
          ? {
              id,
              type: "UPI",
              upi_id: document.getElementById("pm-upi-id").value.trim(),
              holder_name: document.getElementById("pm-upi-holder").value.trim(),
            }
          : {
              id,
              type: "BANK",
              holder_name: document.getElementById("pm-bank-holder").value.trim(),
              account_number: document.getElementById("pm-bank-acc").value.trim(),
              ifsc_code: document.getElementById("pm-bank-ifsc").value.trim(),
            };
      try {
        const res = await runWithActionPopup("Saving Method...", "Method Saved!", async () => {
          const r = await fetch("/api/payment-methods", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          });
          const j = await r.json();
          if (!j.ok) throw new Error(j.error || "Could not save method");
          return j;
        });
        closePopup("add-pm-popup");
        showGreenToast(res.message || "Saved!");
        await refreshBootstrap(false);
      } catch (e) {
        showRedToast(e.message);
      }
    }

    async function selectSavedMethod(id) {
      await fetch("/api/payment-methods/select", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id }),
      });
      await refreshBootstrap(false);
    }

    function setWithdrawPreset(amt, btnEl) {
      document.getElementById("wd-amt-inp").value = amt;
      document.querySelectorAll("#page-withdraw .preset-btn").forEach((b) => b.classList.remove("active"));
      if (btnEl) btnEl.classList.add("active");
    }

    async function confirmWithdraw() {
      const amount = Number(document.getElementById("wd-amt-inp").value || 0);
      try {
        const res = await runWithActionPopup("Submitting...", "Withdrawal Requested!", async () => {
          const r = await fetch("/api/withdraw", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ amount }),
          });
          const j = await r.json();
          if (!j.ok) throw new Error(j.error || "Withdrawal failed");
          return j;
        });
        document.getElementById("wd-amt-inp").value = "";
        showGreenToast(res.message || "Withdrawal submitted!");
        await refreshBootstrap(false);
      } catch (e) {
        showRedToast(e.message);
      }
    }

    async function doDailyClaim() {
      try {
        const res = await runWithActionPopup("Claiming Bonus...", "Bonus Claimed!", async () => {
          const r = await fetch("/api/daily-bonus", { method: "POST" });
          const j = await r.json();
          if (!j.ok) throw new Error(j.error || "Claim failed");
          return j;
        });
        showGreenToast(res.message || "Bonus claimed!");
        await refreshBootstrap(false);
      } catch (e) {
        showRedToast(e.message);
      }
    }

    async function doGiftClaim() {
      const code = document.getElementById("gift-code-inp").value.trim();
      try {
        const res = await runWithActionPopup("Redeeming Code...", "Gift Redeemed!", async () => {
          const r = await fetch("/api/gift-claim", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ code }),
          });
          const j = await r.json();
          if (!j.ok) throw new Error(j.error || "Redeem failed");
          return j;
        });
        document.getElementById("gift-code-inp").value = "";
        showGreenToast(res.message || "Gift redeemed!");
        await refreshBootstrap(false);
      } catch (e) {
        showRedToast(e.message);
      }
    }

    function copyInvite(isLink) {
      if (!APP_STATE.user) return;
      const val = isLink
        ? `${window.location.origin}/?ref=${APP_STATE.user.referral_code}`
        : APP_STATE.user.referral_code;
      navigator.clipboard?.writeText(val).catch(() => {});
      showGreenToast(isLink ? "Invite link copied!" : "Referral code copied!");
    }

    async function saveUsernameOnly() {
      const username = document.getElementById("set-username-inp").value.trim();
      try {
        const res = await runWithActionPopup("Saving...", "Username Saved!", async () => {
          const r = await fetch("/api/profile/username", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ username }),
          });
          const j = await r.json();
          if (!j.ok) throw new Error(j.error || "Failed");
          return j;
        });
        showGreenToast(res.message || "Saved!");
        await refreshBootstrap(false);
      } catch (e) {
        showRedToast(e.message);
      }
    }

    async function changePasswordFlow() {
      const old_password = document.getElementById("set-old-pw").value;
      const new_password = document.getElementById("set-new-pw").value;
      try {
        const res = await runWithActionPopup("Updating Password...", "Password Updated!", async () => {
          const r = await fetch("/api/profile/password", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ old_password, new_password }),
          });
          const j = await r.json();
          if (!j.ok) throw new Error(j.error || "Failed");
          return j;
        });
        document.getElementById("set-old-pw").value = "";
        document.getElementById("set-new-pw").value = "";
        showGreenToast(res.message || "Password updated!");
      } catch (e) {
        showRedToast(e.message);
      }
    }

    async function submitAdminLogin() {
      const admin_id = document.getElementById("adm-id-inp").value.trim();
      const password = document.getElementById("adm-pass-inp").value;
      try {
        const r = await fetch("/api/admin/login", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ admin_id, password }),
        });
        const j = await r.json();
        if (!j.ok) throw new Error(j.error || "Invalid credentials");
        closePopup("admin-auth-popup");
        showGreenToast("Admin signed in!");
        await openAdminPanel();
      } catch (e) {
        showRedToast(e.message);
      }
    }

    async function openAdminPanel() {
      const r = await fetch("/api/admin/data");
      const j = await r.json();
      if (!j.ok) {
        showRedToast("Admin session required.");
        return;
      }
      document.getElementById("auth-screen").style.display = "none";
      document.getElementById("main-shell").style.display = "none";
      document.getElementById("admin-panel").style.display = "block";

      const cfg = j.config;
      document.getElementById("adm-site-name").value = cfg.site_name || "";
      document.getElementById("adm-logo-url").value = cfg.logo_url || "";
      document.getElementById("adm-theme-key").value = cfg.theme_key || "red_white";
      document.getElementById("adm-upi-id").value = cfg.upi_id || "";
      document.getElementById("adm-payee-name").value = cfg.upi_payee_name || "";
      document.getElementById("adm-min-dep").value = cfg.min_deposit || 220;
      document.getElementById("adm-min-wd").value = cfg.min_withdrawal || 150;
      document.getElementById("adm-support-url").value = cfg.telegram_support_url || "";
      document.getElementById("adm-gift-url").value = cfg.gift_channel_url || "";

      document.getElementById("adm-tasks-list").innerHTML = (j.tasks || [])
        .map(
          (t) => `
          <div style="border:1.5px solid var(--border);border-radius:14px;padding:12px;margin-bottom:10px;background:var(--bg);">
            <div style="font-weight:800;margin-bottom:8px;">Task #${t.id}</div>
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:8px;">
              <input id="adm-t-title-${t.id}" class="inp" value="${t.title}" placeholder="Task Title" />
              <input id="adm-t-rew-${t.id}" type="number" class="inp" value="${t.reward_amount}" placeholder="Reward ₹" />
              <input id="adm-t-url-${t.id}" class="inp" value="${t.action_link}" placeholder="Telegram Bot URL" />
              <button type="button" class="btn-blue" onclick="adminUpdateTask(${t.id})">Save Task</button>
            </div>
          </div>
        `
        )
        .join("");

      document.getElementById("adm-rec-tbody").innerHTML = (j.recharges || [])
        .map(
          (r) => `
          <tr>
            <td>#${r.id}</td>
            <td>${r.username} (${r.user_uid})</td>
            <td>${fmtMoney(r.amount)}</td>
            <td>${r.method}</td>
            <td>${r.utr}</td>
            <td><span class="status-badge st-${r.status}">${r.status}</span></td>
            <td>
              ${
                r.status === "Pending"
                  ? `<button class="btn-sm btn-approve" onclick="decideRec(${r.id}, 'Approved')">Approve</button>
                     <button class="btn-sm btn-reject" onclick="decideRec(${r.id}, 'Rejected')">Reject</button>`
                  : "-"
              }
            </td>
          </tr>
        `
        )
        .join("");

      document.getElementById("adm-wd-tbody").innerHTML = (j.withdrawals || [])
        .map(
          (w) => `
          <tr>
            <td>#${w.id}</td>
            <td>${w.username} (${w.user_uid})</td>
            <td>${fmtMoney(w.amount)}</td>
            <td>${w.method_details}</td>
            <td><span class="status-badge st-${w.status}">${w.status}</span></td>
            <td>
              ${
                w.status === "Pending"
                  ? `<button class="btn-sm btn-approve" onclick="decideWd(${w.id}, 'Approved')">Approve</button>
                     <button class="btn-sm btn-reject" onclick="decideWd(${w.id}, 'Rejected')">Reject</button>`
                  : "-"
              }
            </td>
          </tr>
        `
        )
        .join("");

      document.getElementById("adm-users-tbody").innerHTML = (j.users || [])
        .map(
          (u) => `
          <tr>
            <td>${u.uid}</td>
            <td>${u.username}</td>
            <td>${u.mobile}</td>
            <td>${fmtMoney(u.available_fund)}</td>
            <td>${fmtMoney(u.income_balance)}</td>
            <td>${fmtMoney(u.total_invested)}</td>
            <td>${u.is_blocked ? "Blocked" : "Active"}</td>
          </tr>
        `
        )
        .join("");
    }

    function closeAdminPanel() {
      document.getElementById("admin-panel").style.display = "none";
      refreshBootstrap(false);
    }

    async function adminSaveAll() {
      const payload = {
        site_name: document.getElementById("adm-site-name").value.trim(),
        logo_url: document.getElementById("adm-logo-url").value.trim(),
        theme_key: document.getElementById("adm-theme-key").value,
        upi_id: document.getElementById("adm-upi-id").value.trim(),
        upi_payee_name: document.getElementById("adm-payee-name").value.trim(),
        min_deposit: Number(document.getElementById("adm-min-dep").value),
        min_withdrawal: Number(document.getElementById("adm-min-wd").value),
        telegram_support_url: document.getElementById("adm-support-url").value.trim(),
        gift_channel_url: document.getElementById("adm-gift-url").value.trim(),
      };
      const r = await fetch("/api/admin/settings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const j = await r.json();
      if (j.ok) {
        showGreenToast("Settings saved!");
        await refreshBootstrap(false);
      } else {
        showRedToast(j.error || "Save failed");
      }
    }

    async function adminUpdateTask(taskId) {
      const payload = {
        title: document.getElementById(`adm-t-title-${taskId}`).value.trim(),
        reward_amount: Number(document.getElementById(`adm-t-rew-${taskId}`).value),
        action_link: document.getElementById(`adm-t-url-${taskId}`).value.trim(),
      };
      const r = await fetch(`/api/admin/task/${taskId}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const j = await r.json();
      if (j.ok) {
        showGreenToast(j.message || "Task saved!");
        await refreshBootstrap(false);
      } else {
        showRedToast(j.error || "Failed");
      }
    }

    async function adminCreatePlan() {
      const payload = {
        title: document.getElementById("adm-plan-title").value.trim(),
        description: document.getElementById("adm-plan-desc").value.trim(),
        image_url: document.getElementById("adm-plan-img").value.trim(),
        category: document.getElementById("adm-plan-cat").value,
        price: Number(document.getElementById("adm-plan-price").value),
        daily_income: Number(document.getElementById("adm-plan-daily").value),
        total_income: Number(document.getElementById("adm-plan-total").value),
        end_days: Number(document.getElementById("adm-plan-days").value),
      };
      const r = await fetch("/api/admin/plan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const j = await r.json();
      if (j.ok) {
        showGreenToast(j.message || "Product created!");
        await refreshBootstrap(false);
      } else {
        showRedToast(j.error || "Error creating product");
      }
    }

    async function adminCreateGift() {
      const payload = {
        code: document.getElementById("adm-gift-code").value.trim(),
        amount: Number(document.getElementById("adm-gift-amt").value),
      };
      const r = await fetch("/api/admin/gift", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const j = await r.json();
      if (j.ok) {
        document.getElementById("adm-gift-code").value = "";
        document.getElementById("adm-gift-amt").value = "";
        showGreenToast(j.message || "Gift code saved!");
      } else {
        showRedToast(j.error || "Error saving gift code");
      }
    }

    async function decideRec(id, decision) {
      const r = await fetch(`/api/admin/recharge/${id}/decide`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ decision }),
      });
      const j = await r.json();
      if (j.ok) {
        showGreenToast(j.message);
        await openAdminPanel();
      } else {
        showRedToast(j.error);
      }
    }

    async function decideWd(id, decision) {
      const r = await fetch(`/api/admin/withdraw/${id}/decide`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ decision }),
      });
      const j = await r.json();
      if (j.ok) {
        showGreenToast(j.message);
        await openAdminPanel();
      } else {
        showRedToast(j.error);
      }
    }

    function renderAll() {
      const cfg = APP_STATE.config || {};
      applyTheme(cfg.theme_key || "red_white");
      document.title = cfg.site_name || "Kit Kat Rewards";
      document.getElementById("auth-brand-title").textContent = cfg.site_name || "Kit Kat Rewards";
      document.getElementById("home-brand-title").textContent = cfg.site_name || "Kit Kat Rewards";
      document.getElementById("welcome-title").textContent = "Welcome to " + (cfg.site_name || "Kit Kat Rewards");
      if (cfg.logo_url) {
        const resolvedLogo = resolveImgUrl(cfg.logo_url);
        document.getElementById("auth-logo").src = resolvedLogo;
        document.getElementById("welcome-logo").src = resolvedLogo;
        document.getElementById("home-top-logo").src = resolvedLogo;
      }
      if (cfg.auth_bg_url) {
        document.getElementById("auth-screen").style.backgroundImage = `url('${resolveImgUrl(cfg.auth_bg_url)}')`;
      }
      if (cfg.bonus_banner_url) {
        document.getElementById("bonus-banner-img").src = resolveImgUrl(cfg.bonus_banner_url);
      }
      document.getElementById("bonus-amt-heading").textContent = `Claim Daily Bonus (+${fmtMoney(cfg.daily_bonus_amount || 15)})`;
      document.getElementById("support-tg-link").href = cfg.telegram_support_url || "https://t.me";
      document.getElementById("gift-channel-link").href = cfg.gift_channel_url || "https://t.me";
      document.getElementById("tile-online-count").textContent = cfg.online_users_count || 1482;
      document.getElementById("home-announcement").textContent = APP_STATE.announcement || "";

      if (!APP_STATE.user) {
        document.getElementById("auth-screen").style.display = "flex";
        document.getElementById("main-shell").style.display = "none";
        return;
      }

      document.getElementById("auth-screen").style.display = "none";
      document.getElementById("main-shell").style.display = "block";

      if (!APP_STATE.welcomeShownThisSession) {
        openPopup("welcome-popup");
      }

      const u = APP_STATE.user;
      const pfpUri = u.avatar_url ? resolveImgUrl(u.avatar_url) : generateUserAvatarDataUri(u.uid + "_" + u.username);
      document.getElementById("home-username").textContent = u.username;
      document.getElementById("home-avail-fund").textContent = fmtMoney(u.available_fund);
      document.getElementById("home-avatar-img").src = pfpUri;

      renderSlider();
      renderTicker();
      renderPlans();
      renderTasks();

      document.getElementById("inc-total-income").textContent = fmtMoney(u.income_balance);
      document.getElementById("inc-total-invested").textContent = fmtMoney(u.total_invested);
      document.getElementById("orders-container").innerHTML = APP_STATE.orders.length
        ? APP_STATE.orders
            .map(
              (o) => `
              <div class="card slide-item">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                  <strong>${o.plan_title}</strong>
                  <span class="status-badge st-${o.status}">${o.status}</span>
                </div>
                <div style="font-size:12.5px;color:var(--muted);margin-top:6px;">
                  Invested: <strong>${fmtMoney(o.price)}</strong> • Daily: <strong style="color:var(--green);">${fmtMoney(o.daily_income)}</strong> • ${o.end_days} Days
                </div>
              </div>
            `
            )
            .join("")
        : `<div class="card" style="color:var(--muted);font-size:13px;">No purchased plans yet.</div>`;

      const refCnt = u.referrals_count || 0;
      const milestoneCnt = Number(cfg.referral_milestone_count || 10);
      const pct = Math.min(100, Math.round(((refCnt % milestoneCnt) / milestoneCnt) * 100));
      document.getElementById("ref-count").textContent = refCnt;
      document.getElementById("ref-comm-pct").textContent = (cfg.referral_commission_pct || 5) + "%";
      document.getElementById("ref-milestone-text").textContent = `${refCnt} / ${milestoneCnt}`;
      document.getElementById("ref-milestone-bar").style.width = pct + "%";
      document.getElementById("ref-code-box").value = u.referral_code;
      document.getElementById("ref-link-box").value = `${window.location.origin}/?ref=${u.referral_code}`;
      document.getElementById("ref-list-box").innerHTML = (u.referrals || []).length
        ? u.referrals
            .map(
              (r) => `
              <div style="display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid var(--border);">
                <img src="${generateUserAvatarDataUri(r.uid + "_" + r.username)}" alt="Ref" style="width:32px;height:32px;border-radius:50%;" />
                <div><strong>${r.username}</strong> • ${r.mobile_masked} • ${r.joined_at}</div>
              </div>`
            )
            .join("")
        : "No referrals yet.";

      document.getElementById("prof-avatar-img").src = pfpUri;
      document.getElementById("prof-username").textContent = u.username;
      document.getElementById("prof-uid").textContent = u.uid;
      document.getElementById("prof-mobile").textContent = u.mobile;
      document.getElementById("prof-avail").textContent = fmtMoney(u.available_fund);
      document.getElementById("prof-income").textContent = fmtMoney(u.income_balance);
      document.getElementById("set-username-inp").value = u.username;

      document.getElementById("rec-avail-bal").textContent = fmtMoney(u.available_fund);
      document.getElementById("rec-payee-name").textContent = cfg.upi_payee_name || "Kit Kat Rewards";
      document.getElementById("rec-min-dep").textContent = cfg.min_deposit || 220;

      document.getElementById("wd-inc-bal").textContent = fmtMoney(u.income_balance);
      document.getElementById("wd-min-lbl").textContent = cfg.min_withdrawal || 150;
      const methods = u.saved_methods || [];
      document.getElementById("wd-methods-list").innerHTML = methods.length
        ? methods
            .map((m) => {
              const isSel = m.id === u.selected_method_id;
              return `
                <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding:10px;border:1.5px solid ${isSel ? "var(--primary)" : "var(--border)"};border-radius:12px;margin-bottom:8px;background:var(--bg);">
                  <label style="display:flex;align-items:center;gap:8px;font-size:13px;font-weight:700;cursor:pointer;flex:1;">
                    <input type="radio" name="wd-pm-radio" ${isSel ? "checked" : ""} onchange="selectSavedMethod('${m.id}')" />
                    <span>${m.summary}</span>
                  </label>
                  <button type="button" class="back-btn" style="padding:5px 9px;font-size:11.5px;" onclick='openAddPaymentPopup(${JSON.stringify(m)})'>Edit</button>
                </div>
              `;
            })
            .join("")
        : `<div style="font-size:13px;color:var(--muted);">No payment method added yet.</div>`;

      const approvedRecs = APP_STATE.recharges.filter((r) => r.status === "Approved").reduce((s, r) => s + Number(r.amount || 0), 0);
      document.getElementById("rech-approved-sum").textContent = fmtMoney(approvedRecs);
      document.getElementById("rech-req-count").textContent = APP_STATE.recharges.length;
      document.getElementById("rech-list-box").innerHTML = APP_STATE.recharges.length
        ? APP_STATE.recharges
            .map(
              (r) => `
              <div class="card slide-item" style="display:flex;justify-content:space-between;align-items:center;">
                <div>
                  <div style="font-weight:800;">${fmtMoney(r.amount)} • ${r.method}</div>
                  <div style="font-size:12px;color:var(--muted);">UTR: ${r.utr} • ${r.created_at}</div>
                </div>
                <span class="status-badge st-${r.status}">${r.status}</span>
              </div>
            `
            )
            .join("")
        : `<div class="card" style="color:var(--muted);font-size:13px;">No recharge history yet.</div>`;

      const approvedWds = APP_STATE.withdrawals.filter((w) => w.status === "Approved").reduce((s, w) => s + Number(w.amount || 0), 0);
      document.getElementById("wdh-approved-sum").textContent = fmtMoney(approvedWds);
      document.getElementById("wdh-req-count").textContent = APP_STATE.withdrawals.length;
      document.getElementById("wdh-list-box").innerHTML = APP_STATE.withdrawals.length
        ? APP_STATE.withdrawals
            .map(
              (w) => `
              <div class="card slide-item" style="display:flex;justify-content:space-between;align-items:center;">
                <div>
                  <div style="font-weight:800;">${fmtMoney(w.amount)}</div>
                  <div style="font-size:12px;color:var(--muted);">${w.method_details} • ${w.created_at}</div>
                </div>
                <span class="status-badge st-${w.status}">${w.status}</span>
              </div>
            `
            )
            .join("")
        : `<div class="card" style="color:var(--muted);font-size:13px;">No withdrawal history yet.</div>`;

      document.getElementById("bonus-history-box").innerHTML = APP_STATE.bonuses.length
        ? APP_STATE.bonuses.map((b) => `<div style="padding:7px 0;border-bottom:1px solid var(--border);font-size:13px;">+${fmtMoney(b.amount)} • ${b.created_at}</div>`).join("")
        : `<div style="font-size:13px;color:var(--muted);">No bonus claims yet.</div>`;

      document.getElementById("gift-history-box").innerHTML = APP_STATE.gifts.length
        ? APP_STATE.gifts.map((g) => `<div style="padding:7px 0;border-bottom:1px solid var(--border);font-size:13px;"><strong>${g.code}</strong> (+${fmtMoney(g.amount)}) • ${g.created_at}</div>`).join("")
        : `<div style="font-size:13px;color:var(--muted);">No redeemed gift codes yet.</div>`;

      renderViews();
    }

    async function refreshBootstrap(resetWelcome) {
      if (resetWelcome) APP_STATE.welcomeShownThisSession = false;
      const r = await fetch("/api/bootstrap");
      const j = await r.json();
      if (j.ok) {
        APP_STATE.config = j.config;
        APP_STATE.announcement = j.announcement;
        APP_STATE.banners = j.banners || [];
        APP_STATE.plans = j.plans || [];
        APP_STATE.tasks = j.tasks || [];
        APP_STATE.claimedTaskIds = j.claimed_task_ids || [];
        APP_STATE.user = j.user;
        APP_STATE.orders = j.orders || [];
        APP_STATE.recharges = j.recharges || [];
        APP_STATE.withdrawals = j.withdrawals || [];
        APP_STATE.bonuses = j.bonuses || [];
        APP_STATE.gifts = j.gifts || [];
        renderAll();
        if (APP_STATE.user && !APP_STATE.randomPopupTimer) {
          scheduleRandomProductPopup();
        }
      }
    }

    setInterval(() => {
      const now = new Date();
      const el = document.getElementById("live-clock");
      if (el) el.textContent = now.toTimeString().slice(0, 8);
    }, 1000);

    (function initRefParam() {
      const params = new URLSearchParams(window.location.search);
      const ref = params.get("ref");
      if (ref) {
        document.getElementById("reg-ref").value = ref.toUpperCase();
        setAuthMode("register");
      }
    })();

    refreshBootstrap(true);
  </script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


if __name__ == "__main__":
    seed_database()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
