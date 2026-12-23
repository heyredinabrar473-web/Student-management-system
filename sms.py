"""Student Management System
Install: pip install customtkinter
Run:     python sms.py
Login:   admins / admin123 (until you change it)
"""
import hashlib
import json
import os
from pathlib import Path
from tkinter import messagebox

import customtkinter as ctk

# ---------------- Data ----------------
students = {}        # dictionary: {student_id: {"name", "department", "courses"}}
courses = {}         # dictionary: {course_code: (course_name, credit_hours)}  tuple
student_ids = set()  # set: keeps IDs unique
DEPARTMENTS = ("Computer Science", "Information Technology",
               "Software Engineering", "Accounting")  # tuple
PASSWORD_FILE = Path(__file__).with_name("password.json")


# ---------------- Logic ----------------
def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(),
                               bytes.fromhex(salt), 100_000).hex()


def save_password(username, password):
    salt = os.urandom(16).hex()
    USERS[username] = (salt, hash_password(password, salt))  # tuple
    PASSWORD_FILE.write_text(json.dumps(USERS))


def load_users():
    if PASSWORD_FILE.exists():
        USERS.update(json.loads(PASSWORD_FILE.read_text()))
    else:
        save_password("admin", "admin123")


def check_login(username, password):
    username = username.strip().lower()
    if username not in USERS:
        return False
    salt, saved = USERS[username]
    return hash_password(password, salt) == saved


def change_password(username, current, new, confirm):
    if not check_login(username, current):
        raise ValueError("Current password is wrong.")
    if len(new) < 6:
        raise ValueError("New password needs at least 6 characters.")
    if new != confirm:
        raise ValueError("New passwords do not match.")
    save_password(username, new)
    return "Password changed."


USERS = {}  # dictionary: {username: (salt, password_hash)}
load_users()


def register_student(sid, name, email, age, department):
    sid, name = sid.strip().upper(), name.strip().title()  # string methods
    email, age = email.strip().lower(), age.strip()
    if not sid or not name:
        raise ValueError("Enter both student ID and name.")
    if sid in student_ids:
        raise ValueError("This student ID is already registered.")
    if not name.replace(" ", "").isalpha():
        raise ValueError("Name must contain letters only.")
    user, _, domain = email.partition("@")
    if email and (not user or "." not in domain or " " in email
                  or "@" in domain):
        raise ValueError("Enter a valid email, like name@example.com.")
    if not age.isdecimal() or not 15 <= int(age) <= 100:
        raise ValueError("Age must be a whole number from 15 to 100.")
    student_ids.add(sid)
    students[sid] = {"name": name, "email": email, "age": int(age),
                     "department": department, "courses": {}}
    return f"Student {name} registered."


def add_course(code, name, credit):
    code, name = code.strip().upper(), name.strip().title()
    if not code or not name:
        raise ValueError("Enter both course code and name.")
    if code in courses:
        raise ValueError("This course code already exists.")
    if not credit.strip().isdigit() or int(credit) == 0:
        raise ValueError("Credit hours must be a whole number above 0.")
    courses[code] = (name, int(credit))
    return f"Course {name} added."


def find_student(sid):
    sid = sid.strip().upper()
    if sid not in students:
        raise ValueError("Student not found. Register the student first.")
    return students[sid]


def enroll(sid, code):
    student, code = find_student(sid), code.strip().upper()
    if code not in courses:
        raise ValueError("Course not found. Add the course first.")
    if code in student["courses"]:
        raise ValueError("Student is already registered for this course.")
    student["courses"][code] = None  # no mark yet
    return f"{student['name']} registered for {code}."


def enter_mark(sid, code, mark):
    student, code = find_student(sid), code.strip().upper()
    if code not in student["courses"]:
        raise ValueError("Student is not registered for this course.")
    try:
        value = float(mark)
    except ValueError:
        raise ValueError("Mark must be a number.")
    if not 0 <= value <= 100:
        raise ValueError("Mark must be between 0 and 100.")
    student["courses"][code] = value
    return f"Mark {value:g} saved for {student['name']} in {code}."


def calculate_average(marks):
    return sum(marks) / len(marks) if marks else 0


def get_grade(average):
    for limit, grade in [(90, "A+"), (85,"A"), (80, "A-"), (75, "B+"), (70, "B"), (65,"C+"), (60, "C+"), (50, "D")]:
        if average >= limit:
            return grade
    return "F"


