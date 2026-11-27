import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE_DIR = os.path.join(BASE_DIR, "database")
VISITOR_IMAGES_DIR = os.path.join(BASE_DIR, "visitor_images")
QR_CODES_DIR = os.path.join(BASE_DIR, "qr_codes")
ID_CARDS_DIR = os.path.join(BASE_DIR, "id_cards")
TEMP_DIR = os.path.join(BASE_DIR, "temp")

DATABASE_PATH = os.path.join(DATABASE_DIR, "visit.db")

for folder in [
    DATABASE_DIR,
    VISITOR_IMAGES_DIR,
    QR_CODES_DIR,
    ID_CARDS_DIR,
    TEMP_DIR
]:
    os.makedirs(folder, exist_ok=True)