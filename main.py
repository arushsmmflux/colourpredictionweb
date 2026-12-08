import os
import random
import sqlite3
from functools import wraps
from flask import (
    Flask,
    g,
    redirect,
    render_template_string,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

# ==============================================================================
# TOP-LEVEL CONFIGURATION (EDIT TEXT, PRICING, NAMES, PACKS & MEDIA HERE)
# ==============================================================================

APP_CONFIG = {
    "SECRET_KEY": os.environ.get("SECRET_KEY", "change-this-secret-key-in-prod"),
    "DB_PATH": os.environ.get("DB_PATH", "app_data.db"),
    "BRAND_NAME": "PACKVAULT",
    "TAGLINE": "Instant Digital Packs & Fast Wallet Withdrawals",
    "CURRENCY": "₹",
    "MIN_WITHDRAWAL": 100,
    "INITIAL_DEMO_BALANCE": 1500,
    # Replace with your own banner image URL or local static path
    "BANNER_IMAGE_URL": "https://via.placeholder.com/1200x360/141418/ef4444?text=HOMEPAGE+BANNER+(FIT+WITHOUT+CROPPING)",
    "BANNER_ALT": "Homepage Promotional Banner",
    "UI_TEXT": {
        "login_title": "Sign In",
        "register_title": "Create Account",
        "withdraw_heading": "Withdrawal Center",
        "withdraw_sub": "Manage your payout amount, select a saved method, or add a new payment method separately.",
        "amount_card_title": "1. Withdrawal Amount",
        "method_select_title": "2. Select Payment Method",
        "add_method_title": "3. Add Payment Method",
        "activity_label": "LIVE PURCHASES",
    },
}

PACK_NAMES = [
    "Starter Creator Pack",
    "Pro Growth Bundle",
    "VIP Video Vault",
    "Creator Studio Mega Pack",
    "Weekly Trend Booster",
    "Ultra HD Media Pack",
    "Elite Access Pass",
    "Flash Deal Combo",
]

ACTIVITY_BUYER_NAMES = [
    "Rahul Sharma",
    "Vikanshu Verma",
    "Aman Kumar",
    "Rohit Singh",
    "Aditya Mishra",
    "Ankit Yadav",
    "Aryan Gupta",
    "Karan Patel",
    "Shivam Tiwari",
    "Abhishek Sahu",
    "Rohan Mehta",
    "Harsh Rajput",
    "Saurabh Jain",
    "Deepak Choudhary",
    "Nikhil Agarwal",
    "Pranav Joshi",
    "Mohit Thakur",
    "Ayush Pandey",
    "Varun Malhotra",
    "Manish Dubey",
    "Piyush Saxena",
    "Kartik Sharma",
    "Gaurav Verma",
    "Yash Kumar",
    "Akash Singh",
    "Ritesh Gupta",
    "Sameer Khan",
    "Faisal Ahmed",
    "Imran Sheikh",
    "Danish Ali",
    "Zaid Khan",
    "Armaan Qureshi",
    "Kabir Ansari",
    "Sahil Siddiqui",
    "Rehan Malik",
    "Faizan Ahmed",
    "Tushar Patel",
    "Nishant Mishra",
    "Lokesh Yadav",
    "Abhay Thakur",
    "Rajat Jain",
    "Devansh Gupta",
    "Tanmay Joshi",
    "Chirag Shah",
    "Parth Desai",
    "Dhruv Mehta",
    "Kunal Shah",
    "Siddharth Rao",
    "Akhil Nair",
    "Rahul Reddy",
    "Sai Kiran",
    "Naveen Kumar",
    "Praveen Reddy",
    "Vamsi Krishna",
    "Karthik Iyer",
    "Arjun Menon",
    "Vishal Nair",
    "Ajay Kumar",
    "Suraj Patil",
    "Omkar Kulkarni",
    "Sanket Pawar",
    "Abhijeet More",
    "Tejas Deshmukh",
    "Swapnil Jadhav",
    "Akshay Shinde",
    "Pratik Patil",
    "Nitin Kamble",
    "Rohan Bhosale",
    "Mayur Gaikwad",
    "Sagar Chavan",
    "Rajesh Kumar",
    "Sunil Verma",
    "Mukesh Yadav",
    "Dinesh Sharma",
    "Pankaj Gupta",
    "Rakesh Singh",
    "Sanjay Mishra",
    "Vinay Kumar",
    "Ajit Patel",
    "Mahesh Sahu",
    "Keshav Pandey",
    "Lalit Meena",
    "Devendra Rathore",
    "Hemant Solanki",
    "Jatin Bansal",
    "Varun Arora",
    "Anmol Bhatia",
    "Gurpreet Singh",
    "Manpreet Singh",
    "Harpreet Kaur",
    "Simran Kaur",
    "Jaspreet Kaur",
    "Navdeep Singh",
    "Amritpal Singh",
    "Gagandeep Singh",
    "Sukhdeep Kaur",
    "Priya Sharma",
    "Anjali Verma",
    "Neha Gupta",
    "Pooja Singh",
    "Sneha Patel",
    "Riya Mishra",
    "Aditi Sharma",
    "Sakshi Jain",
    "Muskan Yadav",
    "Khushi Agarwal",
    "Nisha Kumari",
    "Shivani Tiwari",
    "Divya Sahu",
    "Komal Mehta",
    "Kriti Pandey",
    "Shreya Joshi",
    "Tanvi Desai",
    "Isha Malhotra",
    "Meera Nair",
    "Kavya Reddy",
    "Ananya Rao",
    "Diya Menon",
    "Saanvi Iyer",
    "Nandini Kulkarni",
    "Radhika Patil",
    "Vaishnavi More",
    "Poonam Choudhary",
    "Payal Rajput",
    "Swati Dubey",
    "Jyoti Yadav",
    "Kiran Kumari",
    "Sonali Jadhav",
    "Mansi Shah",
    "Bhavna Meena",
    "Ayesha Khan",
    "Sana Sheikh",
    "Fatima Ansari",
    "Zoya Siddiqui",
    "Alisha Qureshi",
    "Hina Parveen",
    "Saba Ahmed",
    "Nida Malik",
    "Iqra Khan",
    "Mariam Ali",
    "Lakshmi Nair",
    "Divya Menon",
    "Anusha Reddy",
    "Keerthi Kumar",
    "Harini Iyer",
    "Pooja Rao",
    "Swetha Krishnan",
    "Nivetha Raj",
    "Sneha Pillai",
    "Bhavana Shetty",
    "Aishwarya Gowda",
    "Deepa Hegde",
    "Ramya Bhat",
    "Sandhya Naidu",
    "Sushma Reddy",
    "Monika Das",
    "Ritu Sharma",
    "Payal Gupta",
    "Shalini Verma",
    "Ekta Jain",
    "Garima Mishra",
    "Rachna Sahu",
    "Preeti Yadav",
    "Mamta Kumari",
    "Archana Singh",
    "Seema Patel",
    "Renu Choudhary",
    "Madhu Joshi",
    "Nikita Agarwal",
    "Kirti Saxena",
    "Abhinav Kumar",
    "Rajveer Singh",
    "Rudra Pratap",
    "Samar Khan",
    "Vivaan Gupta",
    "Reyansh Sharma",
    "Shaurya Mishra",
    "Atharv Joshi",
    "Dev Patel",
    "Krish Mehta",
    "Lakshya Verma",
    "Abeer Malhotra",
    "Vedant Jain",
    "Ishaan Kapoor",
    "Raghav Bansal",
    "Pratham Sahu",
    "Yuvraj Thakur",
    "Anshul Pandey",
    "Tarun Dubey",
    "Naman Agarwal",
    "Chirantan Shah",
    "Madhav Rao",
    "Shreyansh Patel",
    "Daksh Sharma",
    "Rishabh Tiwari",
    "Uday Pratap",
    "Samarjeet Singh",
    "Kshitij Mehta",
    "Neeraj Kumar",
    "Abhinandan Das",
]

PLANS = [
    {"id": 1, "name": "Starter Creator Pack", "price": 199, "desc": "Essential templates & daily assets"},
    {"id": 2, "name": "Pro Growth Bundle", "price": 499, "desc": "Full creator toolkit + priority access"},
    {"id": 3, "name": "VIP Video Vault", "price": 999, "desc": "Complete archive + bonus packs"},
    {"id": 4, "name": "Creator Studio Mega Pack", "price": 1499, "desc": "All-in-one bundle for power users"},
]

# ==============================================================================
# FLASK & SQLITE SETUP
# ==============================================================================

app = Flask(__name__)
app.config["SECRET_KEY"] = APP_CONFIG["SECRET_KEY"]


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(APP_CONFIG["DB_PATH"])
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    conn = sqlite3.connect(APP_CONFIG["DB_PATH"])
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            balance REAL NOT NULL DEFAULT 0
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS payment_methods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            method_type TEXT NOT NULL,
            label TEXT NOT NULL,
            details TEXT NOT NULL,
            is_default INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS withdrawals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            payment_method_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (payment_method_id) REFERENCES payment_methods (id)
        )
        """
    )
    conn.commit()
    conn.close()


def login_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)

    return wrapped


def get_current_user():
    uid = session.get("user_id")
    if not uid:
        return None
    return get_db().execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()


def build_activity_items(count=60):
    rng = random.Random(42)
    items = []
    for _ in range(count):
        buyer = rng.choice(ACTIVITY_BUYER_NAMES)
        pack = rng.choice(PACK_NAMES)
        items.append(f"{buyer} purchased {pack}")
    return items


# ==============================================================================
# SHARED HTML / CSS / JS TEMPLATE
# ==============================================================================

BASE_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{{ config.BRAND_NAME }} — {{ page_title }}</title>
  <style>
    :root {
      --bg: #0d0f14;
      --surface: #151922;
      --surface-2: #1c2230;
      --border: #2a3244;
      --text: #f3f4f6;
      --muted: #9ca3af;
      --accent: #ef4444;
      --accent-hover: #dc2626;
      --success: #10b981;
      --radius: 14px;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      min-height: 100vh;
    }

    a { color: inherit; text-decoration: none; }

    /* Top Navigation */
    .navbar {
      background: var(--surface);
      border-bottom: 1px solid var(--border);
      padding: 14px 20px;
      position: sticky;
      top: 0;
      z-index: 30;
    }

    .nav-inner {
      max-width: 1120px;
      margin: 0 auto;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }

    .brand {
      font-weight: 800;
      font-size: 1.15rem;
      letter-spacing: 0.4px;
      color: #fff;
    }

    .nav-links {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }

    .nav-btn {
      padding: 8px 14px;
      border-radius: 10px;
      font-size: 0.9rem;
      font-weight: 600;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      cursor: pointer;
    }

    .nav-btn.primary {
      background: var(--accent);
      border-color: var(--accent);
      color: #fff;
    }

    .nav-btn.primary:hover { background: var(--accent-hover); }

    /* Horizontal Sliding Activity Bar */
    .activity-bar {
      display: flex;
      align-items: center;
      background: var(--surface-2);
      border-bottom: 1px solid var(--border);
      overflow: hidden;
      height: 38px;
    }

    .activity-badge {
      background: var(--accent);
      color: #fff;
      font-size: 0.72rem;
      font-weight: 800;
      letter-spacing: 0.6px;
      padding: 0 12px;
      height: 100%;
      display: flex;
      align-items: center;
      white-space: nowrap;
      flex-shrink: 0;
      z-index: 2;
    }

    .activity-viewport {
      position: relative;
      overflow: hidden;
      width: 100%;
      height: 100%;
      display: flex;
      align-items: center;
    }

    .activity-track {
      display: flex;
      align-items: center;
      gap: 28px;
      white-space: nowrap;
      will-change: transform;
      animation: slideLeft 55s linear infinite;
    }

    .activity-track:hover {
      animation-play-state: paused;
    }

    .activity-pill {
      font-size: 0.84rem;
      color: var(--text);
      display: inline-flex;
      align-items: center;
      gap: 8px;
    }

    .activity-dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: var(--success);
      display: inline-block;
    }

    @keyframes slideLeft {
      0% { transform: translateX(0); }
      100% { transform: translateX(-50%); }
    }

    .container {
      max-width: 1120px;
      margin: 0 auto;
      padding: 24px 20px 60px;
    }

    /* Homepage Banner — Fits Completely Inside Container Without Cropping */
    .banner-box {
      width: 100%;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 10px;
      margin-bottom: 24px;
      display: flex;
      justify-content: center;
      align-items: center;
    }

    .banner-img {
      display: block;
      width: 100%;
      max-width: 100%;
      height: auto;
      max-height: 420px;
      object-fit: contain;
      border-radius: 10px;
    }

    .flash {
      padding: 12px 16px;
      border-radius: 10px;
      margin-bottom: 18px;
      font-size: 0.92rem;
      font-weight: 500;
      border: 1px solid var(--border);
      background: var(--surface-2);
    }

    .flash.success { border-color: rgba(16, 185, 129, 0.5); color: #6ee7b7; }
    .flash.error { border-color: rgba(239, 68, 68, 0.5); color: #fca5a5; }

    .section-head {
      margin-bottom: 18px;
    }

    .section-head h1, .section-head h2 {
      font-size: 1.5rem;
      font-weight: 700;
    }

    .section-head p {
      color: var(--muted);
      font-size: 0.92rem;
      margin-top: 4px;
    }

    /* Plans Grid */
    .plans-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
      gap: 16px;
      margin-bottom: 32px;
    }

    .plan-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 18px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 12px;
    }

    .price {
      font-size: 1.35rem;
      font-weight: 800;
      color: #fff;
    }

    /* Separate Withdrawal Section Blocks */
    .withdrawal-stack {
      display: flex;
      flex-direction: column;
      gap: 22px;
    }

    .withdraw-block {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 22px;
    }

    .block-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 14px;
      padding-bottom: 10px;
      border-bottom: 1px solid var(--border);
    }

    .block-title {
      font-size: 1.1rem;
      font-weight: 700;
    }

    .balance-pill {
      background: var(--surface-2);
      border: 1px solid var(--border);
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 0.88rem;
      font-weight: 700;
      color: #6ee7b7;
    }

    .form-row {
      display: flex;
      flex-direction: column;
      gap: 8px;
      margin-bottom: 14px;
    }

    label {
      font-size: 0.88rem;
      font-weight: 600;
      color: var(--muted);
    }

    input[type="text"],
    input[type="email"],
    input[type="password"],
    input[type="number"],
    select {
      width: 100%;
      padding: 11px 13px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      font-size: 0.95rem;
    }

    input:focus, select:focus {
      outline: 2px solid var(--accent);
      outline-offset: 1px;
    }

    .chips {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      margin-bottom: 14px;
    }

    .chip {
      padding: 6px 12px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      font-size: 0.85rem;
      cursor: pointer;
    }

    .btn-submit {
      padding: 11px 18px;
      border-radius: 10px;
      border: none;
      background: var(--accent);
      color: #fff;
      font-weight: 700;
      font-size: 0.95rem;
      cursor: pointer;
    }

    .btn-submit:hover { background: var(--accent-hover); }

    .btn-secondary {
      padding: 10px 16px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      font-weight: 600;
      font-size: 0.92rem;
      cursor: pointer;
    }

    .method-list {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
      gap: 12px;
      margin-bottom: 16px;
    }

    .method-option {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      padding: 14px;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: var(--surface-2);
      cursor: pointer;
    }

    .method-option input[type="radio"] {
      margin-top: 3px;
      accent-color: var(--accent);
    }

    .method-label { font-weight: 700; font-size: 0.95rem; }
    .method-meta { font-size: 0.84rem; color: var(--muted); }

    .auth-card {
      max-width: 420px;
      margin: 24px auto;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 24px;
    }

    .table-wrap {
      overflow-x: auto;
      margin-top: 12px;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.9rem;
    }

    th, td {
      padding: 10px 12px;
      border-bottom: 1px solid var(--border);
      text-align: left;
    }

    th { color: var(--muted); font-weight: 600; }
  </style>
</head>
<body>
  <nav class="navbar">
    <div class="nav-inner">
      <a href="{{ url_for('home') }}" class="brand">{{ config.BRAND_NAME }}</a>
      <div class="nav-links">
        <a href="{{ url_for('home') }}" class="nav-btn">Home</a>
        {% if current_user %}
          <a href="{{ url_for('withdraw') }}" class="nav-btn primary">Withdrawal</a>
          <span class="nav-btn">{{ config.CURRENCY }}{{ "%.2f"|format(current_user.balance) }}</span>
          <a href="{{ url_for('logout') }}" class="nav-btn">Logout</a>
        {% else %}
          <a href="{{ url_for('login') }}" class="nav-btn">{{ config.UI_TEXT.login_title }}</a>
          <a href="{{ url_for('register') }}" class="nav-btn primary">{{ config.UI_TEXT.register_title }}</a>
        {% endif %}
      </div>
    </div>
  </nav>

  <!-- Small Horizontal Sliding Purchase Activity Bar -->
  <div class="activity-bar" aria-label="Recent purchases">
    <div class="activity-badge">{{ config.UI_TEXT.activity_label }}</div>
    <div class="activity-viewport">
      <div class="activity-track">
        {% for entry in activity_items %}
          <span class="activity-pill"><span class="activity-dot"></span>{{ entry }}</span>
        {% endfor %}
        {% for entry in activity_items %}
          <span class="activity-pill"><span class="activity-dot"></span>{{ entry }}</span>
        {% endfor %}
      </div>
    </div>
  </div>

  <main class="container">
    {% if message %}
      <div class="flash {{ message_type or 'success' }}">{{ message }}</div>
    {% endif %}

    {{ content|safe }}
  </main>

  <script>
    function setWithdrawAmount(val) {
      const input = document.getElementById("withdraw-amount-input");
      if (input) {
        input.value = val;
        input.focus();
      }
    }
  </script>
</body>
</html>
"""

