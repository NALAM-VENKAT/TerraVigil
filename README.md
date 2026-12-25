<p align="center"><img src="docs/banner.svg" alt="TerraVigil: drone-assisted landmine survey" width="100%"></p>

<p align="center">
<b>A low-cost, dual-check landmine survey prototype, designed with poorer and mine-affected countries in mind.</b>
</p>

<p align="center">
<img alt="Status" src="https://img.shields.io/badge/status-prototype-orange">
<img alt="Jetson Nano" src="https://img.shields.io/badge/edge-Jetson%20Nano%204GB-76b900">
<img alt="YOLOv8n" src="https://img.shields.io/badge/vision-YOLOv8n-111f68">
<img alt="Pixhawk" src="https://img.shields.io/badge/flight-Pixhawk%202.4.8-2f6f4f">
<img alt="React" src="https://img.shields.io/badge/dashboard-React%20%2B%20TypeScript-3178c6">
<img alt="Node.js" src="https://img.shields.io/badge/backend-Node.js-339933">
<img alt="Python" src="https://img.shields.io/badge/bridge-Python-3776ab">
</p>

<p align="center">
<a href="#the-idea">Idea</a> ·
<a href="#how-the-dual-check-works">Dual check</a> ·
<a href="#detection-results">Results</a> ·
<a href="#the-dashboard">Dashboard</a> ·
<a href="#generated-reports">Reports</a> ·
<a href="#flight-tests">Flights</a> ·
<a href="#hardware">Hardware</a> ·
<a href="#quick-start">Quick start</a> ·
<a href="#limitations">Limitations</a>
</p>

---

> [!IMPORTANT]
> TerraVigil is a student research prototype. **It cannot certify that any ground is safe or clear**, and it must not be used on a real minefield.

## The problem

Landmines keep injuring people long after a conflict ends. Figures used in our project presentation, from Landmine Monitor reporting:

- **6,279** recorded casualties in 2024, up from 5,757 in 2023
- about **90%** of casualties were civilians, and nearly half of those were children
- a mine can cost **$3 to $30** to make and **$300 to $1,000** to remove

The countries that carry this burden often cannot afford specialised survey equipment.

## The idea

**Survey from the air, with cheap parts, and check twice.**

| Goal | Approach |
| --- | --- |
| Keep people out of the danger area | A drone carries the sensors |
| Keep the cost low | Hobby-grade drone parts, a Jetson Nano, a simple metal detector and open-source software |
| Reduce false alarms | A **dual check**: a camera and a metal detector must agree before a record is marked confirmed |
| Lose no clue | A reading from only one sensor is still saved and shown for review |
| Make results usable | A live map, a detection register and PDF/CSV reports on an ordinary laptop |

## What was built

| Part | Where the project ended |
| --- | --- |
| Drone | Built and flown ([videos](#flight-tests)) |
| Camera detection | Tested on printed pictures of a mine, with the drone held at a set height |
| Metal detection | Done with a small short-range module (about 1 to 2 cm). An 18-turn copper search coil reached about 12 cm in our range check, but was not mounted on the drone |
| Ground station and dashboard | Built and running |
| Dual-check logic | Implemented and covered by software tests |
| Not done | Detections with GPS recorded during flight, and any field trial |

## System architecture

<p align="center"><img src="docs/architecture.svg" alt="System architecture" width="100%"></p>

This is the designed flow. See [what was built](#what-was-built) for how far each part got.

1. Each sensor reading is sent to Firebase with its time.
2. The drone's position is logged separately to a CSV file through Mission Planner.
3. The bridge matches each reading to the GPS row closest in time, within 2 seconds.
4. Readings without a matching position wait in an inbox. No position is ever invented.
5. The dashboard shows matched readings on the map.

## How the dual check works

<p align="center"><img src="docs/dual-check.svg" alt="How the dual check works" width="100%"></p>

| Map symbol | Meaning |
| --- | --- |
| 🔵 Cyan circle | Camera only |
| ➕ Amber cross | Metal only |
| 🔷 Purple diamond | Camera and metal together |

Why two sensors: a camera can be fooled by a look-alike, and a metal detector reacts to any scrap. A mine with very little metal may only be seen by the camera, which is why single-sensor readings are never thrown away.

## Detection results

These are real outputs of the model on **printed pictures of a mine** placed on the KMIT basketball court. The number on each box is the model's own score.

| | | |
| :---: | :---: | :---: |
| <img src="backend/reports/court-photos/SIM-01.jpg" width="260" alt="Printed target detected with score 0.54"><br>score 0.54 | <img src="backend/reports/court-photos/SIM-02.jpg" width="260" alt="Printed target detected with score 0.64"><br>score 0.64 | <img src="backend/reports/court-photos/SIM-05.jpg" width="260" alt="Printed target detected with score 0.49"><br>score 0.49 |
| <img src="backend/reports/court-photos/SIM-06.jpg" width="260" alt="Printed target detected with score 0.62"><br>score 0.62 | <img src="backend/reports/court-photos/SIM-09.jpg" width="260" alt="Printed target detected with score 0.67"><br>score 0.67 | |

What this shows, and what it does not:

- The model can pick out a mine-like picture from above on a plain surface.
- A printed picture is **not** a buried or real mine, and contains no metal.
- These scores are below the 0.70 confirmation threshold, so they would stay **unconfirmed**.

## The dashboard

> [!NOTE]
> The dashboard screenshots show the **simulated** court mission. Its positions, times and sensor scores were generated for demonstration. The photos inside it are real, and were linked to map points by hand.

### Live console
![Live console](docs/screenshots/live-console.png)

### Select a detection to see its evidence
![Detection detail with linked photograph](docs/screenshots/detection-detail.png)

| Risk map | Detection register |
| --- | --- |
| ![Risk map](docs/screenshots/risk-map.png) | ![Detection register](docs/screenshots/detections.png) |
| **Route view** | **Reports** |
| ![Route view](docs/screenshots/route-planner.png) | ![Reports](docs/screenshots/reports.png) |

| Page | What it does |
| --- | --- |
| Operations | Mission summary and connection state |
| Firebase & telemetry | Incoming readings and why any are still waiting |
| Live console | Map, flight readings and detection feed |
| Live preview | Raw view of the telemetry CSV |
| Scan sessions | Mission history |
| Detections | Every reading, with filters and evidence |
| Risk map | Review priority around each reading |
| Route planner | Predefined court flight route |
| Analytics | Counts across sessions |
| Reports | PDF and CSV editions of a mission |
| Field copilot | Questions about a mission, using Gemini (needs your own API key) |

## Generated reports

After a mission, the dashboard turns the records into documents that can be handed to someone else. Each is saved as a numbered **edition**: a frozen copy of the data at that moment, so later changes do not alter an old report.

| Output | What is inside |
| --- | --- |
| **[Observation report (PDF)](Court-Observations.pdf)** | One page: mission time, counts by sensor, and a table of every event with time, coordinates, camera score and metal reading |
| **[Photo register (PDF)](Court-Photo-Register.pdf)** | Seven pages: one linked photograph each, with its event details and how the photo was matched |
| **[Evidence data (CSV)](backend/court-demo/reports/editions/7/report.csv)** | The full records, including content hashes and the stated limitations |

| Observation report | Photo register |
| :---: | :---: |
| <a href="Court-Observations.pdf"><img src="docs/screenshots/report-obs-1.jpg" width="420" alt="First page of the observation report"></a> | <a href="Court-Photo-Register.pdf"><img src="docs/screenshots/report-photo-1.jpg" width="420" alt="First page of the photo register"></a> |

- **Factual by default:** these samples were generated without AI.
- **Optional AI summary:** with your own Gemini API key, a report can include a written summary with citations to the mission records.
- **Honest labelling:** the samples come from the simulated court mission and say *synthetic data, not a clearance certificate*.

To make one, open **Reports** in the dashboard, choose the edition content, then select **Generate report**.

## Flight tests

Real footage of the drone flying at the KMIT basketball court. Select a picture to watch.

| 27 November 2026 | 28 November 2026 |
| :---: | :---: |
| [![Watch the 27 November flight](docs/media/flight-test-2026-11-27.jpg)](docs/media/flight-test-2026-11-27.mp4) | [![Watch the 28 November flight](docs/media/flight-test-2026-11-28.jpg)](docs/media/flight-test-2026-11-28.mp4) |

<p align="center"><img src="docs/media/flight.gif" alt="The drone in flight" width="640"></p>

## Hardware

| Jetson Nano | Search coil | Airframe |
| :---: | :---: | :---: |
| <img src="hardware/photos/jetson-nano.jpg" height="200" alt="Jetson Nano"> | <img src="hardware/photos/search-coil.jpg" height="200" alt="Search coil"> | <img src="hardware/photos/airframe.jpg" height="200" alt="Airframe"> |

| Group | Parts |
| --- | --- |
| Airframe and power | ZD550 frame, 4006 KV620 motors, 40 A ESCs, 4S 5200 mAh battery |
| Flight and navigation | Pixhawk 2.4.8, u-blox M8N GPS with compass, FlySky FS-i6S radio, 433 MHz 3DR telemetry |
| Vision | NVIDIA Jetson Nano 4 GB, Raspberry Pi Camera Module 2 |
| Metal sensing | Short-range detector module, search coil, Arduino Uno, analog-to-digital converter, ESP32, power supply module |

**[See every part with photos →](hardware/README.md)**

### Onboard code

| Code | Runs on |
| --- | --- |
| [Camera detection](hardware/jetson/camera_detection.py) | Jetson Nano |
| [Metal detection](hardware/jetson/metal_detection.py) | Jetson Nano |
| [ADS1115 reader](hardware/metal-detector/ads1115_reader/ads1115_reader.ino) | Arduino Uno |

Setup and known gaps: [Jetson guide](hardware/jetson/README.md).

## Detection model

| | |
| --- | --- |
| Architecture | YOLOv8n (Ultralytics) |
| Weights | [`inference/weights/best.pt`](inference/weights/best.pt), about 6 MB |
| Classes | 13, including `land_mines` (ID 12), vehicles, people and weapons |
| Training | 100 epochs, 640 px images, batch 64, starting from `yolov8n.pt` |
| Stored validation results (all classes) | precision 0.827 · recall 0.622 |
| Validation reported in our [paper](paper/TerraVigil-paper.pdf) | `land_mines` AP@0.5 0.956 · all classes mAP@0.5 0.672 |

The validation figures come from training and were not re-measured here. They do not describe performance in the field. Details: [model description](inference/MODEL.md) · [inference guide](inference/README.md).

## Quick start

The demo needs **no drone and no Firebase key**.

**You need:** Python 3.10 to 3.12, and Node.js 22.12+ (22.x) or 24.

```powershell
git clone https://github.com/NALAM-VENKAT/TerraVigil.git
```

```powershell
cd TerraVigil
```

```powershell
py -3.12 start_terravigil.py --setup
```

```powershell
py -3.12 start_terravigil.py
```

Then open `http://127.0.0.1:3000` and select **KMIT basketball court**. On Linux or macOS use `python3.12` in place of `py -3.12`. Map imagery needs an internet connection.

<details>
<summary><b>Connecting a live drone</b></summary>

1. Put your own Firebase key at `backend/serviceAccountKey.json`. Never commit it.
2. Set `FIREBASE_DATABASE_URL` in `backend/.env` to your database.
3. In Mission Planner, forward MAVLink as outbound TCP to `127.0.0.1:5760`.
4. Run `py -3.12 start_terravigil.py --mode live`.
5. Wait for a GPS fix before flying.

Each detection record needs a time with a UTC offset:

```json
{
  "capture_timestamp": "2026-01-01T10:00:00+00:00",
  "device": "camera",
  "confidence_score": 0.83,
  "image_path": "capture.jpg"
}
```

Full instructions: [START_HERE.md](START_HERE.md).
</details>

<details>
<summary><b>Main settings (backend/.env)</b></summary>

| Setting | Default | Purpose |
| --- | --- | --- |
| `PORT` | `3000` | Dashboard port |
| `FIREBASE_DETECTIONS_PATH` | `detections,metal_detections` | Branches to read |
| `TELEMETRY_MAX_GAP_SECONDS` | `2` | Largest time gap for a GPS match |
| `FUSION_TIME_GAP_SECONDS` | `5` | Camera to metal time window |
| `FUSION_DISTANCE_METERS` | `5` | Camera to metal distance window |
| `GEMINI_API_KEY` | empty | Enables the Field copilot and report narrative |

</details>

## Repository layout

```text
TerraVigil/
├── frontend/     React + TypeScript dashboard
├── backend/      API, sensor fusion, reports, demo mission
├── telemetry/    Firebase bridge, time matching, GPS logger
├── inference/    YOLO weights and runner
├── hardware/     Jetson scripts, Arduino sketch, part photos
├── docs/         Screenshots, videos, developer notes
└── start_terravigil.py
```

## Tests

| Suite | Latest result | Command |
| --- | --- | --- |
| Backend | 126 passed, 1 skipped | `npm --prefix backend test` |
| Frontend | 154 passed | `npm --prefix frontend test` |
| Python | 48 passed, 1 test file does not load | `.venv\Scripts\python.exe -m unittest discover -s telemetry/tests` |

The file that does not load, `test_capture_pipeline.py`, expects an older version of the telemetry logger. These are software tests; they do not measure detection in the field.

## Limitations

- Map points show where the **drone** was, not where an object lies on the ground.
- Neither the short-range module (1 to 2 cm) nor the search coil (about 12 cm) can sense metal from normal flying height.
- No detection was recorded together with GPS during a real flight.
- Testing used printed pictures on a flat court, not soil, vegetation or buried objects.
- The camera cannot see buried mines.
- A camera score between 0.60 and 0.70 passes the first fusion filter but is still not confirmed.
- The onboard code has not been re-run on hardware since it was added here ([details](hardware/jetson/README.md)).
- The ground station counts "metal removed" records as metal detections.
- No cost comparison has been measured.

## Future work

- Mounting the search coil on the drone, and extending its range to work from a safe height
- Recording detections and GPS in the same flight
- Real trial data on different ground, with inert training targets
- A thermal camera for conditions where normal cameras struggle
- A published parts price list

## Research paper

Read [our paper (PDF)](paper/TerraVigil-paper.pdf), or see the [paper folder](paper) for its source and submission checklist.

An AI-generated [research report](research-report) on our draft paper is also included.

## References

- Heuschmid et al. (2025), research on drone thermal imaging for landmine detection, our base paper. DOI [10.1109/ACCESS.2025.3572196](https://doi.org/10.1109/ACCESS.2025.3572196)
- Landmine Monitor, casualty reporting
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics)
- More references in [paper/paper.bib](paper/paper.bib)

## Team

Nalam Venkat · Peduru Sunand · Keetha Sudheer Kumar · Nomula Anirudh Reddy · Patlori Anirudh Umesh

**Mentor:** Dr. T. Aditya Kumar, Assistant Professor, Department of Computer Science and Engineering, Keshav Memorial Institute of Technology, Hyderabad.

## Notices

No licence file has been chosen yet. The detection model and Ultralytics are subject to AGPL-3.0 terms. See [third-party notices](THIRD_PARTY_NOTICES.md).
