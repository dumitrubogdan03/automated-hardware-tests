# these tests check the measuring part on generated signals, so they run without the board
import numpy as np
import pytest

from host.analysis import pwm_metrics

BUFFER_SIZE = 8192


# makes a perfect square signal, like the one the Pico should give
def square_wave(freq_hz, duty_pct, sample_rate, low=0.0, high=3.3):
    t = np.arange(BUFFER_SIZE) / sample_rate
    return np.where((t * freq_hz) % 1 < duty_pct / 100, high, low)


@pytest.mark.parametrize("freq_hz", [100, 1000, 50000])
@pytest.mark.parametrize("duty_pct", [10, 50, 90])
def test_ideal_signal(freq_hz, duty_pct):
    sample_rate = freq_hz * BUFFER_SIZE / 20
    freq, duty = pwm_metrics(square_wave(freq_hz, duty_pct, sample_rate), sample_rate)

    assert freq == pytest.approx(freq_hz, rel=0.001)
    assert duty == pytest.approx(duty_pct, abs=0.5)


def test_noisy_signal():
    sample_rate = 1000 * BUFFER_SIZE / 20
    rng = np.random.default_rng(0)
    signal = square_wave(1000, 30, sample_rate) + rng.normal(0, 0.05, BUFFER_SIZE)  # adds noise like on a real measurement

    freq, duty = pwm_metrics(signal, sample_rate)

    assert freq == pytest.approx(1000, rel=0.001)
    assert duty == pytest.approx(30, abs=0.5)


def test_signal_with_offset():
    sample_rate = 1000 * BUFFER_SIZE / 20
    freq, duty = pwm_metrics(square_wave(1000, 50, sample_rate, low=0.4, high=2.9), sample_rate)

    assert freq == pytest.approx(1000, rel=0.001)
    assert duty == pytest.approx(50, abs=0.5)


def test_flat_signal_raises():
    with pytest.raises(ValueError):
        pwm_metrics(np.full(BUFFER_SIZE, 1.65), 1e6)
