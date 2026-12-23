import os
import sys
import time
import subprocess
from datetime import datetime, timezone

import cv2
import numpy as np
import firebase_admin
from firebase_admin import credentials, db
from ultralytics import YOLO


# =============== CONFIGURATION ===============

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(BASE_DIR, "landmine_best_model.pt")
SERVICE_ACCOUNT_PATH = os.path.join(
    BASE_DIR, "serviceAccountKey.json"
)

# Replace with your exact Firebase Realtime Database URL
FIREBASE_DATABASE_URL = "https://terravigil-e816d-default-rtdb.asia-southeast1.firebasedatabase.app/"

SAVE_DIR = os.path.join(BASE_DIR, "yolo_captures")

WIDTH = 640
HEIGHT = 480
FPS = 30
SAVE_INTERVAL = 2.0
SHOW_PREVIEW = True


# =============== FIREBASE ===============

def initialize_firebase():
    if not os.path.isfile(SERVICE_ACCOUNT_PATH):
        raise FileNotFoundError(
            f"Service account file not found: {SERVICE_ACCOUNT_PATH}"
        )

    if "PASTE_YOUR" in FIREBASE_DATABASE_URL:
        raise ValueError("Set your Firebase Realtime Database URL.")

    if not firebase_admin._apps:
        credential = credentials.Certificate(
            SERVICE_ACCOUNT_PATH
        )
        firebase_admin.initialize_app(
            credential,
            {"databaseURL": FIREBASE_DATABASE_URL}
        )

    return db.reference("detections")


def send_to_firebase(image_path, timestamp):
    try:
        record = {
            "image_path": os.path.abspath(image_path),
            "timestamp": timestamp
        }

        result = detections_ref.push(record)
        print("[FIREBASE] Record saved:", result.key)

    except Exception as error:
        print("[FIREBASE ERROR]", error)


# =============== CAMERA ===============

def start_camera():
    command = [
        "gst-launch-1.0", "-q",
        "nvarguscamerasrc",
        "sensor-id=0",
        "!",
        (
            "video/x-raw(memory:NVMM),"
            f"width={WIDTH},height={HEIGHT},"
            f"framerate={FPS}/1"
        ),
        "!",
        "nvvidconv",
        "!",
        "video/x-raw,format=BGRx",
        "!",
        "videoconvert",
        "!",
        "video/x-raw,format=BGR",
        "!",
        "fdsink", "fd=1",
        "sync=false"
    ]

    return subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=None,
        bufsize=0
    )


def read_exact(stream, size):
    data = bytearray()

    while len(data) < size:
        chunk = stream.read(size - len(data))

        if not chunk:
            return None

        data.extend(chunk)

    return bytes(data)


# =============== MAIN PROGRAM ===============

def main():
    global detections_ref

    os.makedirs(SAVE_DIR, exist_ok=True)

    if not os.path.isfile(MODEL_PATH):
        raise FileNotFoundError(
            f"YOLO model not found: {MODEL_PATH}"
        )

    print("[YOLO] Loading model...")
    model = YOLO(MODEL_PATH)

    print("[FIREBASE] Connecting...")
    detections_ref = initialize_firebase()

    print("[CAMERA] Starting CSI camera...")
    camera = start_camera()

    frame_size = WIDTH * HEIGHT * 3
    last_saved = 0.0

    try:
        while True:
            if camera.poll() is not None:
                raise RuntimeError(
                    "Camera pipeline stopped. Check camera and GStreamer."
                )

            raw = read_exact(camera.stdout, frame_size)

            if raw is None:
                raise RuntimeError("Camera stream ended.")

            frame = np.frombuffer(
                raw, dtype=np.uint8
            ).reshape(HEIGHT, WIDTH, 3)

            # YOLO inference runs locally on the Jetson Nano
            result = model.predict(
                frame, verbose=False
            )[0]

            annotated = result.plot()

            detected = (
                result.boxes is not None
                and len(result.boxes) > 0
            )

            if detected and time.monotonic() - last_saved >= SAVE_INTERVAL:
                timestamp = datetime.now(
                    timezone.utc
                ).isoformat()

                filename = datetime.now(
                    timezone.utc
                ).strftime("detection_%Y%m%d_%H%M%S_%f.jpg")

                image_path = os.path.abspath(
                    os.path.join(SAVE_DIR, filename)
                )

                if cv2.imwrite(image_path, annotated):
                    print("[SAVED]", image_path)
                    print("[TIMESTAMP]", timestamp)

                    # Upload path and timestamp only
                    send_to_firebase(image_path, timestamp)

                    last_saved = time.monotonic()
                else:
                    print("[ERROR] Image save failed.")

            if SHOW_PREVIEW:
                cv2.imshow("YOLO Jetson Nano", annotated)

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

    except KeyboardInterrupt:
        print("\n[INFO] Stopping program...")

    finally:
        if camera.stdout:
            camera.stdout.close()

        if camera.poll() is None:
            camera.terminate()

        try:
            camera.wait(timeout=5)
        except subprocess.TimeoutExpired:
            camera.kill()
            camera.wait()

        if SHOW_PREVIEW:
            cv2.destroyAllWindows()

        print("[INFO] Program stopped.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("[FATAL]", error)
        sys.exit(1)
