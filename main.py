import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import mysql.connector
from datetime import date, timedelta

# ---------------- Settings ----------------
ADMIN_PASSWORD = "admin123"
MAX_BORROW_DAYS = 3

DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = ""
DB_NAME = "iskolend_db"

# ---------------- Database helper ----------------
def run(sql, values=(), fetch=False):
    """Run one SQL command. Returns rows if fetch=True, else the last inserted id."""
    db = mysql.connector.connect(host=DB_HOST, user=DB_USER,
                                 password=DB_PASSWORD, database=DB_NAME)
    cur = db.cursor()
    cur.execute(sql, values)
    if fetch:
        result = cur.fetchall()
    else:
        db.commit()
        result = cur.lastrowid
    cur.close()
    db.close()
    return result


# ---------------- Admin check ----------------
def check_admin():
    password = simpledialog.askstring("Admin", "Enter admin password:", show="*")
    if password is None:
        return False
    if password == ADMIN_PASSWORD:
        return True
    else:
        messagebox.showerror("Error", "Wrong password. Access denied.")
        return False


# ---------------- Terms and Conditions ----------------
TERMS = """TERMS AND CONDITIONS

1. The borrower must provide complete and accurate information.
2. The borrower is responsible for the equipment from the time it is borrowed until it is returned to the admin.
3. Equipment may be borrowed for a maximum of 3 days only.
4. Equipment must be returned on or before the due date. Overdue items are flagged in the system.
5. The borrower must replace or pay for any equipment that is lost or damaged.
6. Only the admin can mark an item as returned or delete a record.
7. Personal information is used only for borrowing records and will not be shared.
8. The admin may refuse a request if the equipment is unavailable or if the borrower has overdue items.
"""

accepted = False


def show_terms():
    global accepted
    terms = tk.Tk()
    terms.title("iSkoLend - Terms and Conditions")
    terms.geometry("500x400")

    box = tk.Text(terms, wrap="word", height=15)
    scroll = tk.Scrollbar(terms, command=box.yview)
    box.config(yscrollcommand=scroll.set)
    box.insert("1.0", TERMS)
    box.config(state="disabled")
    scroll.pack(side="right", fill="y")
    box.pack(fill="both", expand=True, padx=5, pady=5)

    agree = tk.IntVar()

    def toggle():
        if agree.get() == 1:
            accept_btn.config(state="normal")
        else:
            accept_btn.config(state="disabled")

    def accept():
        global accepted
        accepted = True
        terms.destroy()

    def decline():
        terms.destroy()

    ttk.Checkbutton(terms, text="I have read and agree to the Terms and Conditions",
                    variable=agree, command=toggle).pack(pady=5)
    accept_btn = ttk.Button(terms, text="Accept", state="disabled", command=accept)
    accept_btn.pack(side="left", expand=True, pady=10)
    ttk.Button(terms, text="Decline", command=decline).pack(side="left", expand=True, pady=10)

    terms.mainloop()


