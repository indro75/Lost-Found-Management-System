import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

# ---------------- DATABASE CONNECTION ----------------
conn = sqlite3.connect("lost_found.db")
cursor = conn.cursor()

# ---------------- SQL QUERIES ----------------

CREATE_LOST_TABLE = """
CREATE TABLE IF NOT EXISTS lost_items (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_name TEXT NOT NULL,
    category TEXT NOT NULL,
    location_lost TEXT NOT NULL,
    date_lost TEXT NOT NULL,
    reported_by TEXT NOT NULL
)
"""

CREATE_FOUND_TABLE = """
CREATE TABLE IF NOT EXISTS found_items (
    found_id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_name TEXT NOT NULL,
    category TEXT NOT NULL,
    location_found TEXT NOT NULL,
    date_found TEXT NOT NULL,
    submitted_by TEXT NOT NULL
)
"""

INSERT_LOST = """
INSERT INTO lost_items 
(item_name, category, location_lost, date_lost, reported_by)
VALUES (?, ?, ?, ?, ?)
"""

INSERT_FOUND = """
INSERT INTO found_items 
(item_name, category, location_found, date_found, submitted_by)
VALUES (?, ?, ?, ?, ?)
"""

SELECT_LOST = "SELECT * FROM lost_items"
SELECT_FOUND = "SELECT * FROM found_items"

DELETE_ALL_LOST = "DELETE FROM lost_items"
DELETE_ALL_FOUND = "DELETE FROM found_items"

MATCH_QUERY = """
SELECT l.item_name, l.reported_by, f.submitted_by
FROM lost_items l
JOIN found_items f
ON LOWER(l.item_name) = LOWER(f.item_name)
AND LOWER(l.category) = LOWER(f.category)
"""

cursor.execute(CREATE_LOST_TABLE)
cursor.execute(CREATE_FOUND_TABLE)
conn.commit()

# ---------------- FUNCTIONS ----------------

def clear_entries(entries):
    for entry in entries:
        entry.delete(0, tk.END)

def check_match():
    cursor.execute(MATCH_QUERY)
    matches = cursor.fetchall()
    if matches:
        for match in matches:
            messagebox.showinfo(
                "Match Found!",
                f"Item '{match[0]}' reported by {match[1]} "
                f"was found by {match[2]}!"
            )

def report_lost_item():
    if not all([lost_name.get(), lost_category.get(), lost_location.get(),
                lost_date.get(), lost_reported.get()]):
        messagebox.showwarning("Warning", "All fields are required!")
        return

    cursor.execute(INSERT_LOST, (
        lost_name.get(),
        lost_category.get(),
        lost_location.get(),
        lost_date.get(),
        lost_reported.get()
    ))
    conn.commit()

    clear_entries([lost_name, lost_category, lost_location, lost_date, lost_reported])
    messagebox.showinfo("Success", "Lost item reported successfully!")

    check_match()
    view_lost_items()

def add_found_item():
    if not all([found_name.get(), found_category.get(), found_location.get(),
                found_date.get(), found_submitted.get()]):
        messagebox.showwarning("Warning", "All fields are required!")
        return

    cursor.execute(INSERT_FOUND, (
        found_name.get(),
        found_category.get(),
        found_location.get(),
        found_date.get(),
        found_submitted.get()
    ))
    conn.commit()

    clear_entries([found_name, found_category, found_location, found_date, found_submitted])
    messagebox.showinfo("Success", "Found item added successfully!")

    check_match()
    view_found_items()

def view_lost_items():
    tree.delete(*tree.get_children())
    cursor.execute(SELECT_LOST)
    for row in cursor.fetchall():
        tree.insert("", tk.END, values=row)

def view_found_items():
    tree.delete(*tree.get_children())
    cursor.execute(SELECT_FOUND)
    for row in cursor.fetchall():
        tree.insert("", tk.END, values=row)

