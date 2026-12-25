# Metal detector

Two detectors were worked on:

| Detector | Range | On the drone |
| --- | --- | --- |
| Small module | about 1 to 2 cm | used for metal detection tests |
| Search coil, 18 turns of enamelled copper wire, read through an ADS1115 by an Arduino Uno | about 12 cm in our range check | no |

The team's working estimate for the coil is 10 to 20 cm. It has not been tested across different metals, depths or soils.

- [ads1115_reader.ino](ads1115_reader/ads1115_reader.ino): Arduino sketch that streams the voltage readings (needs the Adafruit ADS1X15 library)
- [metal_detection.py](../jetson/metal_detection.py): the Jetson script that reads the Arduino. See its [known gaps](../jetson/README.md#known-gaps)
