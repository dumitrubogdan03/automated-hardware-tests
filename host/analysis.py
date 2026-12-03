import numpy as np


def pwm_metrics(samples, sample_rate):
    samples = np.asarray(samples, dtype=float)

    high = samples > (samples.max() + samples.min()) / 2

    rising = np.flatnonzero(~high[:-1] & high[1:]) + 1
    if len(rising) < 2:
        raise ValueError("Need at least two rising edges to measure a period")

    frequency = sample_rate / np.diff(rising).mean()

    duty = np.mean([high[a:b].mean() for a, b in zip(rising[:-1], rising[1:])]) * 100
    return frequency, duty
