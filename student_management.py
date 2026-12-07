import os
import re
import sqlite3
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
WIDTHS = (90, 150, 70, 50, 150, 70, 110, 190)


class StudentApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Student Management System")
        self.geometry("1250x680")
        self.minsize(1100, 620)

        self.setup_database()
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.build_form()
        self.build_table()
        self.load_records()

    # ------------------------------------------------------------------ DB
    def setup_database(self):
        self.conn = sqlite3.connect(DB_FILE)
        self.conn.execute(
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
        self.conn.commit()

    # ---------------------------------------------------------------- Form
    def build_form(self):
        form = ctk.CTkFrame(self, corner_radius=12)
        form.grid(row=0, column=0, padx=(15, 7), pady=15, sticky="ns")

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
                widget = ctk.CTkEntry(form, width=210)
            else:
                widget = ctk.CTkComboBox(form, values=values, width=210, state="readonly")
                widget.set("")
            widget.grid(row=i, column=1, padx=(0, 20), pady=7)
            self.fields[key] = widget

        # Buttons (2 x 2 grid + clear)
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
        right.grid(row=0, column=1, padx=(7, 15), pady=15, sticky="nsew")
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)

        # Search bar
        bar = ctk.CTkFrame(right, fg_color="transparent")
        bar.grid(row=0, column=0, columnspan=2, padx=15, pady=15, sticky="ew")
        bar.grid_columnconfigure(0, weight=1)
        self.search_entry = ctk.CTkEntry(
            bar, placeholder_text="Search by Student ID, name or department...")
        self.search_entry.grid(row=0, column=0, padx=(0, 10), sticky="ew")
        self.search_entry.bind("<Return>", lambda e: self.search())
        ctk.CTkButton(bar, text="Search", width=90, command=self.search
                      ).grid(row=0, column=1, padx=(0, 10))
        ctk.CTkButton(bar, text="Show All", width=90, fg_color="gray40",
                      hover_color="gray30", command=self.show_all
                      ).grid(row=0, column=2)

        # Treeview styling to match dark theme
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
            self.tree.heading(col, text=head)
            self.tree.column(col, width=w, anchor="center")
        self.tree.grid(row=1, column=0, padx=(15, 0), pady=(0, 15), sticky="nsew")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        sb = ctk.CTkScrollbar(right, command=self.tree.yview)
        sb.grid(row=1, column=1, padx=(0, 15), pady=(0, 15), sticky="ns")
        self.tree.configure(yscrollcommand=sb.set)

        self.count_label = ctk.CTkLabel(right, text="", anchor="w")
        self.count_label.grid(row=2, column=0, columnspan=2, padx=15, pady=(0, 10), sticky="w")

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
        self.tree.delete(*self.tree.get_children())
        for r in rows:
            self.tree.insert("", "end", values=r)
        self.count_label.configure(text=f"Records shown: {len(rows)}")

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
        if not (d["age"].isdigit() and 5 <= int(d["age"]) <= 100):
            return "Age must be a number between 5 and 100."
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
            "FROM students WHERE student_id LIKE ? OR name LIKE ? OR department LIKE ? "
            "ORDER BY student_id", (like, like, like)).fetchall()
        if not rows:
            messagebox.showinfo("No Results",
                                f"No matching record found for '{keyword}'.")
            return
        self.fill_table(rows)

    def show_all(self):
        self.search_entry.delete(0, "end")
        self.load_records()


if __name__ == "__main__":
    app = StudentApp()
    app.mainloop()