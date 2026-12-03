import json
import os
import random
import string
import tkinter as tk
from tkinter import ttk, messagebox

DATA_FILE = "data.json"


# --------------------------------------------------------------------------
# Backend (same data format as your original script, so data.json is reusable)
# --------------------------------------------------------------------------
class Bank:
    def __init__(self, path=DATA_FILE):
        self.path = path
        self.data = []
        self._load()

    def _load(self):
        if not os.path.exists(self.path):
            return
        try:
            with open(self.path, "r") as fs:
                self.data = json.loads(fs.read())
        except Exception as err:
            messagebox.showerror("Load error", f"Could not read {self.path}:\n{err}")
            self.data = []

    def _save(self):
        with open(self.path, "w") as fs:
            fs.write(json.dumps(self.data))

    @staticmethod
    def _generate_account_no():
        digits = random.choices(string.digits, k=3)
        alpha = random.choices(string.ascii_letters, k=2)
        special = random.choices("!@#$%^&*()", k=2)
        chars = digits + alpha + special
        random.shuffle(chars)
        return "".join(chars)

    def find_user(self, account_no, pin):
        """Return the matching account dict, or None."""
        for u in self.data:
            if u["accountNo."] == account_no and u["pin"] == pin:
                return u
        return None

    def create_account(self, name, age, contact, email, pin):
        info = {
            "name": name,
            "age": age,
            "contact": contact,
            "email": email,
            "pin": pin,
            "accountNo.": self._generate_account_no(),
            "Balance": 0,
        }
        self.data.append(info)
        self._save()
        return info

    def deposit(self, user, amount):
        user["Balance"] += amount
        self._save()

    def withdraw(self, user, amount):
        user["Balance"] -= amount
        self._save()

    def update(self, user, changes):
        user.update(changes)
        self._save()

    def delete(self, user):
        self.data.remove(user)
        self._save()


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def parse_int(text, field):
    """Convert text to int or raise ValueError with a friendly message."""
    try:
        return int(text.strip())
    except ValueError:
        raise ValueError(f"{field} must be a number.")


def parse_pin(text, field="PIN"):
    value = parse_int(text, field)
    # PIN is stored as an int (like your original), so a leading 0 would be lost.
    if len(str(value)) != 4 or text.strip().startswith("0"):
        raise ValueError(f"{field} must be exactly 4 digits and cannot start with 0.")
    return value


class Tab(ttk.Frame):
    """Base class: builds labelled entry rows into a form."""

    def __init__(self, parent, bank):
        super().__init__(parent, padding=20)
        self.bank = bank
        self.vars = {}
        self.columnconfigure(1, weight=1)
        self._row = 0

    def add_field(self, key, label, secret=False):
        ttk.Label(self, text=label).grid(row=self._row, column=0, sticky="w", pady=6, padx=(0, 12))
        var = tk.StringVar()
        ttk.Entry(self, textvariable=var, show="*" if secret else "", width=34).grid(
            row=self._row, column=1, sticky="ew", pady=6
        )
        self.vars[key] = var
        self._row += 1

    def add_button(self, text, command):
        ttk.Button(self, text=text, command=command).grid(
            row=self._row, column=0, columnspan=2, pady=(14, 0), sticky="ew"
        )
        self._row += 1

    def get(self, key):
        return self.vars[key].get().strip()

    def clear(self, *keys):
        for k in keys or self.vars:
            self.vars[k].set("")

    def login(self):
        """Verify account number + PIN fields. Returns user dict or None (shows error)."""
        try:
            pin = parse_pin(self.get("pin"))
        except ValueError as e:
            messagebox.showerror("Invalid input", str(e))
            return None
        user = self.bank.find_user(self.get("acc"), pin)
        if user is None:
            messagebox.showerror("Not found", "No such user exists (check account number and PIN).")
        return user


# --------------------------------------------------------------------------
# Tabs
# --------------------------------------------------------------------------
class CreateTab(Tab):
    def __init__(self, parent, bank):
        super().__init__(parent, bank)
        self.add_field("name", "Name")
        self.add_field("age", "Age")
        self.add_field("contact", "Contact")
        self.add_field("email", "Email ID")
        self.add_field("pin", "4-digit PIN", secret=True)
        self.add_button("Create Account", self.submit)

    def submit(self):
        name, email = self.get("name"), self.get("email")
        if not name or not email:
            messagebox.showerror("Invalid input", "Name and email are required.")
            return
        try:
            age = parse_int(self.get("age"), "Age")
            contact = parse_int(self.get("contact"), "Contact")
            pin = parse_pin(self.get("pin"))
        except ValueError as e:
            messagebox.showerror("Invalid input", str(e))
            return
        if age < 18:
            messagebox.showerror("Not allowed", "Bank account cannot be created (must be 18 or older).")
            return

        info = self.bank.create_account(name, age, contact, email, pin)
        details = "\n".join(f"{k} : {v}" for k, v in info.items())
        messagebox.showinfo("Account created", f"Bank Account Created Successfully...\n\n{details}")
        self.clear()


