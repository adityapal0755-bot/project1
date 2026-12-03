import json
import random
import string
import tkinter as tk
from tkinter import ttk, messagebox

DB_FILE = "data.json"


# ---------------------------------------------------------------
# Backend (same logic as your Bank class, with the bugs fixed)
# ---------------------------------------------------------------
class Bank:
    data = []

    @classmethod
    def load(cls):
        try:
            with open(DB_FILE, "r") as fs:
                cls.data = json.loads(fs.read())
        except Exception:
            cls.data = []

    @classmethod
    def save(cls):
        with open(DB_FILE, "w") as fs:
            fs.write(json.dumps(cls.data, indent=4))

    @classmethod
    def generate_accountno(cls):
        while True:
            digits = random.choices(string.digits, k=3)
            alpha = random.choices(string.ascii_letters, k=2)
            special = random.choices("!@#$%^&*()", k=2)
            acc = digits + alpha + special
            random.shuffle(acc)
            acc = "".join(acc)
            if not any(u["accountNo"] == acc for u in cls.data):
                return acc

    @classmethod
    def find_user(cls, accno, pin):
        for u in cls.data:
            if u["accountNo"] == accno and str(u["pin"]) == str(pin):
                return u
        return None


# ---------------------------------------------------------------
# GUI
# ---------------------------------------------------------------
class BankApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bank Management System")
        self.geometry("560x520")
        self.resizable(False, False)

        ttk.Label(self, text="Bank Management System",
                  font=("Segoe UI", 16, "bold")).pack(pady=10)

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.build_create(self.new_tab(nb, "Create"))
        self.build_deposit(self.new_tab(nb, "Deposit"))
        self.build_withdraw(self.new_tab(nb, "Withdraw"))
        self.build_details(self.new_tab(nb, "Details"))
        self.build_update(self.new_tab(nb, "Update"))
        self.build_delete(self.new_tab(nb, "Delete"))

    # ---------- helpers ----------
    def new_tab(self, nb, title):
        frame = ttk.Frame(nb, padding=20)
        nb.add(frame, text=title)
        frame.columnconfigure(1, weight=1)
        return frame

    def add_field(self, parent, row, label, show=None):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=6)
        var = tk.StringVar()
        ttk.Entry(parent, textvariable=var, show=show or "").grid(
            row=row, column=1, sticky="ew", padx=(10, 0), pady=6)
        return var

    # ---------- 1. Create account ----------
    def build_create(self, f):
        self.c_name = self.add_field(f, 0, "Name")
        self.c_age = self.add_field(f, 1, "Age")
        self.c_contact = self.add_field(f, 2, "Contact")
        self.c_email = self.add_field(f, 3, "Email ID")
        self.c_pin = self.add_field(f, 4, "4-digit PIN", show="*")
        ttk.Button(f, text="Create Account", command=self.create_account).grid(
            row=5, column=0, columnspan=2, pady=15)

    def create_account(self):
        name = self.c_name.get().strip()
        age = self.c_age.get().strip()
        contact = self.c_contact.get().strip()
        email = self.c_email.get().strip()
        pin = self.c_pin.get().strip()

        if not (name and age and contact and email and pin):
            return messagebox.showwarning("Missing data", "Please fill in all fields.")
        if not age.isdigit() or not contact.isdigit():
            return messagebox.showerror("Error", "Age and Contact must be numbers.")
        if int(age) < 18:
            return messagebox.showerror("Error", "You must be 18 or older.")
        if len(pin) != 4 or not pin.isdigit():
            return messagebox.showerror("Error", "PIN must be exactly 4 digits.")

        info = {
            "name": name,
            "age": int(age),
            "contact": contact,
            "email": email,
            "pin": pin,
            "accountNo": Bank.generate_accountno(),
            "balance": 0,
        }
        Bank.data.append(info)
        Bank.save()
        messagebox.showinfo(
            "Success",
            f"Account created successfully!\n\nYour account number is:\n{info['accountNo']}\n\n"
            "Please note it down.")
        for v in (self.c_name, self.c_age, self.c_contact, self.c_email, self.c_pin):
            v.set("")

    # ---------- 2. Deposit ----------
    def build_deposit(self, f):
        self.d_acc = self.add_field(f, 0, "Account No.")
        self.d_pin = self.add_field(f, 1, "PIN", show="*")
        self.d_amt = self.add_field(f, 2, "Amount")
        ttk.Button(f, text="Deposit", command=self.deposit).grid(
            row=3, column=0, columnspan=2, pady=15)

    def deposit(self):
        user = Bank.find_user(self.d_acc.get().strip(), self.d_pin.get().strip())
        if not user:
            return messagebox.showerror("Error", "No such user exists.")
        try:
            amount = int(self.d_amt.get())
        except ValueError:
            return messagebox.showerror("Error", "Enter a valid amount.")
        if amount <= 0 or amount > 10000:
            return messagebox.showerror("Error", "Amount must be between 1 and 10000.")
        user["balance"] += amount
        Bank.save()
        messagebox.showinfo("Success", f"Deposited {amount}.\nNew balance: {user['balance']}")
        self.d_amt.set("")

    # ---------- 3. Withdraw ----------
    def build_withdraw(self, f):
        self.w_acc = self.add_field(f, 0, "Account No.")
        self.w_pin = self.add_field(f, 1, "PIN", show="*")
        self.w_amt = self.add_field(f, 2, "Amount")
        ttk.Button(f, text="Withdraw", command=self.withdraw).grid(
            row=3, column=0, columnspan=2, pady=15)

    def withdraw(self):
        user = Bank.find_user(self.w_acc.get().strip(), self.w_pin.get().strip())
        if not user:
            return messagebox.showerror("Error", "No such user exists.")
        try:
            amount = int(self.w_amt.get())
        except ValueError:
            return messagebox.showerror("Error", "Enter a valid amount.")
        if amount <= 0:
            return messagebox.showerror("Error", "Amount must be positive.")
        if user["balance"] < amount:
            return messagebox.showerror("Error", "Insufficient balance.")
        user["balance"] -= amount
        Bank.save()
        messagebox.showinfo("Success", f"Withdrawn {amount}.\nNew balance: {user['balance']}")
        self.w_amt.set("")

    # ---------- 4. Show details ----------
    def build_details(self, f):
        self.s_acc = self.add_field(f, 0, "Account No.")
        self.s_pin = self.add_field(f, 1, "PIN", show="*")
        ttk.Button(f, text="Show Details", command=self.show_details).grid(
            row=2, column=0, columnspan=2, pady=10)
        self.s_text = tk.Text(f, height=10, width=45, state="disabled")
        self.s_text.grid(row=3, column=0, columnspan=2, pady=5)

    def show_details(self):
        user = Bank.find_user(self.s_acc.get().strip(), self.s_pin.get().strip())
        self.s_text.config(state="normal")
        self.s_text.delete("1.0", "end")
        if not user:
            self.s_text.config(state="disabled")
            return messagebox.showerror("Error", "No such user exists.")
        for k, v in user.items():
            self.s_text.insert("end", f"{k} -> {v}\n")
        self.s_text.config(state="disabled")

    # ---------- 5. Update details ----------
    def build_update(self, f):
        self.u_acc = self.add_field(f, 0, "Account No.")
        self.u_pin = self.add_field(f, 1, "Current PIN", show="*")
        ttk.Label(f, text="Leave a field empty to keep it unchanged "
                          "(account no. & balance can't be changed)",
                  foreground="gray").grid(row=2, column=0, columnspan=2, pady=6)
        self.u_name = self.add_field(f, 3, "New Name")
        self.u_age = self.add_field(f, 4, "New Age")
        self.u_contact = self.add_field(f, 5, "New Contact")
        self.u_email = self.add_field(f, 6, "New Email")
        self.u_newpin = self.add_field(f, 7, "New PIN", show="*")
        ttk.Button(f, text="Update", command=self.update_details).grid(
            row=8, column=0, columnspan=2, pady=12)

    def update_details(self):
        user = Bank.find_user(self.u_acc.get().strip(), self.u_pin.get().strip())
        if not user:
            return messagebox.showerror("Error", "No such user exists.")

        name = self.u_name.get().strip()
        age = self.u_age.get().strip()
        contact = self.u_contact.get().strip()
        email = self.u_email.get().strip()
        newpin = self.u_newpin.get().strip()

        if age and (not age.isdigit() or int(age) < 18):
            return messagebox.showerror("Error", "Age must be a number, 18 or above.")
        if contact and not contact.isdigit():
            return messagebox.showerror("Error", "Contact must be a number.")
        if newpin and (len(newpin) != 4 or not newpin.isdigit()):
            return messagebox.showerror("Error", "PIN must be exactly 4 digits.")

        if name: user["name"] = name
        if age: user["age"] = int(age)
        if contact: user["contact"] = contact
        if email: user["email"] = email
        if newpin: user["pin"] = newpin
        Bank.save()
        messagebox.showinfo("Success", "Details updated successfully.")
        for v in (self.u_name, self.u_age, self.u_contact, self.u_email, self.u_newpin):
            v.set("")

    # ---------- 6. Delete account ----------
    def build_delete(self, f):
        self.x_acc = self.add_field(f, 0, "Account No.")
        self.x_pin = self.add_field(f, 1, "PIN", show="*")
        ttk.Button(f, text="Delete Account", command=self.delete_user).grid(
            row=2, column=0, columnspan=2, pady=15)

    def delete_user(self):
        user = Bank.find_user(self.x_acc.get().strip(), self.x_pin.get().strip())
        if not user:
            return messagebox.showerror("Error", "No such user exists.")
        if messagebox.askyesno("Confirm", "Do you really want to delete your account?"):
            Bank.data.remove(user)
            Bank.save()
            messagebox.showinfo("Success", "User deleted successfully.")
            self.x_acc.set("")
            self.x_pin.set("")


if __name__ == "__main__":
    Bank.load()
    BankApp().mainloop()