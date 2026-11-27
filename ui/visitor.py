
import customtkinter as ctk
import os
import qrcode
import threading
import unicodedata

from datetime import datetime
from tkinter import messagebox
from PIL import Image, ImageDraw, ImageFont

from services.camera import CameraService
from services.database_service import DatabaseService
from services.voice_service import VoiceService

from config import QR_CODES_DIR, ID_CARDS_DIR


class VisitorPage(ctk.CTkToplevel):

    def __init__(self, master):

        super().__init__(master)

        self.title("Visitor Registration")
        self.geometry("750x900")
        self.resizable(False, False)
        self.grab_set()

        self.photo_path = None
        self.voice = VoiceService()
        self.voice_busy = False

        # AUTOMATIC WORKFLOW FLAGS
        self.camera_busy = False
        self.auto_register_after_photo = False
        self.registration_in_progress = False

        # TITLE
        title = ctk.CTkLabel(
            self,
            text="Visitor Registration",
            font=("Arial", 28, "bold")
        )
        title.pack(pady=15)

        # NAME
        name_frame = ctk.CTkFrame(self)
        name_frame.pack(pady=8)

        self.name = ctk.CTkEntry(
            name_frame,
            width=300,
            placeholder_text="Visitor Name"
        )
        self.name.pack(side="left", padx=5)

        ctk.CTkButton(
            name_frame,
            text="🎤",
            width=45,
            command=lambda: self.voice_input(
                self.name,
                "Please tell me your name.",
                "దయచేసి మీ పేరు చెప్పండి."
            )
        ).pack(side="left", padx=5)

        # PHONE
        phone_frame = ctk.CTkFrame(self)
        phone_frame.pack(pady=8)

        self.phone = ctk.CTkEntry(
            phone_frame,
            width=300,
            placeholder_text="Phone Number"
        )
        self.phone.pack(side="left", padx=5)

        ctk.CTkButton(
            phone_frame,
            text="🎤",
            width=45,
            command=lambda: self.voice_input(
                self.phone,
                "Please tell me your phone number.",
                "దయచేసి మీ ఫోన్ నంబర్ చెప్పండి."
            )
        ).pack(side="left", padx=5)

        # PERSON TO VISIT
        person_frame = ctk.CTkFrame(self)
        person_frame.pack(pady=8)

        self.person = ctk.CTkEntry(
            person_frame,
            width=300,
            placeholder_text="Person To Visit"
        )
        self.person.pack(side="left", padx=5)

        ctk.CTkButton(
            person_frame,
            text="🎤",
            width=45,
            command=lambda: self.voice_input(
                self.person,
                "Whom do you want to meet?",
                "మీరు ఎవరిని కలవాలనుకుంటున్నారు?"
            )
        ).pack(side="left", padx=5)

        # PURPOSE
        purpose_frame = ctk.CTkFrame(self)
        purpose_frame.pack(pady=8)

        self.purpose = ctk.CTkEntry(
            purpose_frame,
            width=300,
            placeholder_text="Purpose"
        )
        self.purpose.pack(side="left", padx=5)

        ctk.CTkButton(
            purpose_frame,
            text="🎤",
            width=45,
            command=lambda: self.voice_input(
                self.purpose,
                "Please tell me the purpose of your visit.",
                "దయచేసి మీ సందర్శన ఉద్దేశ్యాన్ని చెప్పండి."
            )
        ).pack(side="left", padx=5)

        # LANGUAGE
        self.language = ctk.CTkComboBox(
            self,
            values=["English", "Telugu"],
            width=350
        )
        self.language.set("English")
        self.language.pack(pady=8)

        # AUTOMATIC VOICE REGISTRATION
        self.voice_register_btn = ctk.CTkButton(
            self,
            text="🎙 Start Voice Registration",
            width=300,
            height=45,
            font=("Arial", 16, "bold"),
            fg_color="#167D3F",
            hover_color="#105C2F",
            command=self.start_voice_registration
        )
        self.voice_register_btn.pack(pady=12)

        # VOICE STATUS
        self.voice_status = ctk.CTkLabel(
            self,
            text="Select language and start voice registration",
            font=("Arial", 12)
        )
        self.voice_status.pack(pady=3)

        # PHOTO TITLE
        ctk.CTkLabel(
            self,
            text="Visitor Photo",
            font=("Arial", 18, "bold")
        ).pack(pady=(10, 5))

        # PHOTO PREVIEW
        self.photo_label = ctk.CTkLabel(
            self,
            text="No Photo",
            width=180,
            height=180
        )
        self.photo_label.pack(pady=8)

        # CAPTURE BUTTON
        self.capture_btn = ctk.CTkButton(
            self,
            text="📷 Capture Photo",
            width=250,
            command=self.capture_photo
        )
        self.capture_btn.pack(pady=8)

        # REGISTER BUTTON
        self.register_btn = ctk.CTkButton(
            self,
            text="Register Visitor",
            width=250,
            command=self.save_visitor
        )
        self.register_btn.pack(pady=8)

        # BACK BUTTON
        self.back_btn = ctk.CTkButton(
            self,
            text="Back",
            width=250,
            fg_color="red",
            hover_color="darkred",
            command=self.destroy
        )
        self.back_btn.pack(pady=8)

    # =====================================================
    # TELUGU TO ENGLISH TRANSLITERATION
    # ID CARD DISPLAY ONLY
    # =====================================================

    def transliterate_for_id(self, text, language=None):

        text = str(text).strip()

        has_telugu = any(
            '\u0C00' <= character <= '\u0C7F'
            for character in text
        )

        if not has_telugu:
            return text

        try:

            from indic_transliteration import sanscript

            converted = sanscript.transliterate(
                text,
                sanscript.TELUGU,
                sanscript.ITRANS
            )

            converted = converted.replace("Sh", "sh")

            converted = " ".join(
                word.capitalize()
                for word in converted.split()
            )

            return converted

        except ImportError:

            raise RuntimeError(
                "Telugu transliteration library is missing.\n\n"
                "Please run:\n"
                "python -m pip install indic-transliteration"
            )

        except Exception as e:

            raise RuntimeError(
                f"Telugu transliteration failed: {e}"
            )

    # =====================================================
    # NORMALIZE PHONE NUMBER DIGITS
    # =====================================================

    def normalize_phone(self, phone):

        phone = str(phone).strip()

        normalized = []

        for character in phone:

            try:
                digit = unicodedata.digit(character)
                normalized.append(str(digit))

            except (ValueError, TypeError):
                normalized.append(character)

        return "".join(normalized)

    # =====================================================
    # CONVERT PHONE NUMBER INTO SPOKEN DIGITS
    # ENGLISH CONFIRMATION ONLY
    # =====================================================

    def get_spoken_phone_digits(self, phone):

        digit_words = {
            "0": "zero",
            "1": "one",
            "2": "two",
            "3": "three",
            "4": "four",
            "5": "five",
            "6": "six",
            "7": "seven",
            "8": "eight",
            "9": "nine"
        }

        phone_digits = self.normalize_phone(phone)

        spoken_digits = " ".join(
            digit_words.get(digit, digit)
            for digit in phone_digits
        )

        return spoken_digits

    # =====================================================
    # SPEAK IN SELECTED LANGUAGE
    # =====================================================

    def speak_in_selected_language(self, message, selected_language):

        language = "te" if selected_language == "Telugu" else "en"

        self.voice.speak(
            message,
            language=language
        )

    # =====================================================
    # VOICE INPUT
    # =====================================================

    def voice_input(self, field, english_prompt, telugu_prompt):

        if self.voice_busy or self.camera_busy:
            return

        selected_language = self.language.get()

        if selected_language == "Telugu":
            speech_language = "te-IN"
            prompt = telugu_prompt
        else:
            speech_language = "en-IN"
            prompt = english_prompt

        self.voice_busy = True

        self.voice_status.configure(text="Listening...")

        threading.Thread(
            target=self.process_voice,
            args=(field, prompt, speech_language, selected_language),
            daemon=True
        ).start()

    # =====================================================
    # PROCESS INDIVIDUAL VOICE
    # =====================================================

    def process_voice(
        self,
        field,
        prompt,
        speech_language,
        selected_language
    ):

        try:

            self.speak_in_selected_language(
                prompt,
                selected_language
            )

            result = self.voice.listen(
                language=speech_language
            )

            if result:

                if selected_language == "Telugu":

                    confirmation = (
                        f"మీరు చెప్పింది: {result}. "
                        "ధన్యవాదాలు."
                    )

                elif field == self.phone:

                    spoken_digits = self.get_spoken_phone_digits(
                        result
                    )

                    confirmation = (
                        f"I heard: {spoken_digits}. Thank you."
                    )

                else:

                    confirmation = (
                        f"I heard: {result}. Thank you."
                    )

                self.speak_in_selected_language(
                    confirmation,
                    selected_language
                )

                self.after(
                    0,
                    lambda: self.update_voice_field(
                        field, result, selected_language
                    )
                )

                self.after(
                    0,
                    lambda: self.set_voice_status(
                        "Details captured successfully."
                    )
                )

            else:

                if selected_language == "Telugu":

                    error_message = (
                        "క్షమించండి, మీ మాటలు అర్థం కాలేదు. "
                        "దయచేసి మళ్లీ ప్రయత్నించండి."
                    )

                else:

                    error_message = (
                        "Sorry, I could not understand. "
                        "Please try again."
                    )

                self.speak_in_selected_language(
                    error_message,
                    selected_language
                )

                self.after(
                    0,
                    lambda: self.set_voice_status(
                        "Could not understand. Please try again."
                    )
                )

        except Exception as e:

            print("Voice Processing Error:", repr(e))

            self.after(
                0,
                lambda error=str(e):
                    self.voice_registration_error(error)
            )

        finally:

            self.voice_busy = False

    # =====================================================
    # AUTOMATIC VOICE REGISTRATION
    # =====================================================

    def start_voice_registration(self):

        if self.voice_busy or self.camera_busy:
            return

        if self.registration_in_progress:
            return

        selected_language = self.language.get()

        if selected_language == "Telugu":

            speech_language = "te-IN"

            prompts = [
                "దయచేసి మీ పేరు చెప్పండి.",
                "దయచేసి మీ ఫోన్ నంబర్ చెప్పండి.",
                "మీరు ఎవరిని కలవాలనుకుంటున్నారు?",
                "దయచేసి మీ సందర్శన ఉద్దేశ్యాన్ని చెప్పండి."
            ]

        else:

            speech_language = "en-IN"

            prompts = [
                "Please tell me your name.",
                "Please tell me your phone number.",
                "Whom do you want to meet?",
                "Please tell me the purpose of your visit."
            ]

        fields = [
            self.name,
            self.phone,
            self.person,
            self.purpose
        ]

        self.voice_busy = True

        self.voice_register_btn.configure(
            text="🎙 Voice Registration Running...",
            state="disabled"
        )

        self.voice_status.configure(
            text="Starting voice registration..."
        )

        threading.Thread(
            target=self.process_voice_registration,
            args=(
                fields,
                prompts,
                speech_language,
                selected_language
            ),
            daemon=True
        ).start()

    # =====================================================
    # PROCESS AUTOMATIC VOICE REGISTRATION
    # =====================================================

    def process_voice_registration(
        self,
        fields,
        prompts,
        speech_language,
        selected_language
    ):

        try:

            field_names = [
                "Name",
                "Phone Number",
                "Person to Visit",
                "Purpose"
            ]

            for index, prompt in enumerate(prompts):

                field_name = field_names[index]

                self.after(
                    0,
                    lambda name=field_name:
                        self.set_voice_status(
                            "Waiting for " + name + "..."
                        )
                )

                self.speak_in_selected_language(
                    prompt,
                    selected_language
                )

                result = self.voice.listen(
                    language=speech_language
                )

                if not result:

                    if selected_language == "Telugu":

                        retry_message = (
                            "క్షమించండి, మీ మాటలు అర్థం కాలేదు. "
                            "దయచేసి మళ్లీ ప్రయత్నించండి."
                        )

                    else:

                        retry_message = (
                            "Sorry, I could not understand. "
                            "Please try again."
                        )

                    self.speak_in_selected_language(
                        retry_message,
                        selected_language
                    )

                    result = self.voice.listen(
                        language=speech_language
                    )

                if not result:

                    if selected_language == "Telugu":

                        stop_message = (
                            "వాయిస్ నమోదు ఆపివేయబడింది. "
                            "మిగిలిన వివరాలను దయచేసి "
                            "మాన్యువల్‌గా నమోదు చేయండి."
                        )

                    else:

                        stop_message = (
                            "Voice registration stopped. "
                            "Please enter the remaining details manually."
                        )

                    self.speak_in_selected_language(
                        stop_message,
                        selected_language
                    )

                    self.after(
                        0,
                        lambda: self.voice_registration_finished(False)
                    )

                    return

                # PHONE NUMBER CONFIRMATION
                if index == 1:

                    if selected_language == "Telugu":

                        confirmation = (
                            f"మీరు చెప్పింది: {result}. "
                            "ధన్యవాదాలు."
                        )

                    else:

                        spoken_digits = self.get_spoken_phone_digits(
                            result
                        )

                        confirmation = (
                            f"I heard: {spoken_digits}. Thank you."
                        )

                else:

                    if selected_language == "Telugu":

                        confirmation = (
                            f"మీరు చెప్పింది: {result}. "
                            "ధన్యవాదాలు."
                        )

                    else:

                        confirmation = (
                            f"I heard: {result}. Thank you."
                        )

                self.speak_in_selected_language(
                    confirmation,
                    selected_language
                )

                self.after(
                    0,
                    lambda f=fields[index], r=result:
                        self.update_voice_field(
                            f, r, selected_language
                        )
                )

            if selected_language == "Telugu":

                final_message = (
                    "సందర్శకుడి వివరాలన్నీ విజయవంతంగా "
                    "నమోదు చేయబడ్డాయి. కెమెరా స్వయంచాలకంగా "
                    "తెరుచుకుంటుంది. దయచేసి కెమెరా వైపు చూడండి."
                )

            else:

                final_message = (
                    "All visitor details captured successfully. "
                    "The camera will open automatically. "
                    "Please look at the camera."
                )

            self.speak_in_selected_language(
                final_message,
                selected_language
            )

            self.after(
                0,
                lambda: self.voice_registration_finished(True)
            )

        except Exception as e:

            print("Automatic Voice Error:", repr(e))

            self.after(
                0,
                lambda error=str(e):
                    self.voice_registration_error(error)
            )

    # =====================================================
    # UPDATE ENTRY FIELD
    # =====================================================

    def update_voice_field(self, field, result, selected_language):

        if not self.winfo_exists():
            return

        field.delete(0, "end")
        field.insert(0, result)

        print("Voice Input:", result)

    # =====================================================
    # VOICE STATUS
    # =====================================================

    def set_voice_status(self, text):

        if self.winfo_exists():
            self.voice_status.configure(text=text)

    # =====================================================
    # VOICE REGISTRATION FINISHED
    # =====================================================

    def voice_registration_finished(self, success):

        if not self.winfo_exists():
            return

        self.voice_busy = False

        self.voice_register_btn.configure(
            text="🎙 Start Voice Registration",
            state="normal"
        )

        if success:

            self.voice_status.configure(
                text="Details captured. Camera will open automatically..."
            )

            # Automatically open camera and register after photo.
            self.after(
                700,
                lambda: self.capture_photo(auto_register=True)
            )

        else:

            self.voice_status.configure(
                text="Voice registration incomplete. Enter remaining fields manually."
            )

            messagebox.showwarning(
                "Voice Registration",
                "Some details could not be captured.\n\n"
                "Please complete the remaining fields manually.",
                parent=self
            )

    # =====================================================
    # VOICE ERROR
    # =====================================================

    def voice_registration_error(self, error):

        if not self.winfo_exists():
            return

        self.voice_busy = False

        self.voice_register_btn.configure(
            text="🎙 Start Voice Registration",
            state="normal"
        )

        self.voice_status.configure(
            text="Voice error occurred."
        )

        messagebox.showerror(
            "Voice Error",
            error,
            parent=self
        )

    # =====================================================
    # CAPTURE PHOTO
    # =====================================================

    def capture_photo(self, auto_register=False):

        if self.camera_busy:
            return

        if self.registration_in_progress:
            return

        self.camera_busy = True
        self.auto_register_after_photo = auto_register

        # Keep button text unchanged during capture.
        self.capture_btn.configure(
            text="📷 Capture Photo",
            state="disabled"
        )

        self.register_btn.configure(
            state="disabled"
        )

        self.voice_register_btn.configure(
            state="disabled"
        )

        self.voice_status.configure(
            text="Camera opened. Please look at the camera..."
        )

        # Run camera in background thread.
        threading.Thread(
            target=self.capture_photo_worker,
            daemon=True
        ).start()

    # =====================================================
    # CAMERA WORKER
    # =====================================================

    def capture_photo_worker(self):

        try:

            camera = CameraService()

            photo_path = camera.capture_image(
                auto_capture=True,
                delay=3
            )

            self.after(
                0,
                lambda path=photo_path:
                    self.photo_capture_finished(path)
            )

        except Exception as e:

            print("Camera Capture Error:", repr(e))

            self.after(
                0,
                lambda error=str(e):
                    self.photo_capture_error(error)
            )

    # =====================================================
    # PHOTO CAPTURE FINISHED
    # =====================================================

    def photo_capture_finished(self, photo_path):

        if not self.winfo_exists():
            return

        self.camera_busy = False

        self.capture_btn.configure(
            text="📷 Capture Photo",
            state="normal"
        )

        self.register_btn.configure(
            state="normal"
        )

        self.voice_register_btn.configure(
            state="normal"
        )

        if not photo_path:

            self.photo_path = None

            self.voice_status.configure(
                text="Photo capture cancelled. Please try again."
            )

            if self.auto_register_after_photo:

                self.auto_register_after_photo = False

                messagebox.showwarning(
                    "Photo Capture",
                    "Photo capture was cancelled.\n\n"
                    "Please capture the visitor photo to continue.",
                    parent=self
                )

            return

        self.photo_path = photo_path

        try:

            image = Image.open(
                photo_path
            ).convert("RGB")

            image = image.resize(
                (180, 180)
            )

            photo = ctk.CTkImage(
                light_image=image,
                dark_image=image,
                size=(180, 180)
            )

            # Display captured photo in preview.
            self.photo_label.configure(
                image=photo,
                text=""
            )

            self.photo_label.image = photo

            # Keep original button text and appearance.
            self.capture_btn.configure(
                text="📷 Capture Photo",
                state="normal"
            )

            self.voice_status.configure(
                text="Photo captured successfully."
            )

            print("Visitor Photo Captured:", photo_path)

            # AUTOMATIC REGISTRATION AFTER PHOTO
            if self.auto_register_after_photo:

                self.auto_register_after_photo = False

                self.voice_status.configure(
                    text="Photo captured. Registering visitor..."
                )

                self.after(
                    300,
                    self.save_visitor
                )

            else:

                messagebox.showinfo(
                    "Success",
                    "Photo Captured Successfully!",
                    parent=self
                )

        except Exception as e:

            self.photo_path = None

            self.photo_capture_error(
                str(e)
            )

    # =====================================================
    # CAMERA ERROR
    # =====================================================

    def photo_capture_error(self, error):

        if not self.winfo_exists():
            return

        self.camera_busy = False
        self.auto_register_after_photo = False

        self.capture_btn.configure(
            text="📷 Capture Photo",
            state="normal"
        )

        self.register_btn.configure(
            state="normal"
        )

        self.voice_register_btn.configure(
            state="normal"
        )

        self.voice_status.configure(
            text="Unable to capture photo. Please try again."
        )

        messagebox.showerror(
            "Camera Error",
            f"Unable to capture visitor photo.\n\n{error}",
            parent=self
        )

    # =====================================================
    # GENERATE QR CODE
    # =====================================================

    def generate_qr_code(self, serial, name, phone, person, purpose):

        # Keep original visitor details in QR code.
        qr_data = (
            f"Visitor ID: {serial}\n"
            f"Name: {name}\n"
            f"Phone: {phone}\n"
            f"Visiting: {person}\n"
            f"Purpose: {purpose}"
        )

        qr = qrcode.QRCode(
            version=1,
            box_size=10,
            border=4
        )

        qr.add_data(qr_data)
        qr.make(fit=True)

        qr_image = qr.make_image(
            fill_color="black",
            back_color="white"
        )

        os.makedirs(
            QR_CODES_DIR,
            exist_ok=True
        )

        qr_path = os.path.join(
            QR_CODES_DIR,
            serial + ".png"
        )

        qr_image.save(qr_path)

        print("QR Code Saved:", qr_path)

        return qr_path

    # =====================================================
    # FONT SUPPORT
    # =====================================================

    def get_font(self, size, bold=False):

        if bold:

            font_paths = [
                r"C:\Windows\Fonts\arialbd.ttf",
                r"C:\Windows\Fonts\calibrib.ttf"
            ]

        else:

            font_paths = [
                r"C:\Windows\Fonts\arial.ttf",
                r"C:\Windows\Fonts\calibri.ttf"
            ]

        for path in font_paths:

            if os.path.exists(path):

                try:

                    return ImageFont.truetype(
                        path,
                        size
                    )

                except Exception as font_error:

                    print(
                        "Font Loading Error:",
                        repr(font_error)
                    )

        print("WARNING: Suitable English font not found.")

        return ImageFont.load_default()

    # =====================================================
    # DEDICATED PHONE NUMBER FONT
    # =====================================================

    def get_phone_font(self, size=23):

        font_paths = [
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\calibri.ttf",
            r"C:\Windows\Fonts\tahoma.ttf"
        ]

        for path in font_paths:

            if os.path.exists(path):

                try:

                    return ImageFont.truetype(
                        path,
                        size
                    )

                except Exception as e:

                    print("Phone Font Error:", repr(e))

        return ImageFont.load_default()

    # =====================================================
    # WRAP LONG TEXT
    # =====================================================

    def wrap_text(self, draw, text, font, max_width):

        words = str(text).split()

        lines = []
        current_line = ""

        for word in words:

            test_line = (
                current_line + " " + word
            ).strip()

            bbox = draw.textbbox(
                (0, 0),
                test_line,
                font=font
            )

            text_width = bbox[2] - bbox[0]

            if text_width <= max_width:

                current_line = test_line

            else:

                if current_line:
                    lines.append(current_line)

                current_line = word

        if current_line:
            lines.append(current_line)

        return lines

    # =====================================================
    # GENERATE ID CARD
    # =====================================================

    def generate_id_card(
        self,
        serial,
        name,
        phone,
        person,
        purpose,
        language,
        start_time,
        visit_count,
        photo_path,
        qr_path
    ):

        # Transliterate Telugu only for ID card display.
        display_name = self.transliterate_for_id(name)
        display_person = self.transliterate_for_id(person)
        display_purpose = self.transliterate_for_id(purpose)

        display_phone = self.normalize_phone(phone)

        width = 1100
        height = 700

        blue = (0, 0, 140)
        light_blue = (220, 238, 248)
        black = (0, 0, 0)
        white = (255, 255, 255)

        card = Image.new(
            "RGB",
            (width, height),
            light_blue
        )

        draw = ImageDraw.Draw(card)

        # HEADER
        draw.rectangle(
            (0, 0, width, 85),
            fill=blue
        )

        title_font = self.get_font(
            40,
            bold=True
        )

        draw.text(
            (width // 2, 42),
            "VISITOR PASS",
            fill=white,
            font=title_font,
            anchor="mm"
        )

        # VISITOR PHOTO
        try:

            visitor_image = Image.open(
                photo_path
            ).convert("RGB")

            visitor_image = visitor_image.resize(
                (185, 185),
                Image.Resampling.LANCZOS
            )

            photo_x = 45
            photo_y = 210

            card.paste(
                visitor_image,
                (photo_x, photo_y)
            )

            draw.rectangle(
                (
                    photo_x - 3,
                    photo_y - 3,
                    photo_x + 188,
                    photo_y + 188
                ),
                outline=black,
                width=3
            )

        except Exception as e:

            print("Photo Error:", repr(e))

        # VISITOR DETAILS
        detail_font = self.get_font(23)
        phone_font = self.get_phone_font(23)

        label_font = self.get_font(
            23,
            bold=True
        )

        details = [
            ("Visitor ID", serial),
            ("Name", display_name),
            ("Phone Number", display_phone),
            ("Visiting Person", display_person),
            ("Purpose", display_purpose),
            ("Date and Time", start_time),
            ("Visit Count", str(visit_count))
        ]

        x = 265
        y = 145

        label_width = 185
        value_width = 370
        line_gap = 35
        row_gap = 12

        for label_text, value in details:

            draw.text(
                (x, y),
                label_text + ":",
                fill=black,
                font=label_font
            )

            value_x = x + label_width

            current_font = (
                phone_font
                if label_text == "Phone Number"
                else detail_font
            )

            lines = self.wrap_text(
                draw,
                value,
                current_font,
                value_width
            )

            for line in lines:

                draw.text(
                    (value_x, y),
                    line,
                    fill=black,
                    font=current_font
                )

                y += line_gap

            y += row_gap

        # QR CODE
        try:

            qr_image = Image.open(
                qr_path
            ).convert("RGB")

            qr_image = qr_image.resize(
                (175, 175),
                Image.Resampling.LANCZOS
            )

            qr_x = 850
            qr_y = 130

            draw.rectangle(
                (
                    qr_x - 10,
                    qr_y - 10,
                    qr_x + 185,
                    qr_y + 185
                ),
                fill=white
            )

            card.paste(
                qr_image,
                (qr_x, qr_y)
            )

            qr_label_font = self.get_font(
                20,
                bold=True
            )

            draw.text(
                (qr_x + 87, qr_y + 205),
                "SCAN QR CODE",
                fill=black,
                font=qr_label_font,
                anchor="mm"
            )

        except Exception as e:

            print("QR Error:", repr(e))

        # FOOTER
        footer_y = 620

        draw.rectangle(
            (0, footer_y, width, height),
            fill=blue
        )

        footer_font = self.get_font(
            28,
            bold=True
        )

        draw.text(
            (width // 2, 660),
            "Thank you for visiting!",
            fill=white,
            font=footer_font,
            anchor="mm"
        )

        # SAVE ID CARD
        os.makedirs(
            ID_CARDS_DIR,
            exist_ok=True
        )

        id_card_path = os.path.join(
            ID_CARDS_DIR,
            serial + ".png"
        )

        card.save(id_card_path)

        print("ID Card Saved:", id_card_path)

        return id_card_path

    # =====================================================
    # SHOW ID CARD
    # =====================================================

    def show_id_card(self, id_card_path):

        try:

            image = Image.open(
                id_card_path
            ).convert("RGB")

            image.thumbnail(
                (800, 520),
                Image.Resampling.LANCZOS
            )

            popup = ctk.CTkToplevel(self)

            popup.title("Visitor Pass")
            popup.geometry("850x650")
            popup.grab_set()

            photo = ctk.CTkImage(
                light_image=image,
                dark_image=image,
                size=image.size
            )

            label = ctk.CTkLabel(
                popup,
                image=photo,
                text=""
            )

            label.pack(pady=20)
            label.image = photo

            close_btn = ctk.CTkButton(
                popup,
                text="Close",
                width=200,
                command=popup.destroy
            )

            close_btn.pack(pady=10)

        except Exception as e:

            messagebox.showerror(
                "Error",
                f"Unable to display visitor pass.\n\n{e}",
                parent=self
            )

    # =====================================================
    # SAVE VISITOR
    # =====================================================

    def save_visitor(self):

        # PREVENT DUPLICATE REGISTRATION
        if self.registration_in_progress:
            return

        if self.camera_busy:
            return

        if not self.winfo_exists():
            return

        original_name = self.name.get().strip()
        original_phone = self.phone.get().strip()
        original_person = self.person.get().strip()
        original_purpose = self.purpose.get().strip()
        language = self.language.get().strip()

        # VALIDATION
        if not original_name:

            messagebox.showerror(
                "Error",
                "Please enter visitor name.",
                parent=self
            )
            return

        if not original_phone:

            messagebox.showerror(
                "Error",
                "Please enter phone number.",
                parent=self
            )
            return

        if not original_person:

            messagebox.showerror(
                "Error",
                "Please enter person to visit.",
                parent=self
            )
            return

        if not original_purpose:

            messagebox.showerror(
                "Error",
                "Please enter purpose.",
                parent=self
            )
            return

        if not self.photo_path or not os.path.exists(self.photo_path):

            messagebox.showerror(
                "Error",
                "Please capture visitor photo.",
                parent=self
            )
            return

        # NORMALIZE PHONE NUMBER
        phone = self.normalize_phone(original_phone)

        # CURRENT TIME
        now = datetime.now()

        serial = "VIS" + now.strftime("%Y%m%d%H%M%S")

        start_time = now.strftime("%Y-%m-%d %H:%M:%S")

        self.registration_in_progress = True

        self.register_btn.configure(
            text="Registering...",
            state="disabled"
        )

        self.capture_btn.configure(
            state="disabled"
        )

        self.voice_register_btn.configure(
            state="disabled"
        )

        self.voice_status.configure(
            text="Generating visitor pass and saving details..."
        )

        try:

            # PREVIOUS VISITS
            # Use original visitor details for database lookup.
            previous_visits = DatabaseService.get_visit_count(
                original_name,
                phone,
                original_person,
                original_purpose
            )

            visit_count = previous_visits + 1

            print("Previous Visits:", previous_visits)
            print("Current Visit Count:", visit_count)

            # GENERATE QR CODE
            # Keep original Telugu/English details in QR.
            qr_path = self.generate_qr_code(
                serial,
                original_name,
                phone,
                original_person,
                original_purpose
            )

            # GENERATE ID CARD
            # Telugu transliteration happens inside this method.
            id_card_path = self.generate_id_card(
                serial=serial,
                name=original_name,
                phone=phone,
                person=original_person,
                purpose=original_purpose,
                language=language,
                start_time=start_time,
                visit_count=visit_count,
                photo_path=self.photo_path,
                qr_path=qr_path
            )

            # SAVE ORIGINAL DETAILS IN DATABASE
            DatabaseService.add_visitor(
                serial_number=serial,
                name=original_name,
                phone=phone,
                visiting_person=original_person,
                purpose=original_purpose,
                language=language,
                photo=self.photo_path,
                qr_code=qr_path,
                id_card=id_card_path,
                start_time=start_time
            )

            self.voice_status.configure(
                text="Visitor registered successfully!"
            )

            messagebox.showinfo(
                "Success",
                f"Visitor Registered Successfully!\n\n"
                f"Visitor ID: {serial}\n"
                f"Visit Count: {visit_count}",
                parent=self
            )

            self.show_id_card(id_card_path)

        except Exception as e:

            print(
                "Visitor Registration Error:",
                repr(e)
            )

            messagebox.showerror(
                "Registration Error",
                f"Unable to register visitor.\n\n{e}",
                parent=self
            )

        finally:

            self.registration_in_progress = False

            if self.winfo_exists():

                self.register_btn.configure(
                    text="Register Visitor",
                    state="normal"
                )

                self.capture_btn.configure(
                    text="📷 Capture Photo",
                    state="normal"
                )

                self.voice_register_btn.configure(
                    text="🎙 Start Voice Registration",
                    state="normal"
                )