HOME_CONTENT = """
<div class="banner-box">
  <img src="{{ config.BANNER_IMAGE_URL }}" alt="{{ config.BANNER_ALT }}" class="banner-img" />
</div>

<div class="section-head">
  <h1>{{ config.BRAND_NAME }}</h1>
  <p>{{ config.TAGLINE }}</p>
</div>

<div class="plans-grid">
  {% for plan in plans %}
    <div class="plan-card">
      <div>
        <h3>{{ plan.name }}</h3>
        <p style="color: var(--muted); font-size: 0.88rem; margin-top: 6px;">{{ plan.desc }}</p>
      </div>
      <div style="display:flex; align-items:center; justify-content:space-between; margin-top:8px;">
        <span class="price">{{ config.CURRENCY }}{{ plan.price }}</span>
        <a href="{{ url_for('withdraw') }}" class="btn-secondary">Wallet &amp; Withdraw</a>
      </div>
    </div>
  {% endfor %}
</div>
"""

WITHDRAW_CONTENT = """
<div class="section-head">
  <h1>{{ config.UI_TEXT.withdraw_heading }}</h1>
  <p>{{ config.UI_TEXT.withdraw_sub }}</p>
</div>

<div class="withdrawal-stack">

  <!-- COMPONENT 1: AMOUNT INPUT BOX -->
  <section class="withdraw-block" id="block-amount">
    <div class="block-header">
      <h2 class="block-title">{{ config.UI_TEXT.amount_card_title }}</h2>
      <span class="balance-pill">Balance: {{ config.CURRENCY }}{{ "%.2f"|format(current_user.balance) }}</span>
    </div>

    <form method="POST" action="{{ url_for('submit_withdrawal') }}">
      <div class="form-row">
        <label for="withdraw-amount-input">Enter Amount (Min {{ config.CURRENCY }}{{ config.MIN_WITHDRAWAL }})</label>
        <input
          id="withdraw-amount-input"
          type="number"
          name="amount"
          min="{{ config.MIN_WITHDRAWAL }}"
          step="1"
          placeholder="Enter withdrawal amount"
          required
        />
      </div>

      <div class="chips">
        <button type="button" class="chip" onclick="setWithdrawAmount(100)">{{ config.CURRENCY }}100</button>
        <button type="button" class="chip" onclick="setWithdrawAmount(250)">{{ config.CURRENCY }}250</button>
        <button type="button" class="chip" onclick="setWithdrawAmount(500)">{{ config.CURRENCY }}500</button>
        <button type="button" class="chip" onclick="setWithdrawAmount(1000)">{{ config.CURRENCY }}1000</button>
      </div>

      <!-- COMPONENT 2: PAYMENT METHOD SELECTION -->
      <div style="margin-top: 22px; padding-top: 18px; border-top: 1px solid var(--border);">
        <h3 class="block-title" style="margin-bottom: 12px;">{{ config.UI_TEXT.method_select_title }}</h3>
        {% if methods %}
          <div class="method-list">
            {% for m in methods %}
              <label class="method-option">
                <input
                  type="radio"
                  name="payment_method_id"
                  value="{{ m.id }}"
                  {% if loop.first or m.is_default %}checked{% endif %}
                  required
                />
                <div>
                  <div class="method-label">{{ m.label }} ({{ m.method_type }})</div>
                  <div class="method-meta">{{ m.details }}</div>
                </div>
              </label>
            {% endfor %}
          </div>
          <button type="submit" class="btn-submit">Request Withdrawal</button>
        {% else %}
          <p style="color: var(--muted); margin-bottom: 12px;">
            No saved payment methods yet. Use Section 3 below to add a payment method first.
          </p>
          <a href="#block-add-method" class="btn-secondary">Go to Add Payment Method</a>
        {% endif %}
      </div>
    </form>
  </section>

  <!-- COMPONENT 3: ADD PAYMENT METHOD OPTION (SEPARATE BLOCK) -->
  <section class="withdraw-block" id="block-add-method">
    <div class="block-header">
      <h2 class="block-title">{{ config.UI_TEXT.add_method_title }}</h2>
    </div>

    <form method="POST" action="{{ url_for('add_payment_method') }}">
      <div class="form-row">
        <label for="method_type">Method Type</label>
        <select id="method_type" name="method_type" required>
          <option value="UPI">UPI</option>
          <option value="Bank Transfer">Bank Transfer</option>
          <option value="Wallet">Digital Wallet</option>
        </select>
      </div>

      <div class="form-row">
        <label for="label">Nickname / Label</label>
        <input id="label" type="text" name="label" placeholder="e.g., Personal UPI or Primary Bank" required />
      </div>

      <div class="form-row">
        <label for="details">Account / UPI ID Details</label>
        <input id="details" type="text" name="details" placeholder="e.g., name@upi or Account No. & IFSC" required />
      </div>

      <button type="submit" class="btn-secondary">Save Payment Method</button>
    </form>
  </section>

  <!-- RECENT WITHDRAWALS -->
  <section class="withdraw-block">
    <div class="block-header">
      <h2 class="block-title">Withdrawal History</h2>
    </div>
    {% if withdrawals %}
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Amount</th>
              <th>Payment Method</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {% for w in withdrawals %}
              <tr>
                <td>#{{ w.id }}</td>
                <td>{{ config.CURRENCY }}{{ "%.2f"|format(w.amount) }}</td>
                <td>{{ w.method_label }} ({{ w.method_details }})</td>
                <td>{{ w.status }}</td>
              </tr>
            {% endfor %}
          </tbody>
        </table>
      </div>
    {% else %}
      <p style="color: var(--muted);">No withdrawal requests submitted yet.</p>
    {% endif %}
  </section>

</div>
"""

