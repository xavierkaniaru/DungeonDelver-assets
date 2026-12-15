"""
DungeonDelver sound effects, synthesised from scratch (no samples). Version 2.

Run with a Python that has numpy + scipy:
    python3 build_sfx.py              # build everything
    python3 build_sfx.py Boss_Slam    # only names containing "Boss_Slam"
Writes 16-bit mono 48 kHz WAVs to Audio/out/ and prints a level report.

Why v2: v1 filtered whole files in the frequency domain (smears transients, pre-echo) and
used a dark, wet reverb, so everything sounded underwater. v2 uses causal time-domain filters,
layers a bright transient on every hit, sweeps filters for whooshes, and uses a short, bright
room instead of a dark hall.

Loudness rules
- Boss moves: peak -1 dBFS, dense (RMS >= -15 dB). Every move has its OWN windup cue as long as
  the move's windup (BossMoves.Moves[*].Windup), building to the hit, so players react by ear.
- Enemy basic attacks: peak -3 dBFS. Their swing peaks at PEAK seconds; the game speeds the sound
  up or down so that peak lands on each enemy's real windup.
- Player sounds: peak -6 dBFS, RMS <= -21 dB, little sub-bass, short tails.
"""
import os
import sys
import wave
import numpy as np
from scipy import signal

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
rng = np.random.default_rng(11)


# ------------------------------------------------------------------ basics
def n(d):
    return max(1, int(round(d * SR)))


def tt(d):
    return np.arange(n(d)) / SR


def white(d):
    return rng.uniform(-1, 1, n(d))


def pink(d):
    # Voss-ish: white through a -3 dB/oct filter (Paul Kellet's coefficients)
    b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]
    a = [1, -2.494956002, 2.017265875, -0.522189400]
    x = signal.lfilter(b, a, white(d + 0.05))[n(0.05):]
    return x / (np.max(np.abs(x)) + 1e-9)


def _sos(kind, f, order=2):
    nyq = SR / 2
    if kind == "band":
        lo, hi = max(10, f[0]), min(nyq * 0.95, f[1])
        return signal.butter(order, [lo / nyq, hi / nyq], btype="band", output="sos")
    return signal.butter(order, min(f, nyq * 0.95) / nyq, btype=kind, output="sos")


def lp(x, f, order=2):
    return signal.sosfilt(_sos("low", f, order), x)


def hp(x, f, order=2):
    return signal.sosfilt(_sos("high", f, order), x)


def bp(x, lo, hi, order=2):
    return signal.sosfilt(_sos("band", (lo, hi), order), x)


def peak(x, f, q):
    b, a = signal.iirpeak(f, q, SR)
    return signal.lfilter(b, a, x)


