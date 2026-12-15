"""
DungeonDelver music, composed and synthesised in code (no samples). Reuses build_sfx.py's tools.

    python3 build_music.py            # both tracks
    python3 build_music.py lobby      # one

Writes stereo 48 kHz WAV + FLAC (for upload) to Audio/out/music/. Each track is a seamless loop:
its reverb tail is wrapped back onto the start so the end flows into the beginning.

Lobby  "Hearth"  ~64 s, 90 BPM, D mixolydian: warm, folky tavern by the fire. Plucked lute,
       soft flute tune, pads, frame drum, a little hearth crackle.
Crypt  "Ashen Vault" ~80 s, 48 BPM, D minor/phrygian: cold, slow dread. Low drone, ghostly choir,
       distant bell tolls, wind, dripping water, a sparse music-box motif.

Mastered quiet (RMS ~ -20 dB) so sound effects and boss telegraphs always sit on top.
"""
import os
import subprocess
import sys
import wave
import numpy as np
from scipy import signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_sfx as S  # noqa: E402

SR = S.SR
OUT = os.path.join(S.HERE, "out", "music")
rng = np.random.default_rng(23)
S.rng = rng


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6,
        "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def nm(name):
    """'D4' -> midi number."""
    p, o = (name[:2], name[2:]) if len(name) > 2 and name[1] in "#b" else (name[:1], name[1:])
    return 12 * (int(o) + 1) + NOTE[p]


# ------------------------------------------------------------------ track canvas (stereo)
class Track:
    def __init__(self, seconds, tail=4.0):
        self.len = S.n(seconds)
        self.L = np.zeros(self.len + S.n(tail))
        self.R = np.zeros(self.len + S.n(tail))

    def add(self, at, x, gain=1.0, pan=0.0):
        """pan -1 (left) .. +1 (right), equal power."""
        i = S.n(at) if at > 0 else 0
        j = min(len(self.L), i + len(x))
        if i >= len(self.L):
            return
        a = (pan + 1) * np.pi / 4
        self.L[i:j] += x[: j - i] * gain * np.cos(a)
        self.R[i:j] += x[: j - i] * gain * np.sin(a)

    def reverb(self, rt, wet, tone=7000, pre=0.02):
        for ch in ("L", "R"):
            x = getattr(self, ch)
            ir = S.hp(S.lp(S.white(rt), tone), 200) * np.exp(-6.9 * S.tt(rt) / rt)
            ir = np.concatenate([np.zeros(S.n(pre)), ir])
            ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
            y = signal.fftconvolve(x, ir)[: len(x)]
            setattr(self, ch, x + y * wet)

    def loop(self):
        """Fold everything past the loop point back onto the start: a seamless loop."""
        out = []
        for x in (self.L, self.R):
            body = x[: self.len].copy()
            tail = x[self.len:]
            body[: len(tail)] += tail
            out.append(body)
        return np.stack(out, axis=1)


S.TARGET["music_lobby"] = (-5, -3, -9, -18)  # soft and warm
S.TARGET["music_crypt"] = (-3, -5, -11, -20)  # dark, but never underwater


def master(st, rms_target=-20.0, ceiling=-3.0, balance=None):
    st = st - st.mean(axis=0)
    # filter a copy with the loop's end in front of it, so the filters start "warm" and the seam stays clean
    W = S.n(3.0)
    st = np.concatenate([st[-W:], st], axis=0)
    if balance:
        for c in range(2):
            st[:, c] = S.balance(st[:, c], balance)
    for c in range(2):
        st[:, c] = S.hp(st[:, c], 30, 2)
    st = st[W:]
    r = 20 * np.log10(np.sqrt(np.mean(st ** 2)) + 1e-12)
    st *= 10 ** ((rms_target - r) / 20)
    pk = np.max(np.abs(st))
    lim = 10 ** (ceiling / 20)
    if pk > lim:  # gentle soft-knee limiter on the loud bits only
        st = np.where(np.abs(st) > lim * 0.7, np.sign(st) * (lim * 0.7 + (lim * 0.3) * np.tanh((np.abs(st) - lim * 0.7) / (lim * 0.3))), st)
    return st


# ------------------------------------------------------------------ instruments
def lute(f, d=1.6, bright=0.5):
    """Karplus-Strong plucked string (fast: the delay loop is an IIR filter)."""
    N = max(2, int(round(SR / f)))
    total = S.n(d)
    exc = np.zeros(total)
    burst = rng.uniform(-1, 1, N)
    burst = S.lp(burst, 2000 + 6000 * bright, 1)
    exc[:N] = burst
    g = 0.996
    a = np.zeros(N + 2)
    a[0] = 1
    a[N] = -g / 2
    a[N + 1] = -g / 2
    y = signal.lfilter([1.0], a, exc)
    y = S.hp(y, 70, 1)
    return S.fade(y * np.exp(-S.tt(d) / (d * 0.5)), 0.0005, 0.05)


