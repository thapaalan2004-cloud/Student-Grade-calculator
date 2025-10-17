import tkinter as tk
from tkinter import ttk, messagebox

# ============================
#       STUDENT CLASS
# ============================
class Student:
    def __init__(self, name, student_id):
        self._name = name
        self._student_id = student_id
        self._years = {}  # {year: [marks]}
        self._avg = 0.0
        self._grade = "N/A"

    def add_marks(self, year, marks):
        self._years[year] = marks
        self.compute_average()
        self.assign_grade()

    def compute_average(self):
        total = 0
        count = 0
        for marks in self._years.values():
            total += sum(marks)
            count += len(marks)
        self._avg = total / count if count > 0 else 0
        return self._avg

    def compute_year_average(self, year):
        marks = self._years.get(year, [])
        return sum(marks) / len(marks) if marks else 0

    def assign_grade(self):
        avg = self._avg
        if avg >= 70:
            self._grade = "A"
        elif avg >= 60:
            self._grade = "B"
        elif avg >= 50:
            self._grade = "C"
        elif avg >= 40:
            self._grade = "D"
        else:
            self._grade = "F"
        return self._grade

    def remark(self):
        return "Pass" if self._grade != "F" else "Fail"

    def get_name(self):
        return self._name

    def get_student_id(self):
        return self._student_id

    def get_years(self):
        return self._years

    def get_average(self):
        return self._avg

    def get_grade(self):
        return self._grade


# ============================
#     GRADE CALCULATOR APP
# ============================
class GradeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Student Grade Calculator")
        self.geometry("950x600")

        self.students = {}  # {student_id: Student}

        # --- Top Frame ---
        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")

        ttk.Label(top, text="Student Name:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.name_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.name_var, width=28).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(top, text="Student ID:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.id_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.id_var, width=15).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(top, text="Select Year:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.year_var = tk.IntVar(value=1)
        ttk.Combobox(top, textvariable=self.year_var, values=[1, 2, 3], state="readonly").grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(top, text="Number of Modules:").grid(row=1, column=2, padx=5, pady=5, sticky="w")
        self.module_var = tk.IntVar(value=4)
        ttk.Spinbox(top, from_=1, to=20, textvariable=self.module_var, width=6).grid(row=1, column=3, padx=5, pady=5)

        ttk.Button(top, text="Create/Update Fields", command=self.create_fields).grid(row=1, column=4, padx=8, pady=5)

        # --- Marks Frame ---
        self.marks_frame = ttk.LabelFrame(self, text="Module Marks", padding=10)
        self.marks_frame.pack(fill="x", padx=10, pady=10)
        self.mark_vars = []

        # --- Buttons ---
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill="x", padx=10)
        ttk.Button(btn_frame, text="Add/Update Summary", command=self.add_to_summary).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Clear Marks", command=self.clear_marks).pack(side="left", padx=5)

        # --- Summary Table ---
        table_box = ttk.LabelFrame(self, text="Summary", padding=10)
        table_box.pack(fill="both", expand=True, padx=10, pady=10)
        self.table = ttk.Treeview(
            table_box,
            columns=("name", "id", "year", "avg", "grade", "remark"),
            show="headings",
            height=10
        )
        for col, width in zip(["name", "id", "year", "avg", "grade", "remark"], [150, 100, 60, 120, 80, 80]):
            self.table.heading(col, text=col.title(), anchor="center")
            self.table.column(col, width=width, anchor="center")
        self.table.pack(fill="both", expand=True)
        self.table.bind("<Double-1>", self.select_row)

        # --- Status Bar ---
        self.status = tk.StringVar(value="Ready")
        ttk.Label(self, textvariable=self.status).pack(fill="x", padx=10, pady=5)

    def create_fields(self):
        for w in self.marks_frame.winfo_children():
            w.destroy()
        self.mark_vars.clear()

        count = self.module_var.get()
        for i in range(count):
            ttk.Label(self.marks_frame, text=f"Mark {i+1} (Year {self.year_var.get()}):").grid(row=i, column=0, padx=5, pady=2)
            var = tk.StringVar()
            ttk.Entry(self.marks_frame, textvariable=var, width=8).grid(row=i, column=1, padx=5, pady=2)
            self.mark_vars.append(var)

        self.status.set(f"{count} fields created for Year {self.year_var.get()}.")

    def clear_marks(self):
        for var in self.mark_vars:
            var.set("")
        self.status.set("Marks cleared.")

    def add_to_summary(self):
        name = self.name_var.get().strip()
        student_id = self.id_var.get().strip()
        year = int(self.year_var.get())

        # --- Validation ---
        if not name or not name.replace(" ", "").isalpha():
            messagebox.showerror("Error", "Name must contain only letters.")
            return
        if not student_id.isdigit():
            messagebox.showerror("Error", "ID must be a positive integer.")
            return

        marks = []
        for i, var in enumerate(self.mark_vars):
            try:
                m = float(var.get())
                if not (0 <= m <= 100):
                    raise ValueError
                marks.append(m)
            except ValueError:
                messagebox.showerror("Error", f"Invalid mark at module {i+1}. Must be 0-100.")
                return

        # --- Primary Key Check ---
        if student_id in self.students and self.students[student_id].get_name() != name:
            messagebox.showerror("Error", f"Student ID {student_id} already exists with another name.")
            return

        # --- Create or Update Student ---
        stu = self.students.get(student_id, Student(name, student_id))
        self.students[student_id] = stu
        stu.add_marks(year, marks)

        year_avg = stu.compute_year_average(year)
        grade = stu.assign_grade()
        remark = stu.remark()

        # --- Remove old record ---
        for item in self.table.get_children():
            vals = self.table.item(item)["values"]
            if str(vals[1]) == str(student_id) and int(vals[2]) == year:
                self.table.delete(item)
                break

        # --- Insert updated record ---
        self.table.insert("", "end", values=(name, student_id, year, f"{year_avg:.2f}", grade, remark))

        # --- Sort table ---
        items = [(int(self.table.item(i)["values"][1]), i) for i in self.table.get_children()]
        items.sort(key=lambda x: x[0])
        for index, (sid, item_id) in enumerate(items):
            self.table.move(item_id, "", index)

        self.status.set(f"Student {name} (Year {year}) updated and sorted.")
        self.clear_marks()
        self.name_var.set("")
        self.id_var.set("")

    def select_row(self, event):
        row_id = self.table.identify_row(event.y)
        if not row_id:
            return
        data = self.table.item(row_id)["values"]
        name, student_id, year = data[0], data[1], int(data[2])

        self.name_var.set(name)
        self.id_var.set(student_id)
        self.year_var.set(year)

        marks = self.students[student_id].get_years().get(year, [])
        self.module_var.set(len(marks))
        self.create_fields()
        for i, m in enumerate(marks):
            self.mark_vars[i].set(str(m))

        self.status.set(f"Loaded student {name} (Year {year}) for editing.")


