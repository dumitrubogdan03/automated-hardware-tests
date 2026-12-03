import dwfpy as dwf
import numpy as np

from host.analysis import pwm_metrics

BUFFER_SIZE = 8192
PERIODS_PER_CAPTURE = 20
MAX_ADC_VOLTS = 3.3


class Scope:
    def __init__(self, device):
        self.device = device

    def capture(self, sample_rate):
        scope = self.device.analog_input
        scope[0].setup(range=5.0)
        scope.setup_edge_trigger(mode="normal", channel=0, slope="rising", level=1.65, hysteresis=0.1)
        scope.single(sample_rate=sample_rate, buffer_size=BUFFER_SIZE, configure=True, start=True)
        return np.asarray(scope[0].get_data())

    def measure_pwm(self, expected_freq_hz):
        sample_rate = expected_freq_hz * BUFFER_SIZE / PERIODS_PER_CAPTURE
        return pwm_metrics(self.capture(sample_rate), sample_rate)

    def set_voltage(self, volts):
        if not 0 <= volts <= MAX_ADC_VOLTS:
            raise ValueError(f"{volts} V would damage the Pico ADC (allowed 0..{MAX_ADC_VOLTS} V)")
        self.device.analog_output[0].setup(function="dc", offset=volts, start=True)
