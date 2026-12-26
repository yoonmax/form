# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.5.2", "scipy==1.18.1"]
# ///
"""FORM • stereo printmaster and a 30 Hz bass envelope for the particle simulation."""
from pathlib import Path
from fractions import Fraction
import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, gaussian_filter1d

ROOT = Path(__file__).resolve().parent
SR = 48000
N = SR * 35
rng = np.random.default_rng(409)
T = np.arange(N) / SR


def read(name):
    sr, samples = wavfile.read(ROOT / "src" / (name + ".wav"))
    assert sr == SR and samples.dtype == np.int16 and samples.shape[1] == 2
    return samples.astype(float) / 32768


def gain(db):
    return 10 ** (db / 20)


def eq(x, hz, kind="low", order=3):
    return signal.sosfiltfilt(signal.butter(order, hz, kind, fs=SR, output='sos'), x, axis=0)


def ramp(t, points):
    x, y = zip(*points)
    return np.interp(t, x, y)


def cut(x, start, end, rate=1., attack=.01, release=.05):
    # Varispeed changes mass and grain duration together, like tape.
    take = x[round(start * SR):round(end * SR)]
    if rate < 0:
        take = take[::-1]
    if abs(rate) != 1:
        ratio = Fraction(1 / abs(rate)).limit_denominator(128)
        take = signal.resample_poly(take, ratio.numerator, ratio.denominator, axis=0)
    t = np.arange(len(take)) / SR
    fade = np.clip(np.minimum(t / attack, (t[-1] - t) / release), 0, 1)
    return take * np.sin(.5 * np.pi * fade[:, None]) ** 2


def norm(x, db):
    return x * (gain(db) / np.max(np.abs(x)))


def place(bus, x, start, peak_db, pan=0., end_pan=None):
    if end_pan is None:
        end_pan = pan
    theta = (1 + np.linspace(pan, end_pan, len(x))) * np.pi / 4
    image = np.stack((np.cos(theta), np.sin(theta)), axis=1)
    i = round(start * SR)
    length = min(len(x), len(bus) - i)
    bus[i:i + length] += norm(x * image, peak_db)[:length]


def diffuse(x, rt60, cutoff, predelay):
    # Independent damped responses for the left and right walls.
    time = np.arange(round(rt60 * SR)) / SR
    impulse = rng.normal(size=(len(time), 2)) * (0.001 ** (time[:, None] / rt60))
    impulse = eq(impulse, [160, cutoff], 'bandpass')
    impulse /= np.sqrt((impulse ** 2).sum(axis=0))
    impulse = np.pad(impulse, ((int(predelay * SR), 0), (0, 0)))
    return signal.oaconvolve(x, impulse, axes=0)[:N]


score = eq(eq(read("score"), 15800, order=7), 23, "high")
metal = eq(read("mechanism"), 85, "high")
cloth = eq(read("texture"), [130, 12000], "bandpass")
assert len(score) == N
room = np.zeros_like(score)
motion = np.zeros_like(score)
details = np.zeros_like(score)

# Preserve the score's upper harmonics on small speakers. Shape the existing
# sub line at 120 BPM. Each accent reaches its crest 30 ms after the frame edge.
low = eq(score, 120)
mid = score - low
pulse = np.ones(N)
for n in range(14):
    phase = T - (16 + .5 * n)
    strength = [1.32, .90, 1.12, .96][n % 4]
    if n == 0:
        lead = [(-.05, 1), (-.015, .40)]
    else:
        lead = [(-.05, .40), (-.015, .40)]
    tail = [(.45, .40)] if n < 13 else [(.475, 1)]
    active = (phase >= -.05) & (phase < tail[-1][0])
    pulse[active] = ramp(phase[active], lead + [(.03, strength),
                        (.13, strength * .76), (.34, .44)] + tail)
lo_gain = gain(ramp(T, [(0, 6), (3.85, 6), (4, -2.5), (8, -2.5), (9, -4),
                       (12, -1), (16, -3), (22, -2), (23, -4), (29, -3)]))
bed = low.mean(axis=1)[:, None] * (lo_gain * pulse)[:, None] + mid * 1.32

# The first reflection and the closing brand accent share the same glassy
# partials. Reversing the attack leaves space for the hinge at the opening.
glass = eq(score, [540, 8900], "bandpass")
place(room, cut(glass, 29, 30.7, -.5, .15, .55), .1, -28, -.55, .4)
place(room, cut(glass, 29, 30.45, .5, .015, .75), 31.98, -22, .18, -.12)


