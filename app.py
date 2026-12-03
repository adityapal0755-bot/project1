import html
import json
import random
import string
import streamlit as st

DB_FILE = "data.json"

st.set_page_config(page_title="NeoBank", page_icon="💳", layout="wide")

# ---------------------------------------------------------------
# Modern styling
# ---------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"], .stApp { font-family: 'Poppins', sans-serif; }

.stApp {
    background:
        radial-gradient(circle at 10% 10%, rgba(124,58,237,.25), transparent 40%),
        radial-gradient(circle at 90% 20%, rgba(6,182,212,.20), transparent 40%),
        radial-gradient(circle at 50% 100%, rgba(236,72,153,.18), transparent 45%),
        #0b1020;
    color: #e5e7eb;
}

#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }
.block-container { padding-top: 2rem; max-width: 1100px; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: rgba(15, 23, 42, .85);
    backdrop-filter: blur(12px);
    border-right: 1px solid rgba(255,255,255,.08);
}
.brand {
    font-size: 1.6rem; font-weight: 700; letter-spacing: .5px;
    background: linear-gradient(90deg, #a78bfa, #22d3ee);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin-bottom: .2rem;
}
.brand-sub { color: #94a3b8; font-size: .8rem; margin-bottom: 1.2rem; }

section[data-testid="stSidebar"] div[role="radiogroup"] { gap: .35rem; }
section[data-testid="stSidebar"] div[role="radiogroup"] > label {
    background: rgba(255,255,255,.04);
    border: 1px solid rgba(255,255,255,.06);
    border-radius: 12px; padding: .65rem .9rem; width: 100%;
    transition: all .2s ease; cursor: pointer;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    background: rgba(124,58,237,.18); transform: translateX(4px);
    border-color: rgba(167,139,250,.5);
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
    background: linear-gradient(90deg, rgba(124,58,237,.55), rgba(6,182,212,.35));
    border-color: rgba(167,139,250,.8);
}
section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child { display: none; }

/* Page header */
.page-title { font-size: 2rem; font-weight: 700; color: #fff; margin: 0; }
.page-sub { color: #94a3b8; margin-bottom: 1.4rem; }

/* Glass card / forms */
div[data-testid="stForm"] {
    background: rgba(255,255,255,.05);
    border: 1px solid rgba(255,255,255,.10);
    border-radius: 20px; padding: 1.6rem;
    backdrop-filter: blur(14px);
    box-shadow: 0 10px 40px rgba(0,0,0,.35);
}

/* Inputs */
.stTextInput input, .stNumberInput input {
    background: rgba(15,23,42,.8) !important;
    border: 1px solid rgba(255,255,255,.12) !important;
    border-radius: 12px !important; color: #fff !important;
}
.stTextInput input:focus, .stNumberInput input:focus {
    border-color: #8b5cf6 !important; box-shadow: 0 0 0 2px rgba(139,92,246,.35) !important;
}
label, .stMarkdown p { color: #cbd5e1; }

/* Buttons */
.stButton > button, div[data-testid="stFormSubmitButton"] > button {
    width: 100%; border: none; border-radius: 12px; padding: .7rem 1rem;
    font-weight: 600; color: #fff;
    background: linear-gradient(90deg, #7c3aed, #06b6d4);
    transition: transform .15s ease, box-shadow .15s ease;
    box-shadow: 0 6px 20px rgba(124,58,237,.35);
}
.stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {
    transform: translateY(-2px) scale(1.01);
    box-shadow: 0 10px 28px rgba(6,182,212,.45); color: #fff;
}

/* Stat cards */
.stat {
    border-radius: 20px; padding: 1.3rem 1.4rem; color: #fff;
    box-shadow: 0 10px 30px rgba(0,0,0,.35);
    transition: transform .2s ease;
}
.stat:hover { transform: translateY(-5px); }
.stat .label { font-size: .85rem; opacity: .85; }
.stat .value { font-size: 2rem; font-weight: 700; }
.g1 { background: linear-gradient(135deg, #7c3aed, #4f46e5); }
.g2 { background: linear-gradient(135deg, #06b6d4, #3b82f6); }
.g3 { background: linear-gradient(135deg, #ec4899, #f97316); }

/* Bank card */
.bank-card {
    border-radius: 24px; padding: 1.8rem; color: #fff; min-height: 210px;
    background: linear-gradient(135deg, #7c3aed 0%, #2563eb 55%, #06b6d4 100%);
    box-shadow: 0 20px 50px rgba(37,99,235,.45);
    position: relative; overflow: hidden;
}
.bank-card::after {
    content: ""; position: absolute; width: 260px; height: 260px; right: -80px; top: -90px;
    background: rgba(255,255,255,.12); border-radius: 50%;
}
.bank-card .chip { width: 46px; height: 34px; border-radius: 8px;
    background: linear-gradient(135deg, #fde68a, #f59e0b); margin-bottom: 1.2rem; }
.bank-card .acc { font-size: 1.5rem; letter-spacing: 3px; font-weight: 600; }
.bank-card .row { display: flex; justify-content: space-between; margin-top: 1.4rem; }
.bank-card .small { font-size: .7rem; opacity: .75; text-transform: uppercase; letter-spacing: 1px; }
.bank-card .bal { font-size: 1.6rem; font-weight: 700; }

.info-tile {
    background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.10);
    border-radius: 16px; padding: 1rem 1.2rem; margin-bottom: .8rem;
}
.info-tile .k { color: #94a3b8; font-size: .75rem; text-transform: uppercase; letter-spacing: 1px; }
.info-tile .v { color: #fff; font-size: 1.05rem; font-weight: 500; word-break: break-all; }

.hero {
    border-radius: 24px; padding: 2rem; margin-bottom: 1.4rem;
    background: linear-gradient(120deg, rgba(124,58,237,.35), rgba(6,182,212,.25));
    border: 1px solid rgba(255,255,255,.12);
}
.hero h1 { margin: 0; font-size: 2.2rem; color: #fff; }
.hero p { margin: .4rem 0 0; color: #cbd5e1; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------
# Backend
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


def generate_accountno(data):
    while True:
        digits = random.choices(string.digits, k=3)
        alpha = random.choices(string.ascii_letters, k=2)
        special = random.choices("!@#$%^&*()", k=2)
        acc = digits + alpha + special
        random.shuffle(acc)
        acc = "".join(acc)
        if not any(u["accountNo"] == acc for u in data):
            return acc


def find_user(data, accno, pin):
    for u in data:
        if u["accountNo"] == accno.strip() and str(u["pin"]) == pin.strip():
            return u
    return None


def e(x):
    return html.escape(str(x))


def header(title, subtitle):
    st.markdown(f'<p class="page-title">{title}</p><p class="page-sub">{subtitle}</p>',
                unsafe_allow_html=True)


def stat(col, cls, label, value):
    col.markdown(
        f'<div class="stat {cls}"><div class="label">{label}</div>'
        f'<div class="value">{value}</div></div>', unsafe_allow_html=True)


# ---------------------------------------------------------------
# Pages
# ---------------------------------------------------------------
def page_home(data):
    st.markdown(
        '<div class="hero"><h1>Welcome to NeoBank 👋</h1>'
        '<p>Simple, secure and smart banking. Pick an action from the menu on the left.</p></div>',
        unsafe_allow_html=True)
    total = sum(u["balance"] for u in data)
    avg = total // len(data) if data else 0
    c1, c2, c3 = st.columns(3)
    stat(c1, "g1", "👥 Total Accounts", len(data))
    stat(c2, "g2", "💰 Money in Bank", f"₹ {total:,}")
    stat(c3, "g3", "📊 Avg. Balance", f"₹ {avg:,}")

    st.write("")
    a, b, c = st.columns(3)
    for col, icon, t, d in [
        (a, "🔐", "Secure", "Every action needs your account number and PIN."),
        (b, "⚡", "Instant", "Deposits and withdrawals update immediately."),
        (c, "🧾", "Simple", "Create, update or close your account in seconds."),
    ]:
        col.markdown(
            f'<div class="info-tile"><div class="k">{icon} {t}</div>'
            f'<div class="v" style="font-size:.9rem;font-weight:400">{d}</div></div>',
            unsafe_allow_html=True)


def page_create(data):
    header("Create Account", "Open a new account in under a minute")
    left, right = st.columns([3, 2], gap="large")
    with left:
        with st.form("create_form"):
            name = st.text_input("👤 Full Name", placeholder="e.g. Aditya Pal")
            c1, c2 = st.columns(2)
            age = c1.number_input("🎂 Age", min_value=0, max_value=120, step=1, value=18)
            contact = c2.text_input("📞 Contact", placeholder="10-digit number")
            email = st.text_input("✉️ Email ID", placeholder="you@example.com")
            pin = st.text_input("🔑 4-digit PIN", type="password", max_chars=4)
            submitted = st.form_submit_button("Create Account")
    with right:
        st.markdown(
            '<div class="info-tile"><div class="k">Requirements</div>'
            '<div class="v" style="font-size:.9rem;font-weight:400">'
            '• Age must be 18 or above<br>• PIN must be exactly 4 digits<br>'
            '• Contact must contain digits only</div></div>', unsafe_allow_html=True)

    if submitted:
        if not (name.strip() and contact.strip() and email.strip() and pin):
            st.warning("Please fill in all fields.")
        elif not contact.strip().isdigit():
            st.error("Contact must contain digits only.")
        elif age < 18:
            st.error("Account cannot be created: you must be 18 or older.")
        elif len(pin) != 4 or not pin.isdigit():
            st.error("PIN must be exactly 4 digits.")
        else:
            info = {
                "name": name.strip(), "age": int(age), "contact": contact.strip(),
                "email": email.strip(), "pin": pin,
                "accountNo": generate_accountno(data), "balance": 0,
            }
            data.append(info)
            save_data(data)
            st.balloons()
            st.success("Bank account created successfully!")
            st.info(f"Your account number: **{info['accountNo']}**  (please note it down)")


def money_page(data, mode):
    is_dep = mode == "deposit"
    header("Deposit Money" if is_dep else "Withdraw Money",
           "Add funds to your account (max ₹10,000 per deposit)" if is_dep
           else "Take money out of your account")
    with st.form(f"{mode}_form"):
        c1, c2 = st.columns(2)
        acc = c1.text_input("Account Number")
        pin = c2.text_input("PIN", type="password", max_chars=4)
        amount = st.number_input("💵 Amount (₹)", min_value=0, step=100)
        submitted = st.form_submit_button("Deposit" if is_dep else "Withdraw")

    if submitted:
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
        elif amount <= 0 or (is_dep and amount > 10000):
            st.error("Amount must be between 1 and 10000." if is_dep else "Amount must be positive.")
        elif not is_dep and user["balance"] < amount:
            st.error("Insufficient balance.")
        else:
            user["balance"] += int(amount) if is_dep else -int(amount)
            save_data(data)
            st.toast("Transaction successful", icon="✅")
            st.success(f"{'Deposited' if is_dep else 'Withdrawn'} ₹{int(amount):,} successfully.")
            stat(st, "g2", "Current Balance", f"₹ {user['balance']:,}")


def page_details(data):
    header("My Account", "View your account details securely")
    with st.form("details_form"):
        c1, c2 = st.columns(2)
        acc = c1.text_input("Account Number")
        pin = c2.text_input("PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Show Details")

    if submitted:
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
            return
        left, right = st.columns([3, 2], gap="large")
        left.markdown(
            f'<div class="bank-card"><div class="chip"></div>'
            f'<div class="small">Account Number</div>'
            f'<div class="acc">{e(user["accountNo"])}</div>'
            f'<div class="row"><div><div class="small">Card Holder</div>'
            f'<div>{e(user["name"])}</div></div>'
            f'<div style="text-align:right"><div class="small">Balance</div>'
            f'<div class="bal">₹ {user["balance"]:,}</div></div></div></div>',
            unsafe_allow_html=True)
        for k, v in [("Age", user["age"]), ("Contact", user["contact"]), ("Email", user["email"])]:
            right.markdown(
                f'<div class="info-tile"><div class="k">{k}</div>'
                f'<div class="v">{e(v)}</div></div>', unsafe_allow_html=True)


def page_update(data):
    header("Update Details", "Leave a field empty to keep it unchanged")
    with st.form("update_form"):
        c1, c2 = st.columns(2)
        acc = c1.text_input("Account Number")
        pin = c2.text_input("Current PIN", type="password", max_chars=4)
        st.divider()
        c3, c4 = st.columns(2)
        name = c3.text_input("New Name")
        age = c4.text_input("New Age")
        c5, c6 = st.columns(2)
        contact = c5.text_input("New Contact")
        email = c6.text_input("New Email")
        newpin = st.text_input("New PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Update Details")

    if submitted:
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
        elif age.strip() and (not age.strip().isdigit() or int(age) < 18):
            st.error("Age must be a number, 18 or above.")
        elif contact.strip() and not contact.strip().isdigit():
            st.error("Contact must contain digits only.")
        elif newpin and (len(newpin) != 4 or not newpin.isdigit()):
            st.error("PIN must be exactly 4 digits.")
        else:
            if name.strip(): user["name"] = name.strip()
            if age.strip(): user["age"] = int(age)
            if contact.strip(): user["contact"] = contact.strip()
            if email.strip(): user["email"] = email.strip()
            if newpin: user["pin"] = newpin
            save_data(data)
            st.toast("Profile updated", icon="✨")
            st.success("Details updated successfully.")


def page_delete(data):
    header("Delete Account", "This action cannot be undone")
    with st.form("delete_form"):
        c1, c2 = st.columns(2)
        acc = c1.text_input("Account Number")
        pin = c2.text_input("PIN", type="password", max_chars=4)
        confirm = st.checkbox("⚠️ I really want to delete my account")
        submitted = st.form_submit_button("Delete Account")

    if submitted:
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
        elif not confirm:
            st.info("Bypassed - tick the confirmation box to delete.")
        else:
            data.remove(user)
            save_data(data)
            st.success("User deleted successfully.")


# ---------------------------------------------------------------
# Main
# ---------------------------------------------------------------
def main():
    data = load_data()

    st.sidebar.markdown('<div class="brand">💳 NeoBank</div>'
                        '<div class="brand-sub">Modern banking, made simple</div>',
                        unsafe_allow_html=True)
    pages = {
        "🏠  Home": page_home,
        "➕  Create Account": page_create,
        "💰  Deposit": lambda d: money_page(d, "deposit"),
        "💸  Withdraw": lambda d: money_page(d, "withdraw"),
        "📄  My Account": page_details,
        "✏️  Update Details": page_update,
        "🗑️  Delete Account": page_delete,
    }
    choice = st.sidebar.radio("Navigation", list(pages.keys()), label_visibility="collapsed")
    pages[choice](data)


main()