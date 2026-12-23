import serial
import time

import firebase_admin

from firebase_admin import credentials, db
from datetime import datetime, timezone
from collections import deque

# ==========================================
# 1. SERIAL CONFIGURATION
# ==========================================

ARDUINO_PORT = "/dev/ttyACM0" # Change according to your Arduino port
BAUD_RATE = 115200

# ==========================================
# 2. FIREBASE CONFIGURATION
# ==========================================

SERVICE_ACCOUNT = "serviceAccountKey.json"

DATABASE_URL = (
    "https://terravigil-e816d-default-rtdb."
    "asia-southeast1.firebasedatabase.app/"
)

FIREBASE_PATH = "metal_detections"

# ==========================================
# 3. DETECTION CONFIGURATION
# ==========================================

CALIBRATION_SAMPLES = 50

# Minimum voltage change required for detection
DETECTION_THRESHOLD = 0.05

# Voltage difference below which metal detection ends
CLEAR_THRESHOLD = 0.04

# Number of consecutive readings required
CONSECUTIVE_READINGS = 1

# ==========================================
# 4. INITIALIZE FIREBASE
# ==========================================

cred = credentials.Certificate(SERVICE_ACCOUNT)

firebase_admin.initialize_app(
    cred,
    {

        "databaseURL": DATABASE_URL
    }
)

firebase_ref = db.reference(FIREBASE_PATH)

print("[FIREBASE] Connected successfully")

# ==========================================
# 5. CONNECT TO ARDUINO
# ==========================================

try:

    arduino = serial.Serial(
        ARDUINO_PORT,
        BAUD_RATE,
        timeout=2
    )

    time.sleep(2)

    arduino.reset_input_buffer()

    print("[ARDUINO] Connected successfully")

except serial.SerialException as e:

    print("[ERROR] Arduino connection failed:", e)
    raise SystemExit(1)

# ==========================================
# 6. READ ARDUINO DATA
# ==========================================

def read_sensor():

    try:

        line = arduino.readline().decode(
            "utf-8",
            errors="ignore"
        ).strip()

        if not line:
            return None

        # The Arduino sends five values:
        # time_ms,raw_adc,voltage,min_voltage,max_voltage
        # Only the raw ADC value and the voltage are used.

        parts = line.split(",")

        if len(parts) != 5:
            return None

        raw_value = int(parts[1])

        voltage = float(parts[2])

        return raw_value, voltage

    except (ValueError, IndexError):

        return None

# ==========================================
# 7. FIREBASE EVENT FUNCTION
# ==========================================

def send_to_firebase(
    status,
    raw_value,
    voltage,
    baseline,
    deviation,
    confidence

):

    timestamp = datetime.now(
        timezone.utc
    ).isoformat()

    payload = {

        "type": "metal",

        "device": "metal_detector",

        "source": "ADS1115",

        "microcontroller": "Arduino UNO",

        "status": status,

        "metal_detected": status == "METAL_DETECTED",

        "timestamp": timestamp,

        "raw_adc": raw_value,

        "voltage": round(voltage, 6),

        "baseline_voltage": round(baseline, 6),

        "voltage_deviation": round(deviation, 6),

        "confidence": round(confidence, 2)

    }
    try:

        firebase_ref.push(payload)

        print("[FIREBASE] Event uploaded:", status)

    except Exception as e:

        print("[FIREBASE ERROR]", e)

# ==========================================
# 8. CALCULATE BASELINE
# ==========================================

print("\n[CALIBRATION] Starting calibration...")

print("Keep metal away from the search coil.\n")

calibration_values = []

while len(calibration_values) < CALIBRATION_SAMPLES:

    result = read_sensor()

    if result is None:
        continue

    raw_value, voltage = result

    calibration_values.append(voltage)

    print(
        f"Calibration: "
        f"{len(calibration_values)}/{CALIBRATION_SAMPLES} "
        f"| Voltage: {voltage:.4f} V"
    )

baseline_voltage = sum(calibration_values) / len(
    calibration_values
)

print("\n[CALIBRATION COMPLETED]")

print(
    f"Baseline Voltage: {baseline_voltage:.4f} V"
)

# ==========================================
# 9. METAL DETECTION
# ==========================================

print("\n====================================")
print(" METAL DETECTOR ACTIVE")
print("====================================\n")

metal_detected = False

detection_count = 0
clear_count = 0

recent_voltages = deque(maxlen=10)

try:
    while True:

        result = read_sensor()

        if result is None:
            continue

        raw_value, voltage = result

        # Calculate voltage deviation

        deviation = abs(
            voltage - baseline_voltage
        )

        recent_voltages.append(voltage)

        # Relative signal strength score

        confidence = min(
            (deviation / DETECTION_THRESHOLD) * 100,
            100
        )

        # ==================================
        # METAL DETECTION
        # ==================================

        if not metal_detected:

            if deviation >= DETECTION_THRESHOLD:

                detection_count += 1

            else:

                detection_count = 0

            if detection_count >= CONSECUTIVE_READINGS:

                metal_detected = True

                clear_count = 0

                print("\n" + "=" * 45)

                print(" METAL DETECTED!")

                print("=" * 45)

                send_to_firebase(
                    "METAL_DETECTED",
                    raw_value,
                    voltage,
                    baseline_voltage,
                    deviation,
                    confidence
                )

        # ==================================
        # METAL REMOVED
        # ==================================

        else:

            if deviation <= CLEAR_THRESHOLD:
                clear_count += 1

            else:

                clear_count = 0

            if clear_count >= CONSECUTIVE_READINGS:

                metal_detected = False

                detection_count = 0

                print("\n[METAL REMOVED]")

                send_to_firebase(
                    "NO_METAL",
                    raw_value,
                    voltage,
                    baseline_voltage,
                    deviation,
                    confidence
                )

        # ==================================
        # CONTINUOUS TERMINAL OUTPUT
        # ==================================

        status = (
            "METAL_YES"
            if metal_detected
            else "METAL_NO"
        )

        print(
            f"ADC: {raw_value:5d} | "
            f"Voltage: {voltage:.4f} V | "
            f"Baseline: {baseline_voltage:.4f} V | "
            f"Change: {deviation:.4f} V | "
            f"Confidence: {confidence:.1f}% | "
            f"Status: {status}"
        )

except KeyboardInterrupt:

    print("\n[STOPPED] Metal detector stopped.")

finally:

    arduino.close()

    print("[ARDUINO] Serial connection closed.")
