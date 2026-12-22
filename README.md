# TerraVigil

A drone-based ground hazard detection and mission-monitoring system. A YOLO model runs on a Jetson Nano mounted on a Pixhawk-controlled drone, detections are pushed to Firebase, and a web dashboard places each detection on a map using the drone's GPS telemetry.

> **Team project.** Built together with a teammate ([@patlorianirudh](https://github.com/patlorianirudh), see also their repository [patlorianirudh/Terravigil](https://github.com/patlorianirudh/Terravigil)). This repository is my copy of the codebase.

## How it works

```
Jetson Nano (YOLO)  ->  Firebase /detections  ->  telemetry bridge  ->  Node/Express backend  ->  React dashboard
        ^                                              ^
   Pixhawk flight controller  ->  telemetry CSV (Mission Planner)
```

- **Detection** - YOLO weights (`inference/weights/best.pt`) with a Python inference service.
- **Telemetry bridge** (`telemetry/`) - reads detection metadata from Firebase, looks up the capture timestamp in the Pixhawk telemetry CSV, and attaches coordinates and renamed evidence images.
- **Backend** (`backend/`) - Node/Express API: missions, sessions, reports (PDF/CSV), routing, a RAG assistant, and an inference runner.
- **Frontend** (`frontend/`) - React + TypeScript + Vite dashboard: live console, tactical map, detections, sessions, reports, risk map and route planner.

## Tech stack

Python, YOLO (Ultralytics), Node.js / Express, React, TypeScript, Vite, Firebase, Jetson Nano, Pixhawk / MAVLink.

## Running it

See [START_HERE.md](START_HERE.md) and [README_SETUP.md](README_SETUP.md) for setup. Requires Node.js 22+ and Python 3.10-3.12.

## Not included in this repository

- Credentials: `serviceAccountKey.json` and all `.env` files. Copy `backend/.env.example` and `frontend/.env.example` and add your own Firebase values.
- Recorded telemetry CSVs, mission data, detection images and the cached language-model files.
- Model weights and datasets remain subject to their original licenses, see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Status

The detection model runs on the Jetson and the pipeline has been flight tested. Formal accuracy numbers (mAP, FPS) are not published here yet.