LOGIN_CONTENT = """
<div class="auth-card">
  <h1 style="margin-bottom: 16px;">{{ config.UI_TEXT.login_title }}</h1>
  <form method="POST">
    <div class="form-row">
      <label for="email">Email</label>
      <input id="email" type="email" name="email" required />
    </div>
    <div class="form-row">
      <label for="password">Password</label>
      <input id="password" type="password" name="password" required />
    </div>
    <button type="submit" class="btn-submit" style="width:100%; margin-top:6px;">Sign In</button>
  </form>
  <p style="color: var(--muted); font-size: 0.88rem; margin-top: 14px;">
    New here? <a href="{{ url_for('register') }}" style="color:#fff; text-decoration:underline;">Create an account</a>
  </p>
</div>
"""

REGISTER_CONTENT = """
<div class="auth-card">
  <h1 style="margin-bottom: 16px;">{{ config.UI_TEXT.register_title }}</h1>
  <form method="POST">
    <div class="form-row">
      <label for="name">Full Name</label>
      <input id="name" type="text" name="name" required />
    </div>
    <div class="form-row">
      <label for="email">Email</label>
      <input id="email" type="email" name="email" required />
    </div>
    <div class="form-row">
      <label for="password">Password</label>
      <input id="password" type="password" name="password" required />
    </div>
    <button type="submit" class="btn-submit" style="width:100%; margin-top:6px;">Create Account</button>
  </form>
  <p style="color: var(--muted); font-size: 0.88rem; margin-top: 14px;">
    Already registered? <a href="{{ url_for('login') }}" style="color:#fff; text-decoration:underline;">Sign in</a>
  </p>
</div>
"""


