import sqlite3
import hashlib

from config import DATABASE_PATH


def create_tables():

    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    # ----------------------------
    # Admin Table
    # ----------------------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS admin(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT UNIQUE,

        password TEXT

    )
    """)

    # ----------------------------
    # Visitors Table
    # ----------------------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS visitors(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        serial_number TEXT,

        name TEXT,

        phone TEXT,

        visiting_person TEXT,

        purpose TEXT,

        language TEXT,

        photo TEXT,

        qr_code TEXT,

        id_card TEXT,

        start_time TEXT,

        end_time TEXT,

        visit_count INTEGER DEFAULT 1

    )
    """)

    # ----------------------------
    # Check Existing Columns
    # ----------------------------
    cursor.execute(
        "PRAGMA table_info(visitors)"
    )

    columns = cursor.fetchall()

    column_names = [
        column[1]
        for column in columns
    ]

    # ----------------------------
    # Add End Time to Old Database
    # ----------------------------
    if "end_time" not in column_names:

        cursor.execute("""
            ALTER TABLE visitors
            ADD COLUMN end_time TEXT
        """)

    # ----------------------------
    # Add Visit Count to Old Database
    # ----------------------------
    if "visit_count" not in column_names:

        cursor.execute("""
            ALTER TABLE visitors
            ADD COLUMN visit_count INTEGER DEFAULT 1
        """)

        # Existing visitors are considered
        # to have at least one visit.
        cursor.execute("""
            UPDATE visitors
            SET visit_count = 1
            WHERE visit_count IS NULL
        """)

    # ----------------------------
    # Default Admin
    # ----------------------------
    cursor.execute(
        "SELECT * FROM admin WHERE username=?",
        ("admin",)
    )

    admin = cursor.fetchone()

    if admin is None:

        password = hashlib.sha256(
            "admin123".encode()
        ).hexdigest()

        cursor.execute(
            """
            INSERT INTO admin(username,password)
            VALUES(?,?)
            """,
            ("admin", password)
        )

    # ----------------------------
    # Save Changes
    # ----------------------------
    conn.commit()
    conn.close()