# Student Management System

A desktop application for managing student records, built with Python, CustomTkinter and SQLite.
It is meant for staff (registrars and administrators), so users must log in before they can see any records.

![Screenshot](screenshot.png)
<!-- Replace screenshot.png with a real screenshot of the app and put the file in this folder. -->

## Features

- **Login and registration** with hashed (salted) passwords, plus a Logout button
- **Add, update and delete** student records, with a confirmation before deleting one or several records
- **Table view** (Treeview) with multi-select, a vertical and horizontal scrollbar, and click-to-sort column headings (click again to reverse)
- **Search** by Student ID, name, department or year, with a message when nothing matches
- **Validation**
  - required fields cannot be empty
  - names must contain letters only (spaces, hyphens, apostrophes and periods are allowed)
  - minimum age is 16
  - phone and email format checks
  - duplicate Student ID, phone number or email is rejected
  - new Student IDs must follow the format `NSR/0124/16` (faculty letters / 4 digits / year the student started)
- Success messages after adding, updating and deleting

## Requirements

- Python 3.10 or newer
- CustomTkinter

```
pip install customtkinter
```

## How to run

1. (Optional) Add 12 sample students. This is safe to run more than once and never deletes data:
   ```
   python seed.py
   ```
2. Start the app:
   ```
   python student_management.py
   ```
3. On the first run, open the **Register** tab, create an account, then log in.

## Files

| File | Purpose |
|------|---------|
| `student_management.py` | The whole application (login window, main window, database) |
| `seed.py` | Adds sample students for testing and demos |
| `students.db` | SQLite database, created automatically on first run (not uploaded to GitHub) |