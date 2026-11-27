import customtkinter as ctk
from database import create_tables
from ui.home import HomePage

# -----------------------------
# Application Theme
# -----------------------------
create_tables()
ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

# -----------------------------
# Main Window
# -----------------------------
app = ctk.CTk()

app.title("Automated Visitor Verification System")
app.geometry("1000x650")
app.resizable(False, False)

HomePage(app)

app.mainloop()