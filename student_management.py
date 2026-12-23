import hashlib
import hmac
import os
import re
import sqlite3
import unicodedata
from tkinter import ttk, messagebox

import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.db")

GENDERS = ["Male", "Female"]
DEPARTMENTS = ["Computer Science", "Information Technology", "Engineering",
               "Business", "Medicine", "Law", "Education"]
YEARS = ["Year 1", "Year 2", "Year 3", "Year 4", "Year 5"]

COLUMNS = ("id", "name", "gender", "age", "department", "year", "phone", "email")
HEADINGS = ("Student ID", "Full Name", "Gender", "Age", "Department", "Year", "Phone", "Email")
WIDTHS = (100, 130, 60, 40, 130, 60, 100, 160)

MIN_AGE = 16
# Student ID like NSR/0124/16 = faculty letters / 4 digits / year the student started
ID_PATTERN = r"[A-Z]{2,4}/\d{4}/\d{2}"


# ----------------------------------------------------------------- Helpers
def valid_name(name):
    """Letters (any language), spaces, hyphens, apostrophes and periods only."""
    if len(name) < 2:
        return False
    if unicodedata.category(name[0])[0] != "L":   # must start with a letter
        return False
    for ch in name:
        is_letter = unicodedata.category(ch)[0] in ("L", "M")
        if not (is_letter or ch in " -'."):
            return False
    return True


def hash_password(password, salt=None):
    """Return (salt, hash). Passwords are never stored as plain text."""
    salt = salt or os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), 100_000).hex()
    return salt, digest