def detent(when, index, speed, peak, pan=0):
    # Measured peaks, in seconds, within isolated Foley gestures.
    a, strike, b = [(.24, .266, .41), (1.28, 1.306, 1.44), (3.18, 3.385, 3.52),
                    (4.38, 4.546, 4.7), (5.66, 5.725, 6.17)][index]
    take = cut(metal, a, b, speed, .005, .045)
    place(details, take, when - (strike - a) / speed, peak, pan)


def sweep(when, speed, peak, pan, cutoff=5000):
    # A pass of fabric becomes a broad air displacement when slowed down.
    take = cut(cloth, 6.05, 7.92, speed, .1, .2)
    offset = .625 if speed > 0 else 1.245
    place(motion, eq(take, cutoff), when - offset / abs(speed), peak, pan, -pan)


detent(.83, 0, .74, -16, -.22)
sweep(3.83, .48, -22, -.8, 2700)
place(motion, cut(cloth, .4, 2.26, .8, .13, .16), 4.12, -32, -.3, .46)
place(motion, cut(cloth, 3.04, 5.26, 1.35, .18, .24), 5.92, -28, .4, -.4)
detent(7.50, 1, .93, -17, .27)
sweep(8.99, -.95, -20, .67)
detent(9.03, 3, .67, -11, -.14)
for i, when in enumerate([9.49, 9.84, 10.36, 11., 11.55, 12.31]):
    detent(when, i % 2, .65 + .13 * i, -17 - i, (-1)**i * .52)
sweep(11.62, .32, -26, .6, 1000)
sweep(15.96, -.43, -19, -.8, 3000)

# Turn a filtered magnetic catch into pressure beats. Woven micro-grains
# travel across the stereo field in the same rhythm.
for i in range(14):
    beat = 16 + .5 * i
    pan = .71 * np.sin(i * 1.27)
    accent = [0, -6.5, -2.5, -5][i % 4]
    hit = cut(metal, 5.71, 5.9, [.53, .78, .60, .85][i % 4], .004, .08)
    place(details, eq(hit, 320), beat - .019, -15 + accent)
    grain = cut(cloth, 3.29, 3.46, (-1)**i * (.62 + .06 * i), .035, .06)
    place(room, grain, beat - .032, -27 + accent, pan, pan * .4)

sweep(22.91, .73, -22, -.75, 3300)
# Five progressively heavier stops. The tick and the cushioned body are
# aligned separately so a heavier housing does not delay a contact frame.
for i, (part, speed, pan) in enumerate([(0, 1.05, -.48), (1, .82, .42),
                                        (3, .98, -.27), (2, .83, .24), (3, .68, 0)]):
    contact = 24.5 + i
    sweep(contact - .09, 1.55 - .10 * i, -33 + i * 1.6, -pan, 2800)
    detent(contact, part, speed, -10.5 + i * .55, pan)
    detent(contact + .009, 4, .94 - i * .095, -16 + 2.15 * i, pan * -.35)
sweep(28.98, -.72, -24, .18, 3600)

# The short room preserves the snap. The longer return carries the tail to
# the logo hold without crowding the individual contacts.
air = diffuse(details, .68, 6100, .009)
bloom = diffuse(room + .24 * motion + .14 * mid, 3.3, 7800, .038)
mix = bed + details + room + motion + .19 * air + .54 * bloom
mix *= ramp(T, [(0, 0), (.09, 1), (33.4, 1), (34.96, 0)])[:, None]

# Gentle linked peak control. Smooth the envelope at 1 ms resolution.
mix *= gain(6.3)
peaks = np.abs(mix.reshape(-1, SR // 1000, 2)).max(axis=(1, 2))
reduction = np.minimum(1, gain(-1.6) / np.maximum(maximum_filter1d(peaks, 27), 1e-8))
gain_curve = gaussian_filter1d(reduction, 3)
mix *= np.interp(T, np.arange(len(peaks)) / 1000, gain_curve)[:, None]
assert np.max(np.abs(mix)) <= .95
wavfile.write(ROOT / "form.wav", SR, np.rint(mix * 32767).astype('<i2'))

# Keep the original 30 Hz control curve independent of the video frame rate.
bass = eq(mix.mean(axis=1), 185)
window = bass[16 * SR:23 * SR].reshape(210, SR // 30)
env = np.sqrt(np.mean(window ** 2, axis=1))
env = gaussian_filter1d(env, .8)
np.savetxt(ROOT / "envelope.txt", env / env.max(), fmt="%.6f")
