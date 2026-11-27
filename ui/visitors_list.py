import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime

from services.database_service import DatabaseService


class VisitorsListPage(ctk.CTkToplevel):

    def __init__(self, master):

        super().__init__(master)

        self.title("Registered Visitors")
        self.geometry("1350x700")
        self.resizable(False, False)

        self.grab_set()

        title = ctk.CTkLabel(
            self,
            text="REGISTERED VISITORS",
            font=("Arial", 28, "bold")
        )
        title.pack(pady=15)

        # --------------------------------
        # Search
        # --------------------------------
        search_frame = ctk.CTkFrame(self)
        search_frame.pack(
            fill="x",
            padx=20,
            pady=10
        )

        self.search_entry = ctk.CTkEntry(
            search_frame,
            width=350,
            placeholder_text="Search by Name / Phone / Purpose..."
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
            text="Refresh",
            width=120,
            command=self.load_visitors
        ).pack(
            side="left",
            padx=5
        )

        # --------------------------------
        # Table
        # --------------------------------
        columns = (
            "ID",
            "Serial",
            "Name",
            "Phone",
            "Person",
            "Purpose",
            "Language",
            "Start Time",
            "End Time",
            "Duration"
        )

        self.tree = ttk.Treeview(
            self,
            columns=columns,
            show="headings",
            height=18
        )

        for col in columns:

            self.tree.heading(
                col,
                text=col
            )

            if col == "ID":
                width = 45

            elif col == "Serial":
                width = 100

            elif col in ("Start Time", "End Time"):
                width = 145

            elif col == "Duration":
                width = 120

            else:
                width = 120

            self.tree.column(
                col,
                width=width,
                anchor="center"
            )

        self.tree.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        # --------------------------------
        # Buttons
        # --------------------------------
        button_frame = ctk.CTkFrame(self)
        button_frame.pack(pady=10)

        ctk.CTkButton(
            button_frame,
            text="✅ Check Out Visitor",
            width=180,
            fg_color="green",
            hover_color="darkgreen",
            command=self.checkout_visitor
        ).grid(
            row=0,
            column=0,
            padx=10
        )

        ctk.CTkButton(
            button_frame,
            text="🗑 Delete Visitor",
            width=180,
            fg_color="red",
            hover_color="darkred",
            command=self.delete_visitor
        ).grid(
            row=0,
            column=1,
            padx=10
        )

        ctk.CTkButton(
            button_frame,
            text="Close",
            width=180,
            command=self.destroy
        ).grid(
            row=0,
            column=2,
            padx=10
        )

        self.load_visitors()

    # --------------------------------
    # Calculate Duration
    # --------------------------------
    def calculate_duration(
        self,
        start_time,
        end_time
    ):

        try:

            start = datetime.strptime(
                start_time,
                "%d-%m-%Y %H:%M:%S"
            )

            if not end_time:

                current = datetime.now()

                difference = current - start

            else:

                end = datetime.strptime(
                    end_time,
                    "%d-%m-%Y %H:%M:%S"
                )

                difference = end - start

            seconds = int(
                difference.total_seconds()
            )

            if seconds < 0:
                return "-"

            hours = seconds // 3600

            minutes = (seconds % 3600) // 60

            if hours > 0:
                return f"{hours} hr {minutes} min"

            return f"{minutes} min"

        except Exception:

            return "-"

    # --------------------------------
    # Load Visitors
    # --------------------------------
    def load_visitors(self):

        for row in self.tree.get_children():
            self.tree.delete(row)

        visitors = DatabaseService.get_all_visitors()

        for visitor in visitors:

            values = list(visitor)

            start_time = values[7]
            end_time = values[8]

            if end_time is None or end_time == "":
                display_end_time = "Still Inside"
                duration = self.calculate_duration(
                    start_time,
                    ""
                )
            else:
                display_end_time = end_time
                duration = self.calculate_duration(
                    start_time,
                    end_time
                )

            values[8] = display_end_time

            values.append(duration)

            self.tree.insert(
                "",
                "end",
                values=values
            )

    # --------------------------------
    # Search Visitors
    # --------------------------------
    def search_visitors(self):

        keyword = self.search_entry.get().strip()

        for row in self.tree.get_children():
            self.tree.delete(row)

        if keyword == "":
            visitors = DatabaseService.get_all_visitors()

        else:
            visitors = DatabaseService.search_visitors(
                keyword
            )

        for visitor in visitors:

            values = list(visitor)

            start_time = values[7]
            end_time = values[8]

            if end_time is None or end_time == "":
                display_end_time = "Still Inside"
                duration = self.calculate_duration(
                    start_time,
                    ""
                )
            else:
                display_end_time = end_time
                duration = self.calculate_duration(
                    start_time,
                    end_time
                )

            values[8] = display_end_time

            values.append(duration)

            self.tree.insert(
                "",
                "end",
                values=values
            )

    # --------------------------------
    # Check Out Visitor
    # --------------------------------
    def checkout_visitor(self):

        selected = self.tree.selection()

        if not selected:

            messagebox.showwarning(
                "Warning",
                "Please select a visitor to check out."
            )

            return

        visitor = self.tree.item(
            selected[0]
        )["values"]

        visitor_id = visitor[0]
        visitor_name = visitor[2]
        end_time = visitor[8]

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

        success = DatabaseService.checkout_visitor(
            visitor_id
        )

        if success:

            self.load_visitors()

            messagebox.showinfo(
                "Success",
                f"{visitor_name} checked out successfully."
            )

        else:

            messagebox.showwarning(
                "Warning",
                "Visitor has already been checked out."
            )

    # --------------------------------
    # Delete Visitor
    # --------------------------------
    def delete_visitor(self):

        selected = self.tree.selection()

        if not selected:

            messagebox.showwarning(
                "Warning",
                "Please select a visitor to delete."
            )

            return

        visitor = self.tree.item(
            selected[0]
        )["values"]

        visitor_id = visitor[0]

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this visitor?"
        )

        if confirm:

            DatabaseService.delete_visitor(
                visitor_id
            )

            self.load_visitors()

            messagebox.showinfo(
                "Success",
                "Visitor deleted successfully."
            )