def render_page(content_html, page_title, message=None, message_type="success", **ctx):
    rendered_inner = render_template_string(
        content_html,
        config=APP_CONFIG,
        current_user=get_current_user(),
        plans=PLANS,
        **ctx,
    )
    return render_template_string(
        BASE_TEMPLATE,
        config=APP_CONFIG,
        current_user=get_current_user(),
        activity_items=build_activity_items(),
        page_title=page_title,
        message=message,
        message_type=message_type,
        content=rendered_inner,
    )


# ==============================================================================
# ROUTES (NO FORGOT PASSWORD ROUTES)
# ==============================================================================


@app.route("/")
def home():
    return render_page(HOME_CONTENT, page_title="Home")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or not password:
            return render_page(REGISTER_CONTENT, "Register", "All fields are required.", "error")

        db = get_db()
        existing = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            return render_page(REGISTER_CONTENT, "Register", "Email is already registered.", "error")

        cur = db.execute(
            "INSERT INTO users (name, email, password_hash, balance) VALUES (?, ?, ?, ?)",
            (name, email, generate_password_hash(password), APP_CONFIG["INITIAL_DEMO_BALANCE"]),
        )
        db.commit()
        session["user_id"] = cur.lastrowid
        return redirect(url_for("withdraw"))

    return render_page(REGISTER_CONTENT, "Register")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = get_db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if not user or not check_password_hash(user["password_hash"], password):
            return render_page(LOGIN_CONTENT, "Login", "Invalid email or password.", "error")

        session["user_id"] = user["id"]
        return redirect(url_for("withdraw"))

    return render_page(LOGIN_CONTENT, "Login")


@app.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect(url_for("home"))


@app.route("/withdraw", methods=["GET"])
@login_required
def withdraw():
    user = get_current_user()
    db = get_db()
    methods = db.execute(
        "SELECT * FROM payment_methods WHERE user_id = ? ORDER BY is_default DESC, id DESC",
        (user["id"],),
    ).fetchall()
    withdrawals = db.execute(
        """
        SELECT w.*, pm.label AS method_label, pm.details AS method_details
        FROM withdrawals w
        JOIN payment_methods pm ON w.payment_method_id = pm.id
        WHERE w.user_id = ?
        ORDER BY w.id DESC
        """,
        (user["id"],),
    ).fetchall()
    msg = session.pop("flash_msg", None)
    msg_type = session.pop("flash_type", "success")
    return render_page(
        WITHDRAW_CONTENT,
        page_title="Withdrawal",
        message=msg,
        message_type=msg_type,
        methods=methods,
        withdrawals=withdrawals,
    )


@app.route("/withdraw/add-method", methods=["POST"])
@login_required
def add_payment_method():
    user = get_current_user()
    method_type = request.form.get("method_type", "").strip()
    label = request.form.get("label", "").strip()
    details = request.form.get("details", "").strip()

    if not method_type or not label or not details:
        session["flash_msg"] = "Please complete all fields to add a payment method."
        session["flash_type"] = "error"
        return redirect(url_for("withdraw"))

    db = get_db()
    existing_count = db.execute(
        "SELECT COUNT(*) AS cnt FROM payment_methods WHERE user_id = ?", (user["id"],)
    ).fetchone()["cnt"]
    is_default = 1 if existing_count == 0 else 0

    db.execute(
        """
        INSERT INTO payment_methods (user_id, method_type, label, details, is_default)
        VALUES (?, ?, ?, ?, ?)
        """,
        (user["id"], method_type, label, details, is_default),
    )
    db.commit()

    session["flash_msg"] = f"Saved payment method: {label}."
    session["flash_type"] = "success"
    return redirect(url_for("withdraw"))


