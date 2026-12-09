import os
import sqlite3
import random
import string
import urllib.parse
from datetime import datetime, timedelta
from functools import wraps
from flask import Flask, request, session, redirect, url_for, render_template_string, jsonify

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "kitkat_rewards_super_secret_key_2026")
DB_PATH = os.environ.get("DB_PATH", "kitkat_rewards.db")

# ==============================================================================
# TOP-LEVEL CONFIGURATION (EDITABLE SETTINGS)
# ==============================================================================
CONFIG = {
    "SITE_NAME": "Kit Kat Rewards",
    "CURRENCY": "₹",
    "MIN_INVESTMENT": 220,
    "SIGNUP_BONUS": 20,
    "ADMIN_PASSWORD": os.environ.get("ADMIN_PASSWORD", "admin123"),
    "UPI_ID": "kitkatrewards@upi",
    "UPI_PAYEE_NAME": "Kit Kat Rewards",
    "RANDOM_POPUP_DELAY_MS": 120000,  # 2 minutes (120,000 ms)
    "BANNERS": [
        "https://ibb.co/Nd1c6KdN",
        "https://ibb.co/DggJRs03",
        "https://ibb.co/3mRr9kRb",
        "https://ibb.co/MkCxWC28",
    ],
    "DEFAULT_PRODUCTS": [
        {
            "id": 1,
            "name": "Kit Kat Starter Vault",
            "image": "https://ibb.co/vCQqPgxp",
            "price": 220,
            "daily_return": 35,
            "days": 15,
            "badge": "Best Product of Today",
            "description": "Entry-level high-yield daily reward plan with instant daily settlement."
        },
        {
            "id": 2,
            "name": "Kit Kat Silver Crisp",
            "image": "https://ibb.co/FLydCTt1",
            "price": 550,
            "daily_return": 90,
            "days": 15,
            "badge": "Most Popular Choice",
            "description": "Balanced growth plan engineered for consistent daily payouts."
        },
        {
            "id": 3,
            "name": "Kit Kat Golden Wafer",
            "image": "https://ibb.co/5XsDdQhs",
            "price": 1200,
            "daily_return": 210,
            "days": 15,
            "badge": "High Yield Pick",
            "description": "Accelerated reward tier with priority withdrawal processing."
        },
        {
            "id": 4,
            "name": "Kit Kat Platinum Reserve",
            "image": "https://ibb.co/6GsDrBP",
            "price": 2500,
            "daily_return": 460,
            "days": 15,
            "badge": "Trending Today",
            "description": "Premium wealth multiplier designed for serious investors."
        },
        {
            "id": 5,
            "name": "Kit Kat Royal Velvet",
            "image": "https://ibb.co/5hW1NQq7",
            "price": 5000,
            "daily_return": 980,
            "days": 15,
            "badge": "VIP Exclusive",
            "description": "Executive reward package with maximum daily profit ratio."
        },
        {
            "id": 6,
            "name": "Kit Kat Diamond Apex",
            "image": "https://ibb.co/9974jTnr",
            "price": 10000,
            "daily_return": 2100,
            "days": 15,
            "badge": "Elite Jackpot Plan",
            "description": "Flagship institutional-grade plan with peak total returns."
        }
    ],
    "DEFAULT_TASKS": [
        {
            "id": 1,
            "title": "Join Telegram Channels",
            "subtitle": "Join 2–3 Telegram channels and earn ₹10.",
            "reward": 10,
            "bot_url": "https://t.me/KitKatRewardsBot?start=task1"
        },
        {
            "id": 2,
            "title": "Submit Gmail Account",
            "subtitle": "Earn ₹10.",
            "reward": 10,
            "bot_url": "https://t.me/KitKatRewardsBot?start=task2"
        },
        {
            "id": 3,
            "title": "Connect Telegram Account",
            "subtitle": "Earn ₹45.",
            "reward": 45,
            "bot_url": "https://t.me/KitKatRewardsBot?start=task3"
        },
        {
            "id": 4,
            "title": "Connect WhatsApp Account",
            "subtitle": "Earn ₹45.",
            "reward": 45,
            "bot_url": "https://t.me/KitKatRewardsBot?start=task4"
        },
        {
            "id": 5,
            "title": "Share Our Website",
            "subtitle": "Forward our website link to a friend and submit a screenshot to earn ₹20.",
            "reward": 20,
            "bot_url": "https://t.me/KitKatRewardsBot?start=task5"
        }
    ]
}

# ==============================================================================
# DATABASE INITIALIZATION & HELPERS
# ==============================================================================
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            balance REAL DEFAULT 0,
            total_earned REAL DEFAULT 0,
            referral_code TEXT UNIQUE,
            created_at TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            image TEXT NOT NULL,
            price REAL NOT NULL,
            daily_return REAL NOT NULL,
            days INTEGER NOT NULL,
            badge TEXT DEFAULT 'Best Product of Today',
            description TEXT DEFAULT ''
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subtitle TEXT NOT NULL,
            reward REAL NOT NULL,
            bot_url TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS gift_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            amount REAL NOT NULL,
            max_uses INTEGER DEFAULT 100,
            used_count INTEGER DEFAULT 0,
            active INTEGER DEFAULT 1
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS redeemed_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            code TEXT NOT NULL,
            redeemed_at TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS investments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            amount REAL NOT NULL,
            daily_return REAL NOT NULL,
            days INTEGER NOT NULL,
            total_return REAL NOT NULL,
            status TEXT DEFAULT 'Active',
            created_at TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            type TEXT NOT NULL,
            amount REAL NOT NULL,
            method TEXT DEFAULT '',
            utr_or_details TEXT DEFAULT '',
            status TEXT DEFAULT 'Pending',
            created_at TEXT
        )
    """)

    # Seed settings
    default_settings = {
        "upi_id": CONFIG["UPI_ID"],
        "upi_name": CONFIG["UPI_PAYEE_NAME"],
        "min_investment": str(CONFIG["MIN_INVESTMENT"]),
        "theme": "purple-dark"
    }
    for k, v in default_settings.items():
        c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))

    # Seed products if empty
    c.execute("SELECT COUNT(*) FROM products")
    if c.fetchone()[0] == 0:
        for p in CONFIG["DEFAULT_PRODUCTS"]:
            c.execute("""
                INSERT INTO products (id, name, image, price, daily_return, days, badge, description)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (p["id"], p["name"], p["image"], p["price"], p["daily_return"], p["days"], p["badge"], p["description"]))

    # Seed tasks if empty (keep exact 5 tasks)
    c.execute("SELECT COUNT(*) FROM tasks")
    if c.fetchone()[0] == 0:
        for t in CONFIG["DEFAULT_TASKS"]:
            c.execute("""
                INSERT INTO tasks (id, title, subtitle, reward, bot_url)
                VALUES (?, ?, ?, ?, ?)
            """, (t["id"], t["title"], t["subtitle"], t["reward"], t["bot_url"]))

    # Seed sample gift codes
    sample_codes = [
        ("KITKAT10", 10, 500),
        ("KITKAT20", 20, 500),
        ("KITKAT45", 45, 500),
        ("WELCOME50", 50, 500)
    ]
    for code, amt, uses in sample_codes:
        c.execute("INSERT OR IGNORE INTO gift_codes (code, amount, max_uses) VALUES (?, ?, ?)", (code, amt, uses))

    conn.commit()
    conn.close()

init_db()

def get_setting(key, default=""):
    conn = get_db()
    row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    conn.close()
    return row["value"] if row else default

def set_setting(key, value):
    conn = get_db()
    conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
    conn.commit()
    conn.close()

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("auth"))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated

