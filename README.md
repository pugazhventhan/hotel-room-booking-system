
# 🏨 THE GRAND AVENUE
## Hotel Management System

A Python-based Hotel Management System developed using Tkinter GUI and MySQL database. This application helps hotel administrators manage room bookings, guest details, check-in, check-out, payment records, and booking history.

## 📌 Project Overview

THE GRAND AVENUE is a desktop-based hotel management application designed to simplify hotel room management and booking operations.

The system provides an interactive graphical interface where hotel staff can book rooms, manage guest information, monitor room availability, and view payment summaries.

## ✨ Features

- **Room Management**
  - 30 rooms across three categories.
  - Single, Double, and Suite rooms.
  - Real-time room availability display.
  - Available and booked rooms displayed in different colours.

- **Booking Management**
  - Guest information entry.
  - Check-in and check-out date management.
  - Automatic rent calculation based on stay duration.
  - Prevention of duplicate active room bookings.

- **Check-out Management**
  - Check-out using room number.
  - Automatic room availability update.
  - Booking status management.

- **Payment Management**
  - Cash, UPI, and Card payment methods.
  - Paid amount recording.
  - Total rent calculation.
  - Pending payment calculation.
  - Payment method breakdown.

- **Booking History**
  - View all previous and current bookings.
  - Refresh booking records.
  - Delete selected booking records.

- **Payment Summary**
  - Total rent billed.
  - Total amount collected.
  - Pending payment amount.
  - Payment method-wise summary.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Tkinter | Graphical User Interface |
| MySQL | Database management |
| MySQL Connector | Python-MySQL connectivity |
| datetime | Date and stay-duration calculations |

## 📂 Project Structure

```text
THE-GRAND-AVENUE/
│
├── main.py
│
├── database.py
│
├── requirements.txt
│
└── README.md
```

## ⚙️ System Requirements

- Python 3.10 or later
- MySQL Server
- MySQL Workbench (optional)
- Visual Studio Code (optional)
- Windows / Linux

## 🚀 Installation and Setup

### Step 1: Install Python

Download and install Python:

https://www.python.org/downloads/

Verify installation:

```bash
python --version
```

### Step 2: Install MySQL

Install MySQL Server and make sure the MySQL service is running.

### Step 3: Clone or Download the Project

Download the project files and open the project folder in Visual Studio Code.

### Step 4: Install Dependencies

Open the terminal inside the project folder and execute:

```bash
pip install -r requirements.txt
```

### Step 5: Configure Database Connection

Open `database.py` and update the MySQL credentials.

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "password",
    "database": "hotel"
}
```

Replace `password` with your actual MySQL password.

### Step 6: Initialize the Database

Run:

```bash
python database.py
```

The application automatically creates the `hotel` database and `bookings` table.

### Step 7: Run the Application

Execute:

```bash
python main.py
```

The THE GRAND AVENUE Hotel Management System graphical interface will open.

## 🏨 Room Categories and Pricing

| Room Category | Room Numbers | Rent Per Day |
|---|---|---:|
| Single | 101–110 | ₹999 |
| Double | 111–120 | ₹1,499 |
| Suite | 121–130 | ₹1,699 |

## 🗄️ Database Structure

### Table: bookings

| Column | Data Type | Description |
|---|---|---|
| id | INT | Primary key |
| room_no | INT | Room number |
| room_type | VARCHAR | Room category |
| guest_name | VARCHAR | Guest name |
| checkin_date | DATE | Check-in date |
| checkout_date | DATE | Check-out date |
| rent_amount | DECIMAL | Total room rent |
| paid_amount | DECIMAL | Amount paid |
| payment_date | DATE | Payment date |
| payment_method | VARCHAR | Payment method |
| status | VARCHAR | Booking status |

## 🧮 Rent Calculation

The application calculates the total rent automatically based on the room category and number of stay days.

**Formula:**

```text
Total Rent = Room Rent Per Day × Number of Days
```

Example:

```text
Room Type: Single
Rent Per Day: ₹999
Stay Duration: 3 Days

Total Rent = 999 × 3

Total Rent = ₹2,997
```

## 🔮 Future Enhancements

- Admin login and authentication.
- Guest registration and profile management.
- Room availability based on booking dates.
- Invoice and receipt generation.
- Customer details and contact information.
- Advanced financial reports.
- Improved dashboard and graphical analytics.
- Online hotel room reservations.

## 👨‍💻 Author

**Pugazhl Venthan**

B.Tech – Artificial Intelligence and Data Science

## 📄 License

This project is developed for educational and academic purposes.
