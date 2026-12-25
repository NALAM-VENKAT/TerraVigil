# Code that runs on the Jetson Nano

| File | Purpose |
| --- | --- |
| [camera_detection.py](camera_detection.py) | Reads the CSI camera, runs YOLO on the Jetson, saves a marked photo and sends its path and time to `detections` |
| [metal_detection.py](metal_detection.py) | Reads the Arduino over USB, learns a baseline voltage, and sends changes to `metal_detections` |
| [start_terravigil.py](start_terravigil.py) | Starts the camera script, waits 30 seconds, then starts the metal script |
| [run.sh](run.sh) | Starts everything and writes a log |
| [terravigil.service](terravigil.service) | Template to start on boot (edit the user and path) |

## Setup

1. Copy this folder to the Jetson Nano.
2. `pip3 install -r requirements.txt`
3. Add your own `serviceAccountKey.json` and the model file `landmine_best_model.pt` to the folder. Neither is included here.
4. Run `python3 start_terravigil.py`.

## Settings

| Script | Setting | Value |
| --- | --- | --- |
| Camera | Frame size | 640 × 480 at 30 fps |
| Camera | Time between saved photos | 2 seconds |
| Metal | Serial port and speed | `/dev/ttyACM0`, 115200 |
| Metal | Calibration readings | 50, with no metal nearby |
| Metal | Detect / clear change | 0.05 V / 0.04 V |

## Arduino to Jetson

The [Arduino sketch](../metal-detector/ads1115_reader/ads1115_reader.ino) sends five comma-separated values: `time_ms,raw_adc,voltage,min_voltage,max_voltage`. The Jetson script uses two of them, `raw_adc` and `voltage`, and sends its own record to Firebase when the voltage changes. The line-reading step was rewritten from the team's description and tested with sample lines, not on hardware.

## Known gaps

- The team's final code waited 10 seconds between repeated records. The scripts recovered here do not: the camera script waits 2 seconds and the metal script has no wait.

These are the versions the team could recover. The hardware was not available to check them.

- The camera script sends only the photo path and time, not the device name or confidence score.
- The camera script saves a photo when the model finds any of its classes, not only mines.
- The metal script also sends a `NO_METAL` record when metal is removed. The ground station currently counts every metal record as a detection.