# ---------------- Main window ----------------
def start_main():
    root = tk.Tk()
    root.title("iSkoLend: School Equipment Borrowing System")
    root.geometry("1050x760")

    # simple colors for the tables
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview", rowheight=24, font=("Arial", 10))
    style.configure("Treeview.Heading", font=("Arial", 10, "bold"),
                    background="#1f4e79", foreground="white")

    equipment_ids = {}   # equipment name -> equipment id
    entries = {}         # form field name -> Entry box

    tk.Label(root, text="iSkoLend: School Equipment Borrowing System",
             font=("Arial", 16, "bold"), bg="#1f4e79", fg="white",
             pady=8).pack(fill="x")

    # ---------- Equipment panel ----------
    eq_frame = tk.LabelFrame(root, text="Equipment")
    eq_frame.pack(fill="x", padx=10, pady=3)

    eq_tree = ttk.Treeview(eq_frame, columns=("ID", "Equipment", "Total", "Available"),
                           show="headings", height=5)
    for col in ("ID", "Equipment", "Total", "Available"):
        eq_tree.heading(col, text=col)
        eq_tree.column(col, width=100)
    eq_tree.column("ID", width=50)
    eq_tree.column("Equipment", width=300)
    eq_tree.pack(side="left", padx=(5, 0), pady=5)
    eq_scroll = ttk.Scrollbar(eq_frame, orient="vertical", command=eq_tree.yview)
    eq_tree.configure(yscrollcommand=eq_scroll.set)
    eq_scroll.pack(side="left", fill="y", pady=5)

    # ---------- Borrow form ----------
    form = tk.LabelFrame(root, text="Borrow Form")
    form.pack(fill="x", padx=10, pady=3)

    fields = ["Name", "Section", "Course", "Student No.", "Email", "Contact No."]
    for i in range(len(fields)):
        tk.Label(form, text=fields[i]).grid(row=i // 3, column=(i % 3) * 2, padx=5, pady=3, sticky="e")
        entry = tk.Entry(form, width=22)
        entry.grid(row=i // 3, column=(i % 3) * 2 + 1, padx=5, pady=3)
        entries[fields[i]] = entry

    tk.Label(form, text="Equipment").grid(row=2, column=0, padx=5, pady=3, sticky="e")
    equipment_box = ttk.Combobox(form, state="readonly", width=34)
    equipment_box.grid(row=2, column=1, padx=5, pady=3)

    tk.Label(form, text="Number of Days").grid(row=2, column=2, padx=5, pady=3, sticky="e")
    days_list = []
    for d in range(1, MAX_BORROW_DAYS + 1):
        days_list.append(str(d))
    days_box = ttk.Combobox(form, values=days_list, state="readonly", width=20)
    days_box.set("1")
    days_box.grid(row=2, column=3, padx=5, pady=3)

    due_label = tk.Label(form, text="")
    due_label.grid(row=2, column=4, columnspan=2, padx=5, pady=3)

    def update_due_label(event=None):
        due = date.today() + timedelta(days=int(days_box.get()))
        due_label.config(text="Due date: " + str(due))

    days_box.bind("<<ComboboxSelected>>", update_due_label)
    update_due_label()

    # ---------- Borrowed list ----------
    list_frame = tk.LabelFrame(root, text="Borrowed List")
    list_frame.pack(fill="both", expand=True, padx=10, pady=3)

    search_frame = tk.Frame(list_frame)
    search_frame.pack(fill="x", pady=3)
    tk.Label(search_frame, text="Search by Borrow ID:").pack(side="left", padx=5)
    search_entry = tk.Entry(search_frame, width=10)
    search_entry.pack(side="left")

    columns = ("ID", "Equipment", "Borrower", "Section", "Date Borrowed",
               "Due Date", "Date Returned", "Status")
    tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=8)
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=110)
    tree.column("ID", width=40)
    tree.column("Equipment", width=220)
    tree.tag_configure("overdue", background="#ff9999")
    tree.tag_configure("returned", background="#b3ffb3")

    warning_label = tk.Label(list_frame, text="", fg="red", justify="left")

    # ---------- Functions ----------
    def load_equipment():
        for row in eq_tree.get_children():
            eq_tree.delete(row)
        rows = run("SELECT equipment_id, equipment_name, total_qty, available_qty "
                   "FROM equipment", fetch=True)
        names = []
        equipment_ids.clear()
        for row in rows:
            eq_tree.insert("", "end", values=row)
            names.append(row[1])
            equipment_ids[row[1]] = row[0]
        equipment_box.config(values=names)

    def load_borrowed_list(borrow_id=None):
        for row in tree.get_children():
            tree.delete(row)

        sql = ("SELECT b.borrow_id, e.equipment_name, b.borrower_name, b.section, "
               "b.date_borrowed, b.due_date, b.date_returned, b.status "
               "FROM borrowings b JOIN equipment e ON b.equipment_id = e.equipment_id ")
        if borrow_id is None:
            rows = run(sql + "ORDER BY b.borrow_id", fetch=True)
        else:
            rows = run(sql + "WHERE b.borrow_id = %s", (borrow_id,), fetch=True)

        today = date.today()
        warnings = []
        for row in rows:
            row = list(row)
            tag = ""
            if row[7] == "Borrowed" and row[5] < today:
                days_late = (today - row[5]).days
                row[7] = "OVERDUE"
                tag = "overdue"
                warnings.append("Borrow ID " + str(row[0]) + " is " + str(days_late) + " day(s) late!")
            elif row[7] == "Returned":
                tag = "returned"
            if row[6] is None:
                row[6] = ""
            tree.insert("", "end", values=row, tags=(tag,))

        warning_label.config(text="\n".join(warnings))

    def clear_form():
        for name in fields:
            entries[name].delete(0, "end")
        equipment_box.set("")
        days_box.set("1")
        update_due_label()

    def get_selected_id():
        selected = tree.selection()
        if not selected:
            return None
        return tree.item(selected[0])["values"][0]

    def borrow_item():
        # check empty fields
        for name in fields:
            if entries[name].get().strip() == "":
                messagebox.showwarning("Error", "Please fill in all fields")
                return
        if equipment_box.get() == "":
            messagebox.showwarning("Error", "Please fill in all fields")
            return
        if "@" not in entries["Email"].get():
            messagebox.showwarning("Error", "Email must contain an @ sign")
            return

        equipment_id = equipment_ids[equipment_box.get()]
        days = int(days_box.get())

        # check availability
        rows = run("SELECT available_qty FROM equipment WHERE equipment_id = %s",
                   (equipment_id,), fetch=True)
        if rows[0][0] <= 0:
            messagebox.showwarning("Not available", "No available item")
            return

        today = date.today()
        due = today + timedelta(days=days)
        new_id = run("INSERT INTO borrowings (borrower_name, section, course, email, "
                     "contact_no, student_no, equipment_id, date_borrowed, due_date, status) "
                     "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'Borrowed')",
                     (entries["Name"].get(), entries["Section"].get(), entries["Course"].get(),
                      entries["Email"].get(), entries["Contact No."].get(),
                      entries["Student No."].get(), equipment_id, today, due))
        run("UPDATE equipment SET available_qty = available_qty - 1 WHERE equipment_id = %s",
            (equipment_id,))

        messagebox.showinfo("Success", "Item borrowed!\nYour Borrow ID is: " + str(new_id)
                            + "\nDue date: " + str(due))
        load_equipment()
        load_borrowed_list()

        if messagebox.askyesno("Borrow another item?", "Borrow another item?"):
            equipment_box.set("")          # keep the borrower's details
        else:
            clear_form()

    def return_item():
        if not check_admin():
            return
        borrow_id = simpledialog.askinteger("Return", "Enter Borrow ID:",
                                            initialvalue=get_selected_id())
        if borrow_id is None:
            return
        rows = run("SELECT status, equipment_id FROM borrowings WHERE borrow_id = %s",
                   (borrow_id,), fetch=True)
        if len(rows) == 0:
            messagebox.showerror("Error", "No record found with that ID.")
        elif rows[0][0] == "Returned":
            messagebox.showinfo("Info", "Item already returned.")
        else:
            run("UPDATE borrowings SET status = 'Returned', date_returned = %s "
                "WHERE borrow_id = %s", (date.today(), borrow_id))
            run("UPDATE equipment SET available_qty = available_qty + 1 "
                "WHERE equipment_id = %s", (rows[0][1],))
            messagebox.showinfo("Success", "Item returned")
            load_equipment()
            load_borrowed_list()

    def delete_record():
        borrow_id = get_selected_id()
        if borrow_id is None:
            messagebox.showwarning("Error", "Please select a record first.")
            return
        if not check_admin():
            return
        rows = run("SELECT status, equipment_id FROM borrowings WHERE borrow_id = %s",
                   (borrow_id,), fetch=True)
        if len(rows) == 0:
            messagebox.showerror("Error", "No record found with that ID.")
            return
        if rows[0][0] == "Borrowed":
            run("UPDATE equipment SET available_qty = available_qty + 1 "
                "WHERE equipment_id = %s", (rows[0][1],))
        run("DELETE FROM borrowings WHERE borrow_id = %s", (borrow_id,))
        messagebox.showinfo("Success", "Record deleted")
        load_equipment()
        load_borrowed_list()

    def update_record():
        borrow_id = get_selected_id()
        if borrow_id is None:
            messagebox.showwarning("Error", "Select a record in the list first.")
            return
        for name in fields:
            if entries[name].get().strip() == "":
                messagebox.showwarning("Error", "Please fill in all fields")
                return
        if "@" not in entries["Email"].get():
            messagebox.showwarning("Error", "Email must contain an @ sign")
            return

        rows = run("SELECT date_borrowed FROM borrowings WHERE borrow_id = %s",
                   (borrow_id,), fetch=True)
        due = rows[0][0] + timedelta(days=int(days_box.get()))
        run("UPDATE borrowings SET borrower_name = %s, section = %s, course = %s, "
            "email = %s, contact_no = %s, student_no = %s, due_date = %s "
            "WHERE borrow_id = %s",
            (entries["Name"].get(), entries["Section"].get(), entries["Course"].get(),
             entries["Email"].get(), entries["Contact No."].get(),
             entries["Student No."].get(), due, borrow_id))
        messagebox.showinfo("Success", "Record updated")
        load_borrowed_list()

    def search_record():
        text = search_entry.get().strip()
        if text == "":
            load_borrowed_list()
            return
        if not text.isdigit():
            messagebox.showerror("Error", "Borrow ID must be a number.")
            return
        load_borrowed_list(int(text))

    def on_select(event):
        # fill the form with the selected record so it can be updated
        borrow_id = get_selected_id()
        if borrow_id is None:
            return
        rows = run("SELECT borrower_name, section, course, student_no, email, contact_no, "
                   "DATEDIFF(due_date, date_borrowed) FROM borrowings WHERE borrow_id = %s",
                   (borrow_id,), fetch=True)
        if len(rows) == 0:
            return
        r = rows[0]
        values = [r[0], r[1], r[2], r[3], r[4], r[5]]
        for i in range(len(fields)):
            entries[fields[i]].delete(0, "end")
            entries[fields[i]].insert(0, values[i])
        if 1 <= r[6] <= MAX_BORROW_DAYS:
            days_box.set(str(r[6]))

    # ---------- Admin: equipment management ----------
    def add_equipment():
        if not check_admin():
            return
        name = simpledialog.askstring("Add Equipment", "Equipment name:")
        if name is None or name.strip() == "":
            return
        total = simpledialog.askinteger("Add Equipment", "Total quantity:", minvalue=1)
        if total is None:
            return
        try:
            run("INSERT INTO equipment (equipment_name, total_qty, available_qty) "
                "VALUES (%s, %s, %s)", (name.strip(), total, total))
            messagebox.showinfo("Success", "Equipment added")
            load_equipment()
        except mysql.connector.Error:
            messagebox.showerror("Error", "That equipment already exists.")

    def edit_quantity():
        selected = eq_tree.selection()
        if not selected:
            messagebox.showwarning("Error", "Select an equipment first.")
            return
        if not check_admin():
            return
        equipment_id = eq_tree.item(selected[0])["values"][0]
        new_total = simpledialog.askinteger("Edit Quantity", "New total quantity:", minvalue=0)
        if new_total is None:
            return
        rows = run("SELECT COUNT(*) FROM borrowings WHERE equipment_id = %s "
                   "AND status = 'Borrowed'", (equipment_id,), fetch=True)
        borrowed = rows[0][0]
        if new_total < borrowed:
            messagebox.showerror("Error", "Total cannot be less than the " + str(borrowed)
                                 + " item(s) currently borrowed.")
            return
        run("UPDATE equipment SET total_qty = %s, available_qty = %s WHERE equipment_id = %s",
            (new_total, new_total - borrowed, equipment_id))
        messagebox.showinfo("Success", "Quantity updated")
        load_equipment()

    # ---------- Buttons ----------
    tk.Button(eq_frame, text="Add Equipment (Admin)", command=add_equipment).pack(pady=5, padx=10)
    tk.Button(eq_frame, text="Edit Quantity (Admin)", command=edit_quantity).pack(pady=5, padx=10)

    tk.Button(form, text="Borrow", width=12, bg="#4caf50", fg="white", command=borrow_item).grid(row=3, column=1, pady=5)
    tk.Button(form, text="Clear", width=12, command=clear_form).grid(row=3, column=2, pady=5)

    tk.Button(search_frame, text="Search", command=search_record).pack(side="left", padx=5)
    tk.Button(search_frame, text="Update", command=update_record).pack(side="left", padx=5)
    tk.Button(search_frame, text="Return (Admin)", bg="#ffb74d", command=return_item).pack(side="left", padx=5)
    tk.Button(search_frame, text="Delete (Admin)", bg="#e57373", command=delete_record).pack(side="left", padx=5)
    tk.Button(search_frame, text="Refresh", command=lambda: load_borrowed_list()).pack(side="left", padx=5)

    tree_scroll = ttk.Scrollbar(list_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=tree_scroll.set)
    warning_label.pack(side="bottom", anchor="w", padx=5)
    tree_scroll.pack(side="right", fill="y")
    tree.pack(fill="both", expand=True, padx=(5, 0))
    tree.bind("<<TreeviewSelect>>", on_select)

    # ---------- Start ----------
    load_equipment()
    load_borrowed_list()
    root.mainloop()


# ---------------- Program start ----------------
try:
    run("SELECT 1 FROM equipment LIMIT 1", fetch=True)
except mysql.connector.Error as error:
    print("Cannot connect to the database. Is MySQL running in XAMPP?")
    print(error)
else:
    show_terms()
    if accepted:
        start_main()