# ============================
#         LOGIN WINDOW
# ============================
class LoginWindow:
    def __init__(self, master):
        self.master = master
        master.title("Login Page")
        master.geometry("400x300")
        master.config(bg="#f0f4f7")

        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()

        tk.Label(master, text="🔐 Login Page", font=("Arial", 18, "bold"), bg="#EDECEF").pack(pady=20)

        tk.Label(master, text="Username:", bg="#f0f4f7").pack()
        tk.Entry(master, textvariable=self.username_var, width=30).pack(pady=5)

        tk.Label(master, text="Password:", bg="#f0f4f7").pack()
        self.password_entry = tk.Entry(master, textvariable=self.password_var, width=30, show="*")
        self.password_entry.pack(pady=5)

        self.toggle_btn = tk.Button(master, text="Show", command=self.toggle_password, width=6)
        self.toggle_btn.pack(pady=5)

        tk.Button(master, text="Login", command=self.check_login, bg="#4CAF50", fg="white", width=10).pack(pady=10)
        tk.Button(master, text="Reset", command=self.reset, bg="#f44336", fg="white", width=10).pack()

    def toggle_password(self):
        if self.password_entry.cget("show") == "":
            self.password_entry.config(show="*")
            self.toggle_btn.config(text="Show")
        else:
            self.password_entry.config(show="")
            self.toggle_btn.config(text="Hide")

    def reset(self):
        self.username_var.set("")
        self.password_var.set("")

    def check_login(self):
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()
        if username == "root" and password == "12345":
            messagebox.showinfo("Success", "Login Successful")
            self.master.destroy()
            app = GradeApp()
            app.mainloop()
        else:
            messagebox.showerror("Error", "Invalid Credentials")


# ============================
#            RUN
# ============================
if __name__ == "__main__":
    root = tk.Tk()
    login_page = LoginWindow(root)
    root.mainloop()