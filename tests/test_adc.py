import time

import pytest

pytestmark = pytest.mark.hil


# the generator gives a known voltage and the Pico has to read it with maximum 50 mV error
@pytest.mark.parametrize("volts", [0.5, 1.0, 1.65, 2.5, 3.0])
def test_adc_reading(pico, scope, volts):
    scope.set_voltage(volts)
    time.sleep(0.05)

    assert pico.read_adc_mv() == pytest.approx(volts * 1000, abs=50)
