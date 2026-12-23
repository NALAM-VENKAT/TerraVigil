# Metal detector

A small short-range module (about 1 to 2 cm) was used for metal detection. A larger search coil detector, read through an ADS1115 by an Arduino Uno, was started but not finished.

- [ads1115_reader.ino](ads1115_reader/ads1115_reader.ino): Arduino sketch that streams the voltage readings (needs the Adafruit ADS1X15 library)
- [metal_detection.py](../jetson/metal_detection.py): the Jetson script that reads the Arduino. See its [known gaps](../jetson/README.md#known-gaps)