# 🔥 Reset now deletes ALL records
def reset_database():
    confirm = messagebox.askyesno("Confirm",
                                  "Are you sure you want to delete ALL records?")
    if confirm:
        cursor.execute(DELETE_ALL_LOST)
        cursor.execute(DELETE_ALL_FOUND)
        conn.commit()
        tree.delete(*tree.get_children())
        messagebox.showinfo("Reset Complete", "All records deleted successfully!")

def on_closing():
    conn.close()
    root.destroy()

# ---------------- GUI SETUP ----------------

root = tk.Tk()
root.title("Campus Lost & Found Management System")
root.geometry("1000x650")
root.configure(bg="#fafafa")

title = tk.Label(root,
                 text="Campus Lost & Found Management System",
                 font=("Arial", 20, "bold"),
                 bg="#eef2f3",
                 fg="#2c3e50")
title.pack(pady=15)

# ----------- CENTER CONTAINER -----------
container = tk.Frame(root, bg="#b7e3ee")
container.pack(pady=10)

form_frame = tk.Frame(container, bg="white", bd=2, relief="ridge")
form_frame.pack(padx=20, pady=10)

def create_label_entry(parent, text, row, col):
    tk.Label(parent, text=text, bg="white",
             font=("Arial", 10, "bold")).grid(row=row, column=col,
                                              padx=10, pady=5, sticky="w")
    entry = tk.Entry(parent, width=25)
    entry.grid(row=row, column=col+1, padx=10, pady=5)
    return entry

# ----- Lost Section -----
tk.Label(form_frame, text="Report Lost Item",
         font=("Arial", 14, "bold"),
         bg="white", fg="#2980b9").grid(row=0, column=0, columnspan=2, pady=10)

lost_name = create_label_entry(form_frame, "Item Name", 1, 0)
lost_category = create_label_entry(form_frame, "Category", 2, 0)
lost_location = create_label_entry(form_frame, "Location Lost", 3, 0)
lost_date = create_label_entry(form_frame, "Date Lost", 4, 0)
lost_reported = create_label_entry(form_frame, "Reported By", 5, 0)

tk.Button(form_frame, text="Report Lost Item",
          bg="#3498db", fg="white",
          width=20, command=report_lost_item).grid(row=6, column=0,
                                                   columnspan=2, pady=10)

# ----- Found Section -----
tk.Label(form_frame, text="Add Found Item",
         font=("Arial", 14, "bold"),
         bg="white", fg="#27ae60").grid(row=0, column=2, columnspan=2, pady=10)

found_name = create_label_entry(form_frame, "Item Name", 1, 2)
found_category = create_label_entry(form_frame, "Category", 2, 2)
found_location = create_label_entry(form_frame, "Location Found", 3, 2)
found_date = create_label_entry(form_frame, "Date Found", 4, 2)
found_submitted = create_label_entry(form_frame, "Submitted By", 5, 2)

tk.Button(form_frame, text="Add Found Item",
          bg="#2ecc71", fg="white",
          width=20, command=add_found_item).grid(row=6, column=2,
                                                 columnspan=2, pady=10)

# ---------------- TABLE ----------------
table_frame = tk.Frame(root)
table_frame.pack(padx=20, pady=15, fill="both", expand=True)

columns = ("ID", "Item Name", "Category", "Location", "Date", "Person")

tree = ttk.Treeview(table_frame, columns=columns, show="headings")

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=150, anchor="center")

tree.pack(fill="both", expand=True)

# ---------------- BUTTONS ----------------
button_frame = tk.Frame(root, bg="#fcfbfb")
button_frame.pack(pady=5)

tk.Button(button_frame, text="View Lost Items",
          bg="#9b59b6", fg="white",
          width=20, command=view_lost_items).pack(side="left", padx=10)

tk.Button(button_frame, text="View Found Items",
          bg="#e67e22", fg="white",
          width=20, command=view_found_items).pack(side="left", padx=10)

tk.Button(button_frame, text="Reset All Records",
          bg="#e74c3c", fg="white",
          width=20, command=reset_database).pack(side="left", padx=10)

root.protocol("WM_DELETE_WINDOW", on_closing)
root.mainloop()