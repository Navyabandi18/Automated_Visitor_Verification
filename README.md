# Automated Visitor Verification and ID Pass Creation System

## Project Overview

The Automated Visitor Verification and ID Pass Creation System is a Python-based desktop application designed to simplify and automate the visitor registration process in educational institutions and organizations.

The application collects visitor information, verifies the meeting person's details against the database, captures the visitor's photograph, and generates a digital visitor ID pass containing a QR code.

It also provides voice-based interaction in English and Telugu to make visitor registration easier and more user-friendly.

## Objectives

- Automate the visitor registration process.
- Maintain visitor information using an SQLite database.
- Verify the availability of the person being visited.
- Capture and store visitor photographs.
- Generate digital visitor ID passes with QR codes.
- Provide voice interaction in English and Telugu.
- Maintain visitor records and provide administrative access.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| CustomTkinter | Desktop graphical interface |
| SQLite | Database management |
| OpenCV | Visitor photo capture |
| Pillow (PIL) | Image processing and ID pass creation |
| qrcode | QR code generation |
| SpeechRecognition | Voice input |
| pyttsx3 | Text-to-speech conversion |
| gTTS | Google Text-to-Speech |
| ReportLab | PDF report generation |
| OpenPyXL | Excel report generation |

## Features

### 1. User Interface
- User-friendly desktop interface.
- Login functionality.
- Dashboard for managing visitor activities.

### 2. Visitor Registration
- Collect visitor details.
- Enter contact information.
- Select the person to be visited.
- Verify meeting-person details against the database.
- Record purpose and permitted visit duration.

### 3. Voice-Based Interaction
- English and Telugu language support.
- Voice input for visitor details.
- Speech output for system instructions and feedback.

### 4. Visitor Photo Capture
- Capture visitor photographs using a webcam.
- Store captured photographs for future reference.

### 5. Digital Visitor ID Pass
- Generate visitor ID passes.
- Display visitor photograph and personal details.
- Include purpose of visit and registration date/time.
- Generate a QR code on the visitor ID pass.

### 6. Visitor Management
- View registered visitors.
- Maintain visitor records.
- View stored visitor photographs.
- Access visitor reports.
- Generate PDF and Excel reports.

## Project Structure

```text
Automated_Visitor_Verification_v2/
│
├── assets/
├── services/
│   ├── __init__.py
│   ├── camera.py
│   ├── database_service.py
│   └── voice_service.py
│
├── ui/
│   ├── __init__.py
│   ├── dashboard.py
│   ├── home.py
│   ├── login.py
│   ├── reports_page.py
│   ├── view_photo.py
│   ├── visitor.py
│   └── visitors_list.py
│
├── screenshots/
│   ├── 01_home.jpeg
│   ├── 02_login.jpeg
│   ├── 03_dashboard.jpeg
│   ├── 04_visitor_registration.jpeg
│   ├── 05_camera_capture.jpeg
│   ├── 06_visitor_id_card.jpeg
│   ├── 07_visitor_records.jpeg
│   └── 08_reports.jpeg
│
├── config.py
├── database.py
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3 installed.
- Visual Studio Code (recommended).
- Webcam for visitor photo capture.
- Microphone for voice interaction.

### Step 1: Clone the Repository

```bash
git clone https://github.com/Navyabandi18/Automated_Visitor_Verification.git
```

### Step 2: Navigate to the Project Folder

```bash
cd Automated_Visitor_Verification
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
python main.py
```

## Application Workflow

1. Launch the application.
2. Access the system through the login interface.
3. Open the visitor registration section.
4. Enter visitor information using voice or manual input.
5. Select the person the visitor wants to meet.
6. Verify the meeting person's details.
7. Enter the purpose and permitted visit duration.
8. Capture the visitor's photograph.
9. Generate the digital visitor ID pass with a QR code.
10. View and manage visitor records through the dashboard.

## Screenshots

### 1. Home Screen

![Home Screen](screenshots/01_home.jpeg)

### 2. Admin Login

![Admin Login](screenshots/02_login.jpeg)

### 3. Admin Dashboard

![Admin Dashboard](screenshots/03_dashboard.jpeg)

### 4. Visitor Registration

![Visitor Registration](screenshots/04_visitor_registration.jpeg)

### 5. Camera Capture

![Camera Capture](screenshots/05_camera_capture.jpeg)

### 6. Generated Visitor ID Card

![Visitor ID Card](screenshots/06_visitor_id_card.jpeg)

### 7. Visitor Records

![Visitor Records](screenshots/07_visitor_records.jpeg)

### 8. Reports

![Reports](screenshots/08_reports.jpeg)

## Database

The application uses SQLite to store and manage visitor-related information.

The database supports visitor registration, meeting-person verification, and retrieval of visitor records.

## Future Enhancements

- QR code-based visitor check-in and check-out.
- Email or SMS notifications to meeting persons.
- Cloud-based database integration.
- Enhanced visitor analytics and reporting.
- Integration with institutional access management systems.

## Author

**Navya Bandi**

B.Tech – Computer Science and Engineering

## Project Repository

[GitHub Repository](https://github.com/Navyabandi18/Automated_Visitor_Verification)

---

*This project was developed as an academic project to demonstrate Python application development, database management, computer vision, voice interaction, and desktop application design.*