class DepositTab(Tab):
    def __init__(self, parent, bank):
        super().__init__(parent, bank)
        self.add_field("acc", "Account number")
        self.add_field("pin", "4-digit PIN", secret=True)
        self.add_field("amount", "Amount")
        self.add_button("Deposit", self.submit)

    def submit(self):
        user = self.login()
        if not user:
            return
        try:
            amount = parse_int(self.get("amount"), "Amount")
        except ValueError as e:
            messagebox.showerror("Invalid input", str(e))
            return
        if amount <= 0 or amount > 10000:
            messagebox.showerror("Invalid amount", "Amount must be between 1 and 10000.")
            return
        self.bank.deposit(user, amount)
        messagebox.showinfo("Success", f"Money deposited successfully.\nNew balance: {user['Balance']}")
        self.clear("pin", "amount")


class WithdrawTab(Tab):
    def __init__(self, parent, bank):
        super().__init__(parent, bank)
        self.add_field("acc", "Account number")
        self.add_field("pin", "4-digit PIN", secret=True)
        self.add_field("amount", "Amount")
        self.add_button("Withdraw", self.submit)

    def submit(self):
        user = self.login()
        if not user:
            return
        try:
            amount = parse_int(self.get("amount"), "Amount")
        except ValueError as e:
            messagebox.showerror("Invalid input", str(e))
            return
        if amount <= 0:
            messagebox.showerror("Invalid amount", "Amount must be greater than 0.")
            return
        if user["Balance"] < amount:
            messagebox.showerror("Insufficient funds", "Insufficient funds...")
            return
        self.bank.withdraw(user, amount)
        messagebox.showinfo("Success", f"Money withdrawn successfully.\nNew balance: {user['Balance']}")
        self.clear("pin", "amount")


class DetailsTab(Tab):
    def __init__(self, parent, bank):
        super().__init__(parent, bank)
        self.add_field("acc", "Account number")
        self.add_field("pin", "4-digit PIN", secret=True)
        self.add_button("Show Details", self.submit)
        self.output = tk.Text(self, height=10, width=40, state="disabled", relief="flat")
        self.output.grid(row=self._row, column=0, columnspan=2, pady=(14, 0), sticky="nsew")

    def _write(self, text):
        self.output.config(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.config(state="disabled")

    def submit(self):
        user = self.login()
        if not user:
            self._write("")
            return
        self._write("\n".join(f"{k} -> {v}" for k, v in user.items()))
        self.clear("pin")


class UpdateTab(Tab):
    def __init__(self, parent, bank):
        super().__init__(parent, bank)
        self.add_field("acc", "Account number")
        self.add_field("pin", "Current PIN", secret=True)
        ttk.Separator(self).grid(row=self._row, column=0, columnspan=2, sticky="ew", pady=10)
        self._row += 1
        ttk.Label(
            self,
            text="Leave a field empty to keep it unchanged.\nAccount number and balance cannot be changed.",
            foreground="gray",
        ).grid(row=self._row, column=0, columnspan=2, sticky="w")
        self._row += 1
        self.add_field("name", "New name")
        self.add_field("new_pin", "New PIN", secret=True)
        self.add_field("age", "New age")
        self.add_field("email", "New email")
        self.add_field("contact", "New contact")
        self.add_button("Update Details", self.submit)

    def submit(self):
        user = self.login()
        if not user:
            return
        changes = {}
        try:
            if self.get("name"):
                changes["name"] = self.get("name")
            if self.get("new_pin"):
                changes["pin"] = parse_pin(self.get("new_pin"), "New PIN")
            if self.get("age"):
                age = parse_int(self.get("age"), "Age")
                if age < 18:
                    raise ValueError("Age must be 18 or older.")
                changes["age"] = age
            if self.get("email"):
                changes["email"] = self.get("email")
            if self.get("contact"):
                changes["contact"] = parse_int(self.get("contact"), "Contact")
        except ValueError as e:
            messagebox.showerror("Invalid input", str(e))
            return
        if not changes:
            messagebox.showinfo("Nothing to update", "No new details were entered.")
            return
        self.bank.update(user, changes)
        messagebox.showinfo("Success", "Details updated successfully...")
        self.clear()


class DeleteTab(Tab):
    def __init__(self, parent, bank):
        super().__init__(parent, bank)
        self.add_field("acc", "Account number")
        self.add_field("pin", "4-digit PIN", secret=True)
        self.add_button("Delete Account", self.submit)

    def submit(self):
        user = self.login()
        if not user:
            return
        if messagebox.askyesno("Confirm", "Do you really want to delete your account?\nThis cannot be undone."):
            self.bank.delete(user)
            messagebox.showinfo("Deleted", "User deleted successfully")
            self.clear()
        else:
            messagebox.showinfo("Cancelled", "Bypassed")
            self.clear("pin")


# --------------------------------------------------------------------------
# Main window
# --------------------------------------------------------------------------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bank Management System")
        self.geometry("460x470")
        self.minsize(440, 440)

        bank = Bank()

        ttk.Label(self, text="Bank Management System", font=("Segoe UI", 16, "bold")).pack(pady=(14, 4))

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        for title, cls in [
            ("Create", CreateTab),
            ("Deposit", DepositTab),
            ("Withdraw", WithdrawTab),
            ("Details", DetailsTab),
            ("Update", UpdateTab),
            ("Delete", DeleteTab),
        ]:
            notebook.add(cls(notebook, bank), text=title)


if __name__ == "__main__":
    App().mainloop()