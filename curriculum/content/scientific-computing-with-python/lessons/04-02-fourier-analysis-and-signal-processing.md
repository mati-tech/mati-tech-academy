---
title: Fourier analysis and signal processing
module: 4
position: 2
minutes: 40
objectives:
  - Compute and interpret the FFT
  - Filter signals
  - Avoid aliasing and leakage
skills: [numerical-methods]
sources:
  - title: "NumPy: discrete Fourier transform (numpy.fft)"
    url: https://numpy.org/doc/stable/reference/routines.fft.html
  - title: "SciPy: signal processing (scipy.signal)"
    url: https://docs.scipy.org/doc/scipy/reference/signal.html
  - title: "Smith: The Scientist and Engineer's Guide to Digital Signal Processing"
    url: https://www.dspguide.com/
---

## Why this matters

Signals hide their structure in time but reveal it in frequency: the 50 Hz hum from the mains in a sensor recording, the rotation frequency of a worn bearing in a vibration signal, the pitch of a voice, the periodicity in sunspot counts. The **Fourier transform** decomposes a signal into frequencies, and the FFT computes it in O(n log n) time. Filters then remove what you don't want. Two pitfalls, **aliasing** and **spectral leakage**, cause most wrong conclusions.

## The FFT of a sampled signal

A vibration sensor sampled at 1 kHz records a machine's 37 Hz rotation, a weaker 120 Hz component, 50 Hz mains interference and noise:

```python
import numpy as np

fs = 1000.0                                   # sampling rate (Hz)
t = np.arange(0, 2.0, 1 / fs)                 # 2 seconds -> 2000 samples
rng = np.random.default_rng(2)
x = 1.0 * np.sin(2 * np.pi * 37 * t) + 0.3 * np.sin(2 * np.pi * 120 * t) + 0.5 * np.sin(2 * np.pi * 50 * t) + rng.normal(0, 0.8, t.size)

X = np.fft.rfft(x)                            # real input -> non-negative frequencies
freqs = np.fft.rfftfreq(x.size, d=1 / fs)
amp = 2 * np.abs(X) / x.size                  # single-sided amplitude
print(f"frequency resolution: {freqs[1]:.2f} Hz, highest frequency (Nyquist): {freqs[-1]:.0f} Hz")
top = np.argsort(amp)[::-1][:4]                 # the four largest bins
for i in sorted(top, key=lambda i: -amp[i]):
    print(f"peak at {freqs[i]:6.1f} Hz, amplitude {amp[i]:.2f}")
print(f"noise floor (median amplitude): {np.median(amp):.3f}")
```

```text
frequency resolution: 0.50 Hz, highest frequency (Nyquist): 500 Hz
peak at   37.0 Hz, amplitude 0.99
peak at   50.0 Hz, amplitude 0.50
peak at  120.0 Hz, amplitude 0.29
peak at  175.0 Hz, amplitude 0.11
noise floor (median amplitude): 0.030
```

The three real components stand out clearly even though the noise (standard deviation 0.8) hides them in the time signal; the fourth-largest bin (around 0.1) is just a noise spike, a reminder to judge peaks against the noise floor. Frequency resolution is 1/(duration): 2 seconds of data give 0.5 Hz bins; to separate close frequencies, record longer.

## Aliasing

The highest frequency you can represent is the **Nyquist frequency**, fs/2. Higher frequencies don't disappear; they fold back and masquerade as lower ones:

```python
import numpy as np

fs = 100.0
t = np.arange(0, 1, 1 / fs)
for f_true in [30, 70, 130]:
    x = np.sin(2 * np.pi * f_true * t)
    freqs = np.fft.rfftfreq(t.size, 1 / fs)
    print(f"true {f_true:3} Hz sampled at {fs:.0f} Hz appears at {freqs[np.argmax(np.abs(np.fft.rfft(x)))]:.0f} Hz")
```

```text
true  30 Hz sampled at 100 Hz appears at 30 Hz
true  70 Hz sampled at 100 Hz appears at 30 Hz
true 130 Hz sampled at 100 Hz appears at 30 Hz
```

A 70 Hz or 130 Hz signal sampled at 100 Hz is indistinguishable from 30 Hz. The only cure is **before** sampling: an analogue **anti-aliasing filter** removing content above fs/2, and a sampling rate at least twice the highest frequency of interest (in practice 2.5–10×). When downsampling digitally, filter first (`scipy.signal.decimate` does this).

## Spectral leakage and windows

The FFT assumes the signal repeats; if a component doesn't complete a whole number of cycles in the record, its energy leaks into neighbouring bins, which can hide weak components. Multiplying by a **window** (Hann, Hamming, Blackman) reduces leakage:

