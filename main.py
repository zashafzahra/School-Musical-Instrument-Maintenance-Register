
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from pathlib import Path
import os
from datetime import datetime

# Database Connection
data_folder = Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "SchoolMusicRegister"
data_folder.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(data_folder / "instruments.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS instruments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    condition TEXT,
    last_maintenance TEXT,
    next_maintenance TEXT,
    status TEXT,
    remarks TEXT
)
""")

conn.commit()


# Read and Validate Form
def get_data():
    name = name_entry.get().strip()
    quantity = quantity_entry.get().strip()

    if not name or not quantity:
        messagebox.showwarning(
            "Warning", "Enter instrument name and quantity."
        )
        return None

    try:
        quantity = int(quantity)
        if quantity <= 0:
            raise ValueError
    except ValueError:
        messagebox.showwarning(
            "Warning", "Enter a positive whole number."
        )
        return None

    if not condition_box.get() or not status_box.get():
        messagebox.showwarning(
            "Warning", "Select condition and status."
        )
        return None

    try:
        for date in [last_date.get(), next_date.get()]:
            if date.strip():
                datetime.strptime(date.strip(), "%d-%m-%Y")
    except ValueError:
        messagebox.showwarning(
            "Warning", "Use DD-MM-YYYY date format."
        )
        return None

    return (
        name,
        quantity,
        condition_box.get(),
        last_date.get().strip(),
        next_date.get().strip(),
        status_box.get(),
        remarks_entry.get().strip()
    )


# Add Instrument
def add_instrument():
    data = get_data()

    if data is None:
        return

    cursor.execute("""
    INSERT INTO instruments
    (name, quantity, condition, last_maintenance,
    next_maintenance, status, remarks)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, data)

    conn.commit()
    view_records()
    clear_fields()

    messagebox.showinfo("Success", "Instrument added successfully.")


# View Records
def view_records():
    for item in table.get_children():
        table.delete(item)

    cursor.execute("SELECT * FROM instruments ORDER BY id")

    for row in cursor.fetchall():
        table.insert("", "end", values=row)


# Clear Form
def clear_fields():
    name_entry.delete(0, tk.END)
    quantity_entry.delete(0, tk.END)
    condition_box.set("")
    last_date.delete(0, tk.END)
    next_date.delete(0, tk.END)
    status_box.set("")
    remarks_entry.delete(0, tk.END)

    for item in table.selection():
        table.selection_remove(item)


# Select Record
def select_record(event):
    selected = table.selection()

    if not selected:
        return

    values = table.item(selected[0], "values")

    clear_fields()
    table.selection_set(selected[0])

    name_entry.insert(0, values[1])
    quantity_entry.insert(0, values[2])
    condition_box.set(values[3])
    last_date.insert(0, values[4])
    next_date.insert(0, values[5])
    status_box.set(values[6])
    remarks_entry.insert(0, values[7])


# Update Instrument
def update_instrument():
    selected = table.selection()

    if not selected:
        messagebox.showwarning("Warning", "Select a record first.")
        return

    record_id = table.item(selected[0], "values")[0]

    data = get_data()

    if data is None:
        return

    cursor.execute("""
    UPDATE instruments
    SET name=?, quantity=?, condition=?,
    last_maintenance=?, next_maintenance=?,
    status=?, remarks=?
    WHERE id=?
    """, data + (record_id,))

    conn.commit()
    view_records()
    clear_fields()

    messagebox.showinfo("Success", "Instrument updated successfully.")


# Delete Instrument
def delete_instrument():
    selected = table.selection()

    if not selected:
        messagebox.showwarning("Warning", "Select a record first.")
        return

    record_id = table.item(selected[0], "values")[0]

    confirm = messagebox.askyesno(
        "Confirm Delete",
        "Do you want to delete this record?"
    )

    if confirm:
        cursor.execute(
            "DELETE FROM instruments WHERE id=?",
            (record_id,)
        )

        conn.commit()
        view_records()
        clear_fields()

        messagebox.showinfo("Success", "Instrument deleted.")


# Search Instrument
def search_instrument():
    search = search_entry.get().strip()

    for item in table.get_children():
        table.delete(item)

    cursor.execute(
        "SELECT * FROM instruments WHERE name LIKE ?",
        ("%" + search + "%",)
    )

    for row in cursor.fetchall():
        table.insert("", "end", values=row)


# Main Window
root = tk.Tk()
root.title("School Musical Instrument Maintenance Register")
root.geometry("1100x650")
root.configure(bg="#f1f5f9")

# Heading
tk.Label(
    root,
    text="School Musical Instrument Maintenance Register",
    font=("Arial", 22, "bold"),
    bg="#17365D",
    fg="white",
    pady=20
).pack(fill="x")


# Instrument Form
form = tk.LabelFrame(
    root,
    text="Instrument Details",
    font=("Arial", 12, "bold"),
    padx=15,
    pady=15
)

form.pack(fill="x", padx=20, pady=15)


# Instrument Name
tk.Label(form, text="Instrument Name").grid(
    row=0, column=0, padx=10, pady=10
)

name_entry = tk.Entry(form, width=25)
name_entry.grid(row=0, column=1)


# Quantity
tk.Label(form, text="Quantity").grid(
    row=0, column=2, padx=10, pady=10
)

quantity_entry = tk.Entry(form, width=25)
quantity_entry.grid(row=0, column=3)


# Condition
tk.Label(form, text="Condition").grid(
    row=1, column=0, padx=10, pady=10
)

condition_box = ttk.Combobox(
    form,
    values=["Good", "Fair", "Damaged"],
    state="readonly",
    width=22
)

condition_box.grid(row=1, column=1)


# Last Maintenance
tk.Label(form, text="Last Maintenance (DD-MM-YYYY)").grid(
    row=1, column=2, padx=10, pady=10
)

last_date = tk.Entry(form, width=25)
last_date.grid(row=1, column=3)


# Next Maintenance
tk.Label(form, text="Next Maintenance (DD-MM-YYYY)").grid(
    row=2, column=0, padx=10, pady=10
)

next_date = tk.Entry(form, width=25)
next_date.grid(row=2, column=1)


# Maintenance Status
tk.Label(form, text="Maintenance Status").grid(
    row=2, column=2, padx=10, pady=10
)

status_box = ttk.Combobox(
    form,
    values=["Completed", "Pending"],
    state="readonly",
    width=22
)

status_box.grid(row=2, column=3)


# Remarks
tk.Label(form, text="Remarks").grid(
    row=3, column=0, padx=10, pady=10
)

remarks_entry = tk.Entry(form, width=25)
remarks_entry.grid(row=3, column=1)


# Buttons
button_frame = tk.Frame(root, bg="#f1f5f9")
button_frame.pack(pady=10)

buttons = [
    ("Add", "#198754", add_instrument),
    ("Update", "#0d6efd", update_instrument),
    ("Delete", "#dc3545", delete_instrument),
    ("Clear", "#6c757d", clear_fields),
    ("View All", "#17365D", view_records)
]

for text, color, function in buttons:
    tk.Button(
        button_frame,
        text=text,
        bg=color,
        fg="white",
        width=12,
        font=("Arial", 11, "bold"),
        command=function
    ).pack(side="left", padx=5)


# Search Section
search_frame = tk.Frame(root)
search_frame.pack(pady=10)

tk.Label(
    search_frame,
    text="Search Instrument:"
).pack(side="left", padx=5)

search_entry = tk.Entry(search_frame, width=30)
search_entry.pack(side="left", padx=5)

tk.Button(
    search_frame,
    text="Search",
    command=search_instrument
).pack(side="left", padx=5)


# Record Table
columns = (
    "ID",
    "Name",
    "Quantity",
    "Condition",
    "Last Maintenance",
    "Next Maintenance",
    "Status",
    "Remarks"
)

table = ttk.Treeview(
    root,
    columns=columns,
    show="headings",
    selectmode="browse",
    height=10
)

for col in columns:
    table.heading(col, text=col)
    table.column(col, width=120, anchor="center")

table.column("ID", width=50)
table.column("Quantity", width=70)

table.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=10
)

table.bind("<ButtonRelease-1>", select_record)

# Load Saved Records
view_records()


# Close Application
def close_app():
    conn.close()
    root.destroy()


root.protocol("WM_DELETE_WINDOW", close_app)

root.mainloop()
