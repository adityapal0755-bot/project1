import hashlib
import hmac
import html
import json
import random
import re
import secrets
import string
from datetime import datetime

import pandas as pd
import streamlit as st

DB_FILE = "data.json"
MAX_DEPOSIT = 10000
MAX_LOGIN_ATTEMPTS = 3

st.set_page_config(page_title="NovaBank", page_icon="🏦", layout="centered")

# ---------------------------------------------------------------
# Styling
# ---------------------------------------------------------------
st.markdown(
    """
<style>
#MainMenu, footer {visibility: hidden;}
.block-container {padding-top: 2rem; max-width: 820px;}

.hero {
    background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 50%, #db2777 100%);
    padding: 2rem 1.5rem; border-radius: 20px; color: white;
    text-align: center; margin-bottom: 1.5rem;
    box-shadow: 0 10px 30px rgba(79,70,229,.35);
}
.hero h1 {margin: 0; font-size: 2.2rem; color: white;}
.hero p  {margin: .4rem 0 0; opacity: .9;}

.balance-card {
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 60%, #2563eb 100%);
    color: white; padding: 1.6rem 1.8rem; border-radius: 20px;
    margin-bottom: 1rem; box-shadow: 0 10px 30px rgba(30,58,138,.35);
}
.balance-card .lbl  {font-size: .85rem; opacity: .75; letter-spacing: .08em; text-transform: uppercase;}
.balance-card .amt  {font-size: 2.6rem; font-weight: 700; margin: .2rem 0;}
.balance-card .meta {display: flex; justify-content: space-between; font-size: .9rem; opacity: .85;}

div[data-testid="stMetric"] {
    background: rgba(127,127,127,.08); border: 1px solid rgba(127,127,127,.18);
    padding: .8rem 1rem; border-radius: 14px;
}
.stButton > button, .stFormSubmitButton > button {
    border-radius: 12px; font-weight: 600; transition: transform .15s ease, box-shadow .15s ease;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    transform: translateY(-2px); box-shadow: 0 6px 16px rgba(0,0,0,.2);
}
button[data-baseweb="tab"] {font-weight: 600;}
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------
# Backend helpers
# ---------------------------------------------------------------
def load_data():
    try:
        with open(DB_FILE, "r") as fs:
            return json.loads(fs.read())
    except Exception:
        return []


def save_data(data):
    with open(DB_FILE, "w") as fs:
        fs.write(json.dumps(data, indent=4))


def hash_pin(pin, salt=None):
    salt = salt or secrets.token_hex(8)
    digest = hashlib.sha256((salt + pin).encode()).hexdigest()
    return f"{salt}${digest}"


def check_pin(stored, pin):
    stored = str(stored)
    if "$" in stored:  # hashed PIN
        salt, digest = stored.split("$", 1)
        attempt = hashlib.sha256((salt + pin).encode()).hexdigest()
        return hmac.compare_digest(attempt, digest)
    return stored == pin  # legacy plain-text PIN


def generate_accountno(data):
    while True:
        chars = (random.choices(string.digits, k=3)
                 + random.choices(string.ascii_letters, k=2)
                 + random.choices("!@#$%^&*()", k=2))
        random.shuffle(chars)
        acc = "".join(chars)
        if not any(u["accountNo"] == acc for u in data):
            return acc


def get_user(data, acc):
    return next((u for u in data if u["accountNo"] == acc), None)


def add_txn(user, kind, amount):
    user.setdefault("transactions", []).append({
        "Time": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        "Type": kind,
        "Amount": amount,
        "Balance": user["balance"],
    })


def flash(kind, msg):
    st.session_state["flash"] = (kind, msg)


# ---------------------------------------------------------------
# Callbacks (run before the page re-renders)
# ---------------------------------------------------------------
def set_amount(key, value):
    st.session_state[key] = value


def do_transaction(kind):
    key = "dep_amt" if kind == "Deposit" else "wd_amt"
    amount = int(st.session_state.get(key, 0))
    data = load_data()
    user = get_user(data, st.session_state.get("acc"))
    if not user:
        return
    if amount <= 0:
        return flash("error", "Please enter an amount greater than 0.")

    if kind == "Deposit":
        if amount > MAX_DEPOSIT:
            return flash("error", f"Maximum deposit per transaction is ₹{MAX_DEPOSIT:,}.")
        user["balance"] += amount
    else:
        if amount > user["balance"]:
            return flash("error", "Insufficient balance.")
        user["balance"] -= amount

    add_txn(user, kind, amount)
    save_data(data)
    st.session_state[key] = 0
    verb = "deposited" if kind == "Deposit" else "withdrawn"
    flash("success", f"₹{amount:,} {verb} successfully. New balance: ₹{user['balance']:,}")


def do_delete():
    if st.session_state.get("del_confirm", "").strip() != "DELETE":
        return flash("error", "Type DELETE exactly to confirm.")
    data = load_data()
    user = get_user(data, st.session_state.get("acc"))
    if user:
        data.remove(user)
        save_data(data)
    st.session_state.pop("acc", None)
    st.session_state["del_confirm"] = ""
    flash("success", "Your account has been deleted.")


def logout():
    st.session_state.pop("acc", None)


# ---------------------------------------------------------------
# Landing page: Login / Open account
# ---------------------------------------------------------------
def landing_page():
    st.markdown(
        '<div class="hero"><h1>🏦 NovaBank</h1>'
        "<p>Simple, secure and smart banking</p></div>",
        unsafe_allow_html=True,
    )
    tab_login, tab_open = st.tabs(["🔐 Login", "✨ Open Account"])

    with tab_login:
        attempts = st.session_state.get("attempts", 0)
        if attempts >= MAX_LOGIN_ATTEMPTS:
            st.error("Too many failed attempts. Refresh the page to try again.")
        else:
            with st.form("login_form"):
                acc = st.text_input("Account Number")
                pin = st.text_input("PIN", type="password", max_chars=4)
                go = st.form_submit_button("Login", type="primary")
            if go:
                data = load_data()
                user = get_user(data, acc.strip())
                if user and check_pin(user["pin"], pin.strip()):
                    if "$" not in str(user["pin"]):  # upgrade legacy PIN to hashed
                        user["pin"] = hash_pin(pin.strip())
                        save_data(data)
                    st.session_state["acc"] = user["accountNo"]
                    st.session_state["attempts"] = 0
                    st.rerun()
                else:
                    st.session_state["attempts"] = attempts + 1
                    left = MAX_LOGIN_ATTEMPTS - st.session_state["attempts"]
                    st.error(f"Invalid account number or PIN. Attempts left: {left}")

    with tab_open:
        with st.form("create_form"):
            c1, c2 = st.columns(2)
            name = c1.text_input("Full Name")
            age = c2.number_input("Age", min_value=0, max_value=120, value=18, step=1)
            contact = c1.text_input("Contact Number")
            email = c2.text_input("Email ID")
            p1 = c1.text_input("Create 4-digit PIN", type="password", max_chars=4)
            p2 = c2.text_input("Confirm PIN", type="password", max_chars=4)
            go = st.form_submit_button("Create My Account", type="primary")

        if go:
            if not (name.strip() and contact.strip() and email.strip() and p1):
                st.warning("Please fill in all fields.")
            elif not contact.strip().isdigit():
                st.error("Contact must contain digits only.")
            elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()):
                st.error("Please enter a valid email address.")
            elif age < 18:
                st.error("You must be 18 or older to open an account.")
            elif len(p1) != 4 or not p1.isdigit():
                st.error("PIN must be exactly 4 digits.")
            elif p1 != p2:
                st.error("PINs do not match.")
            else:
                data = load_data()
                user = {
                    "name": name.strip(),
                    "age": int(age),
                    "contact": contact.strip(),
                    "email": email.strip(),
                    "pin": hash_pin(p1),
                    "accountNo": generate_accountno(data),
                    "balance": 0,
                    "transactions": [],
                }
                data.append(user)
                save_data(data)
                st.balloons()
                st.success("Account created successfully! 🎉")
                st.caption("Your account number (copy it using the icon):")
                st.code(user["accountNo"], language=None)
                st.info("Now switch to the Login tab to sign in.")


# ---------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------
def amount_picker(label, key):
    st.session_state.setdefault(key, 0)
    st.number_input(label, min_value=0, step=100, key=key)
    cols = st.columns(4)
    for col, v in zip(cols, (500, 1000, 5000, 10000)):
        col.button(f"₹{v:,}", key=f"{key}_{v}", on_click=set_amount, args=(key, v))


def dashboard(user):
    # Sidebar
    with st.sidebar:
        st.markdown(f"### 👋 {html.escape(user['name'].split()[0])}")
        st.caption("Account number")
        st.code(user["accountNo"], language=None)
        st.button("🚪 Logout", on_click=logout)

    # Flash message from the last action
    if "flash" in st.session_state:
        kind, msg = st.session_state.pop("flash")
        (st.success if kind == "success" else st.error)(msg)

    # Balance card
    txns = user.get("transactions", [])
    st.markdown(
        f"""
<div class="balance-card">
  <div class="lbl">Available Balance</div>
  <div class="amt">₹{user['balance']:,}</div>
  <div class="meta"><span>{html.escape(user['name'])}</span>
  <span>A/C ····{html.escape(user['accountNo'][-3:])}</span></div>
</div>""",
        unsafe_allow_html=True,
    )

    deposits = sum(t["Amount"] for t in txns if t["Type"] == "Deposit")
    withdrawals = sum(t["Amount"] for t in txns if t["Type"] == "Withdraw")
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Deposited", f"₹{deposits:,}")
    m2.metric("Total Withdrawn", f"₹{withdrawals:,}")
    m3.metric("Transactions", len(txns))

    t_over, t_dep, t_wd, t_prof, t_del = st.tabs(
        ["📊 Overview", "➕ Deposit", "➖ Withdraw", "👤 Profile", "⚠️ Close Account"]
    )

    with t_over:
        if not txns:
            st.info("No transactions yet. Make your first deposit!")
        else:
            df = pd.DataFrame(txns)
            st.caption("Balance over time")
            st.line_chart(df["Balance"])
            st.caption("Transaction history")
            st.dataframe(df.iloc[::-1], hide_index=True)

    with t_dep:
        amount_picker("Amount to deposit (₹)", "dep_amt")
        st.button("Deposit", type="primary", on_click=do_transaction, args=("Deposit",))
        st.caption(f"Maximum ₹{MAX_DEPOSIT:,} per transaction.")

    with t_wd:
        amount_picker("Amount to withdraw (₹)", "wd_amt")
        st.button("Withdraw", type="primary", on_click=do_transaction, args=("Withdraw",))

    with t_prof:
        st.caption("Account number and balance cannot be changed.")
        with st.form("profile_form"):
            c1, c2 = st.columns(2)
            name = c1.text_input("Name", value=user["name"])
            age = c2.number_input("Age", min_value=18, max_value=120, value=int(user["age"]))
            contact = c1.text_input("Contact", value=str(user["contact"]))
            email = c2.text_input("Email", value=user["email"])
            newpin = st.text_input("New PIN (leave empty to keep current)",
                                   type="password", max_chars=4)
            go = st.form_submit_button("Save Changes", type="primary")
        if go:
            if not name.strip():
                st.error("Name cannot be empty.")
            elif not contact.strip().isdigit():
                st.error("Contact must contain digits only.")
            elif newpin and (len(newpin) != 4 or not newpin.isdigit()):
                st.error("PIN must be exactly 4 digits.")
            else:
                data = load_data()
                u = get_user(data, user["accountNo"])
                u["name"], u["age"] = name.strip(), int(age)
                u["contact"], u["email"] = contact.strip(), email.strip()
                if newpin:
                    u["pin"] = hash_pin(newpin)
                save_data(data)
                flash("success", "Profile updated successfully.")
                st.rerun()

    with t_del:
        st.warning("This permanently deletes your account and cannot be undone.")
        st.text_input("Type DELETE to confirm", key="del_confirm")
        st.button("Delete My Account", type="primary", on_click=do_delete)


# ---------------------------------------------------------------
# Main
# ---------------------------------------------------------------
def main():
    acc = st.session_state.get("acc")
    user = get_user(load_data(), acc) if acc else None

    if user:
        dashboard(user)
    else:
        st.session_state.pop("acc", None)
        if "flash" in st.session_state:  # e.g. "account deleted"
            kind, msg = st.session_state.pop("flash")
            (st.success if kind == "success" else st.error)(msg)
        landing_page()


main()