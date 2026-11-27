
import cv2
import os
import time
from datetime import datetime

from config import VISITOR_IMAGES_DIR


class CameraService:

    def capture_image(self, auto_capture=False, delay=3):

        cap = cv2.VideoCapture(0)

        if not cap.isOpened():
            print("Unable to access webcam.")
            cap.release()
            return None

        print("Camera opened successfully.")

        start_time = time.time()
        window_name = "Capture Visitor Photo"

        try:

            while True:

                ret, frame = cap.read()

                if not ret:
                    print("Unable to read camera frame.")
                    time.sleep(0.05)
                    continue

                elapsed_time = time.time() - start_time

                # AUTOMATIC COUNTDOWN
                if auto_capture:

                    remaining = max(
                        0,
                        delay - int(elapsed_time)
                    )

                    if remaining > 0:

                        display_text = (
                            f"Photo capturing in {remaining}..."
                        )

                    else:

                        display_text = ""

                else:

                    display_text = (
                        "Press SPACE to capture | ESC to cancel"
                    )

                # DISPLAY INSTRUCTIONS ONLY.
                # Do not display "Capturing Photo..." on the image.
                if display_text:

                    cv2.putText(
                        frame,
                        display_text,
                        (20, 50),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (255, 255, 255),
                        2
                    )

                cv2.imshow(window_name, frame)

                key = cv2.waitKey(1) & 0xFF

                # ESC: CANCEL CAPTURE
                if key == 27:

                    print("Photo capture cancelled.")
                    return None

                # AUTOMATIC PHOTO CAPTURE
                if auto_capture and elapsed_time >= delay:

                    # Capture the clean frame without text.
                    ret, clean_frame = cap.read()

                    if not ret:
                        print("Unable to capture final camera frame.")
                        return None

                    filepath = self.save_image(clean_frame)

                    return filepath

                # MANUAL PHOTO CAPTURE
                if not auto_capture and key == 32:

                    # Capture the clean frame without instructions.
                    ret, clean_frame = cap.read()

                    if not ret:
                        print("Unable to capture final camera frame.")
                        return None

                    filepath = self.save_image(clean_frame)

                    return filepath

        except Exception as e:

            print("Camera Error:", repr(e))
            return None

        finally:

            cap.release()
            cv2.destroyAllWindows()

            print("Camera closed.")

    # -----------------------------------------
    # SAVE VISITOR IMAGE
    # -----------------------------------------

    def save_image(self, frame):

        filename = "VIS_" + datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        ) + ".jpg"

        os.makedirs(
            VISITOR_IMAGES_DIR,
            exist_ok=True
        )

        filepath = os.path.join(
            VISITOR_IMAGES_DIR,
            filename
        )

        try:

            success, buffer = cv2.imencode(
                ".jpg",
                frame
            )

            if not success:
                print("Image encoding failed.")
                return None

            with open(filepath, "wb") as file:

                file.write(buffer.tobytes())

            if os.path.exists(filepath):

                print("Image Saved:", filepath)
                return filepath

        except Exception as e:

            print("Error while saving image:", repr(e))

        return None


# -----------------------------------------
# TEST CAMERA
# -----------------------------------------

if __name__ == "__main__":

    camera = CameraService()

    image = camera.capture_image(
        auto_capture=True,
        delay=3
    )

    print("Captured Image:", image)
