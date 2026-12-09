import json
import os
import random
import re
from datetime import datetime, timedelta

from flask import Flask, jsonify, render_template_string, request, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

# ==============================================================================
# TOP-LEVEL CONFIGURATION & LIVE ACTIVITY DATA (EDIT HERE)
# ==============================================================================

APP_SETTINGS = {
    "SECRET_KEY": os.environ.get("SECRET_KEY", "change-this-secret-in-production-984321"),
    "DATABASE_URL": os.environ.get("DATABASE_URL", "sqlite:///kitkat_rewards.db"),
    "ADMIN_ID": os.environ.get("ADMIN_ID", "7987546"),
    "ADMIN_PASS": os.environ.get("ADMIN_PASS", "arush300"),
    "ACTIVITY_BADGE_TEXT": "LIVE PURCHASES",
}

ACTIVITY_BUYER_NAMES = [
    "Rahul Sharma", "Vikanshu Verma", "Aman Kumar", "Rohit Singh", "Aditya Mishra",
    "Ankit Yadav", "Aryan Gupta", "Karan Patel", "Shivam Tiwari", "Abhishek Sahu",
    "Rohan Mehta", "Harsh Rajput", "Saurabh Jain", "Deepak Choudhary", "Nikhil Agarwal",
    "Pranav Joshi", "Mohit Thakur", "Ayush Pandey", "Varun Malhotra", "Manish Dubey",
    "Piyush Saxena", "Kartik Sharma", "Gaurav Verma", "Yash Kumar", "Akash Singh",
    "Ritesh Gupta", "Sameer Khan", "Faisal Ahmed", "Imran Sheikh", "Danish Ali",
    "Zaid Khan", "Armaan Qureshi", "Kabir Ansari", "Sahil Siddiqui", "Rehan Malik",
    "Faizan Ahmed", "Tushar Patel", "Nishant Mishra", "Lokesh Yadav", "Abhay Thakur",
    "Rajat Jain", "Devansh Gupta", "Tanmay Joshi", "Chirag Shah", "Parth Desai",
    "Dhruv Mehta", "Kunal Shah", "Siddharth Rao", "Akhil Nair", "Rahul Reddy",
    "Sai Kiran", "Naveen Kumar", "Praveen Reddy", "Vamsi Krishna", "Karthik Iyer",
    "Arjun Menon", "Vishal Nair", "Ajay Kumar", "Suraj Patil", "Omkar Kulkarni",
    "Sanket Pawar", "Abhijeet More", "Tejas Deshmukh", "Swapnil Jadhav", "Akshay Shinde",
    "Pratik Patil", "Nitin Kamble", "Rohan Bhosale", "Mayur Gaikwad", "Sagar Chavan",
    "Rajesh Kumar", "Sunil Verma", "Mukesh Yadav", "Dinesh Sharma", "Pankaj Gupta",
    "Rakesh Singh", "Sanjay Mishra", "Vinay Kumar", "Ajit Patel", "Mahesh Sahu",
    "Keshav Pandey", "Lalit Meena", "Devendra Rathore", "Hemant Solanki", "Jatin Bansal",
    "Varun Arora", "Anmol Bhatia", "Gurpreet Singh", "Manpreet Singh", "Harpreet Kaur",
    "Simran Kaur", "Jaspreet Kaur", "Navdeep Singh", "Amritpal Singh", "Gagandeep Singh",
    "Sukhdeep Kaur", "Priya Sharma", "Anjali Verma", "Neha Gupta", "Pooja Singh",
    "Sneha Patel", "Riya Mishra", "Aditi Sharma", "Sakshi Jain", "Muskan Yadav",
    "Khushi Agarwal", "Nisha Kumari", "Shivani Tiwari", "Divya Sahu", "Komal Mehta",
    "Kriti Pandey", "Shreya Joshi", "Tanvi Desai", "Isha Malhotra", "Meera Nair",
    "Kavya Reddy", "Ananya Rao", "Diya Menon", "Saanvi Iyer", "Nandini Kulkarni",
    "Radhika Patil", "Vaishnavi More", "Poonam Choudhary", "Payal Rajput", "Swati Dubey",
    "Jyoti Yadav", "Kiran Kumari", "Sonali Jadhav", "Mansi Shah", "Bhavna Meena",
    "Ayesha Khan", "Sana Sheikh", "Fatima Ansari", "Zoya Siddiqui", "Alisha Qureshi",
    "Hina Parveen", "Saba Ahmed", "Nida Malik", "Iqra Khan", "Mariam Ali",
    "Lakshmi Nair", "Divya Menon", "Anusha Reddy", "Keerthi Kumar", "Harini Iyer",
    "Pooja Rao", "Swetha Krishnan", "Nivetha Raj", "Sneha Pillai", "Bhavana Shetty",
    "Aishwarya Gowda", "Deepa Hegde", "Ramya Bhat", "Sandhya Naidu", "Sushma Reddy",
    "Monika Das", "Ritu Sharma", "Payal Gupta", "Shalini Verma", "Ekta Jain",
    "Garima Mishra", "Rachna Sahu", "Preeti Yadav", "Mamta Kumari", "Archana Singh",
    "Seema Patel", "Renu Choudhary", "Madhu Joshi", "Nikita Agarwal", "Kirti Saxena",
    "Abhinav Kumar", "Rajveer Singh", "Rudra Pratap", "Samar Khan", "Vivaan Gupta",
    "Reyansh Sharma", "Shaurya Mishra", "Atharv Joshi", "Dev Patel", "Krish Mehta",
    "Lakshya Verma", "Abeer Malhotra", "Vedant Jain", "Ishaan Kapoor", "Raghav Bansal",
    "Pratham Sahu", "Yuvraj Thakur", "Anshul Pandey", "Tarun Dubey", "Naman Agarwal",
    "Chirantan Shah", "Madhav Rao", "Shreyansh Patel", "Daksh Sharma", "Rishabh Tiwari",
    "Uday Pratap", "Samarjeet Singh", "Kshitij Mehta", "Neeraj Kumar", "Abhinandan Das",
]

ACTIVITY_PACK_NAMES = [
    "Kit Kat Original 4-Finger",
    "Kit Kat Dark 70% Cocoa",
    "Kit Kat Hazelnut Crunch",
    "Kit Kat Caramel Drizzle",
    "Kit Kat Mint Crisp Bar",
    "Kit Kat White Velvet Pack",
    "Kit Kat Mocha Roast Edition",
    "Kit Kat Cookie Crumble Box",
    "Kit Kat Berry Swirl Pack",
    "Kit Kat Pistachio Classic",
    "Kit Kat Almond Praline",
    "Kit Kat Family Vault Box",
    "Kit Kat Collector Chest",
    "Kit Kat Grand Reserve",
    "Kit Kat Master Hamper",
]

app = Flask(__name__)
app.config["SECRET_KEY"] = APP_SETTINGS["SECRET_KEY"]
app.config["SQLALCHEMY_DATABASE_URI"] = APP_SETTINGS["DATABASE_URL"]
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=30)

db = SQLAlchemy(app)

THEMES = {
    "red_white": {
        "label": "Red and White (Default)",
        "primary": "#C8102E",
        "primary_dark": "#9E0B24",
        "primary_soft": "#FFE6EA",
        "bg": "#FFF6F7",
        "card": "#FFFFFF",
        "text": "#1C1416",
        "muted": "#6E585C",
        "border": "#F2D2D7",
        "green": "#138A36",
        "blue": "#1565C0",
        "nav_bg": "rgba(255, 255, 255, 0.96)",
    },
    "blue_white": {
        "label": "Blue and White",
        "primary": "#1D4ED8",
        "primary_dark": "#1E3A8A",
        "primary_soft": "#DBEAFE",
        "bg": "#F4F8FF",
        "card": "#FFFFFF",
        "text": "#0F172A",
        "muted": "#475569",
        "border": "#CBD5E1",
        "green": "#15803D",
        "blue": "#2563EB",
        "nav_bg": "rgba(255, 255, 255, 0.96)",
    },
    "blue_black": {
        "label": "Blue and Black",
        "primary": "#3B82F6",
        "primary_dark": "#1D4ED8",
        "primary_soft": "#172554",
        "bg": "#090D16",
        "card": "#111827",
        "text": "#F8FAFC",
        "muted": "#94A3B8",
        "border": "#1E293B",
        "green": "#22C55E",
        "blue": "#60A5FA",
        "nav_bg": "rgba(17, 24, 39, 0.96)",
    },
    "orange_white": {
        "label": "Orange and White",
        "primary": "#EA580C",
        "primary_dark": "#C2410C",
        "primary_soft": "#FFEDD5",
        "bg": "#FFF8F3",
        "card": "#FFFFFF",
        "text": "#1C1917",
        "muted": "#57534E",
        "border": "#FED7AA",
        "green": "#15803D",
        "blue": "#1D4ED8",
        "nav_bg": "rgba(255, 255, 255, 0.96)",
    },
    "orange_black": {
        "label": "Orange and Black",
        "primary": "#F97316",
        "primary_dark": "#EA580C",
        "primary_soft": "#431407",
        "bg": "#0C0A09",
        "card": "#181512",
        "text": "#FAFAF9",
        "muted": "#A8A29E",
        "border": "#292524",
        "green": "#22C55E",
        "blue": "#38BDF8",
        "nav_bg": "rgba(24, 21, 18, 0.96)",
    },
    "green_white": {
        "label": "Green and White",
        "primary": "#16A34A",
        "primary_dark": "#15803D",
        "primary_soft": "#DCFCE7",
        "bg": "#F4FBF7",
        "card": "#FFFFFF",
        "text": "#142119",
        "muted": "#4B5E52",
        "border": "#BBF7D0",
        "green": "#15803D",
        "blue": "#1D4ED8",
        "nav_bg": "rgba(255, 255, 255, 0.96)",
    },
    "green_black": {
        "label": "Green and Black",
        "primary": "#22C55E",
        "primary_dark": "#16A34A",
        "primary_soft": "#052E16",
        "bg": "#070D0A",
        "card": "#101A14",
        "text": "#F0FDF4",
        "muted": "#86EFAC",
        "border": "#1E3326",
        "green": "#4ADE80",
        "blue": "#38BDF8",
        "nav_bg": "rgba(16, 26, 20, 0.96)",
    },
    "yellow_white": {
        "label": "Yellow and White",
        "primary": "#CA8A04",
        "primary_dark": "#A16207",
        "primary_soft": "#FEF9C3",
        "bg": "#FEFCE8",
        "card": "#FFFFFF",
        "text": "#1F1B0D",
        "muted": "#6B6242",
        "border": "#FDE047",
        "green": "#15803D",
        "blue": "#1D4ED8",
        "nav_bg": "rgba(255, 255, 255, 0.96)",
    },
    "yellow_black": {
        "label": "Yellow and Black",
        "primary": "#EAB308",
        "primary_dark": "#CA8A04",
        "primary_soft": "#422006",
        "bg": "#0B0A06",
        "card": "#17150E",
        "text": "#FEFCE8",
        "muted": "#D6CE93",
        "border": "#2E2A1B",
        "green": "#22C55E",
        "blue": "#38BDF8",
        "nav_bg": "rgba(23, 21, 14, 0.96)",
    },
}

IMG = {
    "fallback": "https://images.unsplash.com/photo-1511381939415-e44015466834?auto=format&fit=crop&w=800&q=80",
    "banner_1": "https://images.unsplash.com/photo-1481391319762-47dff72954d9?auto=format&fit=crop&w=1000&q=80",
    "banner_2": "https://images.unsplash.com/photo-1549007994-cb92caebd54b?auto=format&fit=crop&w=1000&q=80",
    "banner_3": "https://images.unsplash.com/photo-1587049352846-4a222e784d38?auto=format&fit=crop&w=1000&q=80",
    "normal_plan_1": "https://images.unsplash.com/photo-1511381939415-e44015466834?auto=format&fit=crop&w=800&q=80",
    "normal_plan_2": "https://images.unsplash.com/photo-1549007994-cb92caebd54b?auto=format&fit=crop&w=800&q=80",
    "normal_plan_3": "https://images.unsplash.com/photo-1575377427642-087cf684f29d?auto=format&fit=crop&w=800&q=80",
    "normal_plan_4": "https://images.unsplash.com/photo-1606312619070-d48b4c652a52?auto=format&fit=crop&w=800&q=80",
    "normal_plan_5": "https://images.unsplash.com/photo-1587049352846-4a222e784d38?auto=format&fit=crop&w=800&q=80",
    "normal_plan_6": "https://images.unsplash.com/photo-1621939514649-280e2ee25f60?auto=format&fit=crop&w=800&q=80",
    "normal_plan_7": "https://images.unsplash.com/photo-1499195333224-3ce974eecb47?auto=format&fit=crop&w=800&q=80",
    "vip_plan_1": "https://images.unsplash.com/photo-1526080652727-5b77f74eacd2?auto=format&fit=crop&w=800&q=80",
    "vip_plan_2": "https://images.unsplash.com/photo-1511381939415-e44015466834?auto=format&fit=crop&w=800&q=80",
    "vip_plan_3": "https://images.unsplash.com/photo-1549007994-cb92caebd54b?auto=format&fit=crop&w=800&q=80",
}


class SiteConfig(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    site_name = db.Column(db.String(120), default="Kit Kat Rewards")
    logo_url = db.Column(db.String(500), default=IMG["normal_plan_1"])
    auth_bg_url = db.Column(db.String(500), default=IMG["banner_1"])
    bonus_banner_url = db.Column(db.String(500), default=IMG["banner_2"])
    theme_key = db.Column(db.String(40), default="red_white")
    upi_id = db.Column(db.String(120), default="kitkat.pay@upi")
    upi_payee_name = db.Column(db.String(120), default="Kit Kat")
    min_deposit = db.Column(db.Integer, default=200)
    min_withdrawal = db.Column(db.Integer, default=150)
    daily_bonus_amount = db.Column(db.Integer, default=15)
    online_users_count = db.Column(db.Integer, default=148)
    referral_commission_pct = db.Column(db.Integer, default=5)
    referral_milestone_count = db.Column(db.Integer, default=10)
    referral_milestone_bonus = db.Column(db.Integer, default=100)
    telegram_support_url = db.Column(db.String(300), default="https://t.me")
    gift_channel_url = db.Column(db.String(300), default="https://t.me")


class Announcement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(300), default="Welcome to Kit Kat Rewards! Explore Normal & VIP editions.")
    is_active = db.Column(db.Boolean, default=True)


class Banner(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120))
    image_url = db.Column(db.String(500))
    sort_order = db.Column(db.Integer, default=0)


class Plan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(20), default="normal")
    badge_limit = db.Column(db.String(40), default="Limit 0/10")
    title = db.Column(db.String(120))
    description = db.Column(db.String(240), default="")
    image_url = db.Column(db.String(500))
    price = db.Column(db.Integer, default=300)
    daily_income = db.Column(db.Integer, default=60)
    total_income = db.Column(db.Integer, default=300)
    end_days = db.Column(db.Integer, default=5)


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140))
    description = db.Column(db.String(260))
    action_link = db.Column(db.String(400))
    image_url = db.Column(db.String(500))
    reward_amount = db.Column(db.Integer, default=20)
    is_active = db.Column(db.Boolean, default=True)