# ==============================================================================
# AUTHENTICATION PAGE (BLURRED BACKDROP + PREMIUM GLASSMORPHISM UI)
# ==============================================================================
AUTH_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Kit Kat Rewards — Sign In & Register</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Outfit:wght@600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-dark: #090612;
            --primary: #8b5cf6;
            --primary-glow: rgba(139, 92, 246, 0.45);
            --accent: #ec4899;
            --surface: rgba(20, 15, 36, 0.72);
            --border: rgba(255, 255, 255, 0.12);
            --text: #f8fafc;
            --muted: #94a3b8;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Plus Jakarta Sans', sans-serif;
            background: var(--bg-dark);
            color: var(--text);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
            position: relative;
            overflow-x: hidden;
        }
        /* Blurred Ambient Background Layer */
        .bg-canvas {
            position: fixed;
            inset: 0;
            z-index: 0;
            overflow: hidden;
            background: radial-gradient(circle at 20% 20%, #1e113a 0%, #090612 65%);
        }
        .orb {
            position: absolute;
            border-radius: 50%;
            filter: blur(85px);
            opacity: 0.7;
            animation: floatOrb 12s ease-in-out infinite alternate;
        }
        .orb-1 {
            width: 380px; height: 380px;
            background: linear-gradient(135deg, #7c3aed, #ec4899);
            top: -80px; left: -60px;
        }
        .orb-2 {
            width: 340px; height: 340px;
            background: linear-gradient(135deg, #2563eb, #8b5cf6);
            bottom: -70px; right: -50px;
            animation-delay: -4s;
        }
        .orb-3 {
            width: 240px; height: 240px;
            background: linear-gradient(135deg, #f43f5e, #f59e0b);
            top: 45%; left: 55%;
            opacity: 0.35;
            animation-delay: -8s;
        }
        .backdrop-blur-overlay {
            position: fixed;
            inset: 0;
            backdrop-filter: blur(28px);
            -webkit-backdrop-filter: blur(28px);
            background: rgba(9, 6, 18, 0.45);
            z-index: 1;
        }
        @keyframes floatOrb {
            0% { transform: translate(0, 0) scale(1); }
            100% { transform: translate(35px, 28px) scale(1.12); }
        }
        @keyframes cardEntrance {
            from { opacity: 0; transform: translateY(24px) scale(0.97); }
            to { opacity: 1; transform: translateY(0) scale(1); }
        }

        .auth-wrapper {
            position: relative;
            z-index: 2;
            width: 100%;
            max-width: 440px;
            animation: cardEntrance 0.65s cubic-bezier(0.16, 1, 0.3, 1) forwards;
        }
        .brand-header {
            text-align: center;
            margin-bottom: 26px;
        }
        .brand-badge {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 6px 14px;
            border-radius: 999px;
            background: rgba(139, 92, 246, 0.16);
            border: 1px solid rgba(139, 92, 246, 0.35);
            color: #c4b5fd;
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            margin-bottom: 12px;
        }
        .brand-title {
            font-family: 'Outfit', sans-serif;
            font-size: 34px;
            font-weight: 800;
            letter-spacing: -0.02em;
            background: linear-gradient(135deg, #ffffff 10%, #d8b4fe 55%, #f472b6 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .brand-sub {
            color: var(--muted);
            font-size: 14px;
            margin-top: 6px;
        }

        .glass-card {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 24px;
            padding: 30px;
            box-shadow: 0 25px 60px -15px rgba(0, 0, 0, 0.75), inset 0 1px 0 rgba(255, 255, 255, 0.12);
            backdrop-filter: blur(24px);
            -webkit-backdrop-filter: blur(24px);
        }

        .tab-switcher {
            display: grid;
            grid-template-columns: 1fr 1fr;
            background: rgba(9, 6, 18, 0.65);
            padding: 5px;
            border-radius: 14px;
            border: 1px solid rgba(255, 255, 255, 0.07);
            margin-bottom: 24px;
        }
        .tab-btn {
            border: none;
            background: transparent;
            color: var(--muted);
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-weight: 700;
            font-size: 14px;
            padding: 11px;
            border-radius: 10px;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
        }
        .tab-btn.active {
            background: linear-gradient(135deg, #7c3aed, #a855f7);
            color: #ffffff;
            box-shadow: 0 6px 20px rgba(124, 58, 237, 0.45);
        }

        .alert {
            padding: 12px 14px;
            border-radius: 12px;
            font-size: 13px;
            font-weight: 600;
            margin-bottom: 18px;
            background: rgba(239, 68, 68, 0.14);
            border: 1px solid rgba(239, 68, 68, 0.35);
            color: #fca5a5;
            animation: cardEntrance 0.35s ease;
        }
        .alert.success {
            background: rgba(16, 185, 129, 0.14);
            border-color: rgba(16, 185, 129, 0.35);
            color: #6ee7b7;
        }

        .form-panel {
            display: none;
            animation: fadeSlide 0.35s cubic-bezier(0.16, 1, 0.3, 1);
        }
        .form-panel.active { display: block; }
        @keyframes fadeSlide {
            from { opacity: 0; transform: translateY(8px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .input-group {
            margin-bottom: 16px;
        }
        .input-group label {
            display: block;
            font-size: 12.5px;
            font-weight: 600;
            color: #cbd5e1;
            margin-bottom: 7px;
            letter-spacing: 0.02em;
        }
        .input-wrap {
            position: relative;
        }
        .input-wrap input {
            width: 100%;
            padding: 13px 16px;
            border-radius: 13px;
            border: 1px solid rgba(255, 255, 255, 0.12);
            background: rgba(10, 8, 20, 0.72);
            color: #ffffff;
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 14.5px;
            transition: all 0.25s ease;
            outline: none;
        }
        .input-wrap input::placeholder { color: #64748b; }
        .input-wrap input:focus {
            border-color: #a855f7;
            box-shadow: 0 0 0 4px rgba(168, 85, 247, 0.18);
            background: rgba(15, 11, 30, 0.92);
        }

        .submit-btn {
            width: 100%;
            margin-top: 8px;
            padding: 14px;
            border: none;
            border-radius: 14px;
            background: linear-gradient(135deg, #7c3aed 0%, #c026d3 100%);
            color: #ffffff;
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 15px;
            font-weight: 700;
            letter-spacing: 0.02em;
            cursor: pointer;
            box-shadow: 0 10px 28px -6px rgba(168, 85, 247, 0.6);
            transition: transform 0.2s ease, box-shadow 0.2s ease, filter 0.2s ease;
        }
        .submit-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 14px 32px -4px rgba(192, 38, 211, 0.7);
            filter: brightness(1.06);
        }
        .submit-btn:active { transform: translateY(0); }

        .bonus-note {
            margin-top: 18px;
            padding: 11px 14px;
            border-radius: 12px;
            background: rgba(255, 255, 255, 0.04);
            border: 1px dashed rgba(255, 255, 255, 0.14);
            text-align: center;
            font-size: 12.5px;
            color: #cbd5e1;
        }
        .bonus-note span {
            color: #f472b6;
            font-weight: 700;
        }
    </style>
</head>
<body>
    <div class="bg-canvas">
        <div class="orb orb-1"></div>
        <div class="orb orb-2"></div>
        <div class="orb orb-3"></div>
    </div>
    <div class="backdrop-blur-overlay"></div>

    <div class="auth-wrapper">
        <div class="brand-header">
            <div class="brand-badge">✦ Official Rewards Portal</div>
            <h1 class="brand-title">Kit Kat Rewards</h1>
            <p class="brand-sub">Smart daily returns, instant tasks &amp; seamless payouts</p>
        </div>

        <div class="glass-card">
            <div class="tab-switcher">
                <button type="button" class="tab-btn active" id="tab-login" onclick="switchTab('login')">Sign In</button>
                <button type="button" class="tab-btn" id="tab-register" onclick="switchTab('register')">Create Account</button>
            </div>

            {% if error %}
            <div class="alert">{{ error }}</div>
            {% endif %}
            {% if success %}
            <div class="alert success">{{ success }}</div>
            {% endif %}

            <!-- Login Form -->
            <form method="POST" action="/auth" class="form-panel active" id="panel-login">
                <input type="hidden" name="action" value="login">
                <div class="input-group">
                    <label>Mobile Number</label>
                    <div class="input-wrap">
                        <input type="tel" name="phone" placeholder="Enter 10-digit mobile number" required>
                    </div>
                </div>
                <div class="input-group">
                    <label>Password</label>
                    <div class="input-wrap">
                        <input type="password" name="password" placeholder="Enter your password" required>
                    </div>
                </div>
                <button type="submit" class="submit-btn">Access Dashboard →</button>
            </form>

            <!-- Register Form -->
            <form method="POST" action="/auth" class="form-panel" id="panel-register">
                <input type="hidden" name="action" value="register">
                <div class="input-group">
                    <label>Full Name</label>
                    <div class="input-wrap">
                        <input type="text" name="name" placeholder="Enter your full name" required>
                    </div>
                </div>
                <div class="input-group">
                    <label>Mobile Number</label>
                    <div class="input-wrap">
                        <input type="tel" name="phone" placeholder="Enter 10-digit mobile number" required>
                    </div>
                </div>
                <div class="input-group">
                    <label>Create Password</label>
                    <div class="input-wrap">
                        <input type="password" name="password" placeholder="Choose a strong password" required>
                    </div>
                </div>
                <button type="submit" class="submit-btn">Create Free Account →</button>
                <div class="bonus-note">Instant <span>₹{{ signup_bonus }} Welcome Bonus</span> credited on registration</div>
            </form>
        </div>
    </div>

    <script>
        function switchTab(mode) {
            document.getElementById('tab-login').classList.toggle('active', mode === 'login');
            document.getElementById('tab-register').classList.toggle('active', mode === 'register');
            document.getElementById('panel-login').classList.toggle('active', mode === 'login');
            document.getElementById('panel-register').classList.toggle('active', mode === 'register');
        }
    </script>
</body>
</html>
"""

# ==============================================================================
# MAIN USER APPLICATION (PREMIUM UI, CONSISTENT IMAGES, TASKS, POPUPS, QR)
# ==============================================================================
MAIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Kit Kat Rewards — Premium Investment &amp; Task Platform</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Outfit:wght@600;700;800;900&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #080610;
            --surface: #120e22;
            --surface-elevated: #1a1432;
            --border: rgba(255, 255, 255, 0.09);
            --primary: #8b5cf6;
            --primary-dark: #6d28d9;
            --accent: #ec4899;
            --red-cta: #ef4444;
            --red-cta-hover: #dc2626;
            --green: #10b981;
            --gold: #f59e0b;
            --text: #f8fafc;
            --muted: #94a3b8;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        html { scroll-behavior: smooth; }
        body {
            font-family: 'Plus Jakarta Sans', sans-serif;
            background: var(--bg);
            color: var(--text);
            min-height: 100vh;
            padding-bottom: 92px;
            overflow-x: hidden;
        }

        /* Animations */
        @keyframes fadeUp {
            from { opacity: 0; transform: translateY(18px); }
            to { opacity: 1; transform: translateY(0); }
        }
        @keyframes popIn {
            from { opacity: 0; transform: scale(0.92) translateY(14px); }
            to { opacity: 1; transform: scale(1) translateY(0); }
        }
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
        @keyframes pulseGlow {
            0%, 100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.45); }
            50% { box-shadow: 0 0 0 10px rgba(239, 68, 68, 0); }
        }

        .container {
            max-width: 1120px;
            margin: 0 auto;
            padding: 0 18px;
        }

        /* Top Header & Prominent Homepage Heading */
        .top-header {
            background: linear-gradient(180deg, rgba(24, 17, 48, 0.96) 0%, rgba(8, 6, 16, 0.9) 100%);
            border-bottom: 1px solid var(--border);
            padding: 20px 0 18px;
            position: sticky;
            top: 0;
            z-index: 40;
            backdrop-filter: blur(18px);
        }
        .header-inner {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 14px;
            flex-wrap: wrap;
        }
        .site-main-heading {
            font-family: 'Outfit', sans-serif;
            font-size: clamp(28px, 4.5vw, 40px);
            font-weight: 900;
            letter-spacing: -0.03em;
            line-height: 1.05;
            background: linear-gradient(135deg, #ffffff 15%, #c4b5fd 55%, #f472b6 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .site-tagline {
            font-size: 12.5px;
            color: var(--muted);
            font-weight: 500;
            margin-top: 3px;
        }
        .wallet-pill {
            display: flex;
            align-items: center;
            gap: 12px;
            background: var(--surface-elevated);
            border: 1px solid rgba(139, 92, 246, 0.35);
            padding: 10px 16px;
            border-radius: 16px;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
        }
        .wallet-label {
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: var(--muted);
            font-weight: 700;
        }
        .wallet-amount {
            font-family: 'Outfit', sans-serif;
            font-size: 20px;
            font-weight: 800;
            color: #34d399;
        }
        .btn-mini {
            padding: 8px 14px;
            border-radius: 11px;
            border: none;
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 12.5px;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.25s ease;
        }
        .btn-deposit {
            background: linear-gradient(135deg, #8b5cf6, #ec4899);
            color: #fff;
        }
        .btn-deposit:hover { transform: translateY(-1px); filter: brightness(1.08); }

        /* Section Views */
        .view-section {
            display: none;
            padding-top: 24px;
            animation: fadeUp 0.45s cubic-bezier(0.16, 1, 0.3, 1);
        }
        .view-section.active { display: block; }

        /* =====================================================================
           BANNER CAROUSEL — FIXED PROPORTIONS, NO STRETCHING, SHRINKING, OR CROPPING
           ===================================================================== */
        .banner-showcase {
            position: relative;
            width: 100%;
            max-width: 820px;
            margin: 0 auto 28px;
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 22px;
            padding: 14px;
            box-shadow: 0 20px 45px rgba(0, 0, 0, 0.45);
        }
        .banner-viewport {
            width: 100%;
            height: 240px;
            display: flex;
            align-items: center;
            justify-content: center;
            background: #0d0a1a;
            border-radius: 14px;
            overflow: hidden;
            position: relative;
        }
        .banner-slide {
            display: none;
            width: 100%;
            height: 100%;
            align-items: center;
            justify-content: center;
            animation: fadeUp 0.45s ease;
        }
        .banner-slide.active { display: flex; }
        .banner-slide img {
            max-width: 100%;
            max-height: 100%;
            width: auto;
            height: auto;
            object-fit: contain;
            border-radius: 10px;
        }
        .banner-dots {
            display: flex;
            justify-content: center;
            gap: 8px;
            margin-top: 12px;
        }
        .banner-dot {
            width: 9px;
            height: 9px;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.22);
            border: none;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        .banner-dot.active {
            width: 26px;
            background: linear-gradient(90deg, #8b5cf6, #ec4899);
        }

        /* Quick Action Strip */
        .quick-strip {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 12px;
            margin-bottom: 30px;
        }
        .quick-card {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 14px 10px;
            text-align: center;
            cursor: pointer;
            transition: all 0.28s cubic-bezier(0.16, 1, 0.3, 1);
        }
        .quick-card:hover {
            transform: translateY(-3px);
            border-color: rgba(139, 92, 246, 0.45);
            background: var(--surface-elevated);
        }
        .quick-icon {
            font-size: 22px;
            margin-bottom: 6px;
        }
        .quick-title {
            font-size: 13px;
            font-weight: 700;
            color: #e2e8f0;
        }

        /* Section Headings */
        .section-head {
            display: flex;
            align-items: flex-end;
            justify-content: space-between;
            margin-bottom: 20px;
            gap: 12px;
            flex-wrap: wrap;
        }
        .section-head h2 {
            font-family: 'Outfit', sans-serif;
            font-size: 24px;
            font-weight: 800;
            letter-spacing: -0.02em;
        }
        .min-badge {
            padding: 6px 13px;
            border-radius: 999px;
            background: rgba(245, 158, 11, 0.14);
            border: 1px solid rgba(245, 158, 11, 0.35);
            color: #fbbf24;
            font-size: 12.5px;
            font-weight: 700;
        }

        /* =====================================================================
           PRODUCT CARDS — LARGE, ATTRACTIVE LAYOUT & FIXED CONSISTENT IMAGES
           ===================================================================== */
        .products-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
            gap: 22px;
        }
        .product-card {
            background: linear-gradient(180deg, var(--surface-elevated) 0%, var(--surface) 100%);
            border: 1px solid var(--border);
            border-radius: 24px;
            padding: 20px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 18px 40px rgba(0, 0, 0, 0.38);
            transition: transform 0.32s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.32s ease, box-shadow 0.32s ease;
        }
        .product-card:hover {
            transform: translateY(-6px);
            border-color: rgba(139, 92, 246, 0.5);
            box-shadow: 0 24px 50px rgba(139, 92, 246, 0.18);
        }
        .product-img-frame {
            width: 100%;
            height: 220px;
            background: #0c0918;
            border: 1px solid rgba(255, 255, 255, 0.06);
            border-radius: 16px;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 12px;
            margin-bottom: 18px;
            position: relative;
        }
        .product-img-frame img {
            max-width: 100%;
            max-height: 100%;
            width: auto;
            height: auto;
            object-fit: contain;
            border-radius: 10px;
            transition: transform 0.35s ease;
        }
        .product-card:hover .product-img-frame img {
            transform: scale(1.03);
        }
        .product-tag {
            position: absolute;
            top: 10px;
            left: 10px;
            background: rgba(139, 92, 246, 0.92);
            color: #fff;
            font-size: 11px;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 999px;
            letter-spacing: 0.03em;
        }
        .product-title {
            font-family: 'Outfit', sans-serif;
            font-size: 21px;
            font-weight: 800;
            margin-bottom: 6px;
            color: #ffffff;
        }
        .product-desc {
            font-size: 13px;
            color: var(--muted);
            line-height: 1.5;
            margin-bottom: 16px;
        }
        .metrics-box {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 10px;
            background: rgba(8, 6, 16, 0.65);
            border: 1px solid rgba(255, 255, 255, 0.07);
            border-radius: 16px;
            padding: 14px 10px;
            margin-bottom: 18px;
            text-align: center;
        }
        .metric-label {
            font-size: 11px;
            color: var(--muted);
            font-weight: 600;
            margin-bottom: 4px;
        }
        .metric-val {
            font-family: 'Outfit', sans-serif;
            font-size: 17px;
            font-weight: 800;
            color: #fff;
        }
        .metric-val.green { color: #34d399; }
        .metric-val.gold { color: #fbbf24; }

        .btn-invest-red {
            width: 100%;
            padding: 14px 18px;
            border: none;
            border-radius: 14px;
            background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
            color: #ffffff;
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 15px;
            font-weight: 800;
            letter-spacing: 0.02em;
            cursor: pointer;
            box-shadow: 0 10px 24px -6px rgba(239, 68, 68, 0.55);
            transition: all 0.25s ease;
        }
        .btn-invest-red:hover {
            background: linear-gradient(135deg, #f87171 0%, #ef4444 100%);
            transform: translateY(-2px);
            box-shadow: 0 14px 28px -4px rgba(239, 68, 68, 0.7);
        }

        /* =====================================================================
           TASKS SECTION & DEDICATED TASK VIEW
           ===================================================================== */
        .tasks-list {
            display: grid;
            gap: 16px;
        }
        .task-card {
            background: var(--surface-elevated);
            border: 1px solid var(--border);
            border-radius: 20px;
            padding: 20px 22px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 16px;
            flex-wrap: wrap;
            transition: all 0.28s ease;
        }
        .task-card:hover {
            border-color: rgba(139, 92, 246, 0.45);
            transform: translateX(4px);
        }
        .task-info h3 {
            font-family: 'Outfit', sans-serif;
            font-size: 19px;
            font-weight: 800;
            color: #fff;
            margin-bottom: 4px;
        }
        .task-info p {
            font-size: 13.5px;
            color: var(--muted);
        }
        .task-right {
            display: flex;
            align-items: center;
            gap: 14px;
        }
        .reward-chip {
            padding: 8px 14px;
            border-radius: 12px;
            background: rgba(16, 185, 129, 0.14);
            border: 1px solid rgba(16, 185, 129, 0.35);
            color: #34d399;
            font-family: 'Outfit', sans-serif;
            font-size: 17px;
            font-weight: 800;
        }
        .btn-view-task {
            padding: 11px 18px;
            border-radius: 12px;
            border: none;
            background: linear-gradient(135deg, #7c3aed, #a855f7);
            color: #fff;
            font-weight: 700;
            font-size: 13.5px;
            cursor: pointer;
            transition: all 0.25s ease;
        }
        .btn-view-task:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(124, 58, 237, 0.45);
        }

        /* Dedicated Single Task View */
        .task-detail-box {
            background: linear-gradient(180deg, var(--surface-elevated), var(--surface));
            border: 1px solid rgba(139, 92, 246, 0.35);
            border-radius: 26px;
            padding: 36px 26px;
            text-align: center;
            max-width: 640px;
            margin: 10px auto;
            box-shadow: 0 24px 60px rgba(0, 0, 0, 0.5);
            animation: popIn 0.35s ease;
        }
        .task-detail-instruction {
            font-family: 'Outfit', sans-serif;
            font-size: clamp(24px, 4vw, 32px);
            font-weight: 800;
            color: #ffffff;
            margin: 22px 0 26px;
            line-height: 1.25;
        }
        .btn-complete-task {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
            padding: 16px 34px;
            border-radius: 16px;
            border: none;
            background: linear-gradient(135deg, #10b981 0%, #059669 100%);
            color: #ffffff;
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 16px;
            font-weight: 800;
            text-decoration: none;
            cursor: pointer;
            box-shadow: 0 12px 28px -6px rgba(16, 185, 129, 0.55);
            transition: all 0.25s ease;
        }
        .btn-complete-task:hover {
            transform: translateY(-2px);
            filter: brightness(1.07);
        }
        .gift-hint-card {
            margin-top: 26px;
            padding: 16px;
            border-radius: 16px;
            background: rgba(255, 255, 255, 0.04);
            border: 1px solid rgba(255, 255, 255, 0.08);
            font-size: 13.5px;
            color: #cbd5e1;
            line-height: 1.6;
        }

        /* =====================================================================
           GIFT CODE & WALLET / QR CODE GENERATOR SECTION
           ===================================================================== */
        .panel-card {
            background: var(--surface-elevated);
            border: 1px solid var(--border);
            border-radius: 22px;
            padding: 24px;
            margin-bottom: 20px;
        }
        .form-row {
            display: flex;
            gap: 12px;
            flex-wrap: wrap;
        }
        .text-input {
            flex: 1;
            min-width: 200px;
            padding: 13px 16px;
            border-radius: 13px;
            border: 1px solid rgba(255, 255, 255, 0.14);
            background: rgba(8, 6, 16, 0.8);
            color: #fff;
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 14.5px;
            outline: none;
        }
        .text-input:focus { border-color: #8b5cf6; }

        /* Payment Apps Grid */
        .upi-apps-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
            gap: 12px;
            margin: 16px 0 20px;
        }
        .upi-app-card {
            background: rgba(8, 6, 16, 0.72);
            border: 1.5px solid rgba(255, 255, 255, 0.1);
            border-radius: 16px;
            padding: 14px 10px;
            text-align: center;
            cursor: pointer;
            transition: all 0.25s ease;
        }
        .upi-app-card.selected, .upi-app-card:hover {
            border-color: #a855f7;
            background: rgba(139, 92, 246, 0.14);
            transform: translateY(-2px);
        }
        .app-logo-badge {
            width: 46px;
            height: 46px;
            border-radius: 14px;
            margin: 0 auto 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 900;
            font-size: 15px;
            box-shadow: 0 6px 16px rgba(0, 0, 0, 0.35);
        }
        .logo-gpay { background: #ffffff; color: #1f2937; }
        .logo-phonepe { background: #5f259f; color: #ffffff; }
        .logo-paytm { background: #00baf2; color: #002970; }
        .logo-bhim { background: #f97316; color: #ffffff; }

        .qr-stage {
            margin-top: 20px;
            padding: 24px;
            border-radius: 18px;
            background: rgba(8, 6, 16, 0.8);
            border: 1px dashed rgba(139, 92, 246, 0.4);
            text-align: center;
            display: none;
        }
        .qr-loader {
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 12px;
            padding: 20px 0;
        }
        .spinner {
            width: 44px;
            height: 44px;
            border: 4px solid rgba(139, 92, 246, 0.25);
            border-top-color: #a855f7;
            border-radius: 50%;
            animation: spin 0.85s linear infinite;
        }
        .qr-result-box img {
            width: 210px;
            height: 210px;
            background: #fff;
            padding: 12px;
            border-radius: 16px;
            margin: 12px auto;
            display: block;
        }

        /* =====================================================================
           MODALS / POPUPS (INVEST NOW POPUP & 2-MINUTE RANDOM PRODUCT POPUP)
           ===================================================================== */
        .modal-backdrop {
            position: fixed;
            inset: 0;
            background: rgba(5, 4, 12, 0.78);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            z-index: 100;
            display: none;
            align-items: center;
            justify-content: center;
            padding: 18px;
        }
        .modal-backdrop.open { display: flex; }
        .modal-card {
            position: relative;
            width: 100%;
            max-width: 440px;
            background: linear-gradient(180deg, #1e1738 0%, #110d21 100%);
            border: 1px solid rgba(168, 85, 247, 0.4);
            border-radius: 26px;
            padding: 26px;
            box-shadow: 0 30px 70px rgba(0, 0, 0, 0.8);
            animation: popIn 0.35s cubic-bezier(0.16, 1, 0.3, 1);
            text-align: center;
        }
        .modal-close-x {
            position: absolute;
            top: 16px;
            right: 16px;
            width: 36px;
            height: 36px;
            border-radius: 50%;
            border: 1px solid rgba(255, 255, 255, 0.15);
            background: rgba(255, 255, 255, 0.08);
            color: #fff;
            font-size: 18px;
            font-weight: 700;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.2s ease;
        }
        .modal-close-x:hover {
            background: #ef4444;
            border-color: #ef4444;
            transform: rotate(90deg);
        }
        .promo-pill {
            display: inline-block;
            padding: 6px 14px;
            border-radius: 999px;
            background: linear-gradient(135deg, #f59e0b, #ef4444);
            color: #fff;
            font-size: 12px;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 12px;
        }
        .modal-img-wrap {
            width: 100%;
            height: 190px;
            background: #0b0816;
            border-radius: 16px;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 10px;
            margin: 14px 0;
        }
        .modal-img-wrap img {
            max-width: 100%;
            max-height: 100%;
            width: auto;
            height: auto;
            object-fit: contain;
            border-radius: 10px;
        }

        /* Bottom Navigation */
        .bottom-nav {
            position: fixed;
            bottom: 0;
            left: 0;
            right: 0;
            background: rgba(14, 10, 28, 0.94);
            backdrop-filter: blur(18px);
            border-top: 1px solid var(--border);
            display: grid;
            grid-template-columns: repeat(5, 1fr);
            padding: 10px 6px;
            z-index: 50;
        }
        .nav-item {
            background: none;
            border: none;
            color: var(--muted);
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 11.5px;
            font-weight: 700;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 4px;
            cursor: pointer;
            transition: color 0.2s ease;
        }
        .nav-item.active { color: #c084fc; }
        .nav-item span.ico { font-size: 19px; }

        /* Toast Notification */
        .toast {
            position: fixed;
            top: 86px;
            right: 20px;
            background: #1e1b38;
            border: 1px solid #8b5cf6;
            color: #fff;
            padding: 13px 18px;
            border-radius: 14px;
            font-size: 13.5px;
            font-weight: 600;
            box-shadow: 0 14px 34px rgba(0, 0, 0, 0.55);
            z-index: 200;
            display: none;
            animation: popIn 0.3s ease;
        }

        @media (max-width: 640px) {
            .banner-viewport { height: 185px; }
            .quick-strip { grid-template-columns: repeat(2, 1fr); }
            .products-grid { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>
    <div id="toast" class="toast"></div>

    <!-- Top Header with Large "Kit Kat Rewards" Heading -->
    <header class="top-header">
        <div class="container header-inner">
            <div>
                <h1 class="site-main-heading">Kit Kat Rewards</h1>
                <p class="site-tagline">Welcome back, {{ user['name'] }} • Verified Member</p>
            </div>
            <div class="wallet-pill">
                <div>
                    <div class="wallet-label">Available Balance</div>
                    <div class="wallet-amount" id="header-balance">₹{{ "%.2f"|format(user['balance']) }}</div>
                </div>
                <button class="btn-mini btn-deposit" onclick="switchView('wallet')">+ Add Funds</button>
            </div>
        </div>
    </header>

    <main class="container">
        <!-- ==================== 1. HOME VIEW ==================== -->
        <section id="view-home" class="view-section active">
            <!-- Fixed-Proportion Banner Slider -->
            <div class="banner-showcase">
                <div class="banner-viewport">
                    {% for b in banners %}
                    <div class="banner-slide {% if loop.first %}active{% endif %}">
                        <img src="{{ b }}" alt="Kit Kat Rewards Banner {{ loop.index }}" loading="lazy">
                    </div>
                    {% endfor %}
                </div>
                <div class="banner-dots">
                    {% for b in banners %}
                    <button class="banner-dot {% if loop.first %}active{% endif %}" onclick="goBanner({{ loop.index0 }})"></button>
                    {% endfor %}
                </div>
            </div>

            <!-- Quick Navigation Strip -->
            <div class="quick-strip">
                <div class="quick-card" onclick="switchView('tasks')">
                    <div class="quick-icon">🎯</div>
                    <div class="quick-title">Daily Tasks</div>
                </div>
                <div class="quick-card" onclick="switchView('gift')">
                    <div class="quick-icon">🎁</div>
                    <div class="quick-title">Gift Code</div>
                </div>
                <div class="quick-card" onclick="switchView('wallet')">
                    <div class="quick-icon">💳</div>
                    <div class="quick-title">Add Cash / QR</div>
                </div>
                <div class="quick-card" onclick="switchView('portfolio')">
                    <div class="quick-icon">📈</div>
                    <div class="quick-title">My Plans</div>
                </div>
            </div>

            <!-- Products Grid -->
            <div class="section-head">
                <h2>Featured Investment Plans</h2>
                <div class="min-badge">Minimum Investment: ₹{{ min_investment }}</div>
            </div>

            <div class="products-grid">
                {% for p in products %}
                {% set total_ret = p['daily_return'] * p['days'] %}
                <div class="product-card">
                    <div>
                        <div class="product-img-frame">
                            <span class="product-tag">{{ p['badge'] }}</span>
                            <img src="{{ p['image'] }}" alt="{{ p['name'] }}" loading="lazy">
                        </div>
                        <h3 class="product-title">{{ p['name'] }}</h3>
                        <p class="product-desc">{{ p['description'] }}</p>

                        <div class="metrics-box">
                            <div>
                                <div class="metric-label">Investment</div>
                                <div class="metric-val">₹{{ p['price']|int }}</div>
                            </div>
                            <div>
                                <div class="metric-label">Daily Return</div>
                                <div class="metric-val green">₹{{ p['daily_return']|int }}</div>
                            </div>
                            <div>
                                <div class="metric-label">Total Return</div>
                                <div class="metric-val gold">₹{{ total_ret|int }}</div>
                            </div>
                        </div>
                    </div>

                    <button class="btn-invest-red"
                        onclick='openProductModal({{ p|tojson }})'>
                        Invest Now
                    </button>
                </div>
                {% endfor %}
            </div>
        </section>

        <!-- ==================== 2. TASKS LIST VIEW ==================== -->
        <section id="view-tasks" class="view-section">
            <div class="section-head">
                <h2>Reward Tasks</h2>
                <div class="min-badge">Complete &amp; Redeem via Gift Code</div>
            </div>

            <div class="tasks-list">
                {% for t in tasks %}
                <div class="task-card">
                    <div class="task-info">
                        <h3>{{ loop.index }}. {{ t['title'] }}</h3>
                        <p>{{ t['subtitle'] }}</p>
                    </div>
                    <div class="task-right">
                        <div class="reward-chip">₹{{ t['reward']|int }}</div>
                        <button class="btn-view-task" onclick='openTaskDetail({{ t|tojson }})'>View Task</button>
                    </div>
                </div>
                {% endfor %}
            </div>
        </section>

        <!-- ==================== 2B. DEDICATED TASK DETAIL VIEW ==================== -->
        <section id="view-task-detail" class="view-section">
            <button class="btn-mini" style="background: rgba(255,255,255,0.1); color:#fff; margin-bottom:14px;" onclick="switchView('tasks')">← Back to All Tasks</button>
            <div class="task-detail-box">
                <span class="promo-pill" id="td-badge">Earn ₹10 Reward</span>
                <h2 id="td-title" style="font-family:'Outfit',sans-serif; font-size:26px; margin-top:6px;">Task Title</h2>
                <p id="td-subtitle" style="color:var(--muted); margin-top:6px; font-size:14px;">Task description</p>

                <div class="task-detail-instruction">
                    Click on the Complete Task button.
                </div>

                <a id="td-bot-link" href="#" target="_blank" rel="noopener noreferrer" class="btn-complete-task">
                    Complete Task ↗
                </a>

                <div class="gift-hint-card">
                    After clicking <strong>Complete Task</strong>, our Telegram bot will provide you with a unique reward code.<br>
                    Copy that code and enter it in the <strong>Gift Code</strong> section to credit your wallet immediately.
                    <div style="margin-top:12px;">
                        <button class="btn-view-task" onclick="switchView('gift')">Go to Gift Code Section →</button>
                    </div>
                </div>
            </div>
        </section>

        <!-- ==================== 3. GIFT CODE SECTION ==================== -->
        <section id="view-gift" class="view-section">
            <div class="section-head">
                <h2>Redeem Gift Code</h2>
                <div class="min-badge">Instant Wallet Credit</div>
            </div>
            <div class="panel-card">
                <p style="color:var(--muted); font-size:14px; margin-bottom:16px;">
                    Enter the reward code received from our Telegram bot after completing a task.
                </p>
                <div class="form-row">
                    <input type="text" id="gift-code-input" class="text-input" placeholder="Enter Gift Code (e.g., KITKAT45)" style="text-transform:uppercase;">
                    <button class="btn-view-task" style="padding:13px 26px;" onclick="redeemGiftCode()">Claim Reward</button>
                </div>
            </div>
        </section>

        <!-- ==================== 4. WALLET / QR CODE PAYMENT SECTION ==================== -->
        <section id="view-wallet" class="view-section">
            <div class="section-head">
                <h2>Deposit &amp; Withdraw</h2>
                <div class="min-badge">UPI ID: {{ upi_id }}</div>
            </div>

            <div class="panel-card">
                <h3 style="font-family:'Outfit',sans-serif; font-size:20px; margin-bottom:6px;">Add Balance via UPI QR</h3>
                <p style="color:var(--muted); font-size:13.5px;">Select your preferred payment app, enter amount (minimum ₹{{ min_investment }}), and generate your QR code.</p>

                <div class="upi-apps-grid">
                    <div class="upi-app-card selected" onclick="selectUpiApp(this, 'Google Pay')">
                        <div class="app-logo-badge logo-gpay">G Pay</div>
                        <div style="font-size:13px; font-weight:700;">Google Pay</div>
                    </div>
                    <div class="upi-app-card" onclick="selectUpiApp(this, 'PhonePe')">
                        <div class="app-logo-badge logo-phonepe">Pe</div>
                        <div style="font-size:13px; font-weight:700;">PhonePe</div>
                    </div>
                    <div class="upi-app-card" onclick="selectUpiApp(this, 'Paytm')">
                        <div class="app-logo-badge logo-paytm">Paytm</div>
                        <div style="font-size:13px; font-weight:700;">Paytm</div>
                    </div>
                    <div class="upi-app-card" onclick="selectUpiApp(this, 'BHIM UPI')">
                        <div class="app-logo-badge logo-bhim">BHIM</div>
                        <div style="font-size:13px; font-weight:700;">BHIM UPI</div>
                    </div>
                </div>

                <div class="form-row">
                    <input type="number" id="deposit-amount" class="text-input" min="{{ min_investment }}" value="{{ min_investment }}" placeholder="Enter Amount (Min ₹{{ min_investment }})">
                    <button class="btn-view-task" style="padding:13px 24px;" onclick="generatePaymentQR()">Generate QR Code</button>
                </div>

                <div class="qr-stage" id="qr-stage">
                    <div class="qr-loader" id="qr-loader">
                        <div class="spinner"></div>
                        <div style="font-weight:700; font-size:15px; color:#c4b5fd;">Generating QR...</div>
                    </div>
                    <div class="qr-result-box" id="qr-result" style="display:none;">
                        <div style="font-size:13px; color:#94a3b8;">Scan with <strong id="qr-app-label" style="color:#fff;">Google Pay</strong> to pay <strong id="qr-amt-label" style="color:#34d399;">₹220</strong></div>
                        <img id="qr-image" src="" alt="UPI Payment QR Code">
                        <div style="font-size:12.5px; color:#cbd5e1; margin-bottom:14px;">UPI ID: <strong>{{ upi_id }}</strong></div>
                        <div class="form-row" style="max-width:420px; margin:0 auto;">
                            <input type="text" id="utr-input" class="text-input" placeholder="Enter 12-digit UTR / Ref Number">
                            <button class="btn-complete-task" style="padding:12px 20px; font-size:14px;" onclick="submitDepositUTR()">Submit Payment</button>
                        </div>
                    </div>
                </div>
            </div>

            <div class="panel-card">
                <h3 style="font-family:'Outfit',sans-serif; font-size:20px; margin-bottom:12px;">Withdraw Earnings</h3>
                <div class="form-row">
                    <input type="number" id="withdraw-amount" class="text-input" placeholder="Amount (Min ₹200)">
                    <input type="text" id="withdraw-upi" class="text-input" placeholder="Your UPI ID (e.g. name@oksbi)">
                    <button class="btn-invest-red" style="width:auto; padding:13px 24px;" onclick="submitWithdrawal()">Withdraw</button>
                </div>
            </div>
        </section>

        <!-- ==================== 5. PORTFOLIO / MY PLANS VIEW ==================== -->
        <section id="view-portfolio" class="view-section">
            <div class="section-head">
                <h2>My Active Plans &amp; History</h2>
                <a href="/logout" class="btn-mini" style="background:rgba(239,68,68,0.18); color:#fca5a5; text-decoration:none;">Sign Out</a>
            </div>
            <div class="panel-card">
                <h3 style="font-family:'Outfit',sans-serif; font-size:18px; margin-bottom:14px;">Active Investments</h3>
                {% if investments %}
                    {% for inv in investments %}
                    <div style="padding:14px; border-radius:14px; background:rgba(8,6,16,0.65); border:1px solid var(--border); margin-bottom:10px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
                        <div>
                            <div style="font-weight:800; font-size:16px;">{{ inv['product_name'] }}</div>
                            <div style="font-size:12.5px; color:var(--muted);">Invested: ₹{{ inv['amount']|int }} • Daily: ₹{{ inv['daily_return']|int }} • Total: ₹{{ inv['total_return']|int }}</div>
                        </div>
                        <span style="padding:5px 12px; border-radius:999px; background:rgba(16,185,129,0.16); color:#34d399; font-size:12px; font-weight:700;">{{ inv['status'] }}</span>
                    </div>
                    {% endfor %}
                {% else %}
                    <p style="color:var(--muted); font-size:14px;">No active plans yet. Select any plan from ₹{{ min_investment }} on the Home tab to start earning daily returns.</p>
                {% endif %}
            </div>
        </section>
    </main>

    <!-- ==================== PRODUCT POPUP MODAL (INVEST NOW & 2-MIN RANDOM POPUP) ==================== -->
    <div class="modal-backdrop" id="product-modal">
        <div class="modal-card">
            <button class="modal-close-x" onclick="closeProductModal()" aria-label="Close popup">✕</button>
            <div class="promo-pill" id="modal-promo-heading">Best Product of Today</div>
            <h3 id="modal-product-name" style="font-family:'Outfit',sans-serif; font-size:24px; font-weight:800;">Product Name</h3>

            <div class="modal-img-wrap">
                <img id="modal-product-img" src="" alt="Featured Product">
            </div>

            <div class="metrics-box">
                <div>
                    <div class="metric-label">Investment</div>
                    <div class="metric-val" id="modal-price">₹220</div>
                </div>
                <div>
                    <div class="metric-label">Daily Return</div>
                    <div class="metric-val green" id="modal-daily">₹35</div>
                </div>
                <div>
                    <div class="metric-label">Total Return</div>
                    <div class="metric-val gold" id="modal-total">₹525</div>
                </div>
            </div>

            <button class="btn-invest-red" id="modal-confirm-btn" onclick="confirmInvestment()">Confirm &amp; Invest Now</button>
        </div>
    </div>

    <!-- Bottom Navigation -->
    <nav class="bottom-nav">
        <button class="nav-item active" id="nav-home" onclick="switchView('home')"><span class="ico">🏠</span>Home</button>
        <button class="nav-item" id="nav-tasks" onclick="switchView('tasks')"><span class="ico">🎯</span>Tasks</button>
        <button class="nav-item" id="nav-gift" onclick="switchView('gift')"><span class="ico">🎁</span>Gift Code</button>
        <button class="nav-item" id="nav-wallet" onclick="switchView('wallet')"><span class="ico">💳</span>Wallet</button>
        <button class="nav-item" id="nav-portfolio" onclick="switchView('portfolio')"><span class="ico">👤</span>Account</button>
    </nav>

    <script>
        const ALL_PRODUCTS = {{ products|tojson }};
        const MIN_INVESTMENT = {{ min_investment }};
        const UPI_ID = "{{ upi_id }}";
        const UPI_NAME = "{{ upi_name }}";
        let selectedProduct = null;
        let selectedApp = "Google Pay";

        function showToast(msg) {
            const t = document.getElementById('toast');
            t.textContent = msg;
            t.style.display = 'block';
            setTimeout(() => { t.style.display = 'none'; }, 3500);
        }

        function switchView(viewName) {
            document.querySelectorAll('.view-section').forEach(el => el.classList.remove('active'));
            const target = document.getElementById('view-' + viewName);
            if (target) target.classList.add('active');

            document.querySelectorAll('.nav-item').forEach(btn => btn.classList.remove('active'));
            const navBtn = document.getElementById('nav-' + (viewName === 'task-detail' ? 'tasks' : viewName));
            if (navBtn) navBtn.classList.add('active');
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }

        // Banner Slider
        let currentBanner = 0;
        const slides = document.querySelectorAll('.banner-slide');
        const dots = document.querySelectorAll('.banner-dot');
        function goBanner(idx) {
            if (!slides.length) return;
            slides[currentBanner].classList.remove('active');
            dots[currentBanner].classList.remove('active');
            currentBanner = idx % slides.length;
            slides[currentBanner].classList.add('active');
            dots[currentBanner].classList.add('active');
        }
        if (slides.length > 1) {
            setInterval(() => goBanner(currentBanner + 1), 4200);
        }

        // Task Detail Navigation
        function openTaskDetail(task) {
            document.getElementById('td-badge').textContent = 'Earn ₹' + Math.round(task.reward) + ' Reward';
            document.getElementById('td-title').textContent = task.title;
            document.getElementById('td-subtitle').textContent = task.subtitle;
            document.getElementById('td-bot-link').href = task.bot_url;
            switchView('task-detail');
        }

        // Product Popup (Invest Now & Random 2-Minute Popup)
        function openProductModal(product, customHeading) {
            selectedProduct = product;
            const totalReturn = Math.round(product.daily_return * product.days);
            document.getElementById('modal-promo-heading').textContent = customHeading || product.badge || 'Best Product of Today';
            document.getElementById('modal-product-name').textContent = product.name;
            document.getElementById('modal-product-img').src = product.image;
            document.getElementById('modal-price').textContent = '₹' + Math.round(product.price);
            document.getElementById('modal-daily').textContent = '₹' + Math.round(product.daily_return);
            document.getElementById('modal-total').textContent = '₹' + totalReturn;
            document.getElementById('product-modal').classList.add('open');
        }

        function closeProductModal() {
            document.getElementById('product-modal').classList.remove('open');
        }

        // Show random product popup after staying 2 minutes (120,000 ms) on the website
        setTimeout(() => {
            if (ALL_PRODUCTS && ALL_PRODUCTS.length > 0 && !document.getElementById('product-modal').classList.contains('open')) {
                const randProd = ALL_PRODUCTS[Math.floor(Math.random() * ALL_PRODUCTS.length)];
                openProductModal(randProd, 'Best Product of Today • Special Spotlight');
            }
        }, 120000);

        async function confirmInvestment() {
            if (!selectedProduct) return;
            const res = await fetch('/api/invest', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ product_id: selectedProduct.id })
            });
            const data = await res.json();
            if (data.ok) {
                document.getElementById('header-balance').textContent = '₹' + data.balance.toFixed(2);
                closeProductModal();
                showToast('Investment activated successfully!');
                setTimeout(() => location.reload(), 900);
            } else {
                showToast(data.error || 'Insufficient balance. Please add funds.');
                if (data.need_funds) {
                    closeProductModal();
                    switchView('wallet');
                }
            }
        }

        // Gift Code Redemption
        async function redeemGiftCode() {
            const code = document.getElementById('gift-code-input').value.trim();
            if (!code) return showToast('Please enter a gift code.');
            const res = await fetch('/api/redeem', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ code })
            });
            const data = await res.json();
            if (data.ok) {
                document.getElementById('header-balance').textContent = '₹' + data.balance.toFixed(2);
                document.getElementById('gift-code-input').value = '';
                showToast('Success! ₹' + data.amount + ' added to your wallet.');
            } else {
                showToast(data.error || 'Invalid or already used code.');
            }
        }

        // Payment App Selection & QR Code Generation with Loading Animation
        function selectUpiApp(el, appName) {
            document.querySelectorAll('.upi-app-card').forEach(c => c.classList.remove('selected'));
            el.classList.add('selected');
            selectedApp = appName;
        }

        function generatePaymentQR() {
            const amt = parseFloat(document.getElementById('deposit-amount').value);
            if (isNaN(amt) || amt < MIN_INVESTMENT) {
                return showToast('Minimum deposit amount is ₹' + MIN_INVESTMENT);
            }
            const stage = document.getElementById('qr-stage');
            const loader = document.getElementById('qr-loader');
            const result = document.getElementById('qr-result');

            stage.style.display = 'block';
            loader.style.display = 'flex';
            result.style.display = 'none';

            setTimeout(() => {
                const upiUri = `upi://pay?pa=${encodeURIComponent(UPI_ID)}&pn=${encodeURIComponent(UPI_NAME)}&am=${amt.toFixed(2)}&cu=INR`;
                const qrUrl = `https://api.qrserver.com/v1/create-qr-code/?size=240x240&data=${encodeURIComponent(upiUri)}`;
                document.getElementById('qr-image').src = qrUrl;
                document.getElementById('qr-app-label').textContent = selectedApp;
                document.getElementById('qr-amt-label').textContent = '₹' + amt.toFixed(0);
                loader.style.display = 'none';
                result.style.display = 'block';
            }, 1300);
        }

        async function submitDepositUTR() {
            const amt = parseFloat(document.getElementById('deposit-amount').value);
            const utr = document.getElementById('utr-input').value.trim();
            if (!utr) return showToast('Please enter your UTR / Transaction Reference number.');
            const res = await fetch('/api/deposit', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ amount: amt, method: selectedApp, utr })
            });
            const data = await res.json();
            if (data.ok) {
                document.getElementById('utr-input').value = '';
                showToast('Deposit submitted! Admin will verify shortly.');
            } else {
                showToast(data.error || 'Failed to submit deposit.');
            }
        }

        async function submitWithdrawal() {
            const amt = parseFloat(document.getElementById('withdraw-amount').value);
            const upi = document.getElementById('withdraw-upi').value.trim();
            if (isNaN(amt) || amt < 200) return showToast('Minimum withdrawal is ₹200.');
            if (!upi) return showToast('Enter a valid UPI ID.');
            const res = await fetch('/api/withdraw', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ amount: amt, upi })
            });
            const data = await res.json();
            if (data.ok) {
                document.getElementById('header-balance').textContent = '₹' + data.balance.toFixed(2);
                showToast('Withdrawal request submitted!');
            } else {
                showToast(data.error || 'Unable to withdraw.');
            }
        }
    </script>
</body>
</html>
"""

# ==============================================================================
# ADMIN PANEL (EDIT TASK BOT LINKS, PRODUCTS, GIFT CODES, APPROVE DEPOSITS)
# ==============================================================================
ADMIN_LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Admin Login — Kit Kat Rewards</title>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;700;800&display=swap" rel="stylesheet">
    <style>
        body { font-family: 'Plus Jakarta Sans', sans-serif; background:#090612; color:#fff; display:flex; align-items:center; justify-content:center; min-height:100vh; margin:0; }
        .box { background:#140f24; border:1px solid rgba(255,255,255,0.12); padding:32px; border-radius:22px; width:100%; max-width:380px; }
        input { width:100%; padding:13px; border-radius:12px; border:1px solid rgba(255,255,255,0.15); background:#0a0814; color:#fff; margin:14px 0; box-sizing:border-box; }
        button { width:100%; padding:13px; border-radius:12px; border:none; background:#8b5cf6; color:#fff; font-weight:700; cursor:pointer; }
    </style>
</head>
<body>
    <form method="POST" class="box">
        <h2 style="margin:0 0 6px;">Kit Kat Rewards Admin</h2>
        <p style="color:#94a3b8; font-size:13px; margin:0 0 12px;">Enter admin password to manage tasks, links &amp; products</p>
        {% if error %}<p style="color:#f87171; font-size:13px;">{{ error }}</p>{% endif %}
        <input type="password" name="password" placeholder="Admin Password" required>
        <button type="submit">Unlock Admin Panel</button>
    </form>
</body>
</html>
"""

ADMIN_DASHBOARD_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Admin Panel — Kit Kat Rewards</title>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&family=Outfit:wght@700;800&display=swap" rel="stylesheet">
    <style>
        body { font-family:'Plus Jakarta Sans',sans-serif; background:#090612; color:#f8fafc; margin:0; padding:24px 16px 60px; }
        .wrap { max-width:980px; margin:0 auto; }
        .card { background:#140f24; border:1px solid rgba(255,255,255,0.1); border-radius:20px; padding:22px; margin-bottom:22px; }
        h1, h2 { font-family:'Outfit',sans-serif; margin-top:0; }
        .grid-2 { display:grid; grid-template-columns:repeat(auto-fit, minmax(260px, 1fr)); gap:14px; }
        input { width:100%; padding:11px 13px; border-radius:11px; border:1px solid rgba(255,255,255,0.14); background:#0a0814; color:#fff; box-sizing:border-box; margin-top:5px; margin-bottom:10px; }
        label { font-size:12px; color:#94a3b8; font-weight:700; }
        .btn { padding:10px 18px; border-radius:11px; border:none; background:#8b5cf6; color:#fff; font-weight:700; cursor:pointer; }
        .btn-green { background:#10b981; }
        .btn-red { background:#ef4444; }
        .msg { padding:12px 16px; border-radius:12px; background:rgba(16,185,129,0.16); border:1px solid rgba(16,185,129,0.4); color:#6ee7b7; margin-bottom:18px; }
    </style>
</head>
<body>
<div class="wrap">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:20px;">
        <h1>Kit Kat Rewards — Admin Control</h1>
        <a href="/" class="btn" style="text-decoration:none;">View Website</a>
    </div>

    {% if msg %}<div class="msg">{{ msg }}</div>{% endif %}

    <!-- 1. Manage Task Links & Rewards -->
    <div class="card">
        <h2>Task Telegram Bot Links &amp; Rewards</h2>
        <p style="color:#94a3b8; font-size:13.5px; margin-top:0;">Set a separate Telegram bot link for each of the 5 tasks. Clicking "Complete Task" redirects users directly to the link below.</p>
        {% for t in tasks %}
        <form method="POST" action="/admin/update_task" style="padding:16px; border-radius:14px; background:#0d0919; border:1px solid rgba(255,255,255,0.08); margin-bottom:14px;">
            <input type="hidden" name="task_id" value="{{ t['id'] }}">
            <div class="grid-2">
                <div>
                    <label>Task #{{ t['id'] }} Name</label>
                    <input type="text" name="title" value="{{ t['title'] }}" required>
                </div>
                <div>
                    <label>Reward Amount (₹)</label>
                    <input type="number" step="1" name="reward" value="{{ t['reward']|int }}" required>
                </div>
            </div>
            <label>Task Description</label>
            <input type="text" name="subtitle" value="{{ t['subtitle'] }}" required>
            <label>Telegram Bot Redirect URL</label>
            <input type="url" name="bot_url" value="{{ t['bot_url'] }}" placeholder="https://t.me/YourBot?start=..." required>
            <button type="submit" class="btn">Save Task #{{ t['id'] }}</button>
        </form>
        {% endfor %}
    </div>

    <!-- 2. Manage Product Names & Pricing (When User Sends Product Names Later) -->
    <div class="card">
        <h2>Products (Update Names, Prices &amp; Returns)</h2>
        <p style="color:#94a3b8; font-size:13.5px; margin-top:0;">Minimum investment enforced across the site: ₹{{ min_investment }}.</p>
        {% for p in products %}
        <form method="POST" action="/admin/update_product" style="padding:16px; border-radius:14px; background:#0d0919; border:1px solid rgba(255,255,255,0.08); margin-bottom:14px;">
            <input type="hidden" name="product_id" value="{{ p['id'] }}">
            <div class="grid-2">
                <div>
                    <label>Product Name</label>
                    <input type="text" name="name" value="{{ p['name'] }}" required>
                </div>
                <div>
                    <label>Image URL</label>
                    <input type="url" name="image" value="{{ p['image'] }}" required>
                </div>
                <div>
                    <label>Investment Price (₹ — Min ₹220)</label>
                    <input type="number" min="220" name="price" value="{{ p['price']|int }}" required>
                </div>
                <div>
                    <label>Daily Return (₹)</label>
                    <input type="number" name="daily_return" value="{{ p['daily_return']|int }}" required>
                </div>
                <div>
                    <label>Duration (Days)</label>
                    <input type="number" name="days" value="{{ p['days'] }}" required>
                </div>
                <div>
                    <label>Popup / Card Badge</label>
                    <input type="text" name="badge" value="{{ p['badge'] }}">
                </div>
            </div>
            <button type="submit" class="btn">Update Product #{{ p['id'] }}</button>
        </form>
        {% endfor %}
    </div>

    <!-- 3. Create Gift Codes (Provided by Telegram Bot) -->
    <div class="card">
        <h2>Create Gift Code</h2>
        <form method="POST" action="/admin/create_code" class="grid-2">
            <div>
                <label>Gift Code</label>
                <input type="text" name="code" placeholder="e.g. TASK45WIN" required>
            </div>
            <div>
                <label>Reward Amount (₹)</label>
                <input type="number" name="amount" placeholder="45" required>
            </div>
            <div style="display:flex; align-items:flex-end; padding-bottom:10px;">
                <button type="submit" class="btn btn-green">Add Gift Code</button>
            </div>
        </form>
    </div>

    <!-- 4. Payment Settings & Pending Transactions -->
    <div class="card">
        <h2>UPI Payment Settings</h2>
        <form method="POST" action="/admin/update_settings" class="grid-2">
            <div>
                <label>UPI ID</label>
                <input type="text" name="upi_id" value="{{ upi_id }}" required>
            </div>
            <div>
                <label>Minimum Investment (₹)</label>
                <input type="number" name="min_investment" value="{{ min_investment }}" required>
            </div>
            <div style="display:flex; align-items:flex-end; padding-bottom:10px;">
                <button type="submit" class="btn">Save Settings</button>
            </div>
        </form>
    </div>

    <div class="card">
        <h2>Pending Deposits &amp; Withdrawals</h2>
        {% for tx in transactions %}
        <div style="padding:12px; border-radius:12px; background:#0d0919; margin-bottom:10px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
            <div>
                <strong>{{ tx['type'] }}</strong> • ₹{{ tx['amount']|int }} • User #{{ tx['user_id'] }} • {{ tx['method'] }} ({{ tx['utr_or_details'] }}) — <em>{{ tx['status'] }}</em>
            </div>
            {% if tx['status'] == 'Pending' %}
            <form method="POST" action="/admin/tx_action" style="display:flex; gap:8px;">
                <input type="hidden" name="tx_id" value="{{ tx['id'] }}">
                <button name="decision" value="Approved" class="btn btn-green">Approve</button>
                <button name="decision" value="Rejected" class="btn btn-red">Reject</button>
            </form>
            {% endif %}
        </div>
        {% endfor %}
    </div>
</div>
</body>
</html>
"""

# ==============================================================================
# FLASK ROUTES
# ==============================================================================
@app.route("/")
@login_required
def index():
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()
    if not user:
        session.clear()
        return redirect(url_for("auth"))

    min_inv = int(float(get_setting("min_investment", CONFIG["MIN_INVESTMENT"])))
    products_rows = conn.execute("SELECT * FROM products WHERE price >= ? ORDER BY price ASC", (min_inv,)).fetchall()
    tasks_rows = conn.execute("SELECT * FROM tasks ORDER BY id ASC LIMIT 5").fetchall()
    inv_rows = conn.execute("SELECT * FROM investments WHERE user_id = ? ORDER BY id DESC", (user["id"],)).fetchall()
    conn.close()

    products = [dict(r) for r in products_rows]
    tasks = [dict(r) for r in tasks_rows]
    investments = [dict(r) for r in inv_rows]

    return render_template_string(
        MAIN_TEMPLATE,
        user=dict(user),
        banners=CONFIG["BANNERS"],
        products=products,
        tasks=tasks,
        investments=investments,
        min_investment=min_inv,
        upi_id=get_setting("upi_id", CONFIG["UPI_ID"]),
        upi_name=get_setting("upi_name", CONFIG["UPI_PAYEE_NAME"])
    )

@app.route("/auth", methods=["GET", "POST"])
def auth():
    error = None
    success = None
    if request.method == "POST":
        action = request.form.get("action")
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "").strip()
        conn = get_db()

        if action == "register":
            name = request.form.get("name", "").strip()
            if not name or not phone or not password:
                error = "Please fill in all fields."
            else:
                existing = conn.execute("SELECT id FROM users WHERE phone = ?", (phone,)).fetchone()
                if existing:
                    error = "This mobile number is already registered. Please sign in."
                else:
                    ref_code = "KK" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
                    cur = conn.execute(
                        "INSERT INTO users (name, phone, password, balance, referral_code, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                        (name, phone, password, CONFIG["SIGNUP_BONUS"], ref_code, datetime.utcnow().isoformat())
                    )
                    conn.commit()
                    session["user_id"] = cur.lastrowid
                    conn.close()
                    return redirect(url_for("index"))
        else:
            user = conn.execute("SELECT * FROM users WHERE phone = ? AND password = ?", (phone, password)).fetchone()
            if user:
                session["user_id"] = user["id"]
                conn.close()
                return redirect(url_for("index"))
            else:
                error = "Invalid mobile number or password."
        conn.close()

    return render_template_string(AUTH_TEMPLATE, error=error, success=success, signup_bonus=CONFIG["SIGNUP_BONUS"])

@app.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect(url_for("auth"))

# ==============================================================================
# USER JSON APIS
# ==============================================================================
@app.route("/api/invest", methods=["POST"])
@login_required
def api_invest():
    data = request.get_json(silent=True) or {}
    product_id = data.get("product_id")
    min_inv = float(get_setting("min_investment", CONFIG["MIN_INVESTMENT"]))

    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()
    prod = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()

    if not prod or prod["price"] < min_inv:
        conn.close()
        return jsonify({"ok": False, "error": f"Minimum investment is ₹{int(min_inv)}."})

    if user["balance"] < prod["price"]:
        conn.close()
        return jsonify({"ok": False, "need_funds": True, "error": "Insufficient wallet balance. Please add funds via QR."})

    new_bal = user["balance"] - prod["price"]
    total_ret = prod["daily_return"] * prod["days"]
    conn.execute("UPDATE users SET balance = ? WHERE id = ?", (new_bal, user["id"]))
    conn.execute("""
        INSERT INTO investments (user_id, product_id, product_name, amount, daily_return, days, total_return, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'Active', ?)
    """, (user["id"], prod["id"], prod["name"], prod["price"], prod["daily_return"], prod["days"], total_ret, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()
    return jsonify({"ok": True, "balance": new_bal})

@app.route("/api/redeem", methods=["POST"])
@login_required
def api_redeem():
    data = request.get_json(silent=True) or {}
    code = data.get("code", "").strip().upper()
    conn = get_db()
    gc = conn.execute("SELECT * FROM gift_codes WHERE code = ? AND active = 1", (code,)).fetchone()
    if not gc or gc["used_count"] >= gc["max_uses"]:
        conn.close()
        return jsonify({"ok": False, "error": "Invalid or expired gift code."})

    already = conn.execute("SELECT id FROM redeemed_codes WHERE user_id = ? AND code = ?", (session["user_id"], code)).fetchone()
    if already:
        conn.close()
        return jsonify({"ok": False, "error": "You have already redeemed this code."})

    user = conn.execute("SELECT balance FROM users WHERE id = ?", (session["user_id"],)).fetchone()
    new_bal = user["balance"] + gc["amount"]
    conn.execute("UPDATE users SET balance = ? WHERE id = ?", (new_bal, session["user_id"]))
    conn.execute("UPDATE gift_codes SET used_count = used_count + 1 WHERE id = ?", (gc["id"],))
    conn.execute("INSERT INTO redeemed_codes (user_id, code, redeemed_at) VALUES (?, ?, ?)", (session["user_id"], code, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()
    return jsonify({"ok": True, "amount": gc["amount"], "balance": new_bal})

@app.route("/api/deposit", methods=["POST"])
@login_required
def api_deposit():
    data = request.get_json(silent=True) or {}
    amount = float(data.get("amount", 0))
    method = data.get("method", "UPI")
    utr = data.get("utr", "").strip()
    min_inv = float(get_setting("min_investment", CONFIG["MIN_INVESTMENT"]))
    if amount < min_inv or not utr:
        return jsonify({"ok": False, "error": f"Minimum deposit is ₹{int(min_inv)} and UTR is required."})

    conn = get_db()
    conn.execute("""
        INSERT INTO transactions (user_id, type, amount, method, utr_or_details, status, created_at)
        VALUES (?, 'Deposit', ?, ?, ?, 'Pending', ?)
    """, (session["user_id"], amount, method, utr, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

@app.route("/api/withdraw", methods=["POST"])
@login_required
def api_withdraw():
    data = request.get_json(silent=True) or {}
    amount = float(data.get("amount", 0))
    upi = data.get("upi", "").strip()
    conn = get_db()
    user = conn.execute("SELECT balance FROM users WHERE id = ?", (session["user_id"],)).fetchone()
    if amount < 200 or amount > user["balance"] or not upi:
        conn.close()
        return jsonify({"ok": False, "error": "Check withdrawal amount (Min ₹200) and wallet balance."})

    new_bal = user["balance"] - amount
    conn.execute("UPDATE users SET balance = ? WHERE id = ?", (new_bal, session["user_id"]))
    conn.execute("""
        INSERT INTO transactions (user_id, type, amount, method, utr_or_details, status, created_at)
        VALUES (?, 'Withdrawal', ?, 'UPI', ?, 'Pending', ?)
    """, (session["user_id"], amount, upi, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()
    return jsonify({"ok": True, "balance": new_bal})

# ==============================================================================
# ADMIN ROUTES
# ==============================================================================
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    error = None
    if request.method == "POST":
        if request.form.get("password") == CONFIG["ADMIN_PASSWORD"]:
            session["is_admin"] = True
            return redirect(url_for("admin_panel"))
        error = "Incorrect admin password."
    return render_template_string(ADMIN_LOGIN_TEMPLATE, error=error)

@app.route("/admin")
@admin_required
def admin_panel():
    conn = get_db()
    tasks = [dict(r) for r in conn.execute("SELECT * FROM tasks ORDER BY id ASC").fetchall()]
    products = [dict(r) for r in conn.execute("SELECT * FROM products ORDER BY id ASC").fetchall()]
    transactions = [dict(r) for r in conn.execute("SELECT * FROM transactions ORDER BY id DESC LIMIT 30").fetchall()]
    conn.close()
    return render_template_string(
        ADMIN_DASHBOARD_TEMPLATE,
        tasks=tasks,
        products=products,
        transactions=transactions,
        upi_id=get_setting("upi_id", CONFIG["UPI_ID"]),
        min_investment=get_setting("min_investment", CONFIG["MIN_INVESTMENT"]),
        msg=request.args.get("msg")
    )

@app.route("/admin/update_task", methods=["POST"])
@admin_required
def admin_update_task():
    conn = get_db()
    conn.execute("""
        UPDATE tasks SET title = ?, subtitle = ?, reward = ?, bot_url = ? WHERE id = ?
    """, (
        request.form.get("title"),
        request.form.get("subtitle"),
        float(request.form.get("reward", 10)),
        request.form.get("bot_url"),
        int(request.form.get("task_id"))
    ))
    conn.commit()
    conn.close()
    return redirect(url_for("admin_panel", msg="Task updated successfully!"))

@app.route("/admin/update_product", methods=["POST"])
@admin_required
def admin_update_product():
    price = max(220.0, float(request.form.get("price", 220)))
    conn = get_db()
    conn.execute("""
        UPDATE products SET name = ?, image = ?, price = ?, daily_return = ?, days = ?, badge = ? WHERE id = ?
    """, (
        request.form.get("name"),
        request.form.get("image"),
        price,
        float(request.form.get("daily_return", 35)),
        int(request.form.get("days", 15)),
        request.form.get("badge", "Best Product of Today"),
        int(request.form.get("product_id"))
    ))
    conn.commit()
    conn.close()
    return redirect(url_for("admin_panel", msg="Product updated successfully!"))

@app.route("/admin/create_code", methods=["POST"])
@admin_required
def admin_create_code():
    code = request.form.get("code", "").strip().upper()
    amount = float(request.form.get("amount", 10))
    if code:
        conn = get_db()
        conn.execute("INSERT OR REPLACE INTO gift_codes (code, amount, max_uses, used_count, active) VALUES (?, ?, 500, 0, 1)", (code, amount))
        conn.commit()
        conn.close()
    return redirect(url_for("admin_panel", msg=f"Gift code {code} created!"))

@app.route("/admin/update_settings", methods=["POST"])
@admin_required
def admin_update_settings():
    set_setting("upi_id", request.form.get("upi_id", CONFIG["UPI_ID"]).strip())
    min_inv = max(220, int(float(request.form.get("min_investment", 220))))
    set_setting("min_investment", str(min_inv))
    return redirect(url_for("admin_panel", msg="Settings updated!"))

@app.route("/admin/tx_action", methods=["POST"])
@admin_required
def admin_tx_action():
    tx_id = int(request.form.get("tx_id"))
    decision = request.form.get("decision")
    conn = get_db()
    tx = conn.execute("SELECT * FROM transactions WHERE id = ?", (tx_id,)).fetchone()
    if tx and tx["status"] == "Pending":
        conn.execute("UPDATE transactions SET status = ? WHERE id = ?", (decision, tx_id))
        if tx["type"] == "Deposit" and decision == "Approved":
            conn.execute("UPDATE users SET balance = balance + ? WHERE id = ?", (tx["amount"], tx["user_id"]))
        elif tx["type"] == "Withdrawal" and decision == "Rejected":
            conn.execute("UPDATE users SET balance = balance + ? WHERE id = ?", (tx["amount"], tx["user_id"]))
        conn.commit()
    conn.close()
    return redirect(url_for("admin_panel", msg=f"Transaction #{tx_id} marked as {decision}."))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
