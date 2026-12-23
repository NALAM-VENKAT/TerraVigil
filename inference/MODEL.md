# The detection model

TerraVigil uses **YOLOv8n**, the smallest model of the YOLOv8 family, chosen because it is light enough for a Jetson Nano.

| Item | Value |
| --- | --- |
| File | [`weights/best.pt`](weights/best.pt), 6,255,914 bytes |
| Task | Object detection (a box, a class and a score) |
| Starting point | `yolov8n.pt`, pre-trained weights |
| Ultralytics version | 8.4.157 |
| Saved | 20 September 2026 |

## Training settings

From the training run's [`args.yaml`](training/args.yaml):

| Setting | Value |
| --- | --- |
| Epochs | 100 |
| Image size | 640 × 640 |
| Batch size | 64 |
| Optimizer | auto |
| Initial learning rate | 0.01 |
| Weight decay | 0.0005 |
| Augmentation | mosaic, horizontal flip, colour shifts, translate, scale, random erasing |
| Dataset | `military_object_dataset` (not included) |

The settings file is from the first run, `train`. The bundled model comes from the next run, `train-2`, whose stored settings show the same epochs, image size, batch size and dataset.

## Validation results

Read from the values stored inside `best.pt`, over all 13 classes:

| Measure | Value |
| --- | ---: |
| Precision | 0.827 |
| Recall | 0.622 |
| mAP@0.5 | 0.672 |
| mAP@0.5:0.95 | 0.464 |

The team's training plot also reports **AP@0.5 of 0.956 for `land_mines`**. That figure comes from the plot and could not be re-checked from the model file.

## Classes

| ID | Class | ID | Class |
| --- | --- | --- | --- |
| 0 | camouflage_soldier | 7 | civilian_vehicle |
| 1 | weapon | 8 | military_artillery |
| 2 | military_tank | 9 | trench |
| 3 | military_truck | 10 | military_aircraft |
| 4 | military_vehicle | 11 | military_warship |
| 5 | civilian | 12 | **land_mines** |
| 6 | soldier | | |

## What to keep in mind

- These are validation results from training, not field results.
- Overall recall of 0.622 means many objects were missed across all classes. It is not the recall for mines alone.
- On the court, printed mine pictures scored 0.49 to 0.67.
- The model cannot see buried objects.
- The onboard camera script loads a file named `landmine_best_model.pt`. It has not been confirmed to be identical to `best.pt`.
