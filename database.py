
import mysql.connector
from mysql.connector import Error


# ------------------- Database Configuration -------------------

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "password",  # Change to your MySQL password
    "database": "hotel"
}


# ------------------- Database Connection -------------------

def get_connection():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection

    except Error as error:
        print(f"Database connection failed: {error}")
        return None


# ------------------- Create Database -------------------

def create_database():
    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"]
        )

        cursor = connection.cursor()

        cursor.execute(
            "CREATE DATABASE IF NOT EXISTS hotel"
        )

        print("Database 'hotel' is ready.")

        cursor.close()
        connection.close()

    except Error as error:
        print(f"Database creation failed: {error}")


# ------------------- Create Bookings Table -------------------

def create_bookings_table():
    connection = get_connection()

    if connection is None:
        return False

    try:
        cursor = connection.cursor()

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

        connection.commit()

        print("Bookings table is ready.")

        return True

    except Error as error:
        print(f"Table creation failed: {error}")
        connection.rollback()
        return False

    finally:
        cursor.close()
        connection.close()


# ------------------- Initialize Database -------------------

def initialize_database():
    create_database()
    return create_bookings_table()


# ------------------- Check Database Connection -------------------

if __name__ == "__main__":
    if initialize_database():
        print("Hotel Management System database initialized successfully.")
    else:
        print("Database initialization failed.")
