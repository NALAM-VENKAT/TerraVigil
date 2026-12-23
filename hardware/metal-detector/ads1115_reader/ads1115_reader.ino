#include <Wire.h>
#include <Adafruit_ADS1X15.h>

Adafruit_ADS1115 ads;

// Print one summary every 100 readings.
const int WINDOW_SIZE = 100;

int16_t rawValue;
float voltage;

int16_t windowMinRaw = 32767;
int16_t windowMaxRaw = -32768;

float windowMinVoltage = 100.0;
float windowMaxVoltage = -100.0;

unsigned long sampleCount = 0;
unsigned long windowStartTime = 0;

void setup() {
    Serial.begin(115200);
    Wire.begin();

    if (!ads.begin()) {
        Serial.println("ERROR: ADS1115 not detected!");
        while (true) {
            delay(1000);
        }
    }

    // Gain setting appropriate for measuring a low-voltage signal.
    // The ADS1115 must still receive a voltage within its allowed range.
    ads.setGain(GAIN_ONE);

    Serial.println("TerraVigil - Continuous Sensor Logging");
    Serial.println("No detection threshold is being applied.");
    Serial.println("Format: time_ms,raw_adc,voltage,min_voltage,max_voltage");

    windowStartTime = millis();
}

void loop() {
    // Read the sensor on every loop iteration.
    rawValue = ads.readADC_SingleEnded(0);
    voltage = ads.computeVolts(rawValue);

    // Track the minimum and maximum within the current window.
    if (rawValue < windowMinRaw) {
        windowMinRaw = rawValue;
    }

    if (rawValue > windowMaxRaw) {
        windowMaxRaw = rawValue;
    }

    if (voltage < windowMinVoltage) {
        windowMinVoltage = voltage;
    }

    if (voltage > windowMaxVoltage) {
        windowMaxVoltage = voltage;
    }

    // Print EVERY reading, including any spikes.
    Serial.print(millis());
    Serial.print(",");
    Serial.print(rawValue);
    Serial.print(",");
    Serial.print(voltage, 6);
    Serial.print(",");
    Serial.print(windowMinVoltage, 6);
    Serial.print(",");
    Serial.println(windowMaxVoltage, 6);

    sampleCount++;

    // Reset the min/max window after 100 samples.
    if (sampleCount >= WINDOW_SIZE) {
        sampleCount = 0;

        windowMinRaw = 32767;
        windowMaxRaw = -32768;

        windowMinVoltage = 100.0;
        windowMaxVoltage = -100.0;

        windowStartTime = millis();
    }
}