# ---------------------------------------------------------------- Database
def get_connection():
    """Open the database and make sure both tables exist."""
    conn = sqlite3.connect(DB_FILE)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS students (
               student_id TEXT PRIMARY KEY,
               name TEXT NOT NULL,
               gender TEXT NOT NULL,
               age INTEGER NOT NULL,
               department TEXT NOT NULL,
               year TEXT NOT NULL,
               phone TEXT NOT NULL UNIQUE,
               email TEXT NOT NULL UNIQUE
           )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS users (
               username TEXT PRIMARY KEY COLLATE NOCASE,
               salt TEXT NOT NULL,
               password_hash TEXT NOT NULL
           )"""
    )
    conn.commit()
    return conn


# ------------------------------------------------------------ Login window
class LoginWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Login - Student Management System")
        self.geometry("420x540")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self.quit)

        self.user = None          # set to the username after a successful login
        self.conn = get_connection()

        ctk.CTkLabel(self, text="Student Management System",
                     font=ctk.CTkFont(size=22, weight="bold")).pack(pady=(30, 5))
        ctk.CTkLabel(self, text="Please sign in to continue",
                     text_color="gray").pack(pady=(0, 10))

        self.tabs = ctk.CTkTabview(self, width=340, height=370)
        self.tabs.pack(padx=20, pady=10)
        login_tab = self.tabs.add("Login")
        register_tab = self.tabs.add("Register")

        # ---- Login tab
        ctk.CTkLabel(login_tab, text="Username", anchor="w").pack(fill="x", padx=20, pady=(15, 2))
        self.login_user = ctk.CTkEntry(login_tab, width=260)
        self.login_user.pack(padx=20)
        ctk.CTkLabel(login_tab, text="Password", anchor="w").pack(fill="x", padx=20, pady=(12, 2))
        self.login_pass = ctk.CTkEntry(login_tab, width=260, show="*")
        self.login_pass.pack(padx=20)

        self.show_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(login_tab, text="Show password", variable=self.show_var,
                        command=self.toggle_password).pack(anchor="w", padx=22, pady=12)
        ctk.CTkButton(login_tab, text="Login", width=260, command=self.login
                      ).pack(pady=10)
        self.login_pass.bind("<Return>", lambda e: self.login())
        self.login_user.bind("<Return>", lambda e: self.login_pass.focus())

        # ---- Register tab
        ctk.CTkLabel(register_tab, text="Choose a username", anchor="w"
                     ).pack(fill="x", padx=20, pady=(10, 2))
        self.reg_user = ctk.CTkEntry(register_tab, width=260)
        self.reg_user.pack(padx=20)
        ctk.CTkLabel(register_tab, text="Password", anchor="w"
                     ).pack(fill="x", padx=20, pady=(10, 2))
        self.reg_pass = ctk.CTkEntry(register_tab, width=260, show="*")
        self.reg_pass.pack(padx=20)
        ctk.CTkLabel(register_tab, text="Confirm password", anchor="w"
                     ).pack(fill="x", padx=20, pady=(10, 2))
        self.reg_confirm = ctk.CTkEntry(register_tab, width=260, show="*")
        self.reg_confirm.pack(padx=20)
        ctk.CTkButton(register_tab, text="Create Account", width=260,
                      command=self.register).pack(pady=20)

        self.login_user.focus()

    def toggle_password(self):
        self.login_pass.configure(show="" if self.show_var.get() else "*")

    def login(self):
        username = self.login_user.get().strip()
        password = self.login_pass.get()
        if not username or not password:
            messagebox.showwarning("Missing Information",
                                   "Please enter both username and password.")
            return
        row = self.conn.execute(
            "SELECT username, salt, password_hash FROM users WHERE username = ?",
            (username,)).fetchone()
        if row is None or not hmac.compare_digest(
                hash_password(password, row[1])[1], row[2]):
            messagebox.showerror("Login Failed", "Incorrect username or password.")
            self.login_pass.delete(0, "end")
            return
        self.user = row[0]
        self.quit()   # ends this window's mainloop; main() then opens the app

    def register(self):
        username = self.reg_user.get().strip()
        password = self.reg_pass.get()
        confirm = self.reg_confirm.get()

        if not username or not password or not confirm:
            messagebox.showwarning("Missing Information", "Please fill in all fields.")
            return
        if len(username) < 3:
            messagebox.showwarning("Invalid Username",
                                   "Username must be at least 3 characters.")
            return
        if len(password) < 4:
            messagebox.showwarning("Weak Password",
                                   "Password must be at least 4 characters.")
            return
        if password != confirm:
            messagebox.showwarning("Password Mismatch", "The passwords do not match.")
            return
        if self.conn.execute("SELECT 1 FROM users WHERE username = ?",
                             (username,)).fetchone():
            messagebox.showerror("Duplicate Username",
                                 f"The username '{username}' is already taken.")
            return

        salt, digest = hash_password(password)
        self.conn.execute("INSERT INTO users VALUES (?, ?, ?)", (username, salt, digest))
        self.conn.commit()
        messagebox.showinfo("Success", "Account created! You can now log in.")

        for entry in (self.reg_user, self.reg_pass, self.reg_confirm):
            entry.delete(0, "end")
        self.tabs.set("Login")
        self.login_user.delete(0, "end")
        self.login_user.insert(0, username)
        self.login_pass.focus()


# ------------------------------------------------------------ Main window
class StudentApp(ctk.CTk):
    def __init__(self, username):
        super().__init__()
        self.title("Student Management System")
        self.geometry("1250x720")
        self.minsize(1100, 660)
        self.protocol("WM_DELETE_WINDOW", self.quit)

        self.username = username
        self.logged_out = False
        self.conn = get_connection()

        # Sorting state: which column, and whether it is reversed
        self.sort_col = None
        self.sort_reverse = False
        self.current_rows = []    # rows currently shown (all records or search results)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.build_topbar()
        self.build_form()
        self.build_table()
        self.load_records()

    # ------------------------------------------------------------- Top bar
    def build_topbar(self):
        bar = ctk.CTkFrame(self, corner_radius=12)
        bar.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 0), sticky="ew")
        bar.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(bar, text="Student Management System",
                     font=ctk.CTkFont(size=18, weight="bold")
                     ).grid(row=0, column=0, padx=20, pady=12, sticky="w")
        ctk.CTkLabel(bar, text=f"Logged in as: {self.username}"
                     ).grid(row=0, column=1, padx=10)
        ctk.CTkButton(bar, text="Logout", width=90, fg_color="gray40",
                      hover_color="gray30", command=self.logout
                      ).grid(row=0, column=2, padx=(0, 15))

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to log out?"):
            self.logged_out = True
            self.quit()

    # ---------------------------------------------------------------- Form
    def build_form(self):
        form = ctk.CTkFrame(self, corner_radius=12)
        form.grid(row=1, column=0, padx=(15, 7), pady=15, sticky="ns")

        ctk.CTkLabel(form, text="Student Details",
                     font=ctk.CTkFont(size=20, weight="bold")
                     ).grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 15))

        self.fields = {}
        spec = [
            ("id", "Student ID", "entry", None),
            ("name", "Full Name", "entry", None),
            ("gender", "Gender", "combo", GENDERS),
            ("age", "Age", "entry", None),
            ("department", "Department", "combo", DEPARTMENTS),
            ("year", "Year", "combo", YEARS),
            ("phone", "Phone", "entry", None),
            ("email", "Email", "entry", None),
        ]
        for i, (key, label, kind, values) in enumerate(spec, start=1):
            ctk.CTkLabel(form, text=label, anchor="w").grid(
                row=i, column=0, padx=(20, 10), pady=7, sticky="w")
            if kind == "entry":
                hint = "e.g. NSR/0124/16" if key == "id" else None
                widget = ctk.CTkEntry(form, width=210, placeholder_text=hint)
            else:
                widget = ctk.CTkComboBox(form, values=values, width=210, state="readonly")
                widget.set("")
            widget.grid(row=i, column=1, padx=(0, 20), pady=7)
            self.fields[key] = widget

        btns = ctk.CTkFrame(form, fg_color="transparent")
        btns.grid(row=9, column=0, columnspan=2, padx=20, pady=(20, 20))
        ctk.CTkButton(btns, text="Add", width=100, command=self.add_student
                      ).grid(row=0, column=0, padx=5, pady=5)
        ctk.CTkButton(btns, text="Update", width=100, command=self.update_student
                      ).grid(row=0, column=1, padx=5, pady=5)
        ctk.CTkButton(btns, text="Delete", width=100, fg_color="#c0392b",
                      hover_color="#962d22", command=self.delete_students
                      ).grid(row=1, column=0, padx=5, pady=5)
        ctk.CTkButton(btns, text="Clear", width=100, fg_color="gray40",
                      hover_color="gray30", command=self.clear_form
                      ).grid(row=1, column=1, padx=5, pady=5)

    # --------------------------------------------------------------- Table
    def build_table(self):
        right = ctk.CTkFrame(self, corner_radius=12)
        right.grid(row=1, column=1, padx=(7, 15), pady=15, sticky="nsew")
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)

        bar = ctk.CTkFrame(right, fg_color="transparent")
        bar.grid(row=0, column=0, columnspan=2, padx=15, pady=15, sticky="ew")
        bar.grid_columnconfigure(0, weight=1)
        self.search_entry = ctk.CTkEntry(
            bar, placeholder_text="Search by Student ID, name, department or year...")
        self.search_entry.grid(row=0, column=0, padx=(0, 10), sticky="ew")
        self.search_entry.bind("<Return>", lambda e: self.search())
        ctk.CTkButton(bar, text="Search", width=90, command=self.search
                      ).grid(row=0, column=1, padx=(0, 10))
        ctk.CTkButton(bar, text="Show All", width=90, fg_color="gray40",
                      hover_color="gray30", command=self.show_all
                      ).grid(row=0, column=2)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#2b2b2b", foreground="white",
                        fieldbackground="#2b2b2b", rowheight=30, borderwidth=0,
                        font=("Segoe UI", 10))
        style.map("Treeview", background=[("selected", "#1f6aa5")])
        style.configure("Treeview.Heading", background="#1f1f1f", foreground="white",
                        relief="flat", font=("Segoe UI", 10, "bold"))
        style.map("Treeview.Heading", background=[("active", "#3a3a3a")])

        # selectmode="extended" allows selecting multiple rows (Ctrl/Shift + click)
        self.tree = ttk.Treeview(right, columns=COLUMNS, show="headings",
                                 selectmode="extended")
        for col, head, w in zip(COLUMNS, HEADINGS, WIDTHS):
            # clicking a heading sorts by that column
            self.tree.heading(col, text=head, command=lambda c=col: self.sort_by(c))
            # minwidth stops columns shrinking, so the scrollbar appears when space is short
            self.tree.column(col, width=w, minwidth=w, anchor="center")
        self.tree.grid(row=1, column=0, padx=(15, 0), pady=0, sticky="nsew")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        vsb = ctk.CTkScrollbar(right, command=self.tree.yview)
        vsb.grid(row=1, column=1, padx=(0, 15), pady=0, sticky="ns")
        hsb = ctk.CTkScrollbar(right, orientation="horizontal", command=self.tree.xview)
        hsb.grid(row=2, column=0, padx=(15, 0), pady=(5, 5), sticky="ew")
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.count_label = ctk.CTkLabel(right, text="", anchor="w")
        self.count_label.grid(row=3, column=0, columnspan=2, padx=15, pady=(0, 10), sticky="w")

    # ------------------------------------------------------------- Helpers
    def get_data(self):
        return {k: w.get().strip() for k, w in self.fields.items()}

    def clear_form(self):
        for key, w in self.fields.items():
            if isinstance(w, ctk.CTkComboBox):
                w.set("")
            else:
                w.delete(0, "end")
        self.tree.selection_remove(self.tree.selection())

    def fill_table(self, rows):
        """Show rows in the table, sorted if the user clicked a column heading."""
        self.current_rows = list(rows)
        shown = self.current_rows
        if self.sort_col:
            idx = COLUMNS.index(self.sort_col)
            if self.sort_col == "age":
                key = lambda r: r[idx]                 # sort ages as numbers
            else:
                key = lambda r: str(r[idx]).lower()    # sort text ignoring case
            shown = sorted(self.current_rows, key=key, reverse=self.sort_reverse)
        self.tree.delete(*self.tree.get_children())
        for r in shown:
            self.tree.insert("", "end", values=r)
        self.count_label.configure(text=f"Records shown: {len(shown)}")

    def sort_by(self, col):
        """Click once to sort A-Z (or low-high); click again to reverse."""
        if self.sort_col == col:
            self.sort_reverse = not self.sort_reverse
        else:
            self.sort_col = col
            self.sort_reverse = False
        for c, head in zip(COLUMNS, HEADINGS):
            arrow = ""
            if c == self.sort_col:
                arrow = " \u25bc" if self.sort_reverse else " \u25b2"
            self.tree.heading(c, text=head + arrow)
        self.fill_table(self.current_rows)

    def load_records(self):
        rows = self.conn.execute(
            "SELECT student_id, name, gender, age, department, year, phone, email "
            "FROM students ORDER BY student_id").fetchall()
        self.fill_table(rows)

    def on_select(self, _event=None):
        selected = self.tree.selection()
        if len(selected) != 1:
            return
        values = self.tree.item(selected[0], "values")
        for key, val in zip(COLUMNS, values):
            w = self.fields[key]
            if isinstance(w, ctk.CTkComboBox):
                w.set(val)
            else:
                w.delete(0, "end")
                w.insert(0, val)

    def validate(self, d):
        """Return an error message, or None if the data is valid."""
        labels = dict(zip(COLUMNS, HEADINGS))
        empty = [labels[k] for k, v in d.items() if not v]
        if empty:
            return "Please fill in all required fields:\n- " + "\n- ".join(empty)
        if not valid_name(d["name"]):
            return ("Full Name can only contain letters, spaces, hyphens, "
                    "apostrophes and periods (no numbers).")
        if not (d["age"].isdigit() and MIN_AGE <= int(d["age"]) <= 100):
            return f"Age must be a number between {MIN_AGE} and 100."
        if not re.fullmatch(r"\+?\d{7,15}", d["phone"]):
            return "Phone must contain 7 to 15 digits (a leading + is allowed)."
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", d["email"]):
            return "Please enter a valid email address."
        return None

    def duplicate_message(self, d, ignore_id=None):
        """Return a message if the ID, phone or email already exists."""
        checks = [("student_id", d["id"], "Student ID"),
                  ("phone", d["phone"], "Phone number"),
                  ("email", d["email"], "Email")]
        for column, value, label in checks:
            sql = f"SELECT 1 FROM students WHERE {column} = ?"
            params = [value]
            if ignore_id:
                sql += " AND student_id != ?"
                params.append(ignore_id)
            if self.conn.execute(sql, params).fetchone():
                return f"{label} '{value}' already exists. Duplicate records are not allowed."
        return None

    # ---------------------------------------------------------- Operations
    def add_student(self):
        d = self.get_data()
        error = self.validate(d)
        if error:
            messagebox.showwarning("Validation Error", error)
            return
        # The ID format is checked only when adding, so older records
        # with a different ID style can still be updated later.
        d["id"] = d["id"].upper()
        if not re.fullmatch(ID_PATTERN, d["id"]):
            messagebox.showwarning(
                "Invalid Student ID",
                "Student ID must look like NSR/0124/16:\n"
                "- 2 to 4 letters (faculty code)\n"
                "- 4 digits\n"
                "- 2 digits (the year the student started)")
            return
        dup = self.duplicate_message(d)
        if dup:
            messagebox.showerror("Duplicate Record", dup)
            return
        self.conn.execute(
            "INSERT INTO students VALUES (?,?,?,?,?,?,?,?)",
            (d["id"], d["name"], d["gender"], int(d["age"]), d["department"],
             d["year"], d["phone"], d["email"]))
        self.conn.commit()
        self.load_records()
        self.clear_form()
        messagebox.showinfo("Success", "Student registered successfully!")

    def update_student(self):
        d = self.get_data()
        error = self.validate(d)
        if error:
            messagebox.showwarning("Validation Error", error)
            return
        exists = self.conn.execute(
            "SELECT 1 FROM students WHERE student_id = ?", (d["id"],)).fetchone()
        if not exists:
            messagebox.showwarning(
                "Not Found",
                "No student with this ID exists.\nSelect a record from the table first "
                "(the Student ID cannot be changed).")
            return
        dup = self.duplicate_message(d, ignore_id=d["id"])
        if dup:
            messagebox.showerror("Duplicate Record", dup)
            return
        self.conn.execute(
            "UPDATE students SET name=?, gender=?, age=?, department=?, year=?, "
            "phone=?, email=? WHERE student_id=?",
            (d["name"], d["gender"], int(d["age"]), d["department"], d["year"],
             d["phone"], d["email"], d["id"]))
        self.conn.commit()
        self.load_records()
        self.clear_form()
        messagebox.showinfo("Success", "Student record updated successfully!")

    def delete_students(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection",
                                   "Select one or more records in the table to delete.")
            return
        count = len(selected)
        text = ("Are you sure you want to delete this record?" if count == 1
                else f"Are you sure you want to delete these {count} records?")
        if not messagebox.askyesno("Confirm Delete", text):
            return
        ids = [self.tree.item(i, "values")[0] for i in selected]
        self.conn.executemany("DELETE FROM students WHERE student_id = ?",
                              [(i,) for i in ids])
        self.conn.commit()
        self.load_records()
        self.clear_form()
        messagebox.showinfo("Deleted", f"{count} record(s) deleted successfully.")

    def search(self):
        keyword = self.search_entry.get().strip()
        if not keyword:
            self.load_records()
            return
        like = f"%{keyword}%"
        rows = self.conn.execute(
            "SELECT student_id, name, gender, age, department, year, phone, email "
            "FROM students WHERE student_id LIKE ? OR name LIKE ? "
            "OR department LIKE ? OR year LIKE ? ORDER BY student_id",
            (like, like, like, like)).fetchall()
        if not rows:
            messagebox.showinfo("No Results",
                                f"No matching record found for '{keyword}'.")
            return
        self.fill_table(rows)

    def show_all(self):
        self.search_entry.delete(0, "end")
        self.load_records()


# -------------------------------------------------------------------- Main
def main():
    """Login -> main app -> (logout returns to login, closing the window exits)."""
    while True:
        login = LoginWindow()
        login.mainloop()
        user = login.user
        login.conn.close()
        login.destroy()
        if not user:          # window was closed without logging in
            break

        app = StudentApp(user)
        app.mainloop()
        logged_out = app.logged_out
        app.conn.close()
        app.destroy()
        if not logged_out:    # window was closed with the X button
            break


if __name__ == "__main__":
    main()