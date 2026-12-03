import dwfpy as dwf
import numpy as np

from host.analysis import pwm_metrics

BUFFER_SIZE = 8192  # samples in one capture of the Analog Discovery
PERIODS_PER_CAPTURE = 20  # how many periods of the signal are captured at once
MAX_ADC_VOLTS = 3.3  # the ADC pin of the Pico breaks over 3.3 V


# the Analog Discovery: channel 1 of the oscilloscope measures the PWM, and the generator W1 gives the voltage for the ADC
class Scope:
    def __init__(self, device):
        self.device = device

    def capture(self, sample_rate):
        scope = self.device.analog_input
        scope[0].setup(range=5.0)
        # the capture starts when the signal goes up and passes 1.65 V (middle of 0..3.3 V), so every capture starts in the same place
        scope.setup_edge_trigger(mode="normal", channel=0, slope="rising", level=1.65, hysteresis=0.1)
        scope.single(sample_rate=sample_rate, buffer_size=BUFFER_SIZE, configure=True, start=True)
        return np.asarray(scope[0].get_data())

    def measure_pwm(self, expected_freq_hz):
        # the sample rate is chosen so in the buffer there are aprox 20 periods (around 400 samples for one period)
        sample_rate = expected_freq_hz * BUFFER_SIZE / PERIODS_PER_CAPTURE
        return pwm_metrics(self.capture(sample_rate), sample_rate)

    def set_voltage(self, volts):
        # it checks the voltage before setting it, if the generator gives more than 3.3 V the Pico ADC is burned
        if not 0 <= volts <= MAX_ADC_VOLTS:
            raise ValueError(f"{volts} V would damage the Pico ADC (allowed 0..{MAX_ADC_VOLTS} V)")
        self.device.analog_output[0].setup(function="dc", offset=volts, start=True)
