
import sqlite3

from datetime import datetime

from config import DATABASE_PATH


class DatabaseService:

    # ---------------------------------
    # Add Visitor
    # ---------------------------------
    @staticmethod
    def add_visitor(
        serial_number,
        name,
        phone,
        visiting_person,
        purpose,
        language,
        photo,
        qr_code,
        id_card,
        start_time
    ):

        conn = sqlite3.connect(DATABASE_PATH)

        try:
            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM visitors
                WHERE name = ?
                  AND phone = ?
                  AND visiting_person = ?
                  AND purpose = ?
                """,
                (
                    name.strip(),
                    phone.strip(),
                    visiting_person.strip(),
                    purpose.strip()
                )
            )

            previous_visits = cursor.fetchone()[0]
            visit_count = previous_visits + 1

            cursor.execute(
                """
                INSERT INTO visitors (
                    serial_number,
                    name,
                    phone,
                    visiting_person,
                    purpose,
                    language,
                    photo,
                    qr_code,
                    id_card,
                    start_time,
                    end_time,
                    visit_count
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, ?)
                """,
                (
                    serial_number,
                    name.strip(),
                    phone.strip(),
                    visiting_person.strip(),
                    purpose.strip(),
                    language,
                    photo,
                    qr_code,
                    id_card,
                    start_time,
                    visit_count
                )
            )

            conn.commit()

            return visit_count

        finally:
            conn.close()

    # ---------------------------------
    # Get Visit Count
    # ---------------------------------
    @staticmethod
    def get_visit_count(
        name,
        phone,
        visiting_person,
        purpose
    ):

        conn = sqlite3.connect(DATABASE_PATH)

        try:
            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM visitors
                WHERE name = ?
                  AND phone = ?
                  AND visiting_person = ?
                  AND purpose = ?
                """,
                (
                    name.strip(),
                    phone.strip(),
                    visiting_person.strip(),
                    purpose.strip()
                )
            )

            return cursor.fetchone()[0]

        finally:
            conn.close()

    # ---------------------------------
    # Get All Visitors
    # ---------------------------------
    @staticmethod
    def get_all_visitors():

        conn = sqlite3.connect(DATABASE_PATH)

        try:
            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT
                    id,
                    serial_number,
                    name,
                    phone,
                    visiting_person,
                    purpose,
                    language,
                    start_time,
                    end_time,
                    visit_count
                FROM visitors
                ORDER BY id DESC
                """
            )

            return cursor.fetchall()

        finally:
            conn.close()

    # ---------------------------------
    # Search Visitors
    # ---------------------------------
    @staticmethod
    def search_visitors(keyword):

        conn = sqlite3.connect(DATABASE_PATH)

        try:
            cursor = conn.cursor()

            keyword = "%" + keyword + "%"

            cursor.execute(
                """
                SELECT
                    id,
                    serial_number,
                    name,
                    phone,
                    visiting_person,
                    purpose,
                    language,
                    start_time,
                    end_time,
                    visit_count
                FROM visitors
                WHERE
                    serial_number LIKE ?
                    OR name LIKE ?
                    OR phone LIKE ?
                    OR visiting_person LIKE ?
                    OR purpose LIKE ?
                ORDER BY id DESC
                """,
                (
                    keyword,
                    keyword,
                    keyword,
                    keyword,
                    keyword
                )
            )

            return cursor.fetchall()

        finally:
            conn.close()

    # ---------------------------------
    # Check Out Visitor
    # ---------------------------------
    @staticmethod
    def checkout_visitor(visitor_id):

        conn = sqlite3.connect(DATABASE_PATH)

        try:
            cursor = conn.cursor()

            end_time = datetime.now().strftime(
                "%d-%m-%Y %H:%M:%S"
            )

            cursor.execute(
                """
                UPDATE visitors
                SET end_time = ?
                WHERE id = ?
                  AND (end_time IS NULL OR end_time = '')
                """,
                (
                    end_time,
                    visitor_id
                )
            )

            updated = cursor.rowcount

            conn.commit()

            return updated > 0

        finally:
            conn.close()

    # ---------------------------------
    # Delete Visitor
    # ---------------------------------
    @staticmethod
    def delete_visitor(visitor_id):

        conn = sqlite3.connect(DATABASE_PATH)

        try:
            cursor = conn.cursor()

            cursor.execute(
                "DELETE FROM visitors WHERE id = ?",
                (visitor_id,)
            )

            conn.commit()

        finally:
            conn.close()

    # ---------------------------------
    # Get Visitor Photo Path
    # ---------------------------------
    @staticmethod
    def get_photo_path(visitor_id):

        conn = sqlite3.connect(DATABASE_PATH)

        try:
            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT photo
                FROM visitors
                WHERE id = ?
                """,
                (visitor_id,)
            )

            row = cursor.fetchone()

            if row:
                return row[0]

            return None

        finally:
            conn.close()

    # ---------------------------------
    # Get Current Visitors
    # ---------------------------------
    @staticmethod
    def get_current_visitors():

        conn = sqlite3.connect(DATABASE_PATH)

        try:
            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT
                    id,
                    serial_number,
                    name,
                    phone,
                    visiting_person,
                    purpose,
                    language,
                    start_time,
                    end_time,
                    visit_count
                FROM visitors
                WHERE end_time IS NULL
                   OR end_time = ''
                ORDER BY id DESC
                """
            )

            return cursor.fetchall()

        finally:
            conn.close()

    # ---------------------------------
    # Get Visitor Records for Reports
    # ---------------------------------
    @staticmethod
    def get_report_visitors(start_date=None, end_date=None):

        conn = sqlite3.connect(DATABASE_PATH)

        try:
            cursor = conn.cursor()

            # Convert stored dates into SQLite YYYY-MM-DD format.
            # Supports DD-MM-YYYY and YYYY-MM-DD.
            date_expression = """
                date(
                    CASE
                        WHEN substr(start_time, 3, 1) = '-'
                        THEN
                            substr(start_time, 7, 4) || '-' ||
                            substr(start_time, 4, 2) || '-' ||
                            substr(start_time, 1, 2)
                        ELSE
                            substr(start_time, 1, 10)
                    END
                )
            """

            query = """
                SELECT
                    serial_number,
                    name,
                    phone,
                    visiting_person,
                    purpose,
                    language,
                    start_time,
                    COALESCE(end_time, ''),
                    visit_count
                FROM visitors
            """

            conditions = []
            params = []

            if start_date:
                conditions.append(
                    f"{date_expression} >= date(?)"
                )
                params.append(start_date)

            if end_date:
                conditions.append(
                    f"{date_expression} <= date(?)"
                )
                params.append(end_date)

            if conditions:
                query += " WHERE " + " AND ".join(conditions)

            query += " ORDER BY id DESC"

            cursor.execute(query, params)

            return cursor.fetchall()

        finally:
            conn.close()
