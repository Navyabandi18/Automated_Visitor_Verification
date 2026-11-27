import customtkinter as ctk

from ui.visitor import VisitorPage
from ui.login import LoginPage


class HomePage(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(master)

        self.pack(fill="both", expand=True)

        title = ctk.CTkLabel(
            self,
            text="AUTOMATED VISITOR VERIFICATION\nAND ID PASS CREATION DEVICE",
            font=("Arial", 28, "bold")
        )
        title.pack(pady=(40, 20))

        subtitle = ctk.CTkLabel(
            self,
            text="Welcome",
            font=("Arial", 18)
        )
        subtitle.pack(pady=(0, 30))

        visitor_btn = ctk.CTkButton(
            self,
            text="👤 Visitor Registration",
            width=300,
            height=45,
            command=lambda: VisitorPage(master)
        )
        visitor_btn.pack(pady=10)

        admin_btn = ctk.CTkButton(
            self,
            text="🔐 Admin Login",
            width=300,
            height=45,
            command=lambda: LoginPage(master)
        )
        admin_btn.pack(pady=10)

        exit_btn = ctk.CTkButton(
            self,
            text="❌ Exit",
            width=300,
            height=45,
            fg_color="red",
            hover_color="darkred",
            command=master.destroy
        )
        exit_btn.pack(pady=10)