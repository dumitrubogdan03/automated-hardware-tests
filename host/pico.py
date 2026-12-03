import time

import serial


# talks with the firmware over USB, it sends one comand and waits for one line as reply
class Pico:
    def __init__(self, port, timeout=2.0):
        self.serial = serial.Serial(port, 115200, timeout=timeout)
        time.sleep(0.5)  # the USB port needs a moment after it is opened
        self.serial.reset_input_buffer()  # deletes anything that was sent before the tests started

    def query(self, command):
        self.serial.write((command + "\n").encode())
        reply = self.serial.readline().decode().strip()
        if not reply:
            # if the board does not answer in 2 seconds, something is wrong (not connected or wrong firmware)
            raise TimeoutError(f"No reply to '{command}'")
        return reply

    def identify(self):
        return self.query("ID?")

    def set_pwm(self, freq_hz, duty_pct):
        reply = self.query(f"PWM {freq_hz} {duty_pct}")
        if reply != "OK":
            raise ValueError(reply)

    def pwm_off(self):
        self.query("PWM OFF")

    def read_adc_mv(self):
        return int(self.query("ADC?"))

    def close(self):
        self.serial.close()