```python
import numpy as np

fs, n = 1000.0, 1000
t = np.arange(n) / fs
x = np.sin(2 * np.pi * 100.5 * t) + 0.001 * np.sin(2 * np.pi * 130 * t)   # strong tone between bins, very weak tone nearby
freqs = np.fft.rfftfreq(n, 1 / fs)
k130 = np.argmin(np.abs(freqs - 130))
for name, w in [("no window (rectangular)", np.ones(n)), ("Hann window", np.hanning(n))]:
    spec = np.abs(np.fft.rfft(x * w))
    spec_db = 20 * np.log10(spec / spec.max())
    print(f"{name:24} level at 130 Hz: {spec_db[k130]:6.1f} dB   level at 120 Hz (no signal there): {spec_db[np.argmin(np.abs(freqs - 120))]:6.1f} dB")
```

```text
no window (rectangular)  level at 130 Hz:  -36.4 dB   level at 120 Hz (no signal there):  -32.5 dB
Hann window              level at 130 Hz:  -58.6 dB   level at 120 Hz (no signal there):  -85.9 dB
```

The weak tone is 60 dB (1000×) below the strong one. Without a window, leakage from the strong tone is around −33 to −36 dB across this whole region, more than 20 dB above the weak tone, so what you see at 130 Hz is leakage and the weak tone is lost. With a Hann window the leakage at 120 Hz falls to about −86 dB, and the 130 Hz bin shows the weak tone at its true level of about −60 dB, standing well clear. For noisy signals, average spectra over segments with **Welch's method** (`scipy.signal.welch`) to get a stable power spectral density.

## Filtering

Remove the 50 Hz hum and high-frequency noise from the vibration signal:

```python
import numpy as np
from scipy import signal

fs = 1000.0
t = np.arange(0, 2.0, 1 / fs)
rng = np.random.default_rng(2)
clean = 1.0 * np.sin(2 * np.pi * 37 * t)
x = clean + 0.5 * np.sin(2 * np.pi * 50 * t) + rng.normal(0, 0.8, t.size)

b_notch, a_notch = signal.iirnotch(50, Q=30, fs=fs)                  # narrow notch at 50 Hz
sos_low = signal.butter(4, 80, btype="low", fs=fs, output="sos")     # 4th-order Butterworth low-pass at 80 Hz
y = signal.sosfiltfilt(sos_low, signal.filtfilt(b_notch, a_notch, x))   # zero-phase filtering (forward and backward)
rms = lambda s: np.sqrt(np.mean(s**2))
print(f"error vs clean signal: raw {rms(x - clean):.3f}, filtered {rms(y - clean):.3f}")
f, P = signal.welch(y, fs=fs, nperseg=512)
print(f"remaining 50 Hz power relative to 37 Hz: {P[np.argmin(np.abs(f - 50))] / P[np.argmin(np.abs(f - 37))]:.1e}")
```

```text
error vs clean signal: raw 0.872, filtered 0.277
remaining 50 Hz power relative to 37 Hz: 2.5e-03
```

`filtfilt`/`sosfiltfilt` run the filter forwards and backwards, so there's no phase shift (important when timing matters), but they need the whole signal; real-time systems use causal `lfilter`/`sosfilt` and accept a delay. Use second-order sections (`sos`) for numerical stability with higher-order filters.

## Common mistakes

- **Sampling too slowly** (aliasing can't be fixed afterwards).
- **Reading amplitude from an unwindowed FFT** of a non-periodic segment.
- **Forgetting normalisation** (amplitudes need 2/N for single-sided spectra).
- **Short records** that can't resolve close frequencies.
- **High-order filters in (b, a) form**, which can become numerically unstable.

## Try it

A pump's vibration sensor samples at 2 kHz. The bearing's defect frequency is expected near 157 Hz, the motor runs at 24.8 Hz, and you want to detect the defect early. Describe your analysis.

Possible answer: record long enough for fine resolution (for example 10 s → 0.1 Hz bins), apply a Hann window and average with Welch's method to reduce noise; check the anti-aliasing filter and that 2 kHz comfortably exceeds the frequencies of interest; look for peaks at 157 Hz and its harmonics and sidebands spaced by 24.8 Hz (envelope analysis is common for bearings: band-pass around a resonance, take the envelope with the Hilbert transform, then FFT); track peak amplitudes over weeks and alert on growth.

## Summary

- The FFT reveals frequency content; resolution is 1/duration and the highest frequency is fs/2; normalise amplitudes correctly.
- Aliasing folds frequencies above Nyquist into lower ones and must be prevented before sampling; windows reduce spectral leakage; Welch averaging stabilises noisy spectra.
- Filter with notch, low/high/band-pass designs (Butterworth in SOS form), using zero-phase filtering offline and causal filters in real time.

## Key terms

- **FFT:** Fast Fourier transform.
- **Nyquist frequency:** Half the sampling rate, the highest representable frequency.
- **Aliasing:** High frequencies appearing as low ones after sampling.
- **Spectral leakage:** Energy spreading into neighbouring frequency bins.
- **Window function:** A taper applied before the FFT to reduce leakage.
- **Power spectral density:** Signal power per unit frequency.