def flute(f, d, vib=5.0):
    t = S.tt(d)
    v = 1 + 0.006 * np.sin(2 * np.pi * vib * t) * np.clip((t - 0.25) / 0.3, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * v) / SR
    tone = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    breath = S.bp(S.white(d), f * 0.8, min(f * 4, 12000)) * 0.12
    e = np.minimum(1, t / 0.07) * np.minimum(1, np.maximum(0, (d - t) / 0.12))
    return (tone + breath) * e


def pad(freqs, d, cutoff=1400, attack=0.9, release=1.2, detune=0.006, voice=None):
    t = S.tt(d + release)
    out = np.zeros(len(t))
    for f in freqs:
        for k in (-1, 0, 1):
            ph0 = rng.uniform(0, 1)
            out += signal.sawtooth(2 * np.pi * (f * (1 + k * detune) * t + ph0)) / 3
    lfo = cutoff * (1 + 0.25 * np.sin(2 * np.pi * 0.15 * t + rng.uniform(0, 6)))
    out = S.swept_lp(out, lfo)
    if voice:
        out = sum(S.peak(out, fr, 6) * g for fr, g in zip(voice, (1.0, 0.7, 0.4))) * 0.8
    e = np.minimum(1, t / attack) * np.where(t < d, 1, np.exp(-(t - d) / (release / 3)))
    return out * e / max(1, len(freqs))


def frame_drum(low=True):
    if low:
        return S.add(S.osc(S.line(0.4, 120, 62)) * S.env(0.4, 0.002, 0.11),
                     S.bp(S.pink(0.15), 150, 900) * S.env(0.15, 0.001, 0.03) * 0.5)
    return S.add(S.bp(S.white(0.12), 700, 4000) * S.env(0.12, 0.0008, 0.025),
                 S.osc(S.line(0.12, 300, 200)) * S.env(0.12, 0.001, 0.03) * 0.3)


def shaker():
    return S.bp(S.white(0.08), 4000, 11000) * S.env(0.08, 0.01, 0.02)


def bell(f, d=6.0, decay=2.5, bright=1.0):
    """Inharmonic church/tomb bell."""
    t = S.tt(d)
    parts = [(0.5, 0.6), (1.0, 1.0), (1.19, 0.5), (1.5, 0.35), (2.0, 0.45), (2.52, 0.25), (3.0, 0.15)]
    x = sum(np.sin(2 * np.pi * f * r * t + rng.uniform(0, 6)) * g * np.exp(-t / (decay / (0.6 + 0.5 * i)))
            for i, (r, g) in enumerate(parts))
    x *= np.minimum(1, t / 0.003) * np.minimum(1, (d - t) / 1.5)  # 3 ms attack, 1.5 s fade at the end: no clicks
    strike = S.lp(S.bp(S.white(0.04), 800, 4000) * S.env(0.04, 0.002, 0.008), 5000) * bright * 0.35
    return S.add(x, strike)


def music_box(f, d=2.5):
    t = S.tt(d)
    x = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 3.97 * t) * np.exp(-t / 0.2)) * np.exp(-t / 0.9)
    return S.add(x, S.click(0.004, 2500, 8000) * 0.2)


def choir(freqs, d, vowel=(600, 1050, 2400), attack=1.5, release=2.0):
    t = S.tt(d + release)
    out = np.zeros(len(t))
    for i, f in enumerate(freqs):
        for k in (-1, 1):
            vib = 1 + 0.005 * np.sin(2 * np.pi * (4.6 + 0.4 * i + 0.3 * k) * t + rng.uniform(0, 6))
            src = S.osc(f * (1 + k * 0.004) * vib, "saw") + S.pink(d + release) * 0.25
            out += sum(S.peak(src, fr, 9) * g for fr, g in zip(vowel, (1.0, 0.55, 0.3)))
    e = np.minimum(1, t / attack) ** 1.5 * np.where(t < d, 1, np.exp(-(t - d) / (release / 3)))
    return S.lp(out, 4000) * e / max(1, len(freqs))


# ------------------------------------------------------------------ LOBBY: "Still Hours"
def piano(f, d=5.0, vel=0.7):
    """Soft felt piano: slightly inharmonic partials, brighter when struck harder, long gentle decay."""
    t = S.tt(d)
    B = 0.0004
    x = np.zeros(len(t))
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + B * k * k)
        if fk > 9000:
            break
        g = (1 / k ** (1.6 - 0.6 * vel)) * np.exp(-t * (0.5 + 0.35 * k) * (1 + f / 900))
        x += np.sin(2 * np.pi * fk * t + rng.uniform(0, 6)) * g
    x = S.lp(x, 1800 + 3000 * vel)  # the felt
    thud = S.lp(S.pink(0.05), 600) * S.env(0.05, 0.001, 0.012) * 0.15
    x *= np.minimum(1, t / 0.004) * np.minimum(1, (d - t) / 0.8)
    return S.add(x, thud)


