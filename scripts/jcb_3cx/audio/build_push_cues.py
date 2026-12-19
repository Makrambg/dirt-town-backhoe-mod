from array import array
from math import sqrt, tanh, copysign
from pathlib import Path
import wave

root = Path(__file__).parent
rate = 48000
duration = 1.12

def read(name):
    with wave.open(str(root / name), "rb") as source:
        assert source.getnchannels() == 1 and source.getsampwidth() == 2
        samples = array("h", source.readframes(source.getnframes()))
        return samples, source.getframerate()

def sample_at(recording, time):
    samples, frequency = recording
    position = (time * frequency) % len(samples)
    index = int(position)
    fraction = position - index
    return (samples[index] * (1 - fraction) + samples[(index + 1) % len(samples)] * fraction) / 32768

def smooth(value):
    value = max(0, min(1, value))
    return value * value * (3 - 2 * value)

mid = read("jcb_mid.wav")
high = read("jcb_high.wav")
for name, hard in (("jcb_push_mid.wav", False), ("jcb_push_turbo.wav", True)):
    rpm = 1850 if hard else 1700
    values = []
    lowpass = 0
    for index in range(round(duration * rate)):
        time = index / rate
        envelope = smooth(time / 0.075) * smooth((duration - time) / 0.17)
        middle = sample_at(mid, time * rpm / 1500 + 0.08)
        upper = sample_at(high, time * rpm / 2250 + 0.11)
        deep = sample_at(mid, time * rpm / 1500 + 0.23)
        lowpass += 0.035 * (deep - lowpass)
        value = middle * (0.25 if hard else 0.50) + upper * (0.90 if hard else 0.75)
        if hard:
            value += lowpass * 0.40 * (1 - smooth((time - 0.30) / 0.40))
        values.append(value * envelope)
    # Normalize steady-state RMS, retaining a peak ceiling for the bank mixer.
    steady = values[round(.18 * rate):round(.90 * rate)]
    rms = sqrt(sum(v*v for v in steady) / len(steady))
    target = 10 ** ((-12 if hard else -15) / 20)
    def limited(value):
        magnitude = abs(value)
        if magnitude <= 0.60:
            return value
        return copysign(0.60 + 0.36 * tanh((magnitude - 0.60) / 0.36), value)
    gain = target / rms
    for _ in range(8):
        steady_limited = [limited(v * gain) for v in steady]
        measured = sqrt(sum(v*v for v in steady_limited) / len(steady_limited))
        gain *= target / measured
    output = array("h", (round(limited(v * gain) * 32767) for v in values))
    with wave.open(str(root / name), "wb") as target:
        target.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        target.writeframes(output.tobytes())
