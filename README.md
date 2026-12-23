<p align="center"><img src="docs/banner.svg" alt="TerraVigil" width="100%"></p>

<p align="center">
<img alt="Jetson Nano" src="https://img.shields.io/badge/edge-Jetson%20Nano-76b900">
<img alt="YOLOv8" src="https://img.shields.io/badge/vision-YOLOv8-111f68">
<img alt="Pixhawk" src="https://img.shields.io/badge/GPS-Pixhawk-2f6f4f">
<img alt="React" src="https://img.shields.io/badge/dashboard-React%20%2B%20TypeScript-3178c6">
<img alt="Node" src="https://img.shields.io/badge/backend-Node.js-339933">
<img alt="Python" src="https://img.shields.io/badge/bridge-Python-3776ab">
</p>

A drone carries a camera and a metal detector over an area. TerraVigil collects what each sensor reports, matches it by time to the drone's GPS, and puts it on a map for a person to review.

> [!IMPORTANT]
> TerraVigil is a student research prototype. It does not certify that any ground is safe or clear. Map points show where the **drone** was, not the surveyed position of an object.

> [!NOTE]
> Every dashboard screenshot below shows the **simulated** basketball court demo: positions, times and readings were generated for a classroom demonstration. It is not a recorded flight.

![Live console showing the simulated court survey](docs/screenshots/live-console.png)

## Flight tests

Real footage of the TerraVigil drone flying at the KMIT basketball court. Select a picture to watch the video.

| 27 November 2026 | 28 November 2026 |
| :---: | :---: |
| [![Watch the 27 November flight](docs/media/flight-test-2026-11-27.jpg)](docs/media/flight-test-2026-11-27.mp4) | [![Watch the 28 November flight](docs/media/flight-test-2026-11-28.jpg)](docs/media/flight-test-2026-11-28.mp4) |

<p align="center"><img src="docs/media/flight.gif" alt="Clip from the 28 November flight" width="640"></p>

## Project status

The project has ended at prototype stage.

| Part | Where it ended |
| --- | --- |
| Drone | Flown (see the videos above) |
| Camera detection | Tested with the drone held at a set height over practice targets, not in flight |
| Metal detection | Done with a small short-range module (about 1 to 2 cm). The larger search coil detector was not finished |
| Ground station and dashboard | Built. The court map shown here is a **simulation** |
| Not done | Detections with GPS recorded during flight. There are no photos of the targets on the basketball court |

## Hardware

| Jetson Nano on board | Search coil | Airframe |
| --- | --- | --- |
| ![Jetson Nano](hardware/photos/jetson-nano.jpg) | ![Search coil](hardware/photos/search-coil.jpg) | ![Airframe](hardware/photos/airframe.jpg) |

[All parts with photos](hardware/README.md)

## How it works

```mermaid
flowchart LR
  subgraph Drone
    C[Camera] --> J[Jetson Nano<br/>YOLOv8]
    M[Metal detector] --> A[Microcontroller]
    P[Pixhawk]
  end
  J -- detections --> F[(Firebase)]
  A -- metal_detections --> F
  P -- MAVLink --> MP[Mission Planner] --> CSV[(Telemetry CSV)]
  F --> B[Python bridge<br/>time matching]
  CSV --> B
  B --> S[Node.js API] --> D[React dashboard]
  S --> R[PDF and CSV reports]
```

| Map symbol | Meaning |
| --- | --- |
| Cyan circle | Camera reading only |
| Amber cross | Metal reading only |
| Purple diamond | Camera and metal together |

## Dashboard

| Risk map | Detection register |
| --- | --- |
| ![Risk map](docs/screenshots/risk-map.png) | ![Detections](docs/screenshots/detections.png) |
| **Route planner** | **Reports** |
| ![Route planner](docs/screenshots/route-planner.png) | ![Reports](docs/screenshots/reports.png) |

## Try the demo

Needs Python 3.10 to 3.12 and Node.js 22.12+ or 24. No drone or Firebase key is needed.

```powershell
py -3.12 start_terravigil.py --setup
```

```powershell
py -3.12 start_terravigil.py
```

On Linux or macOS, use `python3.12` in place of `py -3.12`.

## Repository

| Folder | Contents |
| --- | --- |
| [`frontend/`](frontend) | React dashboard |
| [`backend/`](backend) | API, fusion, reports, court demo data |
| [`telemetry/`](telemetry) | Firebase bridge, timestamp matching, GPS logger |
| [`inference/`](inference) | Bundled YOLO weights and runner |
| [`hardware/`](hardware) | Onboard camera and metal detector code, wiring photos |

More: [setup](START_HERE.md) · [court demo](COURT_DEMO.md) · [developer notes](docs/APP_NOTES.md) · [third-party notices](THIRD_PARTY_NOTICES.md) · [paper draft](paper.md)

## Team

Nalam Venkat · Patlori Anirudh Umesh · Keetha Sudheer Kumar · Nomula Anirudh Reddy · Peduru Sunand

Department of Computer Science and Engineering, Keshav Memorial Institute of Technology, Hyderabad.
Mentor: Dr. T. Aditya Kumar.