def swept_bp(x, centers, q=1.2, block=256):
    """Band-pass whose centre follows `centers` (array, Hz, one per sample). Smooth, causal."""
    out = np.zeros_like(x)
    zi = np.zeros((2, 2))
    for i in range(0, len(x), block):
        c = float(np.clip(centers[min(i + block // 2, len(centers) - 1)], 40, SR * 0.45))
        bw = c / q
        lo, hi = max(20, c - bw / 2), min(SR * 0.47, c + bw / 2)
        sos = signal.butter(2, [lo / (SR / 2), hi / (SR / 2)], btype="band", output="sos")
        out[i:i + block], zi = signal.sosfilt(sos, x[i:i + block], zi=zi)
    return out


def swept_lp(x, cutoffs, block=256):
    out = np.zeros_like(x)
    zi = np.zeros((1, 2))
    for i in range(0, len(x), block):
        c = float(np.clip(cutoffs[min(i + block // 2, len(cutoffs) - 1)], 60, SR * 0.45))
        sos = signal.butter(2, c / (SR / 2), output="sos")
        out[i:i + block], zi = signal.sosfilt(sos, x[i:i + block], zi=zi)
    return out


def env(d, a=0.002, decay=0.2, hold=0.0):
    t = tt(d)
    e = np.minimum(1.0, t / a) if a > 0 else np.ones_like(t)
    return e * np.where(t < a + hold, 1.0, np.exp(-(t - a - hold) / decay))


def bell(d, peak_at, rise=2.0, fall=1.6):
    k = tt(d) / d
    return np.where(k < peak_at, (k / peak_at) ** rise, ((1 - k) / (1 - peak_at)) ** fall)


def build_up(d, power=2.2):
    return (tt(d) / d) ** power


def line(d, a, b, curve="exp"):
    k = tt(d) / d
    return a * (b / a) ** k if curve == "exp" else a + (b - a) * k


def osc(freqs, kind="sine"):
    ph = 2 * np.pi * np.cumsum(freqs) / SR
    if kind == "sine":
        return np.sin(ph)
    if kind == "saw":
        return signal.sawtooth(ph)
    if kind == "square":
        return signal.square(ph)
    if kind == "tri":
        return signal.sawtooth(ph, 0.5)


def mix(d, *layers):
    out = np.zeros(n(d))
    for at, x, g in layers:
        i = n(at) if at > 0 else 0
        j = min(len(out), i + len(x))
        if i < len(out):
            out[i:j] += x[: j - i] * g
    return out


def add(*xs):
    """Sum layers of different lengths (all start at 0)."""
    out = np.zeros(max(len(x) for x in xs))
    for x in xs:
        out[: len(x)] += x
    return out


def fade(x, fin=0.001, fout=0.01):
    x = x.copy()
    a, b = min(len(x), n(fin)), min(len(x), n(fout))
    x[:a] *= np.linspace(0, 1, a)
    x[len(x) - b:] *= np.linspace(1, 0, b)
    return x


# ------------------------------------------------------------------ sound "atoms"
def click(d=0.012, lo=2000, tone=7000, gain=1.0):
    """The crisp front edge every hit needs."""
    return hp(lp(white(d), tone), lo) * env(d, 0.0003, d / 5) * gain


def thump(f0, f1, d, decay):
    """Sub/body: a pitch-dropping sine, clean, no long boom."""
    return osc(line(d, f0, f1)) * env(d, 0.001, decay) * 0.6


def body(d, lo, hi, decay):
    return bp(white(d), lo, hi) * env(d, 0.001, decay)


def whoosh(d, f_from, f_peak, f_to, peak_at=0.5, q=1.4, air=0.25):
    """A filter sweep over pink noise: rises in pitch toward the peak and falls away (doppler)."""
    k = tt(d) / d
    c = np.where(k < peak_at, f_from * (f_peak / f_from) ** (k / peak_at),
                 f_peak * (f_to / f_peak) ** ((k - peak_at) / (1 - peak_at)))
    x = swept_bp(pink(d), c, q) * 4.0
    x = x + lp(hp(pink(d), 3500), 9000)[: len(x)] * air * 0.6
    return x * bell(d, peak_at, 2.2, 1.4)


def grains(d, count, lo, hi, length=(0.003, 0.012), when=None, gains=(0.3, 1.0), q=None):
    """Debris, crackle, rattle: short filtered ticks. With q, each tick is a resonant 'tock'."""
    out = np.zeros(n(d))
    times = sorted(rng.uniform(0, d * 0.9, count)) if when is None else when
    for t0 in times:
        L = rng.uniform(*length)
        if q:
            f = rng.uniform(lo, hi)
            g = peak(white(L * 4) * env(L * 4, 0.0003, L / 4), f, q) * 6
        else:
            g = bp(white(L * 2), lo, min(hi, 7000)) * env(L * 2, 0.0003, L / 3)
        i = n(t0)
        j = min(len(out), i + len(g))
        out[i:j] += g[: j - i] * rng.uniform(*gains)
    return out


def stutter(d, count, length=(0.002, 0.004)):
    """A 0..1 gate of `count` random short pulses: makes noise scrape and rasp instead of hiss."""
    g = np.zeros(n(d))
    for t0 in rng.uniform(0, d, count):
        i, L = n(t0), n(rng.uniform(*length))
        g[i:i + L] = np.maximum(g[i:i + L], rng.uniform(0.6, 1.0))
    return lp(g, 2500, 1).clip(0, 1)


def metal(f0, d, decay, ratios=(1, 2.76, 5.40, 8.93), bright=1.0):
    t = tt(d)
    x = sum(np.sin(2 * np.pi * f0 * r * t + rng.uniform(0, 6)) * (0.8 ** i) * np.exp(-t / (decay / (1 + 0.5 * i)))
            for i, r in enumerate(ratios))
    return add(x, click(0.01, 2500, 8000, 0.6 * bright))


def formant_voice(d, f0s, vowel=(700, 1220, 2600), q=8, breath=0.15):
    """A breathy saw through vowel formants: reads as a ghostly voice/choir."""
    src = osc(f0s, "saw") + pink(d) * breath
    return sum(peak(src, f, q) * g for f, g in zip(vowel, (1.0, 0.6, 0.35)))


def fm(d, carrier, ratio, index, decay):
    t = tt(d)
    m = np.sin(2 * np.pi * carrier * ratio * t) * index * np.exp(-t / decay)
    return np.sin(2 * np.pi * carrier * t + m) * np.exp(-t / (decay * 1.5))


def room(x, size=0.5, wet=0.12, bright=8000):
    """Short, clear room: early reflections + a bright diffuse tail (no underwater wash)."""
    taps = [(0.007, 0.55), (0.013, 0.45), (0.019, 0.38), (0.029, 0.30), (0.041, 0.22), (0.057, 0.16)]
    er = np.zeros(len(x) + n(0.15))
    for dly, g in taps:
        i = n(dly * (0.6 + size))
        er[i:i + len(x)] += x * g
    tail_ir = hp(lp(white(size * 1.6), bright), 250) * np.exp(-6.9 * tt(size * 1.6) / (size * 1.6))
    tail_ir /= np.sqrt(np.sum(tail_ir ** 2)) + 1e-9
    tail = signal.fftconvolve(x, tail_ir)
    L = max(len(er), len(tail))
    y = np.zeros(L)
    y[: len(x)] += x
    y[: len(er)] += er * wet * 0.8
    y[: len(tail)] += tail * wet
    return y


def master(x, kind):
    x = hp(x, 32, 2)  # no rumble below what speakers can play
    if kind == "player":
        x = hp(x, 90, 1)  # players keep out of the bosses' low end
    x = x + bp(x, 1500, 5000, 1) * 0.3  # presence (1.5-5 kHz): the anti-underwater lift, without hiss
    x = lp(x, 14000, 2)
    x = x - np.mean(x)
    idx = np.nonzero(np.abs(x) > np.max(np.abs(x)) * 1e-3)[0]
    x = x[: (idx[-1] + n(0.03)) if len(idx) else len(x)]
    return fade(x, 0.0005, 0.02)


# ---- tonal balance: RBJ shelves/peaks steer each band toward a target window
BANDS = ((0, 250), (250, 1000), (1000, 4000), (4000, 24000))
TARGET = {  # dB of total energy per band; a band is only moved if it is more than WINDOW dB off
    "boss": (-5, -5, -6, -14),
    "enemy_boss": (-6, -5, -6, -14),
    "enemy": (-6, -5, -6, -14),
    "player": (-8, -6, -5, -13),
}
WINDOW = 2.0


def _biquad(kind, f0, gain_db, q=0.7):
    A = 10 ** (gain_db / 40)
    w = 2 * np.pi * f0 / SR
    cw, sw = np.cos(w), np.sin(w)
    if kind == "peak":
        al = sw / (2 * q)
        b = [1 + al * A, -2 * cw, 1 - al * A]
        a = [1 + al / A, -2 * cw, 1 - al / A]
    else:
        al = sw / 2 * np.sqrt(2)
        sa = 2 * np.sqrt(A) * al
        if kind == "low":
            b = [A * ((A + 1) - (A - 1) * cw + sa), 2 * A * ((A - 1) - (A + 1) * cw), A * ((A + 1) - (A - 1) * cw - sa)]
            a = [(A + 1) + (A - 1) * cw + sa, -2 * ((A - 1) + (A + 1) * cw), (A + 1) + (A - 1) * cw - sa]
        else:
            b = [A * ((A + 1) + (A - 1) * cw + sa), -2 * A * ((A - 1) + (A + 1) * cw), A * ((A + 1) + (A - 1) * cw - sa)]
            a = [(A + 1) - (A - 1) * cw + sa, 2 * ((A - 1) - (A + 1) * cw), (A + 1) - (A - 1) * cw - sa]
    return np.array(b) / a[0], np.array(a) / a[0]


def band_db(x):
    spec = np.abs(np.fft.rfft(x)) ** 2
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    tot = np.sum(spec) + 1e-12
    return [10 * np.log10(np.sum(spec[(fr >= a) & (fr < b)]) / tot + 1e-12) for a, b in BANDS]


def balance(x, cls):
    target = TARGET[cls]
    filters = (("low", 200), ("peak", 550), ("peak", 2000), ("high", 4500))
    for _ in range(8):
        cur = band_db(x)
        moved = False
        for i, (kind, f0) in enumerate(filters):
            off = cur[i] - target[i]
            if abs(off) <= WINDOW:
                continue
            g = -(off - np.sign(off) * WINDOW)
            g = float(np.clip(g, -15, 6 if i == 0 else 12))
            if i == 0 and g > 0 and cls == "player":
                continue  # never add sub to player sounds
            b, a = _biquad(kind, f0, g)
            x = signal.lfilter(b, a, x)
            moved = True
        if not moved:
            break
    return x


def limit(x, ceiling, drive=1.0):
    y = np.tanh(x / (np.max(np.abs(x)) + 1e-9) * drive)
    return y / (np.max(np.abs(y)) + 1e-9) * ceiling


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


# ------------------------------------------------------------------ BOSS: the Gravedigger
def slam_windup():  # 1.4 s: shovel scrapes up off the stone, the ground groans, then a sharp inhale of air
    d = 1.4
    scrape = bp(white(0.5), 1800, 7000) * env(0.5, 0.01, 0.12) * stutter(0.5, 60) * 2.5
    scrape = add(scrape, metal(820, 0.6, 0.12) * 0.25)
    groan = bp(pink(d), 70, 260) * build_up(d, 2.0) * 2.2
    lift = whoosh(d, 200, 1600, 2500, peak_at=0.97, q=1.6, air=0.4) * build_up(d, 1.2)
    stones = grains(d, 26, 900, 3200, (0.004, 0.01)) * build_up(d, 1.5) * 0.6
    return mix(d, (0, scrape, 1.0), (0, groan, 1.0), (0, lift, 0.9), (0, stones, 1.0))


def slam_impact():
    d = 2.0
    x = mix(d,
            (0, click(0.015, 1800, 8000), 1.3),
            (0, thump(120, 38, 0.9, 0.22), 1.3),
            (0, body(0.5, 120, 900, 0.07), 1.6),
            (0, body(0.4, 900, 4000, 0.03), 0.8),
            (0.01, grains(1.4, 70, 800, 5000, (0.004, 0.014), gains=(0.15, 0.6)) * env(1.4, 0.001, 0.4), 1.0),
            (0.0, bp(pink(1.6), 40, 160) * env(1.6, 0.01, 0.45), 0.9))
    return room(x, 0.7, 0.16)


def toss_windup():  # 1.0 s: gravestone wrenched out of the earth: crunching, rising grind
    d = 1.0
    grind = swept_bp(pink(d), line(d, 300, 1200), 2.0) * 3 * build_up(d, 1.2)
    grind *= 0.65 + 0.35 * np.abs(np.sin(2 * np.pi * 9 * tt(d)))
    crunch = grains(d, 40, 500, 3500, (0.006, 0.02), when=sorted(rng.uniform(0, 0.9, 40))) * build_up(d, 0.8)
    cracks = mix(d, *[(t, add(click(0.02, 1500, 8000), body(0.06, 300, 1500, 0.02)), g) for t, g in [(0.2, 0.5), (0.48, 0.7), (0.74, 0.9)]])
    return mix(d, (0, grind, 1.0), (0, crunch, 0.8), (0, cracks, 1.0))


def toss_throw():
    return whoosh(0.6, 180, 900, 220, peak_at=0.4, q=1.1, air=0.2) * 1.2 + thump(90, 60, 0.6, 0.15) * bell(0.6, 0.4) * 0.3


def toss_land():
    d = 1.8
    x = mix(d,
            (0, click(0.015, 1500, 8000), 1.2),
            (0, thump(140, 45, 0.6, 0.14), 1.2),
            (0, body(0.5, 250, 2500, 0.06), 1.6),
            (0.005, grains(1.0, 90, 500, 4500, (0.005, 0.02), gains=(0.2, 0.8)) * env(1.0, 0.001, 0.25), 1.0),
            (0.08, grains(0.6, 8, 1200, 2600, (0.01, 0.03), q=12), 0.4))
    return room(x, 0.6, 0.14)


def sweep_windup():  # 0.9 s: the shovel blade rings as it's dragged back, then a big draw of breath
    d = 0.9
    ring = metal(1240, d, 0.35, bright=1.2) * 0.6
    drag = bp(white(0.35), 2500, 8000) * env(0.35, 0.005, 0.1) * 0.6
    draw = whoosh(d, 300, 1400, 1800, peak_at=0.98, q=1.3, air=0.5) * build_up(d, 1.6) * 1.1
    return mix(d, (0, ring, 1.0), (0, drag, 1.0), (0, draw, 1.0))


def sweep_swing():
    d = 0.8
    w = whoosh(d, 220, 1300, 160, peak_at=0.38, q=1.0, air=0.35) * 1.6
    wind = lp(pink(d), 400) * bell(d, 0.38) * 0.8
    return room(mix(d, (0, w, 1.0), (0, wind, 1.0)), 0.5, 0.1)


def gravedigger_attack():  # basic shovel strike: short swing + a dull clang on contact (peak 0.4 s)
    d = 0.75
    w = whoosh(0.45, 300, 1600, 300, peak_at=0.85, q=1.2, air=0.3) * 1.2
    clang = add(metal(560, 0.45, 0.09) * 0.7, body(0.2, 200, 1200, 0.03) * 1.2, click(0.01, 2000, 8000))
    return room(mix(d, (0, w, 1.0), (0.4, clang, 1.0)), 0.45, 0.1)


# ------------------------------------------------------------------ BOSS: Vael, the Necromancer
def choir(d, base, rise, vowels=((700, 1220, 2600), (400, 1700, 2500)), voices=(1, 1.5, 2.0, 3.0)):
    t = tt(d)
    out = np.zeros(n(d))
    for i, r in enumerate(voices):
        vib = 1 + 0.008 * np.sin(2 * np.pi * (5.2 + 0.7 * i) * t + i)
        f = base * r * (1 + (rise - 1) * (t / d) ** 2) * vib
        out += formant_voice(d, f, vowels[i % len(vowels)], 10, 0.2) / (1 + 0.4 * i)
    return out


def nova_windup():  # 1.7 s: an eerie choir rises in pitch and volume, air is sucked inward
    d = 1.7
    v = choir(d, 98, 1.8) * build_up(d, 1.6) * 0.9
    suck = whoosh(d, 600, 5000, 6000, peak_at=0.99, q=1.6, air=0.6) * build_up(d, 2.2) * 0.9
    sparkle = grains(d, 60, 3000, 7000, (0.002, 0.005), gains=(0.1, 0.6)) * build_up(d, 2.5)
    return mix(d, (0, v, 1.0), (0, suck, 1.0), (0, sparkle, 0.8))


def nova_blast():
    d = 2.6
    x = mix(d,
            (0, click(0.02, 2000, 8000), 1.4),
            (0, thump(100, 34, 1.0, 0.3), 1.2),
            (0, body(0.7, 150, 2000, 0.09), 1.3),
            (0, lp(hp(pink(1.5), 3000), 8000) * env(1.5, 0.002, 0.3), 0.5),
            (0.01, choir(1.6, 196, 0.6) * env(1.6, 0.005, 0.45), 0.6),
            (0, fm(1.2, 880, 1.41, 6, 0.25), 0.25))
    return room(x, 0.9, 0.2, 11000)


def spikes_windup():  # 1.2 s: bones knock under the floor, faster and faster, then a crack of tension
    d = 1.2
    times, t = [], 0.03
    while t < d - 0.03:
        times.append(t)
        t += 0.12 * (1 - t / d) ** 1.5 + 0.014
    knocks = grains(d, 0, 900, 2600, (0.008, 0.02), when=times, gains=(0.5, 1.0), q=14) * (0.35 + 0.65 * build_up(d, 1.0))
    rumble = bp(pink(d), 60, 220) * build_up(d, 2.0) * 1.5
    tension = osc(line(d, 300, 900), "saw") * build_up(d, 3) * 0.08
    return mix(d, (0, knocks, 1.2), (0, rumble, 1.0), (0, lp(tension, 3000), 1.0))


def spikes_burst():
    d = 1.2
    layers = []
    for i, at in enumerate([0.0, 0.06, 0.13, 0.21, 0.30]):
        g = 1 - i * 0.13
        layers += [(at, click(0.02, 1800, 8000), 1.2 * g),
                   (at, body(0.12, 600, 4000, 0.025), 1.4 * g),
                   (at, grains(0.15, 10, 1200, 3200, (0.01, 0.02), q=16), 0.6 * g),
                   (at, thump(180, 70, 0.15, 0.04), 0.7 * g)]
    return room(mix(d, *layers), 0.5, 0.12)


def hurl_windup():  # 1.0 s: a skull ignites in the hand: fire roars up, crackling, with a low hum
    d = 1.0
    roar = swept_lp(pink(d), line(d, 400, 4000)) * build_up(d, 1.3) * 1.5
    roar *= 0.75 + 0.25 * np.sin(2 * np.pi * 7 * tt(d)) ** 2
    crackle = grains(d, 70, 2000, 7000, (0.001, 0.004), gains=(0.2, 1.0)) * (0.3 + 0.7 * build_up(d, 1))
    hum = choir(d, 147, 1.25, voices=(1, 1.5)) * build_up(d, 2) * 0.4
    return mix(d, (0, roar, 1.0), (0, crackle, 0.9), (0, hum, 1.0))


def hurl_throw():
    d = 1.1
    w = whoosh(d, 250, 1100, 200, peak_at=0.3, q=0.9, air=0.3) * 1.4
    fire = swept_lp(pink(d), line(d, 5000, 900)) * bell(d, 0.3, 1.5, 1.2) * 0.9
    crackle = grains(d, 40, 2500, 9000, (0.001, 0.004)) * bell(d, 0.3)
    return mix(d, (0, w, 1.0), (0, fire, 1.0), (0, crackle, 0.6))


def hurl_land():
    d = 2.2
    x = mix(d,
            (0, click(0.02, 1500, 8000), 1.3),
            (0, thump(110, 36, 0.9, 0.26), 1.3),
            (0, swept_lp(pink(1.4), line(1.4, 9000, 600)) * env(1.4, 0.002, 0.28), 1.8),
            (0.01, grains(1.2, 80, 2500, 9000, (0.001, 0.005)) * env(1.2, 0.001, 0.4), 0.8),
            (0.02, choir(1.0, 294, 0.7, voices=(1, 1.5)) * env(1.0, 0.005, 0.25), 0.35))
    return room(x, 0.8, 0.18, 11000)


def rift_windup():  # 1.4 s: a pulsing low drone and whispering voices, pulse speeding up
    d = 1.4
    t = tt(d)
    rate = 3 + 9 * (t / d) ** 1.5
    pulse = 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(rate) / SR)
    drone = lp(osc(np.full(n(d), 55.0), "saw") + osc(np.full(n(d), 82.6), "saw") * 0.6, 900) * pulse * build_up(d, 1.2) * 0.5
    whisper = bp(white(d), 1500, 6000) * pulse * build_up(d, 1.4) * 0.6
    whisper = sum(peak(whisper, f, 6) for f in (1700, 2600, 3800)) * 1.5
    return mix(d, (0, drone, 1.0), (0, whisper, 1.0), (0, lp(hp(pink(d), 3000), 7000) * build_up(d, 3), 0.15))


def rift_erupt():
    d = 1.5
    k = tt(0.6) / 0.6
    up = swept_bp(pink(0.6), 300 * (20 ** k), 1.3) * 3 * env(0.6, 0.005, 0.18)
    x = mix(d,
            (0, click(0.015, 2000, 8000), 1.0),
            (0, thump(130, 55, 0.4, 0.09), 1.0),
            (0, up, 1.2),
            (0.01, choir(0.9, 220, 1.4, voices=(1, 1.5)) * env(0.9, 0.005, 0.2), 0.5))
    return room(x, 0.6, 0.15, 12000)


def vael_attack():  # basic staff strike: a dark hiss and a cold crack on contact (peak 0.55 s)
    d = 0.95
    hiss = whoosh(0.6, 500, 3000, 800, peak_at=0.9, q=1.4, air=0.5)
    hit = add(click(0.015, 2500, 8000), body(0.25, 300, 3000, 0.05) * 1.2, fm(0.4, 660, 2.01, 4, 0.08) * 0.4)
    return room(mix(d, (0, hiss, 1.0), (0.55, hit, 1.0)), 0.5, 0.12, 11000)


# ------------------------------------------------------------------ ENEMIES (basic attacks peak at PEAK s)
PEAK = 0.4


def claw_swipe():  # Bone Crawler, Crypt Stalker, Ghoul: quick, light, raspy
    d = 0.6
    w = whoosh(0.45, 700, 3500, 1200, peak_at=PEAK / 0.45, q=1.5, air=0.5) * 1.1
    rasp = bp(white(0.12), 2000, 7000) * env(0.12, 0.002, 0.03) * stutter(0.12, 25) * 2
    return mix(d, (0, w, 1.0), (PEAK - 0.02, rasp, 1.0), (PEAK, grains(0.15, 6, 1800, 3500, (0.006, 0.012), q=12), 0.6))


def bone_swing():  # Skeleton, Grave Shambler, Coffin Bearer, Ash Cantor: a weapon swing with a bony rattle
    d = 0.75
    w = whoosh(0.55, 350, 2000, 400, peak_at=PEAK / 0.55, q=1.2, air=0.35) * 1.3
    rattle = grains(0.3, 10, 1000, 2600, (0.008, 0.016), q=14) * bell(0.3, 0.3)
    return mix(d, (0, rattle, 0.8), (0, w, 1.0), (PEAK, grains(0.2, 5, 1100, 2200, (0.01, 0.02), q=14), 0.5))


def heavy_swing():  # Ossuary Brute and the old generic bosses: slow, low, weighty
    d = 0.95
    w = whoosh(0.7, 160, 900, 140, peak_at=PEAK / 0.7 + 0.15, q=0.9, air=0.2) * 1.6
    wind = lp(pink(0.7), 350) * bell(0.7, 0.75) * 0.9
    grunt = formant_voice(0.35, line(0.35, 95, 70), (500, 900, 2400), 6, 0.6) * env(0.35, 0.03, 0.12) * 0.5
    return room(mix(d, (0, grunt, 1.0), (0.0, w, 1.0), (0.0, wind, 1.0)), 0.4, 0.08)


def soul_arrow_draw():  # Soulfire Archer windup: bow creaks as soulfire gathers, then the release twang
    d = 1.0
    creak = grains(0.55, 30, 600, 1400, (0.008, 0.02), when=list(np.linspace(0.02, 0.55, 30)), gains=(0.3, 0.6), q=10)
    hum = fm(0.75, 330, 2.0, 2.5, 0.9) * build_up(0.75, 1.5) * 0.35
    twang = sum(np.sin(2 * np.pi * 180 * k * tt(0.4)) / k for k in (1, 2, 3, 5)) * env(0.4, 0.001, 0.07)
    release = whoosh(0.3, 1500, 5000, 2500, peak_at=0.15, q=1.6, air=0.5)
    return mix(d, (0, creak, 1.0), (0, hum, 1.0), (0.75, add(twang * 0.6, click(0.01, 2000, 8000) * 0.6), 1.0), (0.76, release, 0.8))


def soul_arrow_hit():
    d = 0.7
    return room(mix(d, (0, click(0.012, 2500, 8000), 1.0), (0, body(0.2, 800, 5000, 0.04), 1.0),
                    (0, fm(0.5, 990, 1.5, 3, 0.1), 0.35)), 0.4, 0.12, 12000)


def coffin_summon():  # Coffin Bearer: the coffin lid creaks open, bones spill out
    d = 1.4
    creak = peak(bp(white(0.6), 300, 1500) * (0.5 + 0.5 * np.sin(2 * np.pi * line(0.6, 18, 40, "lin") * tt(0.6))), 700, 6) * 3
    creak *= env(0.6, 0.05, 0.4)
    thud = add(thump(120, 60, 0.3, 0.06), body(0.15, 200, 1200, 0.03))
    spill = grains(0.7, 45, 900, 2800, (0.006, 0.016), q=14)
    return room(mix(d, (0, creak, 1.0), (0.5, thud, 1.0), (0.52, spill, 1.0)), 0.5, 0.12)


def cantor_rally():  # Ash Cantor: a hollow ghostly horn call
    d = 1.4
    f = 147 * (1 + 0.05 * build_up(1.1, 0.5)) * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * tt(1.1)))
    horn = formant_voice(1.1, f, (550, 1000, 2500), 7, 0.25) * bell(1.1, 0.25, 1.2, 1.4)
    return room(mix(d, (0, horn, 1.0), (0, formant_voice(1.1, f * 1.5, (550, 1000, 2500), 7, 0.25) * bell(1.1, 0.25, 1.2, 1.4), 0.4)), 0.8, 0.2)


# ------------------------------------------------------------------ PLAYER
def p_swing():
    return whoosh(0.32, 600, 3200, 900, peak_at=0.45, q=1.4, air=0.5)


def p_shot():
    d = 0.45
    twang = sum(np.sin(2 * np.pi * 210 * k * tt(d)) / k ** 1.2 for k in (1, 2, 3, 4, 6)) * env(d, 0.001, 0.05)
    return mix(d, (0, click(0.01, 2500, 8000), 0.7), (0, twang, 0.6), (0, whoosh(0.3, 2500, 6000, 3000, 0.15, 1.6, 0.6), 0.6))


def p_bolt():  # mage firebolt: no pitched tones (v2's FM zap sounded like an instrument)
    d = 0.55
    ignite = swept_lp(pink(0.3), line(0.3, 9000, 1500)) * env(0.3, 0.003, 0.07) * 1.6
    fwoosh = whoosh(0.45, 700, 3200, 1000, peak_at=0.22, q=0.9, air=0.45) * 1.1
    puff = bp(pink(0.2), 150, 700) * env(0.2, 0.002, 0.04)
    crackle = grains(0.45, 22, 2000, 7000, (0.001, 0.004), gains=(0.2, 0.8)) * env(0.45, 0.001, 0.15)
    return mix(d, (0, click(0.008, 2000, 7000), 0.4), (0, ignite, 1.0), (0, puff, 0.6), (0.01, fwoosh, 1.0), (0.01, crackle, 0.7))


def p_hit():
    d = 0.25
    return mix(d, (0, click(0.01, 2000, 8000), 1.0), (0, body(0.12, 500, 3500, 0.025), 1.3), (0, thump(260, 120, 0.12, 0.03), 0.5))


def p_hurt():  # when an enemy's hit lands on YOU: a dull, punchy thud
    d = 0.35
    return mix(d, (0, click(0.01, 1500, 7000), 0.6), (0, thump(160, 70, 0.25, 0.05), 1.0), (0, body(0.18, 200, 1500, 0.04), 1.2))


def p_ground_slam():
    d = 1.0
    return room(mix(d, (0, click(0.012, 1800, 8000), 1.0), (0, thump(170, 70, 0.35, 0.08), 0.9),
                    (0, body(0.35, 200, 2500, 0.05), 1.3),
                    (0.005, grains(0.7, 40, 800, 4500, (0.004, 0.012)) * env(0.7, 0.001, 0.18), 0.8)), 0.45, 0.1)


def p_charge():
    d = 0.6
    return mix(d, (0, whoosh(0.4, 400, 2800, 1500, 0.75, 1.3, 0.5), 1.0),
               (0.2, add(click(0.01, 2000, 8000), body(0.15, 300, 2500, 0.03) * 1.2, thump(200, 90, 0.15, 0.04) * 0.5), 1.0))


def p_piercing_arrow():
    d = 0.7
    whistle = osc(line(0.5, 3400, 2200)) * bell(0.5, 0.15, 1.5, 1.0) * 0.18
    return mix(d, (0, p_shot(), 1.0), (0.03, whistle, 1.0), (0.02, whoosh(0.45, 2000, 7000, 3000, 0.25, 1.8, 0.6), 0.7))


def p_arrow_rain_cast():
    d = 0.9
    layers = [(i * 0.045, p_shot(), 0.45) for i in range(4)]
    for i in range(6):
        f0 = rng.uniform(2800, 3800)
        layers.append((0.1 + i * 0.06, osc(line(0.6, f0, f0 * 0.6)) * bell(0.6, 0.3, 1.5, 1.2) * 0.08, 1.0))
    return mix(d, *layers)


def p_arrow_rain_land():
    d = 0.9
    times = sorted(rng.uniform(0, 0.55, 16))
    layers = [(t0, add(click(0.008, 1500, 8000), body(0.06, 400, 2500, 0.015) * 1.2), rng.uniform(0.4, 1.0)) for t0 in times]
    return room(mix(d, *layers), 0.35, 0.08)


def p_flame_wave():
    d = 0.9
    roar = swept_lp(pink(d), line(d, 1500, 6000)) * bell(d, 0.2, 1.4, 1.3) * 1.5
    return mix(d, (0, roar, 1.0), (0, grains(d, 50, 2500, 9000, (0.001, 0.004)) * bell(d, 0.25), 0.7),
               (0, whoosh(0.5, 400, 2500, 600, 0.3, 1.0, 0.3), 0.6))


def p_meteor_fall():  # 1.6 s, ends at impact
    d = 1.6
    roar = swept_lp(pink(d), line(d, 500, 5000)) * build_up(d, 1.6) * 1.6
    whistle = osc(line(d, 1200, 500)) * build_up(d, 2) * 0.12
    return mix(d, (0, roar, 1.0), (0, whistle, 1.0), (0, grains(d, 50, 2500, 9000, (0.001, 0.004)) * build_up(d, 1.5), 0.6))


def p_meteor_impact():
    d = 1.5
    return room(mix(d, (0, click(0.015, 1800, 8000), 1.1), (0, thump(150, 55, 0.6, 0.12), 1.0),
                    (0, swept_lp(pink(1.0), line(1.0, 8000, 700)) * env(1.0, 0.002, 0.2), 1.5),
                    (0.005, grains(1.0, 50, 2500, 9000, (0.001, 0.005)) * env(1.0, 0.001, 0.3), 0.7)), 0.6, 0.12)


def chime(f, d, decay):
    t = tt(d)
    return sum(np.sin(2 * np.pi * f * r * t) * g * np.exp(-t / (decay / (1 + i * 0.6)))
               for i, (r, g) in enumerate([(1, 1), (2.0, 0.35), (3.01, 0.18), (4.17, 0.1)]))


def p_holy_nova():
    d = 1.4
    layers = [(0, whoosh(0.25, 800, 5000, 6000, 0.95, 1.4, 0.6), 0.7), (0.22, click(0.01, 2500, 8000), 0.5)]
    layers += [(0.22, chime(f, 1.0, 0.35), 0.22) for f in (784, 988, 1175, 1568)]
    layers.append((0.22, lp(hp(pink(0.6), 3000), 9000) * env(0.6, 0.002, 0.15), 0.2))
    return room(mix(d, *layers), 0.7, 0.18, 14000)


def p_divine_ward():
    d = 1.6
    layers = [(i * 0.08, chime(f, 1.1, 0.45), 0.25) for i, f in enumerate((523, 659, 784, 1047))]
    layers.append((0.25, lp(hp(pink(1.0), 3000), 9000) * bell(1.0, 0.3), 0.15))
    return room(mix(d, *layers), 0.8, 0.2, 14000)


# ------------------------------------------------------------------ table and build
SOUNDS = {
    # name: (builder, class, keep exact length)
    "Boss_SlamWindup": (slam_windup, "boss", True),
    "Boss_SlamImpact": (slam_impact, "boss", False),
    "Boss_TossWindup": (toss_windup, "boss", True),
    "Boss_TossThrow": (toss_throw, "boss", False),
    "Boss_TossLand": (toss_land, "boss", False),
    "Boss_SweepWindup": (sweep_windup, "boss", True),
    "Boss_SweepSwing": (sweep_swing, "boss", False),
    "Boss_NovaWindup": (nova_windup, "boss", True),
    "Boss_NovaBlast": (nova_blast, "boss", False),
    "Boss_SpikesWindup": (spikes_windup, "boss", True),
    "Boss_SpikesBurst": (spikes_burst, "boss", False),
    "Boss_HurlWindup": (hurl_windup, "boss", True),
    "Boss_HurlThrow": (hurl_throw, "boss", False),
    "Boss_HurlLand": (hurl_land, "boss", False),
    "Boss_RiftWindup": (rift_windup, "boss", True),
    "Boss_RiftErupt": (rift_erupt, "boss", False),
    "Boss_GravediggerAttack": (gravedigger_attack, "enemy_boss", False),
    "Boss_VaelAttack": (vael_attack, "enemy_boss", False),
    "Enemy_ClawSwipe": (claw_swipe, "enemy", False),
    "Enemy_BoneSwing": (bone_swing, "enemy", False),
    "Enemy_HeavySwing": (heavy_swing, "enemy", False),
    "Enemy_SoulArrowDraw": (soul_arrow_draw, "enemy", False),
    "Enemy_SoulArrowHit": (soul_arrow_hit, "enemy", False),
    "Enemy_CoffinSummon": (coffin_summon, "enemy", False),
    "Enemy_CantorRally": (cantor_rally, "enemy", False),
    "Player_Swing": (p_swing, "player", False),
    "Player_Shot": (p_shot, "player", False),
    "Player_Bolt": (p_bolt, "player", False),
    "Player_Hit": (p_hit, "player", False),
    "Player_Hurt": (p_hurt, "player", False),
    "Player_GroundSlam": (p_ground_slam, "player", False),
    "Player_Charge": (p_charge, "player", False),
    "Player_PiercingArrow": (p_piercing_arrow, "player", False),
    "Player_ArrowRainCast": (p_arrow_rain_cast, "player", False),
    "Player_ArrowRainLand": (p_arrow_rain_land, "player", False),
    "Player_FlameWave": (p_flame_wave, "player", False),
    "Player_MeteorFall": (p_meteor_fall, "player", True),
    "Player_MeteorImpact": (p_meteor_impact, "player", False),
    "Player_HolyNova": (p_holy_nova, "player", False),
    "Player_DivineWard": (p_divine_ward, "player", False),
}

LEVELS = {  # class: (peak dBFS, min RMS dB or None, max RMS dB or None)
    "boss": (-1.0, -15.0, None),
    "enemy_boss": (-2.0, -17.0, None),
    "enemy": (-3.0, None, -17.0),
    "player": (-6.0, None, -21.0),
}


def finish(x, cls, exact_len):
    peak_db, min_rms, max_rms = LEVELS[cls]
    ceiling = 10 ** (peak_db / 20)
    y = master(x, "player" if cls == "player" else "other")
    y = balance(y, cls)
    if exact_len:
        y = np.pad(y, (0, max(0, len(x) - len(y))))[: len(x)]
        y = fade(y, 0.0005, 0.01)
    drive = 1.0
    out = limit(y, ceiling, drive)
    while min_rms is not None and rms_db(out) < min_rms and drive < 5:
        drive *= 1.12
        out = limit(y, ceiling, drive)
    if max_rms is not None and rms_db(out) > max_rms:
        out *= 10 ** ((max_rms - rms_db(out)) / 20)
    return out


def write_wav(path, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def build(filters=()):
    os.makedirs(OUT, exist_ok=True)
    for name, (fn, cls, exact) in SOUNDS.items():
        if filters and not any(f in name for f in filters):
            continue
        x = finish(fn(), cls, exact)
        write_wav(os.path.join(OUT, name + ".wav"), x)
        spec = np.abs(np.fft.rfft(x))
        fr = np.fft.rfftfreq(len(x), 1 / SR)
        cen = float(np.sum(fr * spec) / (np.sum(spec) + 1e-9))
        tot = np.sum(spec ** 2) + 1e-12
        bands = [10 * np.log10(np.sum(spec[(fr >= a) & (fr < b)] ** 2) / tot + 1e-12)
                 for a, b in ((0, 250), (250, 1000), (1000, 4000), (4000, 24000))]
        print(f"{name:24s} {len(x)/SR:5.2f}s pk {20*np.log10(np.max(np.abs(x))):5.1f} rms {rms_db(x):5.1f} | "
              + " ".join(f"{b:6.1f}" for b in bands) + "   (<250 / 250-1k / 1-4k / >4k dB)")


if __name__ == "__main__":
    build(sys.argv[1:])
