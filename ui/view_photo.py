import customtkinter as ctk
from PIL import Image
import os


class ViewPhotoPage(ctk.CTkToplevel):

    def __init__(self, master, photo_path):

        super().__init__(master)

        self.title("Visitor Photo")
        self.geometry("500x550")
        self.resizable(False, False)

        self.grab_set()

        title = ctk.CTkLabel(
            self,
            text="VISITOR PHOTO",
            font=("Arial", 26, "bold")
        )
        title.pack(pady=20)

        if photo_path and os.path.exists(photo_path):

            image = Image.open(photo_path)

            ctk_image = ctk.CTkImage(
                light_image=image,
                dark_image=image,
                size=(350, 350)
            )

            image_label = ctk.CTkLabel(
                self,
                image=ctk_image,
                text=""
            )
            image_label.pack(pady=15)

        else:

            ctk.CTkLabel(
                self,
                text="Photo not found.",
                font=("Arial", 18)
            ).pack(pady=50)

        ctk.CTkButton(
            self,
            text="Close",
            width=180,
            command=self.destroy
        ).pack(pady=20)