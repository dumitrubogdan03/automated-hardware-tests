# Automated Hardware Tests

This project automatically tests firmware on a real board. A **Raspberry Pi Pico** runs firmware written in **C**, and **Python** tests check, with an **Analog Discovery**, that the signals it produces are correct.

I made this project to learn how firmware is tested on real hardware. I tested it on a Raspberry Pi, with the Pico and the Analog Discovery connected to it over USB.

## Features

- Firmware for the Raspberry Pi Pico, controlled with text commands over USB
- PWM signal with adjustable frequency and duty cycle
- Voltage reading with the Pico ADC
- Real measurements with the Analog Discovery
- Automated tests with pytest, run on every push with GitHub Actions

## How It Works

1. A test sends a command to the Pico, for example `PWM 1000 50` (1 kHz, 50%).
2. The Pico generates the signal.
3. The Analog Discovery measures it, and Python calculates the frequency and the duty cycle.
4. The test passes if the measured values match the requested ones.

## Programming Language and Tools

- **Languages:** C, Python
- **Hardware:** Raspberry Pi Pico, Analog Discovery, Raspberry Pi
- **Tools:** Pico SDK, CMake, pytest, NumPy, GitHub Actions

## How to Run

1. Build the firmware and load it on the Pico:

```bash
cmake -S firmware -B build
cmake --build build
picotool load -f -x build/hil_pico.uf2
```

2. Install the packages and run the tests:

```bash
pip install -r requirements.txt -r requirements-hil.txt
pytest
```
