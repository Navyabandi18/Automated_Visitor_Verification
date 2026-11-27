
import os
import customtkinter as ctk

from tkinter import ttk, filedialog, messagebox
from datetime import datetime, timedelta

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from services.database_service import DatabaseService


class ReportsPage(ctk.CTkToplevel):

    def __init__(self, master):

        super().__init__(master)

        self.title("Visitor Reports")
        self.geometry("1200x700")
        self.resizable(True, True)

        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        self.visitors = []

        # --------------------------------
        # Title
        # --------------------------------
        ctk.CTkLabel(
            self,
            text="VISITOR REPORTS",
            font=("Arial", 28, "bold")
        ).pack(pady=15)

        # --------------------------------
        # Filter Frame
        # --------------------------------
        filter_frame = ctk.CTkFrame(self)
        filter_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            filter_frame,
            text="From Date (DD-MM-YYYY):"
        ).grid(row=0, column=0, padx=8, pady=12)

        self.start_entry = ctk.CTkEntry(
            filter_frame,
            width=150,
            placeholder_text="01-11-2026"
        )
        self.start_entry.grid(row=0, column=1, padx=8)

        ctk.CTkLabel(
            filter_frame,
            text="To Date (DD-MM-YYYY):"
        ).grid(row=0, column=2, padx=8)

        self.end_entry = ctk.CTkEntry(
            filter_frame,
            width=150,
            placeholder_text="26-11-2026"
        )
        self.end_entry.grid(row=0, column=3, padx=8)

        ctk.CTkButton(
            filter_frame,
            text="All Records",
            width=110,
            command=self.load_all_records
        ).grid(row=0, column=4, padx=8)

        ctk.CTkButton(
            filter_frame,
            text="Filter",
            width=100,
            command=self.filter_records
        ).grid(row=0, column=5, padx=8)

        # --------------------------------
        # Quick Filters
        # --------------------------------
        quick_frame = ctk.CTkFrame(self)
        quick_frame.pack(fill="x", padx=20, pady=5)

        ctk.CTkButton(
            quick_frame,
            text="Today",
            width=100,
            command=self.filter_today
        ).pack(side="left", padx=8, pady=8)

        ctk.CTkButton(
            quick_frame,
            text="Last 7 Days",
            width=120,
            command=self.filter_week
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            quick_frame,
            text="This Month",
            width=120,
            command=self.filter_month
        ).pack(side="left", padx=8)

        # --------------------------------
        # Visitor Table
        # --------------------------------
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        columns = (
            "Serial",
            "Name",
            "Phone",
            "Person",
            "Purpose",
            "Language",
            "Check In",
            "Check Out",
            "Visits"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for column in columns:

            self.tree.heading(
                column,
                text=column
            )

            self.tree.column(
                column,
                width=125,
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
        # Export Buttons
        # --------------------------------
        export_frame = ctk.CTkFrame(self)
        export_frame.pack(
            fill="x",
            padx=20,
            pady=10
        )

        ctk.CTkButton(
            export_frame,
            text="Export to Excel",
            fg_color="green",
            hover_color="darkgreen",
            width=180,
            command=self.export_excel
        ).pack(side="left", padx=20, pady=10)

        ctk.CTkButton(
            export_frame,
            text="Export to PDF",
            fg_color="#B22222",
            hover_color="#8B0000",
            width=180,
            command=self.export_pdf
        ).pack(side="left", padx=20)

        self.count_label = ctk.CTkLabel(
            export_frame,
            text="Total Records: 0",
            font=("Arial", 14, "bold")
        )

        self.count_label.pack(
            side="right",
            padx=25
        )

        # Close Button
        ctk.CTkButton(
            export_frame,
            text="Close",
            fg_color="gray",
            hover_color="#555555",
            width=120,
            command=self.destroy
        ).pack(side="right", padx=20, pady=10)

        # Load records initially
        self.load_all_records()

    # ==================================
    # Display Records
    # ==================================
    def display_records(self, records):

        self.visitors = records

        for item in self.tree.get_children():
            self.tree.delete(item)

        for visitor in records:

            values = list(visitor)

            if not values[7]:
                values[7] = "Still Inside"

            self.tree.insert(
                "",
                "end",
                values=values
            )

        self.count_label.configure(
            text=f"Total Records: {len(records)}"
        )

    # ==================================
    # Load All Records
    # ==================================
    def load_all_records(self):

        records = DatabaseService.get_report_visitors()

        self.start_entry.delete(0, "end")
        self.end_entry.delete(0, "end")

        self.display_records(records)

    # ==================================
    # Custom Date Filter
    # ==================================
    def filter_records(self):

        start_date = self.start_entry.get().strip()
        end_date = self.end_entry.get().strip()

        try:

            start_obj = None
            end_obj = None

            if start_date:
                start_obj = datetime.strptime(
                    start_date, "%d-%m-%Y"
                )

            if end_date:
                end_obj = datetime.strptime(
                    end_date, "%d-%m-%Y"
                )

            if start_obj and end_obj:

                if start_obj > end_obj:
                    messagebox.showwarning(
                        "Invalid Date",
                        "Start date cannot be after end date."
                    )
                    return

            # Convert display format to database format
            db_start = (
                start_obj.strftime("%Y-%m-%d")
                if start_obj else None
            )

            db_end = (
                end_obj.strftime("%Y-%m-%d")
                if end_obj else None
            )

            records = DatabaseService.get_report_visitors(
                db_start,
                db_end
            )

            self.display_records(records)

        except ValueError:

            messagebox.showerror(
                "Invalid Date",
                "Please enter dates in DD-MM-YYYY format."
            )

    # ==================================
    # Today Filter
    # ==================================
    def filter_today(self):

        today = datetime.now().date()

        self.apply_quick_filter(today, today)

    # ==================================
    # Last 7 Days Filter
    # ==================================
    def filter_week(self):

        today = datetime.now().date()
        start = today - timedelta(days=6)

        self.apply_quick_filter(start, today)

    # ==================================
    # This Month Filter
    # ==================================
    def filter_month(self):

        today = datetime.now().date()
        start = today.replace(day=1)

        self.apply_quick_filter(start, today)

    # ==================================
    # Apply Quick Date Filter
    # ==================================
    def apply_quick_filter(self, start, end):

        start_text = start.strftime("%d-%m-%Y")
        end_text = end.strftime("%d-%m-%Y")

        self.start_entry.delete(0, "end")
        self.start_entry.insert(0, start_text)

        self.end_entry.delete(0, "end")
        self.end_entry.insert(0, end_text)

        self.filter_records()

    # ==================================
    # Export to Excel
    # ==================================
    def export_excel(self):

        if not self.visitors:

            messagebox.showwarning(
                "No Records",
                "There are no visitor records to export."
            )
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[
                ("Excel Files", "*.xlsx")
            ],
            initialfile="Visitor_Report.xlsx"
        )

        if not file_path:
            return

        try:

            workbook = Workbook()
            sheet = workbook.active

            sheet.title = "Visitor Report"

            sheet.merge_cells("A1:I1")

            sheet["A1"] = "VISITOR MANAGEMENT SYSTEM - VISITOR REPORT"

            sheet["A1"].font = Font(
                bold=True,
                size=15,
                color="FFFFFF"
            )

            sheet["A1"].fill = PatternFill(
                "solid",
                fgColor="1F4E78"
            )

            sheet["A1"].alignment = Alignment(
                horizontal="center"
            )

            headers = [
                "Serial Number",
                "Visitor Name",
                "Phone",
                "Visiting Person",
                "Purpose",
                "Language",
                "Check In",
                "Check Out",
                "Visit Count"
            ]

            for col, header in enumerate(headers, 1):

                cell = sheet.cell(
                    row=3,
                    column=col,
                    value=header
                )

                cell.font = Font(
                    bold=True,
                    color="FFFFFF"
                )

                cell.fill = PatternFill(
                    "solid",
                    fgColor="4472C4"
                )

                cell.alignment = Alignment(
                    horizontal="center"
                )

            for row_index, visitor in enumerate(
                self.visitors,
                start=4
            ):

                values = list(visitor)

                if not values[7]:
                    values[7] = "Still Inside"

                for col_index, value in enumerate(
                    values,
                    start=1
                ):

                    sheet.cell(
                        row=row_index,
                        column=col_index,
                        value=value
                    )

            widths = [18, 22, 16, 22, 28, 14, 22, 22, 14]

            for index, width in enumerate(widths, 1):

                sheet.column_dimensions[
                    chr(64 + index)
                ].width = width

            workbook.save(file_path)

            messagebox.showinfo(
                "Success",
                "Excel report exported successfully!"
            )

        except Exception as error:

            messagebox.showerror(
                "Export Error",
                str(error)
            )

    # ==================================
    # Register Telugu Font
    # ==================================
    def register_telugu_font(self):

        possible_fonts = [
            r"C:\Windows\Fonts\Nirmala.ttf",
            r"C:\Windows\Fonts\NirmalaS.ttf"
        ]

        for font_path in possible_fonts:

            if os.path.exists(font_path):

                try:

                    pdfmetrics.registerFont(
                        TTFont("TeluguFont", font_path)
                    )

                    return "TeluguFont"

                except Exception:
                    pass

        return "Helvetica"

    # ==================================
    # Export to PDF
    # ==================================
    def export_pdf(self):

        if not self.visitors:

            messagebox.showwarning(
                "No Records",
                "There are no visitor records to export."
            )
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[
                ("PDF Files", "*.pdf")
            ],
            initialfile="Visitor_Report.pdf"
        )

        if not file_path:
            return

        try:

            font_name = self.register_telugu_font()

            document = SimpleDocTemplate(
                file_path,
                pagesize=landscape(A4),
                rightMargin=20,
                leftMargin=20,
                topMargin=25,
                bottomMargin=25
            )

            styles = getSampleStyleSheet()

            title_style = ParagraphStyle(
                "ReportTitle",
                parent=styles["Title"],
                alignment=TA_CENTER,
                fontName=font_name,
                fontSize=16
            )

            elements = []

            elements.append(
                Paragraph(
                    "VISITOR MANAGEMENT SYSTEM",
                    title_style
                )
            )

            elements.append(
                Paragraph(
                    "Visitor Report",
                    title_style
                )
            )

            elements.append(Spacer(1, 15))

            headers = [
                "Serial",
                "Name",
                "Phone",
                "Person",
                "Purpose",
                "Language",
                "Check In",
                "Check Out",
                "Visits"
            ]

            table_data = [headers]

            for visitor in self.visitors:

                values = list(visitor)

                if not values[7]:
                    values[7] = "Still Inside"

                row = [
                    Paragraph(str(value), ParagraphStyle(
                        "Cell",
                        fontName=font_name,
                        fontSize=7,
                        leading=9
                    ))
                    for value in values
                ]

                table_data.append(row)

            column_widths = [
                55, 90, 65, 90, 105,
                50, 100, 100, 40
            ]

            table = Table(
                table_data,
                colWidths=column_widths,
                repeatRows=1
            )

            table.setStyle(
                TableStyle([
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        colors.HexColor("#1F4E78")
                    ),
                    (
                        "TEXTCOLOR",
                        (0, 0),
                        (-1, 0),
                        colors.white
                    ),
                    (
                        "FONTNAME",
                        (0, 0),
                        (-1, -1),
                        font_name
                    ),
                    (
                        "FONTSIZE",
                        (0, 0),
                        (-1, -1),
                        7
                    ),
                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        colors.grey
                    ),
                    (
                        "ALIGN",
                        (0, 0),
                        (-1, -1),
                        "CENTER"
                    ),
                    (
                        "VALIGN",
                        (0, 0),
                        (-1, -1),
                        "MIDDLE"
                    ),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [
                            colors.white,
                            colors.HexColor("#EAF2F8")
                        ]
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        6
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        6
                    )
                ])
            )

            elements.append(table)

            document.build(elements)

            messagebox.showinfo(
                "Success",
                "PDF report exported successfully!"
            )

        except Exception as error:

            messagebox.showerror(
                "PDF Export Error",
                str(error)
            )
