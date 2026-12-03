import time

import pytest

pytestmark = pytest.mark.hil  # these tests need the real board


def test_identify(pico):
    assert pico.identify() == "HIL-PICO v1.0"


# frequencies that divide 1 MHz exactly, otherwise the firmware rounds the period and the frequency is a bit higher
@pytest.mark.parametrize("freq_hz", [100, 1000, 10000, 50000])
@pytest.mark.parametrize("duty_pct", [25, 50, 75])
def test_pwm_output(pico, scope, freq_hz, duty_pct):
    pico.set_pwm(freq_hz, duty_pct)
    time.sleep(0.05)  # small pause so the new signal starts

    freq, duty = scope.measure_pwm(freq_hz)

    assert freq == pytest.approx(freq_hz, rel=0.01)
    assert duty == pytest.approx(duty_pct, abs=1.0)


# wrong comands must be refused by the firmware, not ignored
@pytest.mark.parametrize("command", ["PWM 5 50", "PWM 1000 150", "PWM abc", "HELLO"])
def test_rejects_bad_commands(pico, command):
    assert pico.query(command).startswith("ERR")