def lobby():
    """Calm, spacious ambient piano over warm pads: a quiet place to rest between runs. Original."""
    bpm = 66
    beat = 60 / bpm
    bar = beat * 4
    bars = 20
    total = bar * bars
    tr = Track(total, tail=8)
    # Fmaj7 - Am7 - Dm9 - Bbmaj7(#11) ... a gentle, slightly wistful loop; last 4 bars resolve via Gsus-C
    prog = [("F2", ["A3", "C4", "E4"]), ("A2", ["G3", "C4", "E4"]), ("D2", ["F3", "A3", "E4"]), ("Bb1", ["F3", "A3", "D4"]),
            ("F2", ["A3", "C4", "E4"]), ("A2", ["G3", "C4", "E4"]), ("D2", ["F3", "A3", "E4"]), ("Bb1", ["D3", "F3", "A3"]),
            ("G2", ["F3", "A3", "D4"]), ("C3", ["E3", "G3", "D4"])]
    order = [0, 1, 2, 3, 4, 5, 6, 7, 0, 1, 2, 3, 4, 5, 6, 7, 2, 3, 8, 9]
    # an original, sparse right-hand melody: (beat offset in its bar, note); None = no melody that bar
    phrases = {
        4: [(0, "C5"), (1.5, "E5"), (3, "G5")], 5: [(0, "E5"), (2, "C5")], 6: [(0, "D5"), (1, "F5"), (2.5, "A5")], 7: [(0, "F5"), (2, "D5")],
        8: [(0, "A5"), (2, "G5"), (3, "E5")], 9: [(0, "C5"), (3, "E5")], 10: [(0, "F5"), (1.5, "E5"), (2.5, "D5")], 11: [(0, "C5")],
        12: [(0, "E5"), (1, "G5"), (2, "C6")], 13: [(0.5, "B5"), (2, "G5")], 14: [(0, "A5"), (2, "F5")], 15: [(0, "D5"), (2.5, "C5")],
        16: [(0, "A4"), (2, "C5")], 17: [(0, "D5")], 18: [(0, "C5"), (2, "D5")], 19: [(0, "E5")],
    }
    for b, ci in enumerate(order):
        root, upper = prog[ci]
        t0 = b * bar
        # left hand: low root, then the chord rolled gently upward
        tr.add(t0 + rng.normal(0, 0.006), piano(midi(nm(root)), 6.0, 0.45), 0.30, pan=-0.15)
        for k, n_ in enumerate(upper):
            at = t0 + beat * (1 + k * 0.5) + rng.normal(0, 0.01)
            tr.add(at, piano(midi(nm(n_)), 5.0, 0.3 + 0.05 * k), 0.16, pan=-0.05 + 0.1 * k)
        if b % 2 == 1:  # a soft echo of the top note on the off-bar
            tr.add(t0 + beat * 3.5, piano(midi(nm(upper[-1])) * 2, 3.5, 0.25), 0.07, pan=0.3)
        for off, n_ in phrases.get(b, []):
            tr.add(t0 + off * beat + rng.normal(0, 0.01), piano(midi(nm(n_)), 5.0, 0.55), 0.22, pan=0.15)
        # warm, slow-swelling pad under everything
        tr.add(t0, pad([midi(nm(x)) for x in upper], bar * 1.02, cutoff=700, attack=2.2, release=2.5, detune=0.003), 0.07, pan=0.0)
    # soft sub warmth on the root, and a very quiet air bed
    t = S.tt(total + 3)
    bed = S.lp(S.pink(total + 3), 1200) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 17))
    tr.add(0, seamless(bed, total, 3), 0.02, pan=0.4)
    tr.reverb(3.2, 0.42, tone=6500, pre=0.03)
    return master(tr.loop(), rms_target=-22, balance="music_lobby")


def seamless(x, total, xf):
    """x is total+xf long: equal-power crossfade its overhang into the start, so it loops cleanly."""
    T, X = S.n(total), S.n(xf)
    y = x[:T].copy()
    k = np.linspace(0, np.pi / 2, X)
    y[:X] = x[:X] * np.sin(k) + x[T:T + X] * np.cos(k)
    return y


