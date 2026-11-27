
import customtkinter as ctk
import sqlite3
from datetime import datetime

from tkinter import ttk, messagebox

from config import DATABASE_PATH
from ui.visitors_list import VisitorsListPage
from ui.reports_page import ReportsPage


class DashboardPage(ctk.CTkToplevel):

    def __init__(self, master):

        super().__init__(master)

        self.title("Admin Dashboard")
        self.geometry("1250x750")
        self.resizable(False, False)

        self.grab_set()

        # --------------------------------
        # Title
        # --------------------------------
        title = ctk.CTkLabel(
            self,
            text="ADMIN DASHBOARD",
            font=("Arial", 30, "bold")
        )
        title.pack(pady=15)

        # --------------------------------
        # Statistics
        # --------------------------------
        stats_frame = ctk.CTkFrame(self)
        stats_frame.pack(
            fill="x",
            padx=25,
            pady=10
        )

        self.current_label = ctk.CTkLabel(
            stats_frame,
            text="CURRENT VISITORS\n0",
            font=("Arial", 19, "bold"),
            width=250,
            height=80
        )
        self.current_label.pack(
            side="left",
            padx=30,
            pady=15
        )

        self.today_label = ctk.CTkLabel(
            stats_frame,
            text="TODAY'S VISITORS\n0",
            font=("Arial", 19, "bold"),
            width=250,
            height=80
        )
        self.today_label.pack(
            side="left",
            padx=30,
            pady=15
        )

        self.total_label = ctk.CTkLabel(
            stats_frame,
            text="TOTAL VISITORS\n0",
            font=("Arial", 19, "bold"),
            width=250,
            height=80
        )
        self.total_label.pack(
            side="left",
            padx=30,
            pady=15
        )

        # --------------------------------
        # Search
        # --------------------------------
        search_frame = ctk.CTkFrame(self)
        search_frame.pack(
            fill="x",
            padx=25,
            pady=10
        )

        self.search_entry = ctk.CTkEntry(
            search_frame,
            width=400,
            placeholder_text="Search Name / Phone / Serial Number..."
        )
        self.search_entry.pack(
            side="left",
            padx=15,
            pady=10
        )

        ctk.CTkButton(
            search_frame,
            text="Search",
            width=120,
            command=self.search_visitors
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            search_frame,
            text="Clear",
            width=100,
            command=self.load_visitors
        ).pack(
            side="left",
            padx=5
        )

        # --------------------------------
        # Table
        # --------------------------------
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        columns = (
            "ID",
            "Serial",
            "Name",
            "Phone",
            "Person",
            "Purpose",
            "Start Time",
            "End Time",
            "Duration"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=13
        )

        for column in columns:

            self.tree.heading(
                column,
                text=column
            )

            if column == "ID":
                width = 45

            elif column == "Serial":
                width = 105

            elif column in ("Start Time", "End Time"):
                width = 145

            elif column == "Duration":
                width = 120

            else:
                width = 115

            self.tree.column(
                column,
                width=width,
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        # --------------------------------
        # Buttons
        # --------------------------------
        button_frame = ctk.CTkFrame(self)
        button_frame.pack(
            fill="x",
            padx=25,
            pady=10
        )

        ctk.CTkButton(
            button_frame,
            text="👥 View Visitors",
            width=160,
            command=self.open_visitors
        ).grid(
            row=0,
            column=0,
            padx=10,
            pady=10
        )

        ctk.CTkButton(
            button_frame,
            text="🚪 Check Out",
            width=160,
            fg_color="green",
            hover_color="darkgreen",
            command=self.checkout_visitor
        ).grid(
            row=0,
            column=1,
            padx=10,
            pady=10
        )

        ctk.CTkButton(
            button_frame,
            text="🔄 Refresh",
            width=160,
            command=self.refresh_dashboard
        ).grid(
            row=0,
            column=2,
            padx=10,
            pady=10
        )

        # --------------------------------
        # Visitor Reports Button
        # --------------------------------
        ctk.CTkButton(
            button_frame,
            text="📊 Visitor Reports",
            width=160,
            fg_color="#2874A6",
            hover_color="#1B4F72",
            command=self.open_reports
        ).grid(
            row=0,
            column=3,
            padx=10,
            pady=10
        )

        # --------------------------------
        # Logout
        # --------------------------------
        ctk.CTkButton(
            button_frame,
            text="🚪 Logout",
            width=160,
            fg_color="red",
            hover_color="darkred",
            command=self.destroy
        ).grid(
            row=0,
            column=4,
            padx=10,
            pady=10
        )

        # --------------------------------
        # Status
        # --------------------------------
        self.status_label = ctk.CTkLabel(
            self,
            text="Ready",
            font=("Arial", 12)
        )
        self.status_label.pack(
            anchor="w",
            padx=25,
            pady=5
        )

        self.load_visitors()

    # ==========================================
    # Calculate Duration
    # ==========================================
    def calculate_duration(self, start_time, end_time):

        if not start_time:
            return "-"

        try:

            start = datetime.strptime(
                start_time,
                "%d-%m-%Y %H:%M:%S"
            )

            if not end_time or end_time == "":

                current = datetime.now()

                difference = current - start

                return self.format_duration(
                    difference.total_seconds()
                )

            end = datetime.strptime(
                end_time,
                "%d-%m-%Y %H:%M:%S"
            )

            difference = end - start

            return self.format_duration(
                difference.total_seconds()
            )

        except Exception:

            return "-"

    # ==========================================
    # Format Duration
    # ==========================================
    def format_duration(self, seconds):

        seconds = int(seconds)

        if seconds < 0:
            return "-"

        hours = seconds // 3600

        minutes = (seconds % 3600) // 60

        if hours > 0:
            return f"{hours} hr {minutes} min"

        return f"{minutes} min"

    # ==========================================
    # Load Visitors
    # ==========================================
    def load_visitors(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = sqlite3.connect(DATABASE_PATH)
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
                start_time,
                COALESCE(end_time, '')
            FROM visitors
            ORDER BY id DESC
            """
        )

        visitors = cursor.fetchall()

        conn.close()

        for visitor in visitors:

            values = list(visitor)

            start_time = values[6]
            end_time = values[7]

            if end_time == "":
                display_end_time = "Still Inside"
            else:
                display_end_time = end_time

            duration = self.calculate_duration(
                start_time,
                end_time
            )

            values[7] = display_end_time

            values.append(duration)

            self.tree.insert(
                "",
                "end",
                values=values
            )

        self.update_statistics()

    # ==========================================
    # Search
    # ==========================================
    def search_visitors(self):

        keyword = self.search_entry.get().strip()

        if keyword == "":
            self.load_visitors()
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        search = "%" + keyword + "%"

        conn = sqlite3.connect(DATABASE_PATH)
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
                start_time,
                COALESCE(end_time, '')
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
                search,
                search,
                search,
                search,
                search
            )
        )

        visitors = cursor.fetchall()

        conn.close()

        for visitor in visitors:

            values = list(visitor)

            start_time = values[6]
            end_time = values[7]

            if end_time == "":
                display_end_time = "Still Inside"
            else:
                display_end_time = end_time

            duration = self.calculate_duration(
                start_time,
                end_time
            )

            values[7] = display_end_time

            values.append(duration)

            self.tree.insert(
                "",
                "end",
                values=values
            )

        self.status_label.configure(
            text=f"{len(visitors)} visitor(s) found."
        )

    # ==========================================
    # Statistics
    # ==========================================
    def update_statistics(self):

        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT COUNT(*) FROM visitors"
        )

        total = cursor.fetchone()[0]

        today = datetime.now().strftime(
            "%d-%m-%Y"
        )

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM visitors
            WHERE start_time LIKE ?
            """,
            (today + "%",)
        )

        today_count = cursor.fetchone()[0]

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM visitors
            WHERE end_time IS NULL
               OR end_time = ''
            """
        )

        current = cursor.fetchone()[0]

        conn.close()

        self.current_label.configure(
            text=f"CURRENT VISITORS\n{current}"
        )

        self.today_label.configure(
            text=f"TODAY'S VISITORS\n{today_count}"
        )

        self.total_label.configure(
            text=f"TOTAL VISITORS\n{total}"
        )

    # ==========================================
    # Check Out
    # ==========================================
    def checkout_visitor(self):

        selected = self.tree.selection()

        if not selected:

            messagebox.showwarning(
                "Select Visitor",
                "Please select a visitor first."
            )

            return

        visitor = self.tree.item(
            selected[0]
        )["values"]

        visitor_id = visitor[0]
        visitor_name = visitor[2]
        end_time = visitor[7]

        if end_time != "Still Inside":

            messagebox.showinfo(
                "Already Checked Out",
                f"{visitor_name} has already checked out."
            )

            return

        confirm = messagebox.askyesno(
            "Confirm Check Out",
            f"Do you want to check out {visitor_name}?"
        )

        if not confirm:
            return

        current_time = datetime.now().strftime(
            "%d-%m-%Y %H:%M:%S"
        )

        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE visitors
            SET end_time = ?
            WHERE id = ?
            AND (end_time IS NULL OR end_time = '')
            """,
            (
                current_time,
                visitor_id
            )
        )

        updated = cursor.rowcount

        conn.commit()
        conn.close()

        if updated == 0:

            messagebox.showwarning(
                "Warning",
                "Visitor has already been checked out."
            )

            self.load_visitors()

            return

        self.load_visitors()

        messagebox.showinfo(
            "Check Out Successful",
            f"{visitor_name} checked out successfully.\n\n"
            f"End Time: {current_time}"
        )

        self.status_label.configure(
            text=f"{visitor_name} checked out at {current_time}"
        )

    # ==========================================
    # Open Visitors
    # ==========================================
    def open_visitors(self):

        VisitorsListPage(self)

    # ==========================================
    # Open Visitor Reports
    # ==========================================
    def open_reports(self):

        ReportsPage(self)

    # ==========================================
    # Refresh
    # ==========================================
    def refresh_dashboard(self):

        self.search_entry.delete(
            0,
            "end"
        )

        self.load_visitors()

        self.status_label.configure(
            text="Dashboard refreshed successfully."
        )
