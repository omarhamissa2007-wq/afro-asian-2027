import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).with_name("database.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def ensure_booking_schema():
    conn = get_connection()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS flights (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                flight_number TEXT NOT NULL,
                airline TEXT NOT NULL,
                departure_city TEXT NOT NULL,
                arrival_city TEXT NOT NULL,
                departure_date DATE NOT NULL,
                return_date DATE NOT NULL,
                departure_time TIME NOT NULL,
                arrival_time TIME NOT NULL,
                duration TIME NOT NULL,
                price REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        table_columns = {
            "hotels": {
                "price_per_night": "REAL",
                "photo_url": "TEXT",
            },
            "hotal_booking": {
                "hotel_id": "INTEGER",
                "Number_of_Rooms": "INTEGER NOT NULL DEFAULT 1",
                "Status": "TEXT NOT NULL DEFAULT 'Pending'",
            },
            "flight_booking": {"status": "TEXT NOT NULL DEFAULT 'Pending'"},
            "payment": {
                "frist_name": "TEXT NOT NULL DEFAULT ''",
                "last_name": "TEXT NOT NULL DEFAULT ''",
                "email": "TEXT NOT NULL DEFAULT ''",
            },
        }

        for table, columns_to_add in table_columns.items():
            existing_columns = {
                row[1]
                for row in conn.execute(f"PRAGMA table_info({table})").fetchall()
            }
            for column, definition in columns_to_add.items():
                if column not in existing_columns:
                    conn.execute(
                        f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
                    )

        conn.execute(
            """
            UPDATE hotal_booking
            SET Status = 'Confirmed'
            WHERE Status = 'Pending'
              AND EXISTS (
                  SELECT 1
                  FROM payment
                  WHERE payment.hotel_booking_id = hotal_booking.id
                    AND payment.status = 'Confirmed'
              )
            """
        )
        conn.execute(
            """
            UPDATE flight_booking
            SET status = 'Confirmed'
            WHERE status = 'Pending'
              AND EXISTS (
                  SELECT 1
                  FROM payment
                  WHERE payment.flight_booking_id = flight_booking.id
                    AND payment.status = 'Confirmed'
              )
            """
        )
        conn.execute(
            """
            UPDATE payment
            SET frist_name = COALESCE(
                    (SELECT first_name FROM users WHERE users.id = payment.user_id),
                    frist_name
                ),
                last_name = COALESCE(
                    (SELECT last_name FROM users WHERE users.id = payment.user_id),
                    last_name
                ),
                email = COALESCE(
                    (SELECT email FROM users WHERE users.id = payment.user_id),
                    email
                )
            WHERE frist_name = '' OR last_name = '' OR email = ''
            """
        )
        conn.commit()
    finally:
        conn.close()