# ------------------------------------------------------------------ CRYPT: "Ashen Vault"
def crypt():
    bpm = 48
    beat = 60 / bpm
    bar = beat * 4  # 5 s
    bars = 16
    total = bar * bars  # 80 s
    tr = Track(total, tail=8)
    # D minor with phrygian Eb and a harmonic-minor A for dread
    prog = [("D3", "A3", "F4"), ("Eb3", "Bb3", "G4"), ("D3", "A3", "F4"), ("C#3", "A3", "E4"),
            ("Bb2", "F3", "D4"), ("Eb3", "Bb3", "G4"), ("G2", "D3", "Bb3"), ("A2", "C#3", "E3")]
    # the drone: D1 + A1, a slow filter breathing in and out
    XF = 3.0  # continuous layers render XF longer and crossfade across the loop point
    t = S.tt(total + XF)
    drone = (signal.sawtooth(2 * np.pi * midi(nm("D1")) * t) + 0.7 * signal.sawtooth(2 * np.pi * midi(nm("A1")) * t + 1)
             + 0.5 * np.sin(2 * np.pi * midi(nm("D2")) * 1.003 * t))
    drone = S.swept_lp(drone, 220 + 160 * (0.5 + 0.5 * np.sin(2 * np.pi * t / bar / 2)))
    tr.add(0, seamless(drone, total, XF), 0.06, pan=0)
    for b in range(bars):
        chord = [midi(nm(x)) for x in prog[b % 8]]
        t0 = b * bar
        # ghostly choir chords (rest for the first 2 bars, thinner on odd bars)
        if b >= 2:
            tr.add(t0, choir(chord if b % 2 == 0 else chord[:2], bar * 1.0, vowel=(500, 900, 2500) if b % 4 < 2 else (400, 1600, 2600)),
                   0.30, pan=-0.2 if b % 2 else 0.2)
        # cold low pad
        tr.add(t0, pad([c / 2 for c in chord[:2]], bar, cutoff=900, attack=2.0, release=2.5, detune=0.004), 0.10, pan=0)
        # a distant bell tolls every 2 bars
        if b % 2 == 0:
            tr.add(t0 + 0.05, S.lp(bell(midi(nm("D4")) if b % 4 == 0 else midi(nm("A3")), 9.5, 3.0, 0.8), 7000), 0.20, pan=-0.6)
        # a heartbeat-slow low drum in the second half
        if b >= 8:
            for k, g in ((0, 0.22), (beat * 0.45, 0.14)):
                tr.add(t0 + k, S.lp(frame_drum(True), 300), g, pan=0)
    # music-box motif, sparse and detuned a hair, second half only
    motif = [("D5", 0), ("F5", 1), ("A5", 2), ("G#5", 3.5), ("F5", 5), ("E5", 6), ("D5", 8), ("Eb5", 11)]
    for start in (8 * bar, 12 * bar):
        for note, bt in motif:
            tr.add(start + bt * beat, music_box(midi(nm(note)) * 0.997, 3.0), 0.12, pan=0.55)
    # wind: slow filtered noise gusts
    wind = S.swept_bp(S.pink(total + XF), 900 + 600 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 13.0)) + 200 * np.sin(2 * np.pi * t / 7.3), 1.5)
    wind *= 0.5 + 0.5 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 11.0))
    tr.add(0, seamless(wind, total, XF), 0.35, pan=0.3)
    # dripping water: resonant drops at random, panned around
    for _ in range(int(total / 3.5)):
        at = rng.uniform(0, total - 1)
        f = rng.uniform(1400, 2600)
        drop = S.osc(S.line(0.12, f * 0.7, f)) * S.env(0.12, 0.001, 0.03)
        tr.add(at, drop, rng.uniform(0.05, 0.10), pan=rng.uniform(-0.8, 0.8))
    tr.reverb(4.5, 0.45, tone=8000, pre=0.04)
    return master(tr.loop(), rms_target=-22, balance="music_crypt")


TRACKS = {"lobby": ("Music_Lobby_StillHours", lobby), "crypt": ("Music_Crypt_AshenVault", crypt)}


def write(name, st):
    os.makedirs(OUT, exist_ok=True)
    wav = os.path.join(OUT, name + ".wav")
    pcm = (np.clip(st, -1, 1) * 32767).astype("<i2")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    flac = os.path.join(OUT, name + ".flac")  # lossless: no encoder gap, so the loop stays seamless
    ff = "/opt/homebrew/bin/ffmpeg"
    if os.path.exists(ff):
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", wav, "-c:a", "flac", flac], check=True)
    bands = S.band_db(st.mean(axis=1))
    print(f"{name:26s} {len(st)/SR:6.1f}s  peak {20*np.log10(np.max(np.abs(st))):5.1f}  rms {20*np.log10(np.sqrt(np.mean(st**2))):5.1f} | "
          + " ".join(f"{b:6.1f}" for b in bands) + "   (<250 / 250-1k / 1-4k / >4k dB)")


if __name__ == "__main__":
    for key in sys.argv[1:] or TRACKS:
        name, fn = TRACKS[key]
        write(name, fn())
