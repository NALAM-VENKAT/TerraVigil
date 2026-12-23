import subprocess
import time
import sys
import os
import signal

# ==========================================
# TERRAVIGIL AUTOMATIC STARTUP
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CAMERA_FILE = os.path.join(BASE_DIR, "camera_detection.py")
METAL_FILE = os.path.join(BASE_DIR, "metal_detection.py")

camera_process = None
metal_process = None

def start_terravigil():

    global camera_process, metal_process

    print("================================")
    print(" TERRAVIGIL SYSTEM STARTING")
    print("================================")

    # Check whether files exist
    if not os.path.isfile(CAMERA_FILE):
        raise FileNotFoundError(CAMERA_FILE)

    if not os.path.isfile(METAL_FILE):
        raise FileNotFoundError(METAL_FILE)

    # ======================================
    # STEP 1: START CAMERA
    # ======================================

    print("\n[1] Starting Camera Detection...")

    camera_process = subprocess.Popen(
        [sys.executable, "-u", CAMERA_FILE],
        cwd=BASE_DIR
    )

    # ======================================
    # STEP 2: WAIT FOR CAMERA INITIALIZATION
    # ======================================

    print("[2] Waiting for Camera Initialization...")

    for i in range(30):

        if camera_process.poll() is not None:
            raise RuntimeError("Camera Detection failed!")

        time.sleep(1)

    print("[SUCCESS] Camera process is running!")

    # ======================================
    # STEP 3: START METAL DETECTION
    # ======================================

    print("\n[3] Starting Metal Detection...")

    metal_process = subprocess.Popen(
        [sys.executable, "-u", METAL_FILE],
        cwd=BASE_DIR
    )

    print("[SUCCESS] Metal Detection Started!")

    print("\n================================")
    print(" TERRAVIGIL SYSTEM IS RUNNING")
    print("================================")
    # ======================================
    # STEP 4: MONITOR BOTH PROGRAMS
    # ======================================

    while True:

        if camera_process.poll() is not None:
            raise RuntimeError("Camera Detection stopped!")

        if metal_process.poll() is not None:
            raise RuntimeError("Metal Detection stopped!")

        time.sleep(2)

def stop_terravigil():

    print("\nStopping TerraVigil...")

    for process in [metal_process, camera_process]:

        if process and process.poll() is None:
            process.terminate()

    print("TerraVigil stopped.")

if __name__ == "__main__":

    try:
        start_terravigil()

    except KeyboardInterrupt:
        stop_terravigil()

    except Exception as error:
        print("ERROR:", error)
        stop_terravigil()
        sys.exit(1)
