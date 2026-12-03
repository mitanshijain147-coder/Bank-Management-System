import json
import os
import random
import string

import streamlit as st

DATA_FILE = "data.json"


# --------------------------------------------------------------------------
# Backend (same data format as your original script / tkinter version)
# --------------------------------------------------------------------------
def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r") as fs:
            return json.loads(fs.read())
    except Exception as err:
        st.error(f"Could not read {DATA_FILE}: {err}")
        return []


def save_data(data):
    with open(DATA_FILE, "w") as fs:
        fs.write(json.dumps(data))


def generate_account_no():
    digits = random.choices(string.digits, k=3)
    alpha = random.choices(string.ascii_letters, k=2)
    special = random.choices("!@#$%^&*()", k=2)
    chars = digits + alpha + special
    random.shuffle(chars)
    return "".join(chars)


def find_user(data, account_no, pin):
    for u in data:
        if u["accountNo."] == account_no and u["pin"] == pin:
            return u
    return None


# --------------------------------------------------------------------------
# Validation helpers
# --------------------------------------------------------------------------
def parse_int(text, field):
    try:
        return int(str(text).strip())
    except ValueError:
        raise ValueError(f"{field} must be a number.")


def parse_pin(text, field="PIN"):
    text = str(text).strip()
    value = parse_int(text, field)
    # PIN is stored as an int (like the original), so a leading 0 would be lost.
    if len(text) != 4 or text.startswith("0"):
        raise ValueError(f"{field} must be exactly 4 digits and cannot start with 0.")
    return value


def login_fields(key):
    """Account number + PIN inputs. Returns (acc, pin_text)."""
    acc = st.text_input("Account number", key=f"{key}_acc")
    pin = st.text_input("4-digit PIN", type="password", key=f"{key}_pin", max_chars=4)
    return acc.strip(), pin


def authenticate(data, acc, pin_text):
    """Return user dict, or show an error and return None."""
    try:
        pin = parse_pin(pin_text)
    except ValueError as e:
        st.error(str(e))
        return None
    user = find_user(data, acc, pin)
    if user is None:
        st.error("No such user exists (check account number and PIN).")
    return user


# --------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------
def page_create(data):
    st.subheader("Create Account")
    with st.form("create_form", clear_on_submit=False):
        name = st.text_input("Name")
        age = st.number_input("Age", min_value=0, max_value=120, step=1, value=18)
        contact = st.text_input("Contact")
        email = st.text_input("Email ID")
        pin = st.text_input("4-digit PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Create Account", use_container_width=True)

    if submitted:
        if not name.strip() or not email.strip():
            st.error("Name and email are required.")
            return
        try:
            contact_val = parse_int(contact, "Contact")
            pin_val = parse_pin(pin)
        except ValueError as e:
            st.error(str(e))
            return
        if age < 18:
            st.error("Bank account cannot be created (must be 18 or older).")
            return

        info = {
            "name": name.strip(),
            "age": int(age),
            "contact": contact_val,
            "email": email.strip(),
            "pin": pin_val,
            "accountNo.": generate_account_no(),
            "Balance": 0,
        }
        data.append(info)
        save_data(data)
        st.success("Bank Account Created Successfully...")
        st.info("Save your account number — you need it for every other action.")
        st.json(info)


def page_deposit(data):
    st.subheader("Deposit Money")
    with st.form("deposit_form", clear_on_submit=True):
        acc, pin = login_fields("dep")
        amount = st.number_input("Amount (1 – 10000)", min_value=0, step=100, value=0)
        submitted = st.form_submit_button("Deposit", use_container_width=True)

    if submitted:
        user = authenticate(data, acc, pin)
        if not user:
            return
        if amount <= 0 or amount > 10000:
            st.error("Amount must be between 1 and 10000.")
            return
        user["Balance"] += int(amount)
        save_data(data)
        st.success("Money deposited successfully...")
        st.metric("New balance", user["Balance"])


def page_withdraw(data):
    st.subheader("Withdraw Money")
    with st.form("withdraw_form", clear_on_submit=True):
        acc, pin = login_fields("wd")
        amount = st.number_input("Amount", min_value=0, step=100, value=0)
        submitted = st.form_submit_button("Withdraw", use_container_width=True)

    if submitted:
        user = authenticate(data, acc, pin)
        if not user:
            return
        if amount <= 0:
            st.error("Amount must be greater than 0.")
            return
        if user["Balance"] < amount:
            st.error("Insufficient funds...")
            return
        user["Balance"] -= int(amount)
        save_data(data)
        st.success("Money withdrawn successfully...")
        st.metric("New balance", user["Balance"])


def page_details(data):
    st.subheader("Show Details")
    with st.form("details_form"):
        acc, pin = login_fields("det")
        submitted = st.form_submit_button("Show Details", use_container_width=True)

    if submitted:
        user = authenticate(data, acc, pin)
        if not user:
            return
        st.metric("Balance", user["Balance"])
        rows = {k: str(v) for k, v in user.items() if k != "pin"}  # don't display the PIN
        st.table(rows)


def page_update(data):
    st.subheader("Update Details")
    st.caption("Leave a field empty to keep it unchanged. Account number and balance cannot be changed.")
    with st.form("update_form", clear_on_submit=True):
        acc, pin = login_fields("upd")
        st.divider()
        new_name = st.text_input("New name")
        new_pin = st.text_input("New PIN", type="password", max_chars=4)
        new_age = st.text_input("New age")
        new_email = st.text_input("New email")
        new_contact = st.text_input("New contact")
        submitted = st.form_submit_button("Update Details", use_container_width=True)

    if submitted:
        user = authenticate(data, acc, pin)
        if not user:
            return
        changes = {}
        try:
            if new_name.strip():
                changes["name"] = new_name.strip()
            if new_pin.strip():
                changes["pin"] = parse_pin(new_pin, "New PIN")
            if new_age.strip():
                age = parse_int(new_age, "Age")
                if age < 18:
                    raise ValueError("Age must be 18 or older.")
                changes["age"] = age
            if new_email.strip():
                changes["email"] = new_email.strip()
            if new_contact.strip():
                changes["contact"] = parse_int(new_contact, "Contact")
        except ValueError as e:
            st.error(str(e))
            return
        if not changes:
            st.info("No new details were entered.")
            return
        user.update(changes)
        save_data(data)
        st.success("Details updated successfully...")


def page_delete(data):
    st.subheader("Delete Account")
    st.warning("This permanently removes your account and cannot be undone.")
    with st.form("delete_form", clear_on_submit=True):
        acc, pin = login_fields("del")
        confirm = st.checkbox("I really want to delete my account")
        submitted = st.form_submit_button("Delete Account", use_container_width=True)

    if submitted:
        user = authenticate(data, acc, pin)
        if not user:
            return
        if not confirm:
            st.info("Bypassed — tick the confirmation box to delete.")
            return
        data.remove(user)
        save_data(data)
        st.success("User deleted successfully")


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
PAGES = {
    "Create Account": page_create,
    "Deposit Money": page_deposit,
    "Withdraw Money": page_withdraw,
    "Show Details": page_details,
    "Update Details": page_update,
    "Delete Account": page_delete,
}


def main():
    st.set_page_config(page_title="Bank Management System", page_icon="🏦", layout="centered")
    st.title("🏦 Bank Management System")

    choice = st.sidebar.radio("Menu", list(PAGES.keys()))
    st.sidebar.caption(f"{len(load_data())} account(s) on file")

    # Reload from disk on every run so the page always shows current data.
    PAGES[choice](load_data())


if __name__ == "__main__":
    main()