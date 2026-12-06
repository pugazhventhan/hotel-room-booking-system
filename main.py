
import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from datetime import datetime


# ------------------- MySQL Connection -------------------

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="password",  # Change if needed
    database="hotel"
)

cursor = db.cursor()


# ------------------- Create Table -------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    room_no INT NOT NULL,
    room_type VARCHAR(50) NOT NULL,
    guest_name VARCHAR(100) NOT NULL,
    checkin_date DATE NOT NULL,
    checkout_date DATE NOT NULL,
    rent_amount DECIMAL(10,2) DEFAULT 0,
    paid_amount DECIMAL(10,2) DEFAULT 0,
    payment_date DATE,
    payment_method VARCHAR(50),
    status VARCHAR(20) DEFAULT 'Booked'
)
""")

db.commit()


# ------------------- Room Setup -------------------

rooms = {
    "Single": {r: "Available" for r in range(101, 111)},
    "Double": {r: "Available" for r in range(111, 121)},
    "Suite": {r: "Available" for r in range(121, 131)}
}

rent_rates = {
    "Single": 999,
    "Double": 1499,
    "Suite": 1699
}

cursor.execute("""
SELECT room_no, room_type
FROM bookings
WHERE status = 'Booked'
""")

for room_no, room_type in cursor.fetchall():
    if room_type in rooms and room_no in rooms[room_type]:
        rooms[room_type][room_no] = "Booked"


# ------------------- Helper Functions -------------------

def update_room_buttons():
    for category in room_buttons:
        for room_no, btn in room_buttons[category].items():
            btn.config(
                bg="#90ee90"
                if rooms[category][room_no] == "Available"
                else "#ff7f7f"
            )

    available_count = sum(
        1
        for category in rooms
        for status in rooms[category].values()
        if status == "Available"
    )

    lbl_available.config(
        text=f"Available Rooms: {available_count}"
    )


def calculate_days(checkin, checkout):
    d1 = datetime.strptime(checkin, "%Y-%m-%d")
    d2 = datetime.strptime(checkout, "%Y-%m-%d")

    return max(1, (d2 - d1).days)


def is_room_currently_booked_in_db(room_no):
    cursor.execute("""
    SELECT COUNT(*)
    FROM bookings
    WHERE room_no = %s AND status = 'Booked'
    """, (room_no,))

    return cursor.fetchone()[0] > 0


# ------------------- Booking -------------------

def book_room(room_no, room_type):

    if rooms[room_type][room_no] == "Booked":
        messagebox.showerror(
            "Error",
            f"Room {room_no} ({room_type}) already booked."
        )
        return

    name = entry_name.get().strip()
    checkin = entry_checkin.get().strip()
    checkout = entry_checkout_date.get().strip()
    pay_date = entry_payment_date.get().strip()
    pay_method = combo_payment_method.get().strip()
    paid = entry_paid_amount.get().strip() or "0"

    if not all([name, checkin, checkout, pay_date, pay_method]):
        messagebox.showerror(
            "Error",
            "Please fill all required details."
        )
        return

    try:
        d_checkin = datetime.strptime(checkin, "%Y-%m-%d")
        d_checkout = datetime.strptime(checkout, "%Y-%m-%d")
        datetime.strptime(pay_date, "%Y-%m-%d")

        if d_checkout <= d_checkin:
            messagebox.showerror(
                "Error",
                "Checkout must be after check-in."
            )
            return

        paid_f = float(paid)

        if paid_f < 0:
            raise ValueError

    except ValueError:
        messagebox.showerror(
            "Error",
            "Invalid date or amount."
        )
        return

    if is_room_currently_booked_in_db(room_no):
        rooms[room_type][room_no] = "Booked"
        update_room_buttons()

        messagebox.showerror(
            "Error",
            f"Room {room_no} is already booked in database."
        )
        return

    days = calculate_days(checkin, checkout)
    rent_amount = rent_rates[room_type] * days

    try:
        cursor.execute("""
        INSERT INTO bookings (
            room_no,
            room_type,
            guest_name,
            checkin_date,
            checkout_date,
            rent_amount,
            paid_amount,
            payment_date,
            payment_method,
            status
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'Booked')
        """, (
            room_no,
            room_type,
            name,
            checkin,
            checkout,
            rent_amount,
            paid_f,
            pay_date,
            pay_method
        ))

        db.commit()

    except mysql.connector.Error as error:
        db.rollback()
        messagebox.showerror("Database Error", str(error))
        return

    rooms[room_type][room_no] = "Booked"
    update_room_buttons()

    messagebox.showinfo(
        "Success",
        f"{room_type} Room {room_no} booked for {name}!\n"
        f"Stay: {days} days\n"
        f"Rent: ₹{rent_amount}\n"
        f"Paid: ₹{paid_f}"
    )

    entry_name.delete(0, tk.END)
    entry_checkin.delete(0, tk.END)
    entry_checkout_date.delete(0, tk.END)
    entry_payment_date.delete(0, tk.END)
    combo_payment_method.set("")
    entry_paid_amount.delete(0, tk.END)


# ------------------- Checkout -------------------

def checkout_room():

    room_no_text = entry_checkout.get().strip()

    if not room_no_text.isdigit():
        messagebox.showerror(
            "Error",
            "Enter valid room number."
        )
        return

    room_no = int(room_no_text)

    cat_found = next(
        (cat for cat in rooms if room_no in rooms[cat]),
        None
    )

    if not cat_found:
        messagebox.showerror("Error", "Room not found.")
        return

    if rooms[cat_found][room_no] == "Available":
        messagebox.showerror(
            "Error",
            "Room already available."
        )
        return

    cursor.execute("""
    SELECT id
    FROM bookings
    WHERE room_no = %s AND status = 'Booked'
    ORDER BY id DESC
    LIMIT 1
    """, (room_no,))

    res = cursor.fetchone()

    if not res:
        rooms[cat_found][room_no] = "Available"
        update_room_buttons()

        messagebox.showwarning(
            "Warning",
            "No active booking found, marked available."
        )

        entry_checkout.delete(0, tk.END)
        return

    booking_id = res[0]

    try:
        cursor.execute("""
        UPDATE bookings
        SET status = 'Checked-out'
        WHERE id = %s
        """, (booking_id,))

        db.commit()

    except mysql.connector.Error as error:
        db.rollback()
        messagebox.showerror("Database Error", str(error))
        return

    rooms[cat_found][room_no] = "Available"
    update_room_buttons()

    messagebox.showinfo(
        "Checked-out",
        f"Room {room_no} checked out successfully."
    )

    entry_checkout.delete(0, tk.END)


# ------------------- View Current Bookings -------------------

def view_bookings():

    cursor.execute("""
    SELECT
        room_no,
        room_type,
        guest_name,
        rent_amount,
        paid_amount,
        payment_method,
        checkin_date,
        checkout_date
    FROM bookings
    WHERE status = 'Booked'
    """)

    rows = cursor.fetchall()

    if not rows:
        messagebox.showinfo(
            "Bookings",
            "No active bookings."
        )
        return

    text = "\n".join([
        f"{r[1]} Room {r[0]} - {r[2]} | "
        f"Rent ₹{r[3]} | Paid ₹{r[4]} | "
        f"{r[5]} | {r[6]} → {r[7]}"
        for r in rows
    ])

    messagebox.showinfo("Current Bookings", text)


# ------------------- View Booking History -------------------

def view_history():

    history_window = tk.Toplevel(root)
    history_window.title("Booking History - THE GRAND AVENUE")
    history_window.geometry("1100x520")
    history_window.config(bg="#f0f8ff")

    tk.Label(
        history_window,
        text="Booking History",
        bg="#003366",
        fg="white",
        font=("Arial", 14, "bold"),
        pady=8
    ).pack(fill="x")

    cols = (
        "ID", "Room No", "Type", "Guest",
        "Check-in", "Check-out", "Rent",
        "Paid", "Payment Date", "Method", "Status"
    )

    tree = ttk.Treeview(
        history_window,
        columns=cols,
        show="headings",
        height=18
    )

    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, width=95, anchor="center")

    tree.pack(padx=10, pady=10, fill="both", expand=True)

    vsb = ttk.Scrollbar(
        history_window,
        orient="vertical",
        command=tree.yview
    )

    tree.configure(yscroll=vsb.set)
    vsb.pack(side="right", fill="y")

    def load_history():

        cursor.execute("""
        SELECT
            id,
            room_no,
            room_type,
            guest_name,
            checkin_date,
            checkout_date,
            rent_amount,
            paid_amount,
            payment_date,
            payment_method,
            status
        FROM bookings
        ORDER BY id DESC
        """)

        tree.delete(*tree.get_children())

        for row in cursor.fetchall():
            tree.insert("", "end", values=row)

    def delete_selected():

        selected = tree.focus()

        if not selected:
            messagebox.showerror(
                "Error",
                "Select a booking to delete."
            )
            return

        vals = tree.item(selected, "values")

        booking_id = vals[0]
        room_no = int(vals[1])
        status = vals[10]

        if not messagebox.askyesno(
            "Confirm",
            f"Delete booking ID {booking_id}?"
        ):
            return

        try:
            cursor.execute(
                "DELETE FROM bookings WHERE id = %s",
                (booking_id,)
            )

            db.commit()

        except mysql.connector.Error as error:
            db.rollback()
            messagebox.showerror("Database Error", str(error))
            return

        if status == "Booked":
            for cat in rooms:
                if room_no in rooms[cat]:
                    rooms[cat][room_no] = "Available"

        update_room_buttons()
        load_history()

        messagebox.showinfo(
            "Deleted",
            f"Booking ID {booking_id} deleted."
        )

    btn_frame = tk.Frame(history_window, bg="#f0f8ff")
    btn_frame.pack(pady=6)

    ttk.Button(
        btn_frame,
        text="Refresh",
        command=load_history
    ).grid(row=0, column=0, padx=8)

    ttk.Button(
        btn_frame,
        text="Delete Selected",
        command=delete_selected
    ).grid(row=0, column=1, padx=8)

    ttk.Button(
        btn_frame,
        text="Close",
        command=history_window.destroy
    ).grid(row=0, column=2, padx=8)

    load_history()


# ------------------- Payment Summary -------------------

def payment_summary():

    cursor.execute("""
    SELECT SUM(rent_amount), SUM(paid_amount)
    FROM bookings
    """)

    total_rent, total_paid = cursor.fetchone()

    total_rent = total_rent or 0
    total_paid = total_paid or 0

    total_due = total_rent - total_paid

    cursor.execute("""
    SELECT payment_method, SUM(paid_amount)
    FROM bookings
    GROUP BY payment_method
    """)

    by_method = cursor.fetchall()

    summary = "TOTAL EARNINGS SUMMARY\n\n"

    summary += f"Total Rent Collected: ₹{total_paid:.2f}\n"
    summary += f"Total Rent Billed: ₹{total_rent:.2f}\n"
    summary += f"Pending Amount: ₹{total_due:.2f}\n\n"

    summary += "Payment Method Breakdown:\n"

    for method, amount in by_method:
        summary += f"• {method}: ₹{amount:.2f}\n"

    messagebox.showinfo("Payment Summary", summary)


# ------------------- GUI -------------------

root = tk.Tk()

root.title("THE GRAND AVENUE - Hotel Management System")
root.geometry("1000x900")
root.config(bg="#e9efff")

title_label = tk.Label(
    root,
    text="THE GRAND AVENUE",
    font=("Times New Roman", 28, "bold"),
    bg="#003366",
    fg="white",
    pady=10
)

title_label.pack(fill="x")

frame = tk.Frame(
    root,
    bg="white",
    relief="ridge",
    bd=6
)

frame.place(x=25, y=80, width=950, height=780)


# ------------------- Check-In & Payment -------------------

box = tk.LabelFrame(
    frame,
    text="Check-In & Payment",
    bg="#f0f8ff",
    font=("Arial", 12, "bold")
)

box.grid(
    row=0,
    column=0,
    columnspan=8,
    padx=10,
    pady=10,
    sticky="w"
)

tk.Label(box, text="Guest Name:", bg="#f0f8ff").grid(
    row=0, column=0, padx=10, pady=5
)

entry_name = tk.Entry(box, width=30)
entry_name.grid(row=0, column=1, padx=10)

tk.Label(box, text="Check-in (YYYY-MM-DD):", bg="#f0f8ff").grid(
    row=1, column=0, padx=10
)

entry_checkin = tk.Entry(box, width=20)
entry_checkin.grid(row=1, column=1, padx=10)

tk.Label(box, text="Check-out (YYYY-MM-DD):", bg="#f0f8ff").grid(
    row=1, column=2, padx=10
)

entry_checkout_date = tk.Entry(box, width=20)
entry_checkout_date.grid(row=1, column=3, padx=10)

tk.Label(box, text="Payment Date:", bg="#f0f8ff").grid(
    row=2, column=0, padx=10
)

entry_payment_date = tk.Entry(box, width=20)
entry_payment_date.grid(row=2, column=1, padx=10)

tk.Label(box, text="Payment Method:", bg="#f0f8ff").grid(
    row=2, column=2, padx=10
)

combo_payment_method = ttk.Combobox(
    box,
    values=["Cash", "UPI", "Card"],
    state="readonly",
    width=18
)

combo_payment_method.grid(row=2, column=3, padx=10)

tk.Label(box, text="Paid Amount (₹):", bg="#f0f8ff").grid(
    row=3, column=0, padx=10, pady=5
)

entry_paid_amount = tk.Entry(box, width=20)
entry_paid_amount.grid(row=3, column=1, padx=10)


# ------------------- Room Buttons -------------------

room_buttons = {}

categories = [
    ("Single", "lightyellow"),
    ("Double", "lightcyan"),
    ("Suite", "lavender")
]

row_index = 4

for category, color in categories:

    tk.Label(
        frame,
        text=f"{category} Rooms (₹{rent_rates[category]}/day)",
        bg=color,
        font=("Arial", 12, "bold"),
        relief="ridge",
        width=100
    ).grid(
        row=row_index,
        column=0,
        columnspan=8,
        pady=5
    )

    row_index += 1
    room_buttons[category] = {}

    col = 0

    for room_no in rooms[category]:

        btn = tk.Button(
            frame,
            text=str(room_no),
            width=10,
            height=2,
            font=("Arial", 9, "bold"),
            command=lambda r=room_no, t=category: book_room(r, t)
        )

        btn.grid(
            row=row_index,
            column=col,
            padx=8,
            pady=8
        )

        room_buttons[category][room_no] = btn

        col += 1

        if col == 5:
            col = 0
            row_index += 1

    row_index += 1


# ------------------- Checkout + View + Summary Buttons -------------------

tk.Label(
    frame,
    text="Check-out Room No:",
    bg="white",
    font=("Arial", 10, "bold")
).grid(
    row=row_index,
    column=0,
    padx=10,
    pady=10
)

entry_checkout = tk.Entry(frame, width=10)
entry_checkout.grid(row=row_index, column=1, padx=10, pady=10)

tk.Button(
    frame,
    text="Check-out",
    bg="#b19cd9",
    width=12,
    command=checkout_room
).grid(row=row_index, column=2, padx=10, pady=10)

tk.Button(
    frame,
    text="Current Bookings",
    bg="#87cefa",
    width=15,
    command=view_bookings
).grid(row=row_index, column=3, padx=10)

tk.Button(
    frame,
    text="View Booking History",
    bg="#ffc107",
    width=18,
    command=view_history
).grid(row=row_index, column=4, padx=10)

tk.Button(
    frame,
    text="Payment Summary",
    bg="#90ee90",
    width=15,
    command=payment_summary
).grid(row=row_index, column=5, padx=10)

lbl_available = tk.Label(
    frame,
    text="",
    bg="white",
    font=("Arial", 11, "bold"),
    fg="darkgreen"
)

lbl_available.grid(
    row=row_index + 1,
    column=0,
    columnspan=8,
    pady=10
)

update_room_buttons()

root.mainloop()
