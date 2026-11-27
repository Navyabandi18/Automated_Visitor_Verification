import customtkinter as ctk
import sqlite3
import hashlib
from tkinter import messagebox

from config import DATABASE_PATH
from ui.dashboard import DashboardPage


class LoginPage(ctk.CTkToplevel):

    def __init__(self, master):

        super().__init__(master)

        self.title("Admin Login")
        self.geometry("450x420")
        self.resizable(False, False)

        self.grab_set()

        title = ctk.CTkLabel(
            self,
            text="ADMIN LOGIN",
            font=("Arial", 28, "bold")
        )
        title.pack(pady=30)

        self.username = ctk.CTkEntry(
            self,
            width=250,
            placeholder_text="Username"
        )
        self.username.pack(pady=15)

        self.password = ctk.CTkEntry(
            self,
            width=250,
            show="*",
            placeholder_text="Password"
        )
        self.password.pack(pady=15)

        ctk.CTkButton(
            self,
            text="Login",
            width=220,
            command=self.login
        ).pack(pady=20)

        ctk.CTkButton(
            self,
            text="Back",
            width=220,
            fg_color="red",
            hover_color="darkred",
            command=self.destroy
        ).pack()

    def login(self):

        username = self.username.get()

        password = hashlib.sha256(
            self.password.get().encode()
        ).hexdigest()

        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT * FROM admin
            WHERE username=? AND password=?
            """,
            (username, password)
        )

        result = cursor.fetchone()
        conn.close()

        if result:
            messagebox.showinfo(
                "Success",
                "Login Successful!"
            )

            self.destroy()

            DashboardPage(self.master)

        else:
            messagebox.showerror(
                "Error",
                "Invalid Username or Password"
            )