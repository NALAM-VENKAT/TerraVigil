---
title: 'TerraVigil: A Low-Cost, Dual-Check UAV Prototype for Landmine Survey Evidence'
tags:
  - Python
  - TypeScript
  - UAV
  - geospatial
  - computer vision
  - sensor fusion
  - humanitarian demining
authors:
  - name: Nalam Venkat
    corresponding: true
    affiliation: 1
  - name: Patlori Anirudh Umesh
    affiliation: 1
  - name: Keetha Sudheer Kumar
    affiliation: 1
  - name: Nomula Anirudh Reddy
    affiliation: 1
  - name: Peduru Sunand
    affiliation: 1
affiliations:
  - name: Department of Computer Science and Engineering, Keshav Memorial Institute of Technology, Hyderabad, Telangana, India
    index: 1
date: 23 December 2026
bibliography: paper.bib
---

# Summary

TerraVigil is a student-built prototype for surveying suspected hazardous ground from the air with inexpensive parts. It combines a camera detector and a metal detector on an unmanned aerial vehicle (UAV) with a laptop ground station that keeps a reviewable record of what each sensor reported, when, and where the aircraft was. A record is marked confirmed only when both sensors agree; readings from a single sensor are kept for human review. The design is motivated by mine-affected countries where specialised survey equipment is hard to afford. TerraVigil is not a mine clearance system and cannot certify that ground is safe.

# Statement of need

Landmines continue to harm civilians: 6,279 casualties were recorded in 2024, most of them civilians [@monitor2025]. Technical survey depends on records that specialists can check [@imas0820]. Recent work shows that lightweight neural networks on UAVs can classify thermal images of landmines with high accuracy [@heuschmid2025]. Low-cost student and field prototypes, however, often lose the information needed to review an alert: which sensor raised it, when, and from what position.

TerraVigil addresses two problems:

1. **Loss of single-sensor evidence.** Storing only alerts where both sensors agree discards clues such as a low-metal mine seen only by the camera, or a buried object found only by the metal detector.
2. **Unverified position.** A UAV's GPS gives the position of the aircraft, not of an object on the ground. TerraVigil labels positions accordingly and leaves a reading unplaced when no GPS sample is close enough in time.

# System design

![Designed data flow.](../docs/architecture.svg)

**On the UAV.** A ZD550 quadcopter carries a Pixhawk 2.4.8 flight controller with GPS. An NVIDIA Jetson Nano reads a Raspberry Pi Camera Module 2 and runs a YOLOv8n detector [@ultralytics_yolov8], sending the path and time of saved images to Firebase Realtime Database. For metal sensing, an Arduino Uno reads an ADS1115 analog-to-digital converter and streams values over USB to the Jetson Nano, which compares the voltage with a calibrated baseline and records changes. The final onboard code applied a 10-second wait between repeated records; the recovered scripts in the repository do not include it.

**At the ground station.** Mission Planner logs telemetry to a CSV file. A read-only Python bridge matches each reading to the nearest valid GPS sample within two seconds. A Node.js and Express service stores records and applies the dual check, and a React dashboard shows a map, a detection register, and PDF and CSV reports saved as frozen editions.

**Dual check.** A camera reading is confirmed when a metal reading lies within five seconds and five metres and the camera score is at least 0.70.

![The dual check.](../docs/dual-check.svg)

# Verification and results

**Software tests.** On the repository version described here, 126 backend tests passed with one skipped, 154 frontend tests passed, and 48 Python tests passed. One Python test file does not load because it expects an earlier telemetry logger. These tests check software behaviour, not detection performance.

**Detection model.** The bundled 13-class model reports a validation average precision (AP@0.5) of 0.956 for the `land_mines` class and a mean average precision of 0.672 over all classes. These are training-time figures that were not re-measured for this paper.

**Camera tests.** With the UAV held at a set height, the detector marked printed pictures of a mine placed on a basketball court, with scores from 0.49 to 0.67. All are below the 0.70 confirmation level. Printed pictures contain no metal and do not represent buried or real mines.

![Model output on a printed target.](../backend/reports/court-photos/SIM-09.jpg){width=55%}

**Flight tests.** The UAV was flown at the same court. No detections were recorded together with GPS during flight. The court mission shown in the dashboard is a simulation: its positions, times and sensor scores were generated for demonstration, and photographs were linked to map points by hand.

# Limitations

- No field trial, and no test on soil, vegetation or buried objects.
- Metal detection tests used a short-range module (about 1 to 2 cm). A search coil of 18 turns of enamelled copper wire reached about 12 cm in a range check, with a working estimate of 10 to 20 cm, but was not mounted on the UAV. Its range has not been validated across materials, depths or soils.
- The onboard scripts in the repository were recovered after the project ended and have not been re-run on hardware.
- The ground station counts the record sent when metal is removed as a further metal detection.
- Camera and position timing accuracy, onboard performance and system cost were not measured.

# Future work

A longer-range metal sensor, detection and GPS recorded in the same flight, trials with inert targets on varied ground, thermal imaging, and a costed parts list.

# Availability

Source code: <https://github.com/NALAM-VENKAT/TerraVigil>. No licence has been chosen yet.

# AI usage disclosure

A generative AI assistant (Anthropic's Claude) was used to draft and edit this paper and the repository documentation, to draw the diagrams, and to make a small change to the metal detector script. The authors are responsible for checking the content.

# Acknowledgements

We thank Dr. T. Aditya Kumar, Assistant Professor and project mentor, and the Department of Computer Science and Engineering at Keshav Memorial Institute of Technology, Hyderabad.

# References