@app.route("/withdraw/request", methods=["POST"])
@login_required
def submit_withdrawal():
    user = get_current_user()
    raw_amount = request.form.get("amount", "0").strip()
    method_id = request.form.get("payment_method_id", "").strip()

    try:
        amount = float(raw_amount)
    except ValueError:
        amount = 0.0

    min_amt = float(APP_CONFIG["MIN_WITHDRAWAL"])
    if amount < min_amt:
        session["flash_msg"] = f"Minimum withdrawal amount is {APP_CONFIG['CURRENCY']}{int(min_amt)}."
        session["flash_type"] = "error"
        return redirect(url_for("withdraw"))

    if amount > float(user["balance"]):
        session["flash_msg"] = "Insufficient wallet balance for this withdrawal."
        session["flash_type"] = "error"
        return redirect(url_for("withdraw"))

    db = get_db()
    method = db.execute(
        "SELECT * FROM payment_methods WHERE id = ? AND user_id = ?",
        (method_id, user["id"]),
    ).fetchone()
    if not method:
        session["flash_msg"] = "Please select a valid saved payment method."
        session["flash_type"] = "error"
        return redirect(url_for("withdraw"))

    new_balance = float(user["balance"]) - amount
    db.execute("UPDATE users SET balance = ? WHERE id = ?", (new_balance, user["id"]))
    db.execute(
        "INSERT INTO withdrawals (user_id, payment_method_id, amount, status) VALUES (?, ?, ?, 'Pending')",
        (user["id"], method["id"], amount),
    )
    db.commit()

    session["flash_msg"] = (
        f"Withdrawal of {APP_CONFIG['CURRENCY']}{amount:.2f} submitted via {method['label']}."
    )
    session["flash_type"] = "success"
    return redirect(url_for("withdraw"))


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