class GiftCode(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(60), unique=True, nullable=False)
    amount = db.Column(db.Integer, default=50)
    max_users = db.Column(db.Integer, default=100)
    used_users = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    uid = db.Column(db.String(20), unique=True, nullable=False)
    username = db.Column(db.String(80), nullable=False)
    mobile = db.Column(db.String(20), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    avatar_url = db.Column(db.String(500), default=IMG["normal_plan_1"])
    referral_code = db.Column(db.String(24), unique=True, nullable=False)
    invited_by = db.Column(db.String(24), nullable=True)
    recharge_balance = db.Column(db.Integer, default=0)
    income_balance = db.Column(db.Integer, default=0)
    available_fund = db.Column(db.Integer, default=0)
    total_invested = db.Column(db.Integer, default=0)
    saved_methods_json = db.Column(db.Text, default="[]")
    selected_method_id = db.Column(db.String(60), default="")
    last_bonus_date = db.Column(db.String(20), nullable=True)
    is_blocked = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class UserOrder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    plan_id = db.Column(db.Integer, nullable=False)
    plan_title = db.Column(db.String(120))
    plan_image = db.Column(db.String(500))
    price = db.Column(db.Integer)
    daily_income = db.Column(db.Integer)
    total_income = db.Column(db.Integer)
    end_days = db.Column(db.Integer)
    status = db.Column(db.String(30), default="Active")
    bought_at = db.Column(db.DateTime, default=datetime.utcnow)


class TaskClaim(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    task_id = db.Column(db.Integer, nullable=False)
    proof = db.Column(db.String(300))
    status = db.Column(db.String(30), default="Approved")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class RechargeOrder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    method = db.Column(db.String(60), default="Kit Kat QR / UPI")
    utr = db.Column(db.String(120), nullable=False)
    status = db.Column(db.String(30), default="Pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class WithdrawOrder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    payout_summary = db.Column(db.String(240), nullable=False)
    status = db.Column(db.String(30), default="Pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class BonusLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    claimed_at = db.Column(db.DateTime, default=datetime.utcnow)


class GiftClaim(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    gift_id = db.Column(db.Integer, nullable=False)
    code = db.Column(db.String(60))
    amount = db.Column(db.Integer)
    claimed_at = db.Column(db.DateTime, default=datetime.utcnow)


def seed_database():
    db.create_all()
    if not SiteConfig.query.first():
        db.session.add(SiteConfig())
    if not Announcement.query.first():
        db.session.add(
            Announcement(
                text="Welcome to Kit Kat Rewards! Classic packs, daily check-ins & fast UPI/QR deposits.",
                is_active=True,
            )
        )
    if Banner.query.count() == 0:
        db.session.add_all([
            Banner(title="Classic Wafer Pack", image_url=IMG["banner_1"], sort_order=1),
            Banner(title="Dark Edition Collection", image_url=IMG["banner_2"], sort_order=2),
            Banner(title="Festive Assortment", image_url=IMG["banner_3"], sort_order=3),
        ])
    if Plan.query.count() == 0:
        db.session.add_all([
            Plan(category="normal", badge_limit="Limit 0/10", title="Kit Kat Original 4-Finger", description="Crisp wafer layers coated in smooth milk chocolate.", image_url=IMG["normal_plan_1"], price=300, daily_income=60, total_income=300, end_days=5),
            Plan(category="normal", badge_limit="Limit 0/10", title="Kit Kat Dark 70% Cocoa", description="Rich dark cocoa block with classic wafer crunch.", image_url=IMG["normal_plan_2"], price=500, daily_income=90, total_income=540, end_days=6),
            Plan(category="normal", badge_limit="Limit 0/8", title="Kit Kat Hazelnut Crunch", description="Roasted hazelnut pieces folded into milk chocolate.", image_url=IMG["normal_plan_3"], price=800, daily_income=135, total_income=945, end_days=7),
            Plan(category="normal", badge_limit="Limit 0/8", title="Kit Kat Caramel Drizzle", description="Golden caramel finish over crisp baked wafers.", image_url=IMG["normal_plan_4"], price=1200, daily_income=190, total_income=1520, end_days=8),
            Plan(category="normal", badge_limit="Limit 0/6", title="Kit Kat Mint Crisp Bar", description="Refreshing peppermint notes with light cocoa.", image_url=IMG["normal_plan_5"], price=1500, daily_income=230, total_income=2070, end_days=9),
            Plan(category="normal", badge_limit="Limit 0/6", title="Kit Kat White Velvet Pack", description="Creamy white confection layered with crisp wafers.", image_url=IMG["normal_plan_6"], price=2000, daily_income=300, total_income=3000, end_days=10),
            Plan(category="normal", badge_limit="Limit 0/5", title="Kit Kat Mocha Roast Edition", description="Bold roasted coffee aroma paired with wafer snaps.", image_url=IMG["normal_plan_7"], price=2500, daily_income=370, total_income=3700, end_days=10),
            Plan(category="normal", badge_limit="Limit 0/5", title="Kit Kat Cookie Crumble Box", description="Crushed biscuit bits with smooth chocolate glaze.", image_url=IMG["normal_plan_2"], price=3000, daily_income=440, total_income=4840, end_days=11),
            Plan(category="normal", badge_limit="Limit 0/5", title="Kit Kat Berry Swirl Pack", description="Subtle berry sweetness balanced with crisp wafers.", image_url=IMG["normal_plan_3"], price=3500, daily_income=510, total_income=5610, end_days=11),
            Plan(category="normal", badge_limit="Limit 0/4", title="Kit Kat Pistachio Classic", description="Pistachio-inspired flavor on signature wafers.", image_url=IMG["normal_plan_4"], price=4000, daily_income=580, total_income=6960, end_days=12),
            Plan(category="normal", badge_limit="Limit 0/4", title="Kit Kat Almond Praline", description="Toasted almond praline notes with crisp crunch.", image_url=IMG["normal_plan_5"], price=4500, daily_income=650, total_income=7800, end_days=12),
            Plan(category="normal", badge_limit="Limit 0/3", title="Kit Kat Family Vault Box", description="Large assortment box for group sharing.", image_url=IMG["normal_plan_6"], price=5500, daily_income=780, total_income=10140, end_days=13),
            Plan(category="vip", badge_limit="VIP", title="Kit Kat Collector Chest", description="Limited edition collector tin with signature bars.", image_url=IMG["vip_plan_1"], price=6000, daily_income=950, total_income=13300, end_days=14),
            Plan(category="vip", badge_limit="VIP", title="Kit Kat Grand Reserve", description="Special reserve selection with crisp wafer layers.", image_url=IMG["vip_plan_2"], price=10000, daily_income=1600, total_income=24000, end_days=15),
            Plan(category="vip", badge_limit="VIP", title="Kit Kat Master Hamper", description="Flagship hamper edition for dedicated members.", image_url=IMG["vip_plan_3"], price=18000, daily_income=2900, total_income=46400, end_days=16),
        ])
    if Task.query.count() == 0:
        db.session.add_all([
            Task(title="Visit Official Channel", description="Open our official channel link to view latest updates.", action_link="https://t.me", image_url=IMG["normal_plan_1"], reward_amount=20),
            Task(title="Explore Featured Editions", description="Browse our featured collection page and return.", action_link="https://example.com", image_url=IMG["normal_plan_2"], reward_amount=25),
        ])
    if GiftCode.query.count() == 0:
        db.session.add(GiftCode(code="KITKAT50", amount=50, max_users=500, is_active=True))
    db.session.commit()


with app.app_context():
    seed_database()


def build_activity_feed(plans_list):
    pack_pool = [p.title for p in plans_list] if plans_list else ACTIVITY_PACK_NAMES
    rng = random.Random(2026)
    entries = []
    for name in ACTIVITY_BUYER_NAMES:
        pack = rng.choice(pack_pool)
        entries.append(f"{name} purchased {pack}")
    rng.shuffle(entries)
    return entries


def mask_mobile(mobile: str) -> str:
    m = re.sub(r"\D", "", mobile or "")
    if len(m) >= 10:
        return f"{m[:2]}******{m[-2:]}"
    return m


def current_user():
    uid = session.get("user_id")
    if not uid:
        return None
    u = db.session.get(User, uid)
    if not u or u.is_blocked:
        return None
    return u


def is_admin_logged() -> bool:
    return bool(session.get("admin_auth"))


def get_user_methods(u: User) -> list:
    try:
        data = json.loads(u.saved_methods_json or "[]")
        return data if isinstance(data, list) else []
    except Exception:
        return []


def serialize_user(u: User) -> dict:
    orders = UserOrder.query.filter_by(user_id=u.id).order_by(UserOrder.id.desc()).all()
    claims = TaskClaim.query.filter_by(user_id=u.id, status="Approved").all()
    done_ids = [c.task_id for c in claims]
    tasks_by_id = {t.id: t for t in Task.query.all()}
    task_earn = sum(tasks_by_id[tid].reward_amount for tid in done_ids if tid in tasks_by_id)
    recharges = RechargeOrder.query.filter_by(user_id=u.id).order_by(RechargeOrder.id.desc()).all()
    withdrawals = WithdrawOrder.query.filter_by(user_id=u.id).order_by(WithdrawOrder.id.desc()).all()
    bonuses = BonusLog.query.filter_by(user_id=u.id).order_by(BonusLog.id.desc()).all()
    gifts = GiftClaim.query.filter_by(user_id=u.id).order_by(GiftClaim.id.desc()).all()
    refs = User.query.filter_by(invited_by=u.referral_code).order_by(User.id.desc()).all()

    return {
        "id": u.id,
        "uid": u.uid,
        "username": u.username,
        "mobile": u.mobile,
        "masked_mobile": mask_mobile(u.mobile),
        "avatar_url": u.avatar_url or IMG["normal_plan_1"],
        "referral_code": u.referral_code,
        "invited_by": u.invited_by,
        "recharge_balance": u.recharge_balance,
        "income_balance": u.income_balance,
        "available_fund": u.available_fund,
        "total_invested": u.total_invested,
        "payment_methods": get_user_methods(u),
        "selected_method_id": u.selected_method_id or "",
        "completed_task_ids": done_ids,
        "approved_tasks_count": len(done_ids),
        "approved_task_earnings": task_earn,
        "refer_count": len(refs),
        "referrals": [{"uid": r.uid, "username": r.username, "mobile": mask_mobile(r.mobile)} for r in refs],
        "orders": [
            {
                "id": o.id,
                "plan_title": o.plan_title,
                "plan_image": o.plan_image or IMG["normal_plan_1"],
                "price": o.price,
                "daily_income": o.daily_income,
                "total_income": o.total_income,
                "end_days": o.end_days,
                "status": o.status,
                "bought_at": o.bought_at.strftime("%Y-%m-%d %H:%M"),
            }
            for o in orders
        ],
        "recharges": [
            {
                "id": r.id,
                "amount": r.amount,
                "method": r.method,
                "utr": r.utr,
                "status": r.status,
                "at": r.created_at.strftime("%Y-%m-%d %H:%M"),
            }
            for r in recharges
        ],
        "withdrawals": [
            {
                "id": w.id,
                "amount": w.amount,
                "method": w.payout_summary,
                "status": w.status,
                "at": w.created_at.strftime("%Y-%m-%d %H:%M"),
            }
            for w in withdrawals
        ],
        "bonuses": [{"amount": b.amount, "at": b.claimed_at.strftime("%Y-%m-%d %H:%M")} for b in bonuses],
        "gifts": [{"code": g.code, "amount": g.amount, "at": g.claimed_at.strftime("%Y-%m-%d %H:%M")} for g in gifts],
    }


HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, minimum-scale=1.0, user-scalable=no, viewport-fit=cover" />
  <title>{{ cfg.site_name }}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" rel="stylesheet">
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
      --green: {{ th.green }};
      --blue: {{ th.blue }};
      --nav-bg: {{ th.nav_bg }};
      --radius-card: 18px;
      --radius-btn: 14px;
      --shadow-card: 0 8px 24px rgba(0, 0, 0, 0.08);
      --shadow-btn: 0 4px 14px rgba(0, 0, 0, 0.2);
    }

    *, *::before, *::after {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      -webkit-tap-highlight-color: transparent;
    }

    html, body {
      width: 100%;
      max-width: 100%;
      min-height: 100dvh;
      overflow-x: hidden;
      overflow-y: auto;
      -webkit-overflow-scrolling: touch;
      overscroll-behavior-y: contain;
      background: var(--bg);
      color: var(--text);
      font-family: "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      letter-spacing: -0.01em;
      -webkit-font-smoothing: antialiased;
      -webkit-text-size-adjust: 100%;
      touch-action: pan-y;
    }

    input, button, select, textarea {
      font-family: inherit;
    }

    /* Custom Pull-to-Refresh & Top Refresh Pill */
    .ptr-indicator {
      position: fixed;
      top: 0;
      left: 50%;
      transform: translate3d(-50%, -70px, 0);
      z-index: 150;
      background: var(--card);
      color: var(--primary);
      border: 1.5px solid var(--border);
      border-radius: 999px;
      padding: 8px 16px;
      font-size: 12px;
      font-weight: 800;
      display: flex;
      align-items: center;
      gap: 8px;
      box-shadow: 0 10px 26px rgba(0, 0, 0, 0.18);
      transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.2s ease;
      pointer-events: none;
      opacity: 0;
    }
    .ptr-indicator.visible {
      opacity: 1;
    }
    .ptr-spin {
      width: 16px;
      height: 16px;
      border: 2.5px solid var(--primary-soft);
      border-top-color: var(--primary);
      border-radius: 50%;
      animation: spin360 0.65s linear infinite;
    }
    .app-refresh-btn {
      width: 34px;
      height: 34px;
      border-radius: 50%;
      border: 1px solid rgba(255,255,255,0.35);
      background: rgba(255,255,255,0.18);
      color: #fff;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      flex-shrink: 0;
      transition: transform 0.25s ease, background 0.15s ease;
    }
    .app-refresh-btn:active {
      transform: scale(0.92);
    }
    .app-refresh-btn.spinning svg {
      animation: spin360 0.65s linear infinite;
    }

    button, a, input, select, [role="button"], .menu-link, .premium-tile, .saved-method-card, .pm-choice-card, .add-method-card {
      touch-action: manipulation;
      outline: none;
    }

    button::-moz-focus-inner, a::-moz-focus-inner {
      border: 0;
      padding: 0;
    }

    button:focus-visible, a:focus-visible, input:focus-visible, select:focus-visible {
      outline: 2px solid var(--primary);
      outline-offset: 2px;
    }

    @keyframes authReveal {
      0% { opacity: 0; transform: translate3d(0, 26px, 0) scale(0.97); }
      100% { opacity: 1; transform: translate3d(0, 0, 0) scale(1); }
    }

    @keyframes floatSlow {
      0%, 100% { transform: translate3d(0, 0, 0); }
      50% { transform: translate3d(0, -5px, 0); }
    }

    .auth-page {
      min-height: 100dvh;
      width: 100%;
      background-image: url("{{ cfg.auth_bg_url }}");
      background-size: cover;
      background-position: center;
      background-repeat: no-repeat;
      position: relative;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: flex-end;
      padding: 28px 0 0;
    }

    .auth-scrim {
      position: absolute;
      inset: 0;
      background: linear-gradient(
        180deg,
        rgba(10, 8, 12, 0.24) 0%,
        rgba(12, 9, 14, 0.58) 40%,
        rgba(12, 9, 14, 0.90) 76%,
        rgba(10, 8, 12, 0.98) 100%
      );
    }

    .auth-sheet {
      position: relative;
      z-index: 2;
      width: 100%;
      max-width: 480px;
      background: linear-gradient(180deg, rgba(22, 18, 24, 0.54) 0%, rgba(14, 11, 16, 0.88) 100%);
      -webkit-backdrop-filter: blur(18px);
      backdrop-filter: blur(18px);
      border-top: 1px solid rgba(255, 255, 255, 0.2);
      border-top-left-radius: 32px;
      border-top-right-radius: 32px;
      padding: 26px 22px 34px;
      box-shadow: 0 -16px 48px rgba(0, 0, 0, 0.45);
      color: #FFFFFF;
      animation: authReveal 0.44s cubic-bezier(0.22, 1, 0.36, 1) both;
    }

    .auth-sheet .lbl {
      color: rgba(255, 255, 255, 0.78);
      font-size: 11px;
      letter-spacing: 0.04em;
      text-transform: uppercase;
    }

    .auth-sheet .inp {
      background: rgba(255, 255, 255, 0.09);
      border: 1px solid rgba(255, 255, 255, 0.18);
      color: #FFFFFF;
      border-radius: 14px;
      padding: 12px 14px;
      font-size: 14px;
    }

    .auth-sheet .inp::placeholder {
      color: rgba(255, 255, 255, 0.45);
    }

    .auth-sheet .inp:focus {
      background: rgba(255, 255, 255, 0.14);
      border-color: var(--primary);
      box-shadow: 0 0 0 3px rgba(255, 255, 255, 0.12);
    }

    .auth-logo {
      width: 68px;
      height: 68px;
      border-radius: 22px;
      object-fit: contain;
      background: rgba(255, 255, 255, 0.12);
      border: 1.5px solid rgba(255, 255, 255, 0.28);
      box-shadow: 0 10px 26px rgba(0, 0, 0, 0.32);
      display: block;
      margin: 0 auto 10px;
      animation: floatSlow 3.6s ease-in-out infinite;
    }

    .mode-switch {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 6px;
      background: rgba(255, 255, 255, 0.08);
      padding: 4px;
      border-radius: 15px;
      border: 1px solid rgba(255, 255, 255, 0.14);
      margin-bottom: 16px;
    }

    .mode-tab {
      border: none;
      background: transparent;
      padding: 10px 10px;
      border-radius: 11px;
      font-weight: 800;
      font-size: 13px;
      color: rgba(255, 255, 255, 0.65);
      cursor: pointer;
      transition: background 0.2s ease, color 0.2s ease, transform 0.12s ease;
    }

    .mode-tab.active {
      background: linear-gradient(135deg, var(--primary), var(--primary-dark));
      color: #fff;
      box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35);
    }

    .mode-tab:active {
      transform: scale(0.97);
    }

    .shell {
      width: 100%;
      max-width: 480px;
      min-height: 100dvh;
      margin: 0 auto;
      background: var(--bg);
      padding-bottom: 94px;
      position: relative;
    }

    .page {
      display: none;
      padding: 12px 14px 18px;
      animation: pageFadeIn 0.22s ease-out;
    }

    .page.active {
      display: block;
    }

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

    .home-top-red-bar {
      background: linear-gradient(135deg, var(--primary), var(--primary-dark));
      color: #fff;
      border-radius: 20px;
      padding: 13px 15px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 12px;
      box-shadow: var(--shadow-btn);
    }

    .home-user-meta {
      min-width: 0;
      flex: 1;
    }

    .home-user-name {
      font-size: 15px;
      font-weight: 800;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .home-user-bal {
      font-size: 12px;
      font-weight: 700;
      opacity: 0.94;
      margin-top: 2px;
    }

    .home-pfp {
      width: 44px;
      height: 44px;
      border-radius: 50%;
      object-fit: contain;
      background: #fff;
      border: 2px solid rgba(255, 255, 255, 0.85);
      flex-shrink: 0;
      cursor: pointer;
    }

    /* Homepage Banner: Fits Completely Inside Container Without Cropping */
    .hero-slider {
      position: relative;
      width: 100%;
      border-radius: 20px;
      overflow: hidden;
      background: var(--card);
      border: 1px solid var(--border);
      box-shadow: var(--shadow-card);
      margin-bottom: 10px;
      padding: 6px;
    }

    .hero-slider img {
      width: 100%;
      max-width: 100%;
      height: auto;
      max-height: 240px;
      object-fit: contain;
      background: var(--bg);
      border-radius: 14px;
      display: block;
      margin: 0 auto;
    }

    .slider-dots {
      position: absolute;
      bottom: 12px;
      left: 50%;
      transform: translateX(-50%);
      display: flex;
      gap: 6px;
      background: rgba(0, 0, 0, 0.42);
      padding: 4px 8px;
      border-radius: 999px;
    }

    .s-dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: rgba(255, 255, 255, 0.55);
      cursor: pointer;
      transition: all 0.2s ease;
    }

    .s-dot.active {
      width: 18px;
      border-radius: 999px;
      background: #fff;
    }

    /* Slower, Smoother Horizontal Purchase Activity Bar */
    .activity-ticker {
      display: flex;
      align-items: center;
      width: 100%;
      height: 36px;
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 13px;
      overflow: hidden;
      margin-bottom: 12px;
      box-shadow: 0 3px 10px rgba(0, 0, 0, 0.04);
    }

    .activity-tag {
      background: var(--primary);
      color: #fff;
      font-size: 9.5px;
      font-weight: 800;
      letter-spacing: 0.4px;
      padding: 0 11px;
      height: 100%;
      display: inline-flex;
      align-items: center;
      white-space: nowrap;
      flex-shrink: 0;
    }

    .activity-viewport {
      position: relative;
      overflow: hidden;
      flex: 1;
      height: 100%;
      display: flex;
      align-items: center;
      mask-image: linear-gradient(to right, transparent, black 4%, black 96%, transparent);
      -webkit-mask-image: linear-gradient(to right, transparent, black 4%, black 96%, transparent);
    }

    .activity-track {
      display: inline-flex;
      align-items: center;
      gap: 32px;
      white-space: nowrap;
      will-change: transform;
      transform: translate3d(0, 0, 0);
      backface-visibility: hidden;
      animation: tickerSmoothGlide 480s linear infinite;
    }

    .activity-track:hover {
      animation-play-state: paused;
    }

    .activity-item {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      font-size: 11.5px;
      font-weight: 700;
      color: var(--text);
    }

    .activity-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: var(--green);
      display: inline-block;
      flex-shrink: 0;
    }

    @keyframes tickerSmoothGlide {
      0% { transform: translate3d(0, 0, 0); }
      100% { transform: translate3d(-50%, 0, 0); }
    }

    .grid-3 {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 10px;
      margin-bottom: 12px;
    }

    .premium-tile {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 12px 8px;
      text-align: center;
      cursor: pointer;
      box-shadow: var(--shadow-card);
      transition: transform 0.14s ease, box-shadow 0.18s ease, border-color 0.18s ease;
    }

    .premium-tile:hover {
      transform: translateY(-2px);
      border-color: var(--primary);
    }

    .premium-tile:active {
      transform: scale(0.96);
    }

    .premium-icon-ring {
      width: 44px;
      height: 44px;
      margin: 0 auto 7px;
      border-radius: 14px;
      display: flex;
      align-items: center;
      justify-content: center;
    }

    .ann-strip {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 9px 13px;
      font-size: 12px;
      font-weight: 700;
      color: var(--primary);
      margin-bottom: 12px;
      box-shadow: 0 3px 10px rgba(0, 0, 0, 0.03);
    }

    .seg-tabs {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      margin-bottom: 12px;
    }

    .seg-btn {
      padding: 10px 12px;
      border-radius: 14px;
      border: 1px solid var(--border);
      background: var(--card);
      color: var(--text);
      font-weight: 800;
      font-size: 13px;
      cursor: pointer;
      transition: all 0.16s ease;
    }

    .seg-btn.active {
      background: var(--primary);
      color: #fff;
      border-color: var(--primary);
      box-shadow: var(--shadow-btn);
    }

    .seg-btn:active {
      transform: scale(0.97);
    }

    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: var(--radius-card);
      padding: 14px;
      margin-bottom: 12px;
      box-shadow: var(--shadow-card);
    }

    /* Withdrawal Section Clean Flow (No 1, 2, 3 Numbers) */
    .add-method-card {
      background: var(--card);
      border: 1.5px dashed var(--primary);
      border-radius: 18px;
      padding: 18px 14px;
      margin-bottom: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 10px;
      cursor: pointer;
      color: var(--primary);
      font-weight: 800;
      font-size: 14px;
      box-shadow: var(--shadow-card);
      transition: transform 0.14s ease, background 0.18s ease;
    }

    .add-method-card:hover {
      background: var(--primary-soft);
    }

    .add-method-card:active {
      transform: scale(0.98);
    }

    .add-plus-big {
      width: 34px;
      height: 34px;
      border-radius: 50%;
      background: var(--primary);
      color: #fff;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-size: 22px;
      font-weight: 700;
      line-height: 1;
    }

    .add-more-mini-btn {
      width: 100%;
      padding: 9px 12px;
      margin-top: 8px;
      border-radius: 12px;
      border: 1px dashed var(--border);
      background: var(--bg);
      color: var(--primary);
      font-size: 12px;
      font-weight: 800;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      cursor: pointer;
      transition: background 0.15s ease, transform 0.12s ease;
    }

    .add-more-mini-btn:hover {
      background: var(--primary-soft);
    }

    .add-more-mini-btn:active {
      transform: scale(0.98);
    }

    .mini-plus-circle {
      width: 18px;
      height: 18px;
      border-radius: 50%;
      background: var(--primary);
      color: #fff;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-size: 14px;
      font-weight: 800;
      line-height: 1;
    }

    .pm-choice-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
      margin: 12px 0 14px;
    }

    .pm-choice-card {
      border: 1.5px solid var(--border);
      border-radius: 16px;
      padding: 14px 10px;
      background: var(--bg);
      color: var(--text);
      text-align: center;
      cursor: pointer;
      transition: border-color 0.15s ease, background 0.15s ease, transform 0.12s ease;
    }

    .pm-choice-card.active {
      border-color: var(--primary);
      background: var(--primary-soft);
    }

    .pm-choice-card:active {
      transform: scale(0.97);
    }

    .wd-instructions-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 14px;
      margin-top: 12px;
      font-size: 12px;
      line-height: 1.65;
      color: var(--muted);
    }

    .wd-instructions-card h4 {
      color: var(--text);
      font-size: 13.5px;
      font-weight: 800;
      margin-bottom: 6px;
    }

    .wd-instructions-card ul {
      padding-left: 18px;
    }

    /* Animated Transaction History Cards */
    .tx-summary-bar {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
      margin-bottom: 12px;
    }

    .tx-stat-box {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 12px;
      box-shadow: var(--shadow-card);
    }

    .tx-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 13px 14px;
      margin-bottom: 10px;
      box-shadow: var(--shadow-card);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      animation: slideUpItem 0.28s ease-out both;
      transition: transform 0.16s ease, border-color 0.16s ease;
    }

    .tx-card:hover {
      transform: translateY(-2px);
      border-color: var(--primary);
    }

    .tx-left {
      display: flex;
      align-items: center;
      gap: 11px;
      min-width: 0;
      flex: 1;
    }

    .tx-icon-box {
      width: 40px;
      height: 40px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }

    .tx-meta {
      min-width: 0;
      flex: 1;
    }

    .tx-title {
      font-size: 13.5px;
      font-weight: 800;
      color: var(--text);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .tx-sub {
      font-size: 11px;
      color: var(--muted);
      margin-top: 2px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .tx-right {
      text-align: right;
      flex-shrink: 0;
    }

    .tx-amt {
      font-size: 14.5px;
      font-weight: 800;
      margin-bottom: 4px;
    }

    .empty-state-box {
      background: var(--card);
      border: 1px dashed var(--border);
      border-radius: 18px;
      padding: 28px 16px;
      text-align: center;
      color: var(--muted);
      font-size: 12.5px;
      animation: pageFadeIn 0.25s ease-out;
    }

    .plan-item {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 20px;
      padding: 14px;
      margin-bottom: 12px;
      box-shadow: var(--shadow-card);
      transition: transform 0.16s ease;
    }

    .plan-item:hover {
      transform: translateY(-1px);
    }

    .plan-grid {
      display: grid;
      grid-template-columns: 106px minmax(0, 1fr);
      gap: 12px;
      align-items: center;
    }

    .plan-thumb {
      position: relative;
      width: 106px;
      height: 106px;
      border-radius: 16px;
      overflow: hidden;
      background: var(--bg);
      border: 1px solid var(--border);
    }

    .plan-thumb img {
      width: 100%;
      height: 100%;
      object-fit: contain;
      display: block;
    }

    .plan-limit {
      position: absolute;
      top: 6px;
      left: 6px;
      background: rgba(20, 16, 18, 0.84);
      color: #fff;
      font-size: 10px;
      font-weight: 800;
      padding: 2px 7px;
      border-radius: 999px;
    }

    .metric-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 12px;
      padding: 4px 0;
      border-bottom: 1px dashed var(--border);
      gap: 8px;
    }

    .metric-row:last-child {
      border-bottom: none;
    }

    .metric-row span:first-child {
      color: var(--muted);
      font-weight: 600;
    }

    .metric-row span:last-child {
      font-weight: 800;
      color: var(--green);
      text-align: right;
    }

    @keyframes btnShineSweep {
      0% { transform: translate3d(-140%, 0, 0) skewX(-22deg); }
      45%, 100% { transform: translate3d(260%, 0, 0) skewX(-22deg); }
    }

    @keyframes pulseGlow {
      0%, 100% { transform: scale(1); }
      50% { transform: scale(1.025); }
    }

    @keyframes coinBounce {
      0% { transform: scale(0.4) translateY(10px); opacity: 0; }
      60% { transform: scale(1.15) translateY(-4px); opacity: 1; }
      100% { transform: scale(1) translateY(0); opacity: 1; }
    }

    .btn {
      position: relative;
      overflow: hidden;
      border: none;
      border-radius: var(--radius-btn);
      padding: 12px 15px;
      font-weight: 800;
      font-size: 13px;
      letter-spacing: 0.2px;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      text-decoration: none;
      will-change: transform;
      transform: translate3d(0, 0, 0);
      transition: transform 0.14s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.18s ease;
    }

    .btn:active {
      transform: scale(0.96);
    }

    .btn-red, .btn-green, .btn-blue {
      border-top: 1px solid rgba(255, 255, 255, 0.38);
    }

    .btn-red::after, .btn-green::after, .btn-blue::after, .b-center::after {
      content: "";
      position: absolute;
      top: 0;
      left: 0;
      width: 42%;
      height: 100%;
      background: linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.42) 50%, rgba(255,255,255,0) 100%);
      pointer-events: none;
      animation: btnShineSweep 3.2s ease-in-out infinite;
    }

    .btn-red {
      background: linear-gradient(180deg, rgba(255,255,255,0.16) 0%, rgba(255,255,255,0) 50%), linear-gradient(135deg, var(--primary), var(--primary-dark));
      color: #fff;
      box-shadow: 0 6px 16px rgba(0, 0, 0, 0.22), inset 0 1px 0 rgba(255, 255, 255, 0.32);
    }

    .btn-green {
      background: linear-gradient(180deg, rgba(255,255,255,0.18) 0%, rgba(255,255,255,0) 50%), linear-gradient(135deg, var(--green), #0F6B29);
      color: #fff;
      box-shadow: 0 6px 16px rgba(19, 138, 54, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.34);
    }

    .btn-blue {
      background: linear-gradient(180deg, rgba(255,255,255,0.18) 0%, rgba(255,255,255,0) 50%), linear-gradient(135deg, var(--blue), #104B8E);
      color: #fff;
      box-shadow: 0 6px 16px rgba(21, 101, 192, 0.26), inset 0 1px 0 rgba(255, 255, 255, 0.34);
    }

    .btn-soft {
      background: var(--primary-soft);
      color: var(--primary);
      border: 1px solid var(--border);
      box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
    }

    .hero-banner-top {
      background: linear-gradient(135deg, var(--primary), var(--primary-dark));
      color: #fff;
      padding: 20px 16px 24px;
      border-bottom-left-radius: 24px;
      border-bottom-right-radius: 24px;
      margin-bottom: 12px;
      box-shadow: var(--shadow-btn);
    }

    .grid-2 {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;
      margin-bottom: 12px;
    }

    .stat-strip {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 12px 6px;
      margin: 0 14px 12px;
      text-align: center;
      box-shadow: var(--shadow-card);
    }

    .prog-track {
      height: 9px;
      background: var(--primary-soft);
      border-radius: 999px;
      overflow: hidden;
      margin: 8px 0;
    }

    .prog-fill {
      height: 100%;
      background: linear-gradient(90deg, var(--primary), var(--primary-dark));
      border-radius: 999px;
      transition: width 0.35s ease;
    }

    .menu-link {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 13px 4px;
      border-bottom: 1px solid var(--border);
      font-size: 13.5px;
      font-weight: 700;
      cursor: pointer;
      transition: transform 0.12s ease, color 0.15s ease;
    }

    .menu-link:active {
      transform: translateX(3px);
    }

    .menu-link:last-child {
      border-bottom: none;
    }

    .sub-topbar {
      display: flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 12px;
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
      transition: transform 0.13s ease, background 0.15s ease;
    }

    .back-btn:active {
      transform: scale(0.95);
    }

    .lbl {
      display: block;
      font-size: 12px;
      font-weight: 800;
      color: var(--muted);
      margin-bottom: 5px;
    }

    .inp, .sel {
      width: 100%;
      padding: 11px 12px;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--text);
      font-size: 13.5px;
      margin-bottom: 11px;
      transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }

    .inp:focus, .sel:focus {
      border-color: var(--primary);
      box-shadow: 0 0 0 3px var(--primary-soft);
    }

    .pay-app-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;
      margin-bottom: 12px;
    }

    .pay-app-btn {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 10px 12px;
      border-radius: 14px;
      border: 1px solid var(--border);
      background: var(--card);
      color: var(--text);
      font-weight: 800;
      font-size: 12.5px;
      cursor: pointer;
      transition: transform 0.13s ease, border-color 0.15s ease;
    }

    .pay-app-btn:hover {
      border-color: var(--primary);
    }

    .pay-app-btn:active {
      transform: scale(0.97);
    }

    .pay-logo-chip {
      width: 34px;
      height: 34px;
      border-radius: 10px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      background: var(--bg);
      border: 1px solid var(--border);
      flex-shrink: 0;
    }

    .qr-timer-pill {
      display: inline-block;
      background: var(--primary-soft);
      color: var(--primary);
      font-size: 12px;
      font-weight: 800;
      padding: 4px 12px;
      border-radius: 999px;
      margin-bottom: 8px;
    }

    .saved-method-card {
      border: 1.5px solid var(--border);
      border-radius: 14px;
      padding: 11px 12px;
      margin-bottom: 8px;
      background: var(--bg);
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      cursor: pointer;
      transition: border-color 0.15s ease, background 0.15s ease;
    }

    .saved-method-card.selected {
      border-color: var(--primary);
      background: var(--primary-soft);
    }

    .bottom-bar {
      position: fixed;
      bottom: 0;
      left: 50%;
      transform: translateX(-50%);
      width: 100%;
      max-width: 480px;
      height: 68px;
      background: var(--nav-bg);
      
      border-top: 1px solid var(--border);
      display: grid;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      align-items: center;
      z-index: 40;
      box-shadow: 0 -6px 20px rgba(0, 0, 0, 0.08);
    }

    .b-tab {
      border: none;
      background: transparent;
      color: var(--muted);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 3px;
      font-size: 10.5px;
      font-weight: 700;
      cursor: pointer;
      padding: 6px 2px;
      transition: color 0.15s ease, transform 0.12s ease;
    }

    .b-tab:active {
      transform: scale(0.94);
    }

    .b-tab .icon-pill {
      width: 34px;
      height: 26px;
      border-radius: 999px;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: background 0.18s ease;
    }

    .b-tab.active {
      color: var(--primary);
      font-weight: 800;
    }

    .b-tab.active .icon-pill {
      background: var(--primary-soft);
    }

    .b-center-wrap {
      display: flex;
      align-items: center;
      justify-content: center;
      transform: translateY(-10px);
    }

    .b-center {
      position: relative;
      overflow: hidden;
      width: 58px;
      height: 58px;
      border-radius: 50%;
      border: 3px solid var(--card);
      background: linear-gradient(180deg, rgba(255,255,255,0.2) 0%, rgba(255,255,255,0) 50%), linear-gradient(135deg, var(--primary), var(--primary-dark));
      color: #fff;
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.3), inset 0 1px 0 rgba(255,255,255,0.4);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      font-size: 10px;
      font-weight: 800;
      cursor: pointer;
      will-change: transform;
      transition: transform 0.14s cubic-bezier(0.22, 1, 0.36, 1);
    }

    .b-center:active {
      transform: scale(0.93);
    }

    .popup-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(10, 10, 14, 0.62);
      
      display: none;
      align-items: center;
      justify-content: center;
      padding: 18px;
      z-index: 80;
    }

    .popup-backdrop.open {
      display: flex;
    }

    .popup-card {
      width: 100%;
      max-width: 380px;
      background: var(--card);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 24px;
      padding: 22px 18px;
      box-shadow: 0 20px 46px rgba(0, 0, 0, 0.34);
      text-align: center;
      animation: popIn 0.2s ease-out;
    }

    .spinner-ring {
      width: 44px;
      height: 44px;
      border: 4px solid var(--border);
      border-top-color: var(--primary);
      border-radius: 50%;
      margin: 0 auto 12px;
      animation: spin360 0.75s linear infinite;
    }

    @keyframes spin360 {
      to { transform: rotate(360deg); }
    }

    .check-circle {
      width: 52px;
      height: 52px;
      border-radius: 50%;
      background: #DCFCE7;
      color: var(--green);
      display: flex;
      align-items: center;
      justify-content: center;
      margin: 0 auto 10px;
      animation: popIn 0.25s ease-out;
    }

    .toast {
      position: fixed;
      top: 16px;
      left: 50%;
      transform: translateX(-50%) translateY(-80px);
      padding: 11px 16px;
      border-radius: 14px;
      color: #fff;
      font-weight: 800;
      font-size: 12.5px;
      z-index: 120;
      transition: transform 0.24s ease;
      max-width: 92vw;
      display: flex;
      align-items: center;
      gap: 8px;
      box-shadow: 0 10px 24px rgba(0, 0, 0, 0.24);
    }

    .toast.show {
      transform: translateX(-50%) translateY(0);
    }

    .toast-green { background: var(--green); }
    .toast-red { background: #B91C1C; }

    .badge-status {
      display: inline-block;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 10.5px;
      font-weight: 800;
    }

    .badge-pending { background: #FEF3C7; color: #92400E; }
    .badge-approved { background: #DCFCE7; color: #166534; }
    .badge-rejected { background: #FEE2E2; color: #991B1B; }

    .admin-wrap {
      display: none;
      max-width: 1040px;
      width: 100%;
      margin: 0 auto;
      padding: 14px;
    }

    .admin-wrap.open {
      display: block;
    }

    .admin-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 14px;
    }

    @media (max-width: 760px) {
      .admin-grid {
        grid-template-columns: 1fr;
      }
      .admin-wrap {
        padding: 10px;
      }
    }

    .table-wrap {
      width: 100%;
      overflow-x: auto;
    }

    .row-line {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 9px 0;
      border-bottom: 1px solid var(--border);
      font-size: 12px;
      gap: 8px;
      flex-wrap: wrap;
    }

    .row-line:last-child {
      border-bottom: none;
    }
  </style>
</head>
<body>

  <!-- CUSTOM IN-APP PULL-TO-REFRESH INDICATOR -->
  <div id="ptr-indicator" class="ptr-indicator">
    <span class="ptr-spin"></span>
    <span id="ptr-text">Pull to refresh</span>
  </div>

  <div id="toast-green" class="toast toast-green">
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6"><polyline points="20 6 9 17 4 12"/></svg>
    <span id="toast-green-msg"></span>
  </div>
  <div id="toast-red" class="toast toast-red">
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6"><circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></svg>
    <span id="toast-red-msg"></span>
  </div>

  <!-- CONTEXT-AWARE LOADING & CONFIRMATION POPUP -->
  <div class="popup-backdrop" id="submit-popup">
    <div class="popup-card">
      <div id="submit-spinner-box">
        <div class="spinner-ring"></div>
        <div id="submit-loading-title" style="font-size:15px;font-weight:800;">Submitting...</div>
        <div id="submit-loading-sub" style="font-size:12px;color:var(--muted);margin-top:4px;">Please wait a moment.</div>
      </div>
      <div id="submit-done-box" style="display:none;">
        <div class="check-circle">
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><polyline points="20 6 9 17 4 12"/></svg>
        </div>
        <div id="submit-done-msg" style="font-size:15px;font-weight:800;color:var(--green);">Done!</div>
      </div>
    </div>
  </div>

  <!-- SVG SPRITE: OFFICIAL UPI LOGO, BANK LOGO, PAYMENT APPS & NAVIGATION -->
  <svg xmlns="http://www.w3.org/2000/svg" style="display:none;">
    <!-- Official-style UPI Emblem -->
    <symbol id="logo-upi-official" viewBox="0 0 48 48">
      <rect width="48" height="48" rx="12" fill="#FFFFFF"/>
      <polygon points="16,10 25,24 16,38" fill="#FF671F"/>
      <polygon points="22,10 31,24 22,38" fill="#046A38"/>
      <text x="32" y="28" fill="#1E293B" font-size="7.5" font-weight="900" font-family="sans-serif">UPI</text>
    </symbol>
    <!-- Bank Account Emblem -->
    <symbol id="logo-bank-official" viewBox="0 0 48 48">
      <rect width="48" height="48" rx="12" fill="#EFF6FF"/>
      <polygon points="24,10 10,18 38,18" fill="#1D4ED8"/>
      <rect x="13" y="20" width="4" height="13" rx="1" fill="#2563EB"/>
      <rect x="22" y="20" width="4" height="13" rx="1" fill="#2563EB"/>
      <rect x="31" y="20" width="4" height="13" rx="1" fill="#2563EB"/>
      <rect x="10" y="34" width="28" height="4" rx="1.5" fill="#1E3A8A"/>
    </symbol>
    <symbol id="logo-phonepe" viewBox="0 0 36 36">
      <rect width="36" height="36" rx="9" fill="#5F259F"/>
      <path d="M21.5 10h-5.2a2.3 2.3 0 0 0-2.3 2.3v1.7h7.5v2.4h-7.5v6.9h2.8v-4.5h4.7a3.2 3.2 0 0 0 3.2-3.2V13.2A3.2 3.2 0 0 0 21.5 10z" fill="#fff"/>
    </symbol>
    <symbol id="logo-gpay" viewBox="0 0 36 36">
      <rect width="36" height="36" rx="9" fill="#FFFFFF"/>
      <path d="M25.6 18.2c0-.6-.1-1.2-.2-1.7H18v3.2h4.3c-.2 1-.7 1.8-1.6 2.4v2h2.6c1.5-1.4 2.3-3.4 2.3-5.9z" fill="#4285F4"/>
      <path d="M18 26c2.1 0 3.9-.7 5.3-2l-2.6-2c-.7.5-1.6.8-2.7.8-2.1 0-3.8-1.4-4.5-3.3h-2.7v2.1A8 8 0 0 0 18 26z" fill="#34A853"/>
      <path d="M13.5 19.5a4.8 4.8 0 0 1 0-3v-2.1h-2.7a8 8 0 0 0 0 7.2l2.7-2.1z" fill="#FBBC05"/>
      <path d="M18 13.2c1.2 0 2.2.4 3 1.2l2.2-2.2A7.6 7.6 0 0 0 18 10a8 8 0 0 0-7.2 4.4l2.7 2.1c.7-1.9 2.4-3.3 4.5-3.3z" fill="#EA4335"/>
    </symbol>
    <symbol id="logo-paytm" viewBox="0 0 36 36">
      <rect width="36" height="36" rx="9" fill="#002970"/>
      <rect x="6" y="13" width="11" height="10" rx="2" fill="#00BAF2"/>
      <text x="19" y="21" fill="#FFFFFF" font-size="8.5" font-weight="800" font-family="sans-serif">UPI</text>
    </symbol>
    <symbol id="logo-bhim" viewBox="0 0 36 36">
      <rect width="36" height="36" rx="9" fill="#FFF7ED"/>
      <polygon points="15,9 22,18 15,27" fill="#FF671F"/>
      <polygon points="19,9 26,18 19,27" fill="#046A38"/>
    </symbol>
    <symbol id="ico-withdraw-distinct" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
      <path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><rect x="4" y="18" width="16" height="3" rx="1.5"/>
    </symbol>
    <symbol id="ico-deposit-distinct" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
      <path d="M12 16V4"/><path d="m7 9 5-5 5 5"/><rect x="4" y="18" width="16" height="3" rx="1.5"/>
    </symbol>
    <symbol id="ico-online-distinct" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
      <path d="M3 14v-2a9 9 0 0 1 18 0v2"/><rect x="2" y="13" width="4" height="6" rx="2"/><rect x="18" y="13" width="4" height="6" rx="2"/><path d="M18 19a4 4 0 0 1-4 2h-2"/>
    </symbol>
    <symbol id="ico-home" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/></symbol>
    <symbol id="ico-income" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="20" x2="12" y2="10"/><line x1="18" y1="20" x2="18" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></symbol>
    <symbol id="ico-task" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="m9 12 2 2 4-4"/></symbol>
    <symbol id="ico-refer" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 19a6.5 6.5 0 0 1 13 0"/><circle cx="17.5" cy="9.5" r="2.5"/><path d="M16.5 19a5 5 0 0 1 5-4.5"/></symbol>
    <symbol id="ico-profile" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="4"/><path d="M4 20a8 8 0 0 1 16 0"/></symbol>
    <symbol id="ico-back" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"><path d="m15 18-6-6 6-6"/></symbol>
    <symbol id="ico-gear" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></symbol>
    <symbol id="ico-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 18 15 12 9 6"/></symbol>
  </svg>

  <!-- AUTH SCREEN -->
  <div id="auth-screen" class="auth-page">
    <div class="auth-scrim"></div>
    <div class="auth-sheet">
      <img src="{{ cfg.logo_url }}" onerror="this.src='{{ fallback }}'" class="auth-logo" alt="Logo" />
      <h1 style="text-align:center;font-size:23px;font-weight:800;letter-spacing:-0.02em;color:#fff;">{{ cfg.site_name }}</h1>
      <p style="text-align:center;font-size:12.5px;color:rgba(255,255,255,0.72);margin:4px 0 16px;">Classic rewards &amp; permanent member access</p>

      <div class="mode-switch">
        <button type="button" class="mode-tab active" id="tab-reg-mode" onclick="setAuthMode('register')">Register</button>
        <button type="button" class="mode-tab" id="tab-log-mode" onclick="setAuthMode('login')">Login</button>
      </div>

      <div id="auth-err" style="display:none;background:#FFE4E8;color:#9E0018;padding:10px 12px;border-radius:12px;font-size:12px;font-weight:700;margin-bottom:10px;"></div>

      <form id="auth-form">
        <label class="lbl">Mobile Number</label>
        <input class="inp" id="a-mobile" placeholder="10-digit mobile number" required />

        <label class="lbl">Password</label>
        <input class="inp" type="password" id="a-pass" placeholder="At least 8 characters &amp; 1 number" required />

        <div id="a-reg-fields">
          <label class="lbl">Confirm Password</label>
          <input class="inp" type="password" id="a-cpass" placeholder="Re-enter password" />

          <label class="lbl">Referral Code (Optional)</label>
          <input class="inp" id="a-ref" placeholder="Enter invite code if you have one" />
        </div>

        <div style="display:flex;align-items:center;margin-bottom:14px;">
          <label style="display:flex;align-items:center;gap:6px;font-size:12px;font-weight:600;color:rgba(255,255,255,0.8);">
            <input type="checkbox" id="a-rem" checked /> Keep me signed in
          </label>
        </div>

        <button type="submit" class="btn btn-red" style="width:100%;" id="a-submit">Create Account</button>
      </form>

      <div style="margin-top:14px;text-align:center;">
        <button type="button" onclick="openAdminScreen()" style="background:none;border:none;font-size:11.5px;font-weight:700;color:rgba(255,255,255,0.68);cursor:pointer;text-decoration:underline;">Admin Sign In</button>
      </div>
    </div>
  </div>

  <div class="shell" id="main-shell" style="display:none;">
    <section id="page-home" class="page active">
      <div class="home-top-red-bar" style="animation: slideUpItem 0.3s ease-out both;">
        <div class="home-user-meta">
          <div class="home-user-name" id="home-bar-name">Member</div>
          <div class="home-user-bal" id="home-bar-bal">Available Fund: ₹0</div>
        </div>
        <button type="button" id="top-refresh-btn" class="app-refresh-btn" onclick="triggerCustomRefresh()" aria-label="Refresh">
          <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/></svg>
        </button>
        <img id="home-bar-pfp" src="{{ fallback }}" onerror="this.src='{{ fallback }}'" class="home-pfp" onclick="goTab('profile', true)" alt="Profile" />
      </div>

      <!-- HOMEPAGE BANNER: FITS COMPLETELY INSIDE CONTAINER WITHOUT CROPPING -->
      <div class="hero-slider" id="hero-slider"></div>

      <!-- SLOW, SMOOTH HORIZONTAL SLIDING PURCHASE ACTIVITY BAR -->
      <div class="activity-ticker" aria-label="Live Purchase Activity">
        <span class="activity-tag">{{ activity_badge }}</span>
        <div class="activity-viewport">
          <div class="activity-track">
            {% for item in activity_feed %}
              <span class="activity-item"><span class="activity-dot"></span>{{ item }}</span>
            {% endfor %}
            {% for item in activity_feed %}
              <span class="activity-item"><span class="activity-dot"></span>{{ item }}</span>
            {% endfor %}
          </div>
        </div>
      </div>

      <div class="grid-3">
        <div class="premium-tile" onclick="openSubpage('page-withdraw', true)">
          <div class="premium-icon-ring" style="background:var(--primary-soft);color:var(--primary);">
            <svg width="22" height="22"><use href="#ico-withdraw-distinct"/></svg>
          </div>
          <span style="font-size:12px;font-weight:800;">Withdrawal</span>
        </div>
        <div class="premium-tile" onclick="openSubpage('page-recharge', true)">
          <div class="premium-icon-ring" style="background:linear-gradient(135deg,#DCFCE7,#BBF7D0);color:var(--green);">
            <svg width="22" height="22"><use href="#ico-deposit-distinct"/></svg>
          </div>
          <span style="font-size:12px;font-weight:800;">Deposit</span>
        </div>
        <div class="premium-tile" onclick="openSubpage('page-support', true)">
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

    <section id="page-task" class="page">
      <div class="grid-2">
        <div class="card"><div style="font-size:11px;color:var(--muted);font-weight:700;">Task Completed</div><div id="t-done" style="font-size:21px;font-weight:800;color:var(--blue);margin-top:2px;">0</div></div>
        <div class="card"><div style="font-size:11px;color:var(--muted);font-weight:700;">Earning (₹)</div><div id="t-earn" style="font-size:21px;font-weight:800;color:var(--green);margin-top:2px;">₹0</div></div>
      </div>
      <div id="tasks-list"></div>
    </section>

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

    <section id="page-profile" class="page" style="padding:0;">
      <div class="hero-banner-top" style="position:relative;">
        <button type="button" onclick="openSubpage('page-settings', true)" aria-label="Settings" style="position:absolute;top:16px;right:14px;width:36px;height:36px;border-radius:12px;border:none;background:rgba(255,255,255,0.22);color:#fff;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;">
          <svg width="18" height="18"><use href="#ico-gear"/></svg>
        </button>
        <h2 style="font-size:20px;font-weight:800;">Profile</h2>
      </div>

      <div class="card" style="margin:0 14px 12px;display:flex;align-items:center;gap:12px;">
        <img id="p-avatar" src="{{ fallback }}" onerror="this.src='{{ fallback }}'" style="width:60px;height:60px;border-radius:50%;object-fit:contain;background:var(--bg);border:2px solid var(--primary);flex-shrink:0;" />
        <div style="min-width:0;">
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
        <button type="button" class="btn btn-red" onclick="openSubpage('page-withdraw', true)">Withdrawal</button>
        <button type="button" class="btn btn-green" onclick="openSubpage('page-recharge', true)">Recharge</button>
      </div>

      <div class="card" style="margin:0 14px 14px;">
        <div class="menu-link" onclick="openSubpage('page-rec-history', true)"><span>Recharge History</span><svg width="16" height="16"><use href="#ico-chevron"/></svg></div>
        <div class="menu-link" onclick="openSubpage('page-wd-history', true)"><span>Withdrawal History</span><svg width="16" height="16"><use href="#ico-chevron"/></svg></div>
        <div class="menu-link" onclick="openSubpage('page-support', true)"><span>Support</span><svg width="16" height="16"><use href="#ico-chevron"/></svg></div>
        <div class="menu-link" onclick="openSubpage('page-bonus', true)"><span>Daily Bonus (₹{{ cfg.daily_bonus_amount }})</span><svg width="16" height="16"><use href="#ico-chevron"/></svg></div>
        <div class="menu-link" onclick="openSubpage('page-gift', true)"><span>Gift Codes</span><svg width="16" height="16"><use href="#ico-chevron"/></svg></div>
        <div class="menu-link" style="color:var(--primary);" onclick="logoutNow()"><span>Logout</span><svg width="16" height="16"><use href="#ico-chevron"/></svg></div>
      </div>
    </section>

    <section id="page-recharge" class="page">
      <div class="sub-topbar">
        <button type="button" class="back-btn" onclick="goBackOrHome()"><svg width="18" height="18"><use href="#ico-back"/></svg></button>
        <h2 style="font-size:19px;font-weight:800;">Recharge Fund</h2>
      </div>

      <div class="card" style="background:linear-gradient(135deg,var(--primary),var(--primary-dark));color:#fff;">
        <div style="font-size:12px;opacity:0.9;">Available Fund Balance</div>
        <div id="rec-page-bal" style="font-size:28px;font-weight:800;margin:4px 0;">₹0</div>
        <div style="font-size:12px;opacity:0.9;">Payee: <b>Kit Kat</b> · Min Deposit: ₹{{ cfg.min_deposit }}</div>
      </div>

      <div class="card">
        <label class="lbl">Choose Amount</label>
        <div class="grid-3" style="margin-bottom:10px;">
          <button type="button" class="btn btn-soft" onclick="setRechargeAmount(200)">₹200</button>
          <button type="button" class="btn btn-soft" onclick="setRechargeAmount(500)">₹500</button>
          <button type="button" class="btn btn-soft" onclick="setRechargeAmount(1000)">₹1,000</button>
        </div>

        <label class="lbl">Or Enter Custom Amount</label>
        <input class="inp" type="number" id="rec-amt-inp" placeholder="Minimum ₹{{ cfg.min_deposit }}" />

        <div style="border-top:1px dashed var(--border);padding-top:12px;margin-top:2px;">
          <label class="lbl">Pay Directly via UPI App (Instant Redirect)</label>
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
          <label class="lbl">Or Add Fund by QR Code</label>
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

        <img id="qr-code-image" src="" alt="Payment QR" style="width:184px;height:184px;margin:0 auto 12px;display:block;border-radius:14px;border:1px solid var(--border);padding:8px;background:#fff;object-fit:contain;" />

        <button type="button" class="btn btn-soft" style="width:100%;margin-bottom:14px;" onclick="generateQrStep()">Generate Another QR Code</button>

        <label class="lbl" style="text-align:left;">Submit Your UTR Number After Payment</label>
        <input class="inp" id="rec-utr-inp" placeholder="Enter 12-digit UTR / Reference ID" />
        <button type="button" class="btn btn-green" style="width:100%;" onclick="submitPaymentUtr()">Submit</button>
      </div>
    </section>

    <!-- WITHDRAWAL SECTION (EXACT 9-POINT LAYOUT WITHOUT 1, 2, 3 NUMBERS) -->
    <section id="page-withdraw" class="page">
      <div class="sub-topbar">
        <button type="button" class="back-btn" onclick="goBackOrHome()"><svg width="18" height="18"><use href="#ico-back"/></svg></button>
        <h2 style="font-size:19px;font-weight:800;">Withdrawal</h2>
      </div>

      <!-- 1. Available Balance Card -->
      <div class="card" style="background:linear-gradient(135deg,var(--primary),var(--primary-dark));color:#fff;">
        <div style="font-size:12px;opacity:0.9;">Available Income Balance</div>
        <div id="wd-page-inc" style="font-size:28px;font-weight:800;margin:4px 0;">₹0</div>
        <div style="font-size:12px;opacity:0.9;">Minimum Withdrawal: ₹{{ cfg.min_withdrawal }}</div>
      </div>

      <!-- 2. Initial Large "+ Add Payment Method" Card (shown when no payment method saved yet) -->
      <div id="wd-initial-add-card" class="add-method-card" onclick="openAddPaymentPopup('upi')">
        <span class="add-plus-big">+</span>
        <span>Add Payment Method</span>
      </div>

      <!-- 5 & 6. Saved Payment Methods + Smaller "+ Add Another Payment Method" below them -->
      <div id="wd-saved-methods-card" class="card" style="display:none;">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
          <span style="font-size:13px;font-weight:800;">Saved Payment Methods</span>
          <span style="font-size:11px;color:var(--primary);font-weight:800;" id="wd-selected-summary">Active</span>
        </div>
        <div id="saved-methods-list"></div>
        <button type="button" class="add-more-mini-btn" onclick="openAddPaymentPopup('upi')">
          <span class="mini-plus-circle">+</span>
          <span>Add Payment Method</span>
        </button>
      </div>

      <!-- 7 & 8. Amount Input Box + Quick-Select Amount Buttons -->
      <div class="card">
        <label class="lbl" for="wd-amt-inp">Withdrawal Amount (₹)</label>
        <input class="inp" type="number" id="wd-amt-inp" min="{{ cfg.min_withdrawal }}" placeholder="Enter amount (Min ₹{{ cfg.min_withdrawal }})" />

        <div class="grid-2" style="grid-template-columns:repeat(4, minmax(0, 1fr));gap:8px;margin-bottom:12px;">
          <button type="button" class="btn btn-soft" style="padding:9px 4px;font-size:12px;" onclick="setWithdrawPreset(200)">₹200</button>
          <button type="button" class="btn btn-soft" style="padding:9px 4px;font-size:12px;" onclick="setWithdrawPreset(400)">₹400</button>
          <button type="button" class="btn btn-soft" style="padding:9px 4px;font-size:12px;" onclick="setWithdrawPreset(500)">₹500</button>
          <button type="button" class="btn btn-soft" style="padding:9px 4px;font-size:12px;" onclick="setWithdrawPreset(1000)">₹1,000</button>
        </div>

        <button type="button" class="btn btn-red" style="width:100%;" onclick="confirmWithdraw()">Submit</button>
      </div>

      <!-- 9. Withdrawal Instructions at the Bottom -->
      <div class="wd-instructions-card">
        <h4>Withdrawal Instructions</h4>
        <ul>
          <li>Minimum withdrawal amount is <b>₹{{ cfg.min_withdrawal }}</b> per request.</li>
          <li>Verify your UPI ID or Bank Account details carefully before submitting.</li>
          <li>Withdrawals are processed directly to your selected payout method within 24 hours.</li>
          <li>Ensure your Income Balance covers the requested withdrawal amount.</li>
        </ul>
      </div>
    </section>

    <section id="page-bonus" class="page">
      <div class="sub-topbar">
        <button type="button" class="back-btn" onclick="goBackOrHome()"><svg width="18" height="18"><use href="#ico-back"/></svg></button>
        <h2 style="font-size:19px;font-weight:800;">Daily Bonus</h2>
      </div>
      <div class="card" style="padding:0;overflow:hidden;">
        <img src="{{ cfg.bonus_banner_url }}" onerror="this.src='{{ fallback }}'" style="width:100%;max-height:180px;object-fit:contain;background:var(--bg);display:block;" />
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

    <section id="page-gift" class="page">
      <div class="sub-topbar">
        <button type="button" class="back-btn" onclick="goBackOrHome()"><svg width="18" height="18"><use href="#ico-back"/></svg></button>
        <h2 style="font-size:19px;font-weight:800;">Gift Codes</h2>
      </div>
      <div class="card">
        <label class="lbl">Enter Gift Code</label>
        <input class="inp" id="gift-code-field" placeholder="Enter gift code" />
        <button type="button" class="btn btn-red" style="width:100%;margin-bottom:10px;" onclick="doGiftClaim()">Submit</button>
        <a class="btn btn-blue" style="width:100%;" href="{{ cfg.gift_channel_url }}" target="_blank" rel="noopener noreferrer">Join Gift Code Channel</a>
      </div>
      <div class="card">
        <h3 style="font-size:14px;font-weight:800;margin-bottom:6px;">Redeemed History</h3>
        <div id="gift-log-list"></div>
      </div>
    </section>

    <section id="page-support" class="page">
      <div class="sub-topbar">
        <button type="button" class="back-btn" onclick="goBackOrHome()"><svg width="18" height="18"><use href="#ico-back"/></svg></button>
        <h2 style="font-size:19px;font-weight:800;">Support</h2>
      </div>
      <div class="card">
        <h3 style="font-size:16px;font-weight:800;margin-bottom:6px;">Need Assistance?</h3>
        <p style="font-size:13px;color:var(--muted);margin-bottom:14px;">Connect directly with our official Telegram chat support for recharge, withdrawal, or account help.</p>
        <a class="btn btn-blue" style="width:100%;" href="{{ cfg.telegram_support_url }}" target="_blank" rel="noopener noreferrer">Chat Support</a>
      </div>
    </section>

    <!-- ENHANCED ANIMATED RECHARGE HISTORY -->
    <section id="page-rec-history" class="page">
      <div class="sub-topbar">
        <button type="button" class="back-btn" onclick="goBackOrHome()"><svg width="18" height="18"><use href="#ico-back"/></svg></button>
        <h2 style="font-size:19px;font-weight:800;">Recharge History</h2>
      </div>
      <div class="tx-summary-bar">
        <div class="tx-stat-box">
          <div style="font-size:11px;color:var(--muted);font-weight:700;">Total Approved</div>
          <div id="rec-hist-total" style="font-size:19px;font-weight:800;color:var(--green);margin-top:2px;">₹0</div>
        </div>
        <div class="tx-stat-box">
          <div style="font-size:11px;color:var(--muted);font-weight:700;">Total Requests</div>
          <div id="rec-hist-count" style="font-size:19px;font-weight:800;color:var(--primary);margin-top:2px;">0</div>
        </div>
      </div>
      <div id="rec-history-box"></div>
    </section>

    <!-- ENHANCED ANIMATED WITHDRAWAL HISTORY -->
    <section id="page-wd-history" class="page">
      <div class="sub-topbar">
        <button type="button" class="back-btn" onclick="goBackOrHome()"><svg width="18" height="18"><use href="#ico-back"/></svg></button>
        <h2 style="font-size:19px;font-weight:800;">Withdrawal History</h2>
      </div>
      <div class="tx-summary-bar">
        <div class="tx-stat-box">
          <div style="font-size:11px;color:var(--muted);font-weight:700;">Total Withdrawn</div>
          <div id="wd-hist-total" style="font-size:19px;font-weight:800;color:var(--primary);margin-top:2px;">₹0</div>
        </div>
        <div class="tx-stat-box">
          <div style="font-size:11px;color:var(--muted);font-weight:700;">Total Requests</div>
          <div id="wd-hist-count" style="font-size:19px;font-weight:800;color:var(--blue);margin-top:2px;">0</div>
        </div>
      </div>
      <div id="wd-history-box"></div>
    </section>

    <section id="page-settings" class="page">
      <div class="sub-topbar">
        <button type="button" class="back-btn" onclick="goBackOrHome()"><svg width="18" height="18"><use href="#ico-back"/></svg></button>
        <h2 style="font-size:19px;font-weight:800;">Account Settings</h2>
      </div>

      <div class="card">
        <h3 style="font-size:15px;font-weight:800;margin-bottom:10px;">Profile Details</h3>
        <label class="lbl">Display Username</label>
        <input class="inp" id="cfg-username" placeholder="Your display name" />
        <button type="button" class="btn btn-red" style="width:100%;" onclick="saveUsernameOnly()">Submit</button>
      </div>

      <div class="card">
        <h3 style="font-size:15px;font-weight:800;margin-bottom:4px;">Change Password</h3>
        <p style="font-size:11px;color:var(--muted);margin-bottom:10px;">Enter your current old password first, then set your new password (min 8 chars + 1 number).</p>
        <label class="lbl">Old Password</label>
        <input class="inp" type="password" id="cfg-old-pass" placeholder="Enter current password" />
        <label class="lbl">New Password</label>
        <input class="inp" type="password" id="cfg-new-pass" placeholder="Enter new password" />
        <button type="button" class="btn btn-blue" style="width:100%;" onclick="changePasswordFlow()">Submit</button>
      </div>
    </section>

    <nav class="bottom-bar" aria-label="Primary Navigation">
      <button type="button" class="b-tab active" id="tab-home" onclick="goTab('home', true)">
        <span class="icon-pill"><svg width="19" height="19"><use href="#ico-home"/></svg></span>
        <span>Home</span>
      </button>
      <button type="button" class="b-tab" id="tab-income" onclick="goTab('income', true)">
        <span class="icon-pill"><svg width="19" height="19"><use href="#ico-income"/></svg></span>
        <span>Income</span>
      </button>
      <div class="b-center-wrap">
        <button type="button" class="b-center" onclick="goTab('task', true)">
          <svg width="21" height="21"><use href="#ico-task"/></svg>
          <span>Task</span>
        </button>
      </div>
      <button type="button" class="b-tab" id="tab-refer" onclick="goTab('refer', true)">
        <span class="icon-pill"><svg width="19" height="19"><use href="#ico-refer"/></svg></span>
        <span>Refer</span>
      </button>
      <button type="button" class="b-tab" id="tab-profile" onclick="goTab('profile', true)">
        <span class="icon-pill"><svg width="19" height="19"><use href="#ico-profile"/></svg></span>
        <span>Profile</span>
      </button>
    </nav>
  </div>

  <!-- ADD PAYMENT METHOD POPUP (ADD UPI & ADD BANK ACCOUNT WITH LOGOS) -->
  <div class="popup-backdrop" id="add-pm-popup">
    <div class="popup-card" style="text-align:left;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
        <h3 style="font-size:17px;font-weight:800;" id="pm-modal-title">Add Payment Method</h3>
        <button type="button" onclick="closePopup('add-pm-popup')" style="background:none;border:none;font-size:20px;color:var(--muted);cursor:pointer;">&times;</button>
      </div>
      <p style="font-size:11.5px;color:var(--muted);">Choose how you want to receive withdrawals</p>

      <input type="hidden" id="pm-edit-id" value="" />
      <input type="hidden" id="pm-type" value="upi" />

      <div class="pm-choice-grid">
        <div class="pm-choice-card active" id="pm-choice-upi" onclick="selectPopupMethodType('upi')">
          <svg width="38" height="38" style="display:block;margin:0 auto 6px;"><use href="#logo-upi-official"/></svg>
          <div style="font-size:12.5px;font-weight:800;">Add UPI</div>
        </div>
        <div class="pm-choice-card" id="pm-choice-bank" onclick="selectPopupMethodType('bank')">
          <svg width="38" height="38" style="display:block;margin:0 auto 6px;"><use href="#logo-bank-official"/></svg>
          <div style="font-size:12.5px;font-weight:800;">Add Bank Account</div>
        </div>
      </div>

      <div id="pm-upi-box">
        <label class="lbl" for="pm-upi-id">UPI ID</label>
        <input class="inp" id="pm-upi-id" placeholder="yourname@upi" />
        <label class="lbl" for="pm-upi-name">Account Holder Name</label>
        <input class="inp" id="pm-upi-name" placeholder="Full name as on UPI" />
      </div>

      <div id="pm-bank-box" style="display:none;">
        <label class="lbl" for="pm-bank-name">Account Holder Name</label>
        <input class="inp" id="pm-bank-name" placeholder="Account holder name" />
        <label class="lbl" for="pm-bank-acc">Account Number</label>
        <input class="inp" id="pm-bank-acc" placeholder="Bank account number" />
        <label class="lbl" for="pm-bank-ifsc">IFSC Code</label>
        <input class="inp" id="pm-bank-ifsc" placeholder="e.g. HDFC0001234" />
      </div>

      <div class="grid-2" style="margin-bottom:0;">
        <button type="button" class="btn btn-red" onclick="savePaymentMethodForm()">Submit</button>
        <button type="button" class="btn btn-soft" onclick="closePopup('add-pm-popup')">Cancel</button>
      </div>
    </div>
  </div>

  <div class="popup-backdrop" id="welcome-popup">
    <div class="popup-card">
      <img src="{{ cfg.logo_url }}" onerror="this.src='{{ fallback }}'" class="auth-logo" alt="Logo" />
      <div style="font-size:12px;color:var(--muted);font-weight:600;">Welcome to</div>
      <div style="font-size:22px;font-weight:800;color:var(--primary);margin-top:2px;">{{ cfg.site_name }}</div>
      <div style="background:var(--primary-soft);border:1px solid var(--border);border-radius:16px;padding:13px;margin:14px 0 18px;text-align:left;font-size:13px;line-height:1.75;">
        <div>• Minimum Deposit Amount: <b>₹{{ cfg.min_deposit }}</b></div>
        <div>• Minimum Withdrawal Amount: <b>₹{{ cfg.min_withdrawal }}</b></div>
      </div>
      <button type="button" class="btn btn-red" style="width:100%;" onclick="dismissWelcome()">Continue</button>
    </div>
  </div>

  <div class="popup-backdrop" id="admin-auth-popup">
    <div class="popup-card" style="text-align:left;">
      <h3 style="font-size:18px;font-weight:800;margin-bottom:10px;">Admin Sign In</h3>
      <label class="lbl">Admin ID</label>
      <input class="inp" id="adm-login-id" placeholder="Enter Admin ID" />
      <label class="lbl">Password</label>
      <input class="inp" type="password" id="adm-login-pw" placeholder="Enter Admin Password" />
      <div class="grid-2">
        <button type="button" class="btn btn-red" onclick="submitAdminLogin()">Login</button>
        <button type="button" class="btn btn-soft" onclick="closePopup('admin-auth-popup')">Cancel</button>
      </div>
    </div>
  </div>

  <!-- ADMIN PANEL WITH ALL 8 REQUESTED THEMES -->
  <div class="admin-wrap" id="admin-panel">
    <div class="card" style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
      <h2 style="font-size:20px;font-weight:800;color:var(--primary);">Admin Panel — Live Control</h2>
      <button type="button" class="btn btn-soft" onclick="closeAdminPanel()">Back to App</button>
    </div>

    <div class="admin-grid">
      <div class="card">
        <h3 style="font-size:15px;font-weight:800;margin-bottom:10px;">Theme, Site &amp; Payment Settings</h3>
        <label class="lbl">Website Name</label>
        <input class="inp" id="ad-site-name" value="{{ cfg.site_name }}" />
        <label class="lbl">Logo Image URL</label>
        <input class="inp" id="ad-logo-url" value="{{ cfg.logo_url }}" />
        <label class="lbl">Color Theme</label>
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
        <button type="button" class="btn btn-red" style="width:100%;" onclick="adminSaveAll()">Submit</button>
      </div>

      <div class="card">
        <h3 style="font-size:15px;font-weight:800;margin-bottom:10px;">Add Plan, Task &amp; Gift Code</h3>
        <input class="inp" id="ad-p-title" placeholder="Plan Name" />
        <input class="inp" id="ad-p-desc" placeholder="Short Plan Description" />
        <input class="inp" id="ad-p-img" value="{{ img.normal_plan_1 }}" placeholder="Plan Image URL" />
        <select class="sel" id="ad-p-cat"><option value="normal">Normal Product</option><option value="vip">VIP Product</option></select>
        <div class="grid-2">
          <input class="inp" type="number" id="ad-p-price" value="500" placeholder="Price" />
          <input class="inp" type="number" id="ad-p-daily" value="200" placeholder="Per day income" />
          <input class="inp" type="number" id="ad-p-total" value="600" placeholder="Total" />
          <input class="inp" type="number" id="ad-p-days" value="3" placeholder="End day" />
        </div>
        <button type="button" class="btn btn-green" style="width:100%;margin-bottom:14px;" onclick="adminCreatePlan()">Submit</button>

        <div class="grid-2">
          <input class="inp" id="ad-g-code" placeholder="Gift Code" />
          <input class="inp" type="number" id="ad-g-amt" value="50" placeholder="Amount ₹" />
        </div>
        <button type="button" class="btn btn-blue" style="width:100%;margin-bottom:14px;" onclick="adminCreateGift()">Submit</button>

        <input class="inp" id="ad-t-title" placeholder="New Task Title" />
        <div class="grid-2">
          <input class="inp" id="ad-t-link" value="https://youtube.com" placeholder="Task URL" />
          <input class="inp" type="number" id="ad-t-rew" value="25" placeholder="Reward ₹" />
        </div>
        <button type="button" class="btn btn-red" style="width:100%;" onclick="adminCreateTask()">Submit</button>
      </div>
    </div>

    <div class="admin-grid">
      <div class="card">
        <h3 style="font-size:14px;font-weight:800;margin-bottom:8px;">Pending &amp; Recent Recharges</h3>
        <div class="table-wrap" id="ad-rec-rows"></div>
      </div>
      <div class="card">
        <h3 style="font-size:14px;font-weight:800;margin-bottom:8px;">Withdrawal Requests</h3>
        <div class="table-wrap" id="ad-wd-rows"></div>
      </div>
    </div>

    <div class="card">
      <h3 style="font-size:14px;font-weight:800;margin-bottom:8px;">Registered Users</h3>
      <div class="table-wrap" id="ad-user-rows"></div>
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
      qrSecondsLeft: 600,
      currentView: "page-home",
      submitting: false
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

    async function runWithActionPopup(asyncAction, loadingTitle, successText) {
      if (APP.submitting) return null;
      APP.submitting = true;
      const backdrop = document.getElementById("submit-popup");
      const spinBox = document.getElementById("submit-spinner-box");
      const doneBox = document.getElementById("submit-done-box");
      document.getElementById("submit-loading-title").textContent = loadingTitle || "Submitting...";
      spinBox.style.display = "block";
      doneBox.style.display = "none";
      backdrop.classList.add("open");

      try {
        const result = await asyncAction();
        if (!result || !result.ok) {
          backdrop.classList.remove("open");
          showRedToast((result && result.error) || "Action failed.");
          return null;
        }
        spinBox.style.display = "none";
        document.getElementById("submit-done-msg").textContent = successText || "Completed!";
        doneBox.style.display = "block";
        await new Promise((r) => setTimeout(r, 700));
        backdrop.classList.remove("open");
        return result;
      } catch (err) {
        backdrop.classList.remove("open");
        showRedToast("Network error. Please try again.");
        return null;
      } finally {
        APP.submitting = false;
      }
    }

    function applyViewDom(viewId) {
      const target = document.getElementById(viewId);
      if (!target) return;
      APP.currentView = viewId;
      document.querySelectorAll(".page").forEach((p) => p.classList.remove("active"));
      target.classList.add("active");

      const baseTab = viewId.replace(/^page-/, "");
      document.querySelectorAll(".b-tab").forEach((b) => b.classList.remove("active"));
      const navBtn = document.getElementById("tab-" + baseTab);
      if (navBtn) navBtn.classList.add("active");
    }

    function pushViewState(viewId) {
      try {
        history.pushState({ viewId }, "", "#" + viewId);
      } catch (_) {}
    }

    window.addEventListener("popstate", (e) => {
      if (!APP.user) return;
      const vid = (e.state && e.state.viewId) || "page-home";
      applyViewDom(vid);
    });

    function goBackOrHome() {
      if (window.history.length > 1) {
        history.back();
      } else {
        applyViewDom("page-home");
      }
    }

    /* Prevent Pinch-to-Zoom & Ctrl+Wheel Zoom without blocking vertical scrolling */
    document.addEventListener("gesturestart", (e) => e.preventDefault(), { passive: false });
    document.addEventListener("gesturechange", (e) => e.preventDefault(), { passive: false });
    document.addEventListener("gestureend", (e) => e.preventDefault(), { passive: false });
    document.addEventListener("wheel", (e) => {
      if (e.ctrlKey) e.preventDefault();
    }, { passive: false });

    /* Custom In-App Swipe-Down Pull-to-Refresh & Button Refresh */
    let ptrStartY = 0;
    let ptrCurrentPull = 0;
    let ptrPulling = false;
    let ptrRefreshing = false;

    function getScrollTop() {
      return window.pageYOffset || document.documentElement.scrollTop || document.body.scrollTop || 0;
    }

    async function triggerCustomRefresh() {
      if (ptrRefreshing) return;
      ptrRefreshing = true;
      const ptrEl = document.getElementById("ptr-indicator");
      const ptrTxt = document.getElementById("ptr-text");
      const topBtn = document.getElementById("top-refresh-btn");
      if (topBtn) topBtn.classList.add("spinning");
      ptrTxt.textContent = "Refreshing...";
      ptrEl.classList.add("visible");
      ptrEl.style.transform = "translate3d(-50%, 16px, 0)";

      try {
        if (!APP.user) {
          await new Promise((r) => setTimeout(r, 450));
          showGreenToast("Refreshed!");
        } else {
          const res = await fetch("/api/state", { cache: "no-store" });
          const d = await res.json();
          if (d && d.ok) {
            APP.user = d.user;
            if (d.plans) APP.plans = d.plans;
            if (d.tasks) APP.tasks = d.tasks;
            renderPlans();
            syncUI();
            showGreenToast("Updated!");
          }
        }
      } catch (_) {
        showRedToast("Could not refresh.");
      } finally {
        setTimeout(() => {
          ptrEl.style.transform = "translate3d(-50%, -70px, 0)";
          ptrEl.classList.remove("visible");
          if (topBtn) topBtn.classList.remove("spinning");
          ptrRefreshing = false;
          ptrCurrentPull = 0;
        }, 420);
      }
    }

    document.addEventListener("touchstart", (e) => {
      if (e.touches && e.touches.length === 1 && getScrollTop() <= 1 && !ptrRefreshing) {
        ptrStartY = e.touches[0].clientY;
        ptrCurrentPull = 0;
        ptrPulling = true;
      } else {
        ptrPulling = false;
      }
    }, { passive: true });

    document.addEventListener("touchmove", (e) => {
      if (e.touches && e.touches.length > 1) {
        e.preventDefault();
        ptrPulling = false;
        return;
      }
      if (!ptrPulling || ptrRefreshing) return;
      const dy = e.touches[0].clientY - ptrStartY;
      if (dy > 14 && getScrollTop() <= 1) {
        ptrCurrentPull = Math.min(dy * 0.48, 76);
        const ptrEl = document.getElementById("ptr-indicator");
        const ptrTxt = document.getElementById("ptr-text");
        ptrEl.classList.add("visible");
        ptrEl.style.transform = `translate3d(-50%, ${ptrCurrentPull - 48}px, 0)`;
        ptrTxt.textContent = ptrCurrentPull >= 54 ? "Release to refresh" : "Swipe down to refresh";
      } else if (dy < 0) {
        ptrPulling = false;
      }
    }, { passive: false });

    document.addEventListener("touchend", () => {
      if (!ptrPulling || ptrRefreshing) return;
      ptrPulling = false;
      const ptrEl = document.getElementById("ptr-indicator");
      if (ptrCurrentPull >= 54) {
        triggerCustomRefresh();
      } else {
        ptrEl.style.transform = "translate3d(-50%, -70px, 0)";
        ptrEl.classList.remove("visible");
      }
      ptrCurrentPull = 0;
    }, { passive: true });

    function init() {
      renderSlider();
      renderPlans();
      renderTasks();
      setInterval(() => {
        if (APP.banners.length > 1) {
          APP.slideIdx = (APP.slideIdx + 1) % APP.banners.length;
          renderSlider();
        }
      }, 3600);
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
      document.getElementById("a-submit").textContent = isReg ? "Register" : "Login";
    }

    document.getElementById("auth-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const err = document.getElementById("auth-err");
      err.style.display = "none";
      const isReg = APP.authMode === "register";
      const url = isReg ? "/api/register" : "/api/login";
      const loadingLabel = isReg ? "Registering..." : "Logging in...";
      const doneLabel = isReg ? "Registered!" : "Logged in!";

      const data = await runWithActionPopup(async () => {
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
        return await res.json();
      }, loadingLabel, doneLabel);

      if (!data || !data.ok) {
        if (data && data.error) {
          err.textContent = data.error;
          err.style.display = "block";
        }
        return;
      }
      APP.user = data.user;
      openMainShell(true);
    });

    function openMainShell(showWelcome) {
      document.getElementById("auth-screen").style.display = "none";
      document.getElementById("admin-panel").classList.remove("open");
      document.getElementById("main-shell").style.display = "block";
      try { history.replaceState({ viewId: "page-home" }, "", "#page-home"); } catch (_) {}
      applyViewDom("page-home");
      syncUI();
      if (showWelcome) {
        document.getElementById("welcome-popup").classList.add("open");
      }
    }

    function dismissWelcome() {
      document.getElementById("welcome-popup").classList.remove("open");
    }

    function goTab(tabName, push = false) {
      const vid = "page-" + tabName;
      if (push && APP.currentView !== vid) pushViewState(vid);
      applyViewDom(vid);
    }

    function openSubpage(pageId, push = false) {
      if (pageId === "page-recharge") {
        setRechargeAmount(APP.minDep);
        document.getElementById("qr-wait-card").style.display = "none";
        document.getElementById("qr-ready-card").style.display = "none";
      }
      if (push && APP.currentView !== pageId) pushViewState(pageId);
      applyViewDom(pageId);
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
      document.getElementById("plans-list").innerHTML = items.map((p, i) => `
        <div class="plan-item" style="animation: slideUpItem 0.25s ease-out ${Math.min(i * 0.04, 0.24)}s both;">
          <div style="font-size:15px;font-weight:800;margin-bottom:3px;">${p.title}</div>
          <div style="font-size:11.5px;color:var(--muted);margin-bottom:9px;">${p.description || ""}</div>
          <div class="plan-grid">
            <div class="plan-thumb">
              <img src="${p.image_url}" onerror="this.src='{{ fallback }}'" alt="${p.title}" />
              <span class="plan-limit">${p.badge_limit}</span>
            </div>
            <div>
              <div class="metric-row"><span>Price</span><span>₹${p.price}</span></div>
              <div class="metric-row"><span>Per day rate</span><span>₹${p.daily_income}</span></div>
              <div class="metric-row"><span>Cycle total</span><span>₹${p.total_income}</span></div>
              <div class="metric-row"><span>Duration</span><span style="color:var(--text);">${p.end_days} day</span></div>
            </div>
          </div>
          <button type="button" class="btn btn-red" style="width:100%;margin-top:11px;" onclick="buyPlan(${p.id}, ${p.price})">Purchase</button>
        </div>
      `).join("");
    }

    async function buyPlan(id, price) {
      const availableFund = Number(APP.user?.available_fund || 0);
      if (availableFund < Number(price)) {
        showRedToast("Insufficient Balance");
        return;
      }

      const data = await runWithActionPopup(async () => {
        const res = await fetch("/api/buy-plan/" + id, { method: "POST" });
        return await res.json();
      }, "Processing Purchase...", "Purchase Successful!");

      if (data && data.ok) {
        APP.user = data.user;
        syncUI();
        showGreenToast("Plan added to your holdings!");
      }
    }

    function renderTasks() {
      const doneIds = APP.user?.completed_task_ids || [];
      document.getElementById("tasks-list").innerHTML = APP.tasks.map((t) => {
        const done = doneIds.includes(t.id);
        return `
          <div class="card">
            <div style="display:flex;gap:11px;align-items:center;margin-bottom:12px;">
              <img src="${t.image_url}" onerror="this.src='{{ fallback }}'" style="width:56px;height:56px;border-radius:14px;object-fit:contain;background:var(--bg);flex-shrink:0;" />
              <div style="flex:1;min-width:0;">
                <div style="font-size:14px;font-weight:800;">${t.title}</div>
                <div style="font-size:12px;color:var(--muted);margin-top:2px;">${t.description}</div>
                <div style="font-size:12px;font-weight:800;color:var(--green);margin-top:4px;">Reward: +₹${t.reward_amount}</div>
              </div>
            </div>
            <button type="button" class="btn ${done ? 'btn-soft' : 'btn-green'}" style="width:100%;" onclick="completeTaskUrl(${t.id}, '${t.action_link.replace(/'/g, "\\'")}')">
              Submit
            </button>
          </div>
        `;
      }).join("");
    }

    async function completeTaskUrl(tid, url) {
      if (url) window.open(url, "_blank", "noopener,noreferrer");
      const data = await runWithActionPopup(async () => {
        const res = await fetch("/api/task-complete/" + tid, { method: "POST" });
        return await res.json();
      }, "Submitting...", "Task completed!");

      if (data && data.ok) {
        APP.user = data.user;
        syncUI();
        showGreenToast(`₹${data.reward_amount} claimed!`);
      }
    }

    function setRechargeAmount(amt) {
      document.getElementById("rec-amt-inp").value = amt;
    }

    function setWithdrawPreset(amt) {
      const el = document.getElementById("wd-amt-inp");
      if (el) {
        el.value = amt;
        el.focus();
      }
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
      }, 600);
    }

    async function submitPaymentUtr() {
      const amt = Number(document.getElementById("rec-amt-inp").value);
      const utr = document.getElementById("rec-utr-inp").value.trim();

      const data = await runWithActionPopup(async () => {
        const res = await fetch("/api/recharge-utr", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ amount: amt, utr })
        });
        return await res.json();
      }, "Submitting...", "Recharge Submitted!");

      if (data && data.ok) {
        APP.user = data.user;
        document.getElementById("rec-utr-inp").value = "";
        syncUI();
        showGreenToast("Recharge submitted as Pending for admin review.");
        goTab("home", true);
      }
    }

    /* WITHDRAWAL POPUP & PAYMENT METHOD HANDLERS */
    function openAddPaymentPopup(defaultType = "upi") {
      document.getElementById("pm-edit-id").value = "";
      document.getElementById("pm-modal-title").textContent = "Add Payment Method";
      document.getElementById("pm-upi-id").value = "";
      document.getElementById("pm-upi-name").value = "";
      document.getElementById("pm-bank-name").value = "";
      document.getElementById("pm-bank-acc").value = "";
      document.getElementById("pm-bank-ifsc").value = "";
      selectPopupMethodType(defaultType);
      document.getElementById("add-pm-popup").classList.add("open");
    }

    function selectPopupMethodType(mtype) {
      document.getElementById("pm-type").value = mtype;
      document.getElementById("pm-choice-upi").classList.toggle("active", mtype === "upi");
      document.getElementById("pm-choice-bank").classList.toggle("active", mtype === "bank");
      document.getElementById("pm-upi-box").style.display = mtype === "upi" ? "block" : "none";
      document.getElementById("pm-bank-box").style.display = mtype === "bank" ? "block" : "none";
    }

    function startEditPaymentMethod(methodId) {
      const m = (APP.user?.payment_methods || []).find((x) => x.id === methodId);
      if (!m) return;
      document.getElementById("pm-edit-id").value = m.id;
      document.getElementById("pm-modal-title").textContent = "Edit Payment Method";
      selectPopupMethodType(m.type || "upi");
      if (m.type === "bank") {
        document.getElementById("pm-bank-name").value = m.holder || "";
        document.getElementById("pm-bank-acc").value = m.account || "";
        document.getElementById("pm-bank-ifsc").value = m.ifsc || "";
      } else {
        document.getElementById("pm-upi-id").value = m.upi_id || "";
        document.getElementById("pm-upi-name").value = m.holder || "";
      }
      document.getElementById("add-pm-popup").classList.add("open");
    }

    async function savePaymentMethodForm() {
      const editId = document.getElementById("pm-edit-id").value;
      const data = await runWithActionPopup(async () => {
        const res = await fetch("/api/payment-method", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            method_id: editId,
            pay_method: document.getElementById("pm-type").value,
            upi_id: document.getElementById("pm-upi-id").value,
            upi_holder: document.getElementById("pm-upi-name").value,
            bank_holder: document.getElementById("pm-bank-name").value,
            bank_account: document.getElementById("pm-bank-acc").value,
            bank_ifsc: document.getElementById("pm-bank-ifsc").value
          })
        });
        return await res.json();
      }, "Submitting...", editId ? "Payment method updated!" : "Payment method added!");

      if (data && data.ok) {
        APP.user = data.user;
        closePopup("add-pm-popup");
        syncUI();
      }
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
      const initCard = document.getElementById("wd-initial-add-card");
      const savedCard = document.getElementById("wd-saved-methods-card");

      if (!methods.length) {
        initCard.style.display = "flex";
        savedCard.style.display = "none";
        return;
      }

      initCard.style.display = "none";
      savedCard.style.display = "block";

      const selId = APP.user?.selected_method_id || "";
      const chosen = methods.find((m) => m.id === selId) || methods[0];
      document.getElementById("wd-selected-summary").textContent = chosen ? chosen.label : "Active";

      document.getElementById("saved-methods-list").innerHTML = methods.map((m) => {
        const active = m.id === (chosen && chosen.id);
        const logoSym = m.type === "bank" ? "#logo-bank-official" : "#logo-upi-official";
        return `
          <div class="saved-method-card ${active ? 'selected' : ''}" onclick="pickPaymentMethod('${m.id}')">
            <svg width="34" height="34" style="flex-shrink:0;"><use href="${logoSym}"/></svg>
            <div style="min-width:0;flex:1;">
              <div style="font-size:12.5px;font-weight:800;">${m.label}</div>
              <div style="font-size:11px;color:var(--muted);">${m.detail}</div>
            </div>
            <div style="display:flex;align-items:center;gap:6px;">
              <button type="button" onclick="event.stopPropagation();startEditPaymentMethod('${m.id}')" style="background:var(--card);border:1px solid var(--border);color:var(--text);font-size:10.5px;font-weight:800;padding:4px 8px;border-radius:8px;cursor:pointer;">Edit</button>
              <span style="font-size:11px;font-weight:800;color:${active ? 'var(--primary)' : 'var(--muted)'};">${active ? 'Active' : 'Select'}</span>
            </div>
          </div>
        `;
      }).join("");
    }

    async function confirmWithdraw() {
      const amt = Number(document.getElementById("wd-amt-inp").value);
      const methods = APP.user?.payment_methods || [];
      const chosen = methods.find((m) => m.id === APP.user?.selected_method_id) || methods[0];

      if (!amt || amt < APP.minWd) {
        showRedToast("Minimum withdrawal amount is ₹" + APP.minWd);
        return;
      }
      if (!chosen) {
        showRedToast("Please add a payment method first.");
        return;
      }
      if (!window.confirm(`Confirm withdrawal of ₹${amt} to ${chosen.label}?`)) {
        return;
      }

      const data = await runWithActionPopup(async () => {
        const res = await fetch("/api/withdraw", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ amount: amt })
        });
        return await res.json();
      }, "Submitting...", "Withdrawal submitted!");

      if (data && data.ok) {
        APP.user = data.user;
        document.getElementById("wd-amt-inp").value = "";
        syncUI();
        showGreenToast("Withdrawal request is now Pending review.");
      }
    }

    async function doDailyClaim() {
      const data = await runWithActionPopup(async () => {
        const res = await fetch("/api/daily-bonus", { method: "POST" });
        return await res.json();
      }, "Claiming...", "Daily Bonus Claimed!");

      if (data && data.ok) {
        APP.user = data.user;
        syncUI();
        showGreenToast(`+₹${data.claimed_amount} Daily Bonus Claimed!`);
      }
    }

    async function doGiftClaim() {
      const code = document.getElementById("gift-code-field").value;
      const data = await runWithActionPopup(async () => {
        const res = await fetch("/api/gift-claim", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ code })
        });
        return await res.json();
      }, "Submitting...", "Gift code applied!");

      if (data && data.ok) {
        APP.user = data.user;
        document.getElementById("gift-code-field").value = "";
        syncUI();
        showGreenToast(`₹${data.claimed_amount} claimed!`);
      }
    }

    async function saveUsernameOnly() {
      const data = await runWithActionPopup(async () => {
        const res = await fetch("/api/settings/profile", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ username: document.getElementById("cfg-username").value })
        });
        return await res.json();
      }, "Submitting...", "Profile saved!");

      if (data && data.ok) {
        APP.user = data.user;
        syncUI();
        showGreenToast("Profile name updated!");
      }
    }

    async function changePasswordFlow() {
      const data = await runWithActionPopup(async () => {
        const res = await fetch("/api/settings/password", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            old_password: document.getElementById("cfg-old-pass").value,
            new_password: document.getElementById("cfg-new-pass").value
          })
        });
        return await res.json();
      }, "Submitting...", "Password updated!");

      if (data && data.ok) {
        document.getElementById("cfg-old-pass").value = "";
        document.getElementById("cfg-new-pass").value = "";
        showGreenToast("Password changed successfully!");
      }
    }

    function openAdminScreen() { document.getElementById("admin-auth-popup").classList.add("open"); }
    function closePopup(id) { document.getElementById(id).classList.remove("open"); }

    async function submitAdminLogin() {
      const data = await runWithActionPopup(async () => {
        const res = await fetch("/api/admin/login", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            admin_id: document.getElementById("adm-login-id").value,
            admin_pass: document.getElementById("adm-login-pw").value
          })
        });
        return await res.json();
      }, "Logging in...", "Logged in!");

      if (data && data.ok) {
        closePopup("admin-auth-popup");
        document.getElementById("auth-screen").style.display = "none";
        document.getElementById("main-shell").style.display = "none";
        document.getElementById("admin-panel").classList.add("open");
        loadAdminPanel();
      }
    }

    function statusBadgeClass(st) {
      if (st === "Approved") return "badge-status badge-approved";
      if (st === "Rejected") return "badge-status badge-rejected";
      return "badge-status badge-pending";
    }

    async function loadAdminPanel() {
      const res = await fetch("/api/admin/overview");
      const d = await res.json();
      if (!d.ok) return;

      document.getElementById("ad-rec-rows").innerHTML = d.recharges.length ? d.recharges.map((r) => `
        <div class="row-line">
          <div><b>₹${r.amount}</b> · UTR: ${r.utr} · User: ${r.user_mobile}<br><span style="color:var(--muted);">${r.at}</span> <span class="${statusBadgeClass(r.status)}">${r.status}</span></div>
          ${r.status === "Pending" ? `<div style="display:flex;gap:5px;">
            <button type="button" class="btn btn-green" style="padding:6px 10px;" onclick="decideRec(${r.id},'Approved')">Approve</button>
            <button type="button" class="btn btn-red" style="padding:6px 10px;" onclick="decideRec(${r.id},'Rejected')">Reject</button>
          </div>` : ""}
        </div>
      `).join("") : `<div style="font-size:12px;color:var(--muted);">No recharge requests.</div>`;

      document.getElementById("ad-wd-rows").innerHTML = d.withdrawals.length ? d.withdrawals.map((w) => `
        <div class="row-line">
          <div><b>₹${w.amount}</b> · ${w.method} <span class="${statusBadgeClass(w.status)}">${w.status}</span></div>
          ${w.status === "Pending" ? `<div style="display:flex;gap:5px;">
            <button type="button" class="btn btn-green" style="padding:6px 10px;" onclick="decideWd(${w.id},'Approved')">Approve</button>
            <button type="button" class="btn btn-red" style="padding:6px 10px;" onclick="decideWd(${w.id},'Rejected')">Reject</button>
          </div>` : ""}
        </div>
      `).join("") : `<div style="font-size:12px;color:var(--muted);">No withdrawal requests.</div>`;

      document.getElementById("ad-user-rows").innerHTML = d.users.map((u) =>
        `<div class="row-line"><div><b>${u.username}</b> (${u.mobile})</div><div>Fund <b>₹${u.available_fund}</b> · Income <b>₹${u.income_balance}</b></div></div>`
      ).join("");
    }

    async function decideRec(id, status) {
      await fetch(`/api/admin/recharge/${id}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status })
      });
      showGreenToast(`Recharge ${status.toLowerCase()}.`);
      loadAdminPanel();
    }

    async function decideWd(id, status) {
      await fetch(`/api/admin/withdraw/${id}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status })
      });
      showGreenToast(`Withdrawal ${status.toLowerCase()}.`);
      loadAdminPanel();
    }

    async function adminSaveAll() {
      const data = await runWithActionPopup(async () => {
        const res = await fetch("/api/admin/config", {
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
        return await res.json();
      }, "Submitting...", "Theme & settings saved!");

      if (data && data.ok) {
        window.location.reload();
      }
    }

    async function adminCreatePlan() {
      const data = await runWithActionPopup(async () => {
        const res = await fetch("/api/admin/plan", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            title: document.getElementById("ad-p-title").value || "New Plan",
            description: document.getElementById("ad-p-desc").value || "Curated edition item.",
            image_url: document.getElementById("ad-p-img").value,
            category: document.getElementById("ad-p-cat").value,
            price: Number(document.getElementById("ad-p-price").value),
            daily_income: Number(document.getElementById("ad-p-daily").value),
            total_income: Number(document.getElementById("ad-p-total").value),
            end_days: Number(document.getElementById("ad-p-days").value)
          })
        });
        return await res.json();
      }, "Submitting...", "Plan added!");

      if (data && data.ok) {
        window.location.reload();
      }
    }

    async function adminCreateGift() {
      const data = await runWithActionPopup(async () => {
        const res = await fetch("/api/admin/gift", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            code: document.getElementById("ad-g-code").value,
            amount: Number(document.getElementById("ad-g-amt").value)
          })
        });
        return await res.json();
      }, "Submitting...", "Gift code created!");

      if (data && data.ok) {
        showGreenToast("Gift code created!");
      }
    }

    async function adminCreateTask() {
      const data = await runWithActionPopup(async () => {
        const res = await fetch("/api/admin/task", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            title: document.getElementById("ad-t-title").value || "New Task",
            action_link: document.getElementById("ad-t-link").value,
            reward_amount: Number(document.getElementById("ad-t-rew").value)
          })
        });
        return await res.json();
      }, "Submitting...", "Task added!");

      if (data && data.ok) {
        window.location.reload();
      }
    }

    function closeAdminPanel() {
      document.getElementById("admin-panel").classList.remove("open");
      if (APP.user) {
        openMainShell(false);
      } else {
        document.getElementById("auth-screen").style.display = "flex";
      }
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
            <img src="${o.plan_image}" onerror="this.src='{{ fallback }}'" style="width:44px;height:44px;border-radius:10px;object-fit:contain;background:var(--bg);" />
            <div><b>${o.plan_title}</b> <span class="${statusBadgeClass(o.status)}">${o.status}</span><br><span style="color:var(--muted);">Rate ₹${o.daily_income}/d · Total ₹${o.total_income} · ${o.end_days}d · ${o.bought_at}</span></div>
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

      /* Animated Recharge History */
      const approvedRecSum = u.recharges.filter((r) => r.status === "Approved").reduce((acc, r) => acc + Number(r.amount || 0), 0);
      document.getElementById("rec-hist-total").textContent = "₹" + approvedRecSum;
      document.getElementById("rec-hist-count").textContent = u.recharges.length;
      document.getElementById("rec-history-box").innerHTML = u.recharges.length ? u.recharges.map((r, idx) => `
        <div class="tx-card" style="animation-delay:${idx * 0.05}s;">
          <div class="tx-left">
            <div class="tx-icon-box" style="background:#DCFCE7;color:var(--green);">
              <svg width="20" height="20"><use href="#ico-deposit-distinct"/></svg>
            </div>
            <div class="tx-meta">
              <div class="tx-title">${r.method || "UPI / QR Deposit"}</div>
              <div class="tx-sub">UTR: ${r.utr} · ${r.at}</div>
            </div>
          </div>
          <div class="tx-right">
            <div class="tx-amt" style="color:var(--green);">+₹${r.amount}</div>
            <span class="${statusBadgeClass(r.status)}">${r.status}</span>
          </div>
        </div>
      `).join("") : `<div class="empty-state-box">No recharge transactions yet.</div>`;

      /* Animated Withdrawal History */
      const approvedWdSum = u.withdrawals.filter((w) => w.status === "Approved").reduce((acc, w) => acc + Number(w.amount || 0), 0);
      document.getElementById("wd-hist-total").textContent = "₹" + approvedWdSum;
      document.getElementById("wd-hist-count").textContent = u.withdrawals.length;
      document.getElementById("wd-history-box").innerHTML = u.withdrawals.length ? u.withdrawals.map((w, idx) => `
        <div class="tx-card" style="animation-delay:${idx * 0.05}s;">
          <div class="tx-left">
            <div class="tx-icon-box" style="background:var(--primary-soft);color:var(--primary);">
              <svg width="20" height="20"><use href="#ico-withdraw-distinct"/></svg>
            </div>
            <div class="tx-meta">
              <div class="tx-title">${w.method}</div>
              <div class="tx-sub">${w.at}</div>
            </div>
          </div>
          <div class="tx-right">
            <div class="tx-amt" style="color:var(--primary);">-₹${w.amount}</div>
            <span class="${statusBadgeClass(w.status)}">${w.status}</span>
          </div>
        </div>
      `).join("") : `<div class="empty-state-box">No withdrawal requests yet.</div>`;

      document.getElementById("bonus-log-list").innerHTML = u.bonuses.length ? u.bonuses.map((b) =>
        `<div class="row-line"><span style="color:var(--green);font-weight:800;">+₹${b.amount}</span><span>${b.at}</span></div>`
      ).join("") : `<div style="font-size:12px;color:var(--muted);">No daily claims yet.</div>`;

      document.getElementById("gift-log-list").innerHTML = u.gifts.length ? u.gifts.map((g) =>
        `<div class="row-line"><span><b>${g.code}</b> (+₹${g.amount})</span><span>${g.at}</span></div>`
      ).join("") : `<div style="font-size:12px;color:var(--muted);">No gift codes claimed yet.</div>`;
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
        activity_badge=APP_SETTINGS["ACTIVITY_BADGE_TEXT"],
        activity_feed=build_activity_feed(plans),
        banners=[{"id": b.id, "title": b.title, "image_url": b.image_url} for b in banners],
        plans=[
            {
                "id": p.id,
                "category": p.category,
                "badge_limit": p.badge_limit,
                "title": p.title,
                "description": p.description,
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
        return jsonify({"ok": False, "error": "This phone number is already registered. Please sign in."}), 409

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

    session.clear()
    session["user_id"] = u.id
    session.permanent = bool(d.get("remember", True))
    session.modified = True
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
    session.clear()
    session["user_id"] = u.id
    session.permanent = bool(d.get("remember", True))
    session.modified = True
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.get("/api/state")
def api_state():
    u = current_user()
    if not u:
        return jsonify({"ok": False}), 401
    plans = Plan.query.order_by(Plan.id.asc()).all()
    tasks = Task.query.filter_by(is_active=True).order_by(Task.id.asc()).all()
    return jsonify({
        "ok": True,
        "user": serialize_user(u),
        "plans": [
            {
                "id": p.id,
                "category": p.category,
                "badge_limit": p.badge_limit,
                "title": p.title,
                "description": p.description,
                "image_url": p.image_url,
                "price": p.price,
                "daily_income": p.daily_income,
                "total_income": p.total_income,
                "end_days": p.end_days,
            }
            for p in plans
        ],
        "tasks": [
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
    })


@app.post("/api/logout")
def api_logout():
    session.pop("user_id", None)
    session.modified = True
    return jsonify({"ok": True})


@app.post("/api/buy-plan/<int:pid>")
def api_buy_plan(pid):
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "Please login first."}), 401
    p = db.session.get(Plan, pid)
    if not p:
        return jsonify({"ok": False, "error": "Plan not found."}), 404

    if u.available_fund < p.price:
        return jsonify({"ok": False, "error": "Insufficient Balance"}), 400

    u.available_fund -= p.price
    if u.recharge_balance >= p.price:
        u.recharge_balance -= p.price
    else:
        rem = p.price - u.recharge_balance
        u.recharge_balance = 0
        u.income_balance = max(0, u.income_balance - rem)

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
    t = db.session.get(Task, tid)
    if not t:
        return jsonify({"ok": False, "error": "Task not found."}), 404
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

    db.session.add(RechargeOrder(user_id=u.id, amount=amt, method="Kit Kat QR / UPI", utr=utr, status="Pending"))
    db.session.commit()
    return jsonify({"ok": True, "user": serialize_user(u)})


@app.post("/api/payment-method")
def api_save_payment_method():
    u = current_user()
    if not u:
        return jsonify({"ok": False, "error": "Login required."}), 401
    d = request.get_json(silent=True) or {}
    edit_id = str(d.get("method_id") or "").strip()
    mtype = "bank" if d.get("pay_method") == "bank" else "upi"
    methods = get_user_methods(u)

    if mtype == "upi":
        upi_id = (str(d.get("upi_id") or "")).strip()
        holder = (str(d.get("upi_holder") or "")).strip()
        if not upi_id or "@" not in upi_id:
            return jsonify({"ok": False, "error": "Enter a valid UPI ID."}), 400
        entry = {
            "id": edit_id or f"upi_{random.randint(10000,99999)}",
            "type": "upi",
            "upi_id": upi_id,
            "holder": holder or u.username,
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
            "id": edit_id or f"bank_{random.randint(10000,99999)}",
            "type": "bank",
            "holder": holder or u.username,
            "account": acc,
            "ifsc": ifsc,
            "label": f"Bank · {acc[-4:] if len(acc) >= 4 else acc} ({ifsc})",
            "detail": f"Holder: {holder or u.username} · Acc: {acc}",
            "summary": f"Bank: {acc} / {ifsc} ({holder or u.username})",
        }

    if edit_id:
        methods = [entry if m.get("id") == edit_id else m for m in methods]
    else:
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
    if str(d.get("admin_id") or "").strip() == APP_SETTINGS["ADMIN_ID"] and str(d.get("admin_pass") or "") == APP_SETTINGS["ADMIN_PASS"]:
        session["admin_auth"] = True
        session.modified = True
        return jsonify({"ok": True})
    return jsonify({"ok": False, "error": "Invalid Admin ID or Password."}), 401


@app.get("/api/admin/overview")
def api_admin_overview():
    if not is_admin_logged():
        return jsonify({"ok": False}), 403
    recs = RechargeOrder.query.order_by(RechargeOrder.created_at.desc()).limit(30).all()
    wds = WithdrawOrder.query.order_by(WithdrawOrder.created_at.desc()).limit(30).all()
    users = User.query.order_by(User.created_at.desc()).limit(30).all()
    user_map = {x.id: mask_mobile(x.mobile) for x in users}
    return jsonify({
        "ok": True,
        "recharges": [
            {
                "id": r.id,
                "amount": r.amount,
                "utr": r.utr,
                "status": r.status,
                "user_mobile": user_map.get(r.user_id, str(r.user_id)),
                "at": r.created_at.strftime("%Y-%m-%d %H:%M"),
            }
            for r in recs
        ],
        "withdrawals": [{"id": w.id, "amount": w.amount, "method": w.payout_summary, "status": w.status} for w in wds],
        "users": [{"username": u.username, "mobile": mask_mobile(u.mobile), "available_fund": u.available_fund, "income_balance": u.income_balance} for u in users],
    })


@app.post("/api/admin/recharge/<int:rid>")
def api_admin_decide_recharge(rid):
    if not is_admin_logged():
        return jsonify({"ok": False}), 403
    d = request.get_json(silent=True) or {}
    r = db.session.get(RechargeOrder, rid)
    if not r:
        return jsonify({"ok": False, "error": "Recharge order not found."}), 404
    status = "Approved" if d.get("status") == "Approved" else "Rejected"
    if r.status == "Pending" and status == "Approved":
        u = db.session.get(User, r.user_id)
        if u:
            u.recharge_balance += r.amount
            u.available_fund += r.amount
            if u.invited_by:
                inviter = User.query.filter_by(referral_code=u.invited_by).first()
                cfg = SiteConfig.query.first()
                if inviter:
                    comm = (r.amount * cfg.referral_commission_pct) // 100
                    inviter.income_balance += comm
                    inviter.available_fund += comm
    r.status = status
    db.session.commit()
    return jsonify({"ok": True})


@app.post("/api/admin/withdraw/<int:wid>")
def api_admin_decide_withdraw(wid):
    if not is_admin_logged():
        return jsonify({"ok": False}), 403
    d = request.get_json(silent=True) or {}
    w = db.session.get(WithdrawOrder, wid)
    if not w:
        return jsonify({"ok": False, "error": "Withdrawal order not found."}), 404
    status = "Approved" if d.get("status") == "Approved" else "Rejected"
    if w.status == "Pending" and status == "Rejected":
        u = db.session.get(User, w.user_id)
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
            description=(str(d.get("description") or "Curated edition item.")).strip(),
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