def build_report():
    if not students:
        return "No students registered yet."
    lines = []
    for sid, info in students.items():
        lines.append(f"{sid}  {info['name']}  ({info['department']})")
        lines.append(f"   Email: {info['email'] or 'not given'}   Age: {info['age']}")
        marks = []  # list
        for code, mark in info["courses"].items():
            shown = ("not entered" if mark is None
                     else f"{mark:g}   Grade: {get_grade(mark)}")
            lines.append(f"   {code} {courses[code][0]}: {shown}")
            if mark is not None:
                marks.append(mark)
        if marks:
            avg = calculate_average(marks)
            lines.append(f"   Average: {avg:.2f}   Overall grade: {get_grade(avg)}")
        else:
            lines.append("   Average: no marks yet")
        lines.append("")
    return "\n".join(lines)


# ---------------- GUI ----------------
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Student Management System")
        self.geometry("650x500")
        self.show_login()

    def show_login(self):
        frame = ctk.CTkFrame(self)
        frame.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(frame, text="Sign in", font=("Arial", 22)).pack(pady=15)
        username = ctk.CTkEntry(frame, placeholder_text="Username", width=260)
        username.pack(padx=30, pady=8)
        password = ctk.CTkEntry(frame, placeholder_text="Password",
                                show="*", width=260)
        password.pack(padx=30, pady=8)

        def login(event=None):
            if check_login(username.get(), password.get()):
                self.user = username.get().strip().lower()
                frame.destroy()
                self.show_main()
            else:
                messagebox.showerror("Login failed",
                                     "Wrong username or password.")
                password.delete(0, "end")

        password.bind("<Return>", login)
        ctk.CTkButton(frame, text="Log in", command=login,
                      width=260).pack(pady=20)

    def logout(self):
        if messagebox.askyesno("Log out", "Do you want to log out?"):
            self.logout_button.destroy()
            self.tabs.destroy()
            self.show_login()

    def show_main(self):
        self.logout_button = ctk.CTkButton(self, text="Log out", width=90,
                                           command=self.logout)
        self.logout_button.pack(anchor="e", padx=15, pady=(10, 0))
        self.tabs = ctk.CTkTabview(self, command=self.refresh)
        self.tabs.pack(fill="both", expand=True, padx=15, pady=15)

        self.make_form("Student", ["Student ID", "Full name", "Email (optional)", "Age"], "Register student",
                       register_student, DEPARTMENTS)
        self.make_form("Course", ["Course code", "Course name", "Credit hours"],
                       "Add course", add_course)
        self.make_form("Enroll", ["Student ID", "Course code"],
                       "Register for course", enroll)
        self.make_form("Marks", ["Student ID", "Course code", "Mark (0-100)"],
                       "Save mark", enter_mark)

        self.make_form("Password",
                       ["Current password", "New password", "Confirm password"],
                       "Change password",
                       lambda *values: change_password(self.user, *values))

        report_tab = self.tabs.add("Report")
        self.report = ctk.CTkTextbox(report_tab, font=("Courier", 14))
        self.report.pack(fill="both", expand=True, padx=10, pady=10)
        self.refresh()

    def make_form(self, tab_name, fields, button_text, action, options=None):
        tab = self.tabs.add(tab_name)
        entries = []
        for field in fields:
            entry = ctk.CTkEntry(tab, placeholder_text=field, width=300)
            if "password" in field.lower():
                entry.configure(show="*")
            entry.pack(pady=8)
            entries.append(entry)

        menu = None
        if options:
            menu = ctk.CTkOptionMenu(tab, values=list(options), width=300)
            menu.pack(pady=8)

        def submit():
            values = [e.get() for e in entries]
            if menu:
                values.append(menu.get())
            try:
                message = action(*values)
            except ValueError as error:
                messagebox.showerror("Check your input", str(error))
                return
            messagebox.showinfo("Saved", message)
            for e in entries:
                e.delete(0, "end")

        ctk.CTkButton(tab, text=button_text, command=submit, width=300).pack(pady=15)

    def refresh(self):
        self.report.configure(state="normal")
        self.report.delete("1.0", "end")
        self.report.insert("1.0", build_report())
        self.report.configure(state="disabled")


if __name__ == "__main__":
    ctk.set_appearance_mode("system")
    App().mainloop()
