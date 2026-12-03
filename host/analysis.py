import numpy as np


# calculates the frequency and the duty cycle of a square signal from the samples measured by the oscilloscope
def pwm_metrics(samples, sample_rate):
    samples = np.asarray(samples, dtype=float)

    # a sample is high if it is over the middle between the lowest and the highest value
    high = samples > (samples.max() + samples.min()) / 2

    # rising edge = a low sample followed by a high one, it is where a new period starts
    rising = np.flatnonzero(~high[:-1] & high[1:]) + 1
    if len(rising) < 2:
        raise ValueError("Need at least two rising edges to measure a period")

    # the frequency comes from the average number of samples between two rising edges
    frequency = sample_rate / np.diff(rising).mean()

    # duty = how many samples are high in a period, only the complete periods are used
    duty = np.mean([high[a:b].mean() for a, b in zip(rising[:-1], rising[1:])]) * 100
    return frequency, duty
