#!/usr/bin/env python3
"""
Kavasha Reborn - the scene score: five long, seamless, slowly evolving loops.

Written for PLAYING, not for a trailer: mild, spacious and mysterious, so the
player can think. Each mood is a small ensemble in a large, dark hall:

  ambience : desert wind (or river water) - filtered noise that slowly breathes
  drone    : tanpura (Karplus-Strong string with a soft buzzing bridge)
  low      : contrabass / cello notes that swell in and out
  pad      : warm pad, choir or strings, held chords with slow volume swells
  melody   : sparse bansuri / shakuhachi / pan-flute phrases with long silences
  plucks   : rare high koto / harp / celesta notes far away in the reverb
  perc     : (fury only) slow, distant taiko

Instruments: General MIDI soundfont FluidR3_GM via fluidsynth.
Needs:  apt-get install fluidsynth fluid-soundfont-gm ;  pip install pretty_midi numpy scipy
Run:    python3 gen_music.py   ->  audio/<mood>.mp3   (lament, suspense, fury, veil, river)
"""
import os, subprocess, random, wave
import numpy as np, pretty_midi as pm
from scipy.signal import lfilter, butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.join(HERE, "audio"); os.makedirs(AUD, exist_ok=True)
SF2 = next(p for p in ["/usr/share/sounds/sf2/FluidR3_GM.sf2", "/usr/share/soundfonts/FluidR3_GM.sf2"] if os.path.exists(p))
SR = 44100
T = 64.0                    # loop length (s)
TAIL = 8.0                  # rendered beyond the loop, folded back in for a seamless loop
SA = 50                     # D3, the tonic
RAGA = {"bhairav": [0, 1, 4, 5, 7, 8, 11], "yaman": [0, 2, 4, 6, 7, 9, 11],
        "todi": [0, 1, 3, 6, 7, 8, 11], "marwa": [0, 1, 4, 6, 7, 9, 11]}
GM = {"flute": 73, "pan": 75, "shaku": 77, "sitar": 104, "koto": 107, "kalimba": 108, "celesta": 8,
      "harp": 46, "strings": 48, "slowstr": 49, "cello": 42, "contrabass": 43, "tremolo": 44,
      "choir": 52, "voice": 53, "warmpad": 89, "choirpad": 91, "halopad": 94, "taiko": 116, "bells": 14}
rng = np.random.default_rng(11)

def note_of(raga, deg, octave=1):
    sc = RAGA[raga]; o, d = divmod(deg, len(sc)); return SA + 12 * (octave + o) + sc[d]
def hz(m): return 440 * 2 ** ((m - 69) / 12)

# ---------------- tanpura ----------------
def ks_string(freq, dur, decay=0.9978, bright=0.5, seed=0):
    r = np.random.default_rng(seed); n = int(dur * SR); N = int(SR / freq)
    buf = r.uniform(-1, 1, N)
    for _ in range(3): buf = 0.5 * (buf + np.roll(buf, 1))
    out = np.empty(n); idx = 0
    for i in range(n):
        a = buf[idx]; b = buf[(idx + 1) % N]; v = decay * (bright * a + (1 - bright) * b)
        buf[idx] = 0.997 * v + 0.003 * np.tanh(5 * v); out[i] = a; idx = (idx + 1) % N
    att = int(0.006 * SR); out[:att] *= np.linspace(0, 1, att)
    return out / (np.abs(out).max() + 1e-9)
_ks = {}
def tanpura(fifth=7, cycle=4.8):
    out = np.zeros(int((T + TAIL) * SR)); seq = [SA - 12 + fifth, SA, SA, SA - 12]; t, k = 0.0, 0
    while t < T + TAIL - 1:
        for j, m in enumerate(seq):
            key = (m, k % 4 * 4 + j)
            if key not in _ks: _ks[key] = ks_string(hz(m), 5.5, seed=key[1])
            s = _ks[key]; i = int((t + j * cycle / 4) * SR); n = min(len(s), len(out) - i)
            if n > 0: out[i:i + n] += s[:n]
        t += cycle; k += 1
    return out

# ---------------- ambience ----------------
def breathing(n, period=11.0, lo=0.35, hi=1.0, seed=0):
    r = np.random.default_rng(seed); t = np.arange(n) / SR
    m = 0.5 + 0.3 * np.sin(2 * np.pi * t / period + r.uniform(0, 6)) + 0.2 * np.sin(2 * np.pi * t / (period * 2.7) + r.uniform(0, 6))
    return lo + (hi - lo) * np.clip(m, 0, 1)
def wind(seed=1, centre=380):
    n = int((T + TAIL) * SR); r = np.random.default_rng(seed)
    x = r.standard_normal(n); out = np.zeros(n); blk = 4096; zi = None
    sweep = breathing(n, 13.0, 0.5, 1.6, seed)
    for i in range(0, n, blk):                       # a band-pass whose centre slowly wanders
        c = centre * sweep[i]; sos = butter(2, [c * 0.55, c * 1.8], btype="band", fs=SR, output="sos")
        if zi is None: zi = np.zeros((sos.shape[0], 2))
        out[i:i + blk], zi = sosfilt(sos, x[i:i + blk], zi=zi)
    return out * breathing(n, 9.0, 0.25, 1.0, seed + 3)
def water(seed=2):
    n = int((T + TAIL) * SR); r = np.random.default_rng(seed)
    x = sosfilt(butter(2, [450, 2400], btype="band", fs=SR, output="sos"), r.standard_normal(n))
    flutter = 0.55 + 0.45 * np.abs(sosfilt(butter(2, 9, fs=SR, output="sos"), r.standard_normal(n))) * 6
    out = x * np.clip(flutter, 0, 1.4) * 0.6
    t = np.arange(int(0.25 * SR)) / SR                     # a few soft droplets
    for _ in range(int(T * 0.7)):
        f = r.uniform(900, 1700); d = np.sin(2 * np.pi * f * t * (1 + 0.5 * np.exp(-t * 40))) * np.exp(-t * 26) * 0.25
        i = int(r.uniform(0, T) * SR); out[i:i + len(d)] += d[:n - i]
    return out

# ---------------- MIDI layers ----------------
def new_layer(name, drum=False):
    m = pm.PrettyMIDI(initial_tempo=60); inst = pm.Instrument(program=0 if drum else GM[name], is_drum=drum, name=name)
    m.instruments.append(inst); return m, inst
def add(i, pitch, t, d, vel=70):
    if t < T + TAIL - 0.5: i.notes.append(pm.Note(velocity=int(np.clip(vel, 1, 127)), pitch=int(pitch), start=t, end=min(t + d, T + TAIL)))
def swell(i, t0, dur, lo=25, hi=110, step=0.2):
    """slow crescendo / decrescendo on expression (CC11)"""
    for k in range(int(dur / step) + 1):
        x = k * step / dur; v = lo + (hi - lo) * np.sin(np.pi * x) ** 1.6
        i.control_changes.append(pm.ControlChange(11, int(v), t0 + k * step))
def render(m, tag):
    p = os.path.join(AUD, "_" + tag); m.write(p + ".mid")
    subprocess.run(["fluidsynth", "-ni", "-g", "0.8", "-r", str(SR), "-F", p + ".wav", SF2, p + ".mid"], check=True, capture_output=True)
    w = wave.open(p + ".wav"); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    a = a.reshape(-1, w.getnchannels()); os.remove(p + ".wav"); os.remove(p + ".mid")
    n = int((T + TAIL) * SR); out = np.zeros((n, 2)); k = min(n, len(a)); out[:k] = a[:k]; return out

def chords(raga, prog, name, every=16.0, octave=0, lo=20, hi=95, vel=62):
    m, i = new_layer(name); t = 0.0; k = 0
    while t < T + TAIL:
        for deg in prog[k % len(prog)]: add(i, note_of(raga, deg, octave), t, every + 1.5, vel)
        swell(i, t, every + 1.5, lo, hi); t += every; k += 1
    return m
def low_notes(raga, degs, name="contrabass", every=16.0, vel=70):
    m, i = new_layer(name); t = 2.0; k = 0
    while t < T + TAIL:
        add(i, note_of(raga, degs[k % len(degs)], -1), t, every - 2, vel); swell(i, t, every - 2, 0, 100); t += every; k += 1
    return m
def phrases(raga, name, motifs, start=6.0, rest=(6, 11), lens=(1.3, 3.4), octave=1, vel=(52, 72), seed=3):
    """sparse melody: a short phrase, then a long silence"""
    m, i = new_layer(name); r = random.Random(seed); t = start
    while t < T + TAIL - 4:
        ph = r.choice(motifs)
        for k, deg in enumerate(ph):
            d = r.uniform(*lens) * (1.7 if k == len(ph) - 1 else 1)
            if k and r.random() < 0.3:                       # kan swar: a grace note from above
                add(i, note_of(raga, deg + 1, octave), t, 0.1, r.randint(*vel) - 14); t += 0.09
            add(i, note_of(raga, deg, octave), t, d * 0.96, r.randint(*vel)); t += d
        t += r.uniform(*rest)
    return m
def plucks(raga, name, degs, every=(4, 9), octave=2, vel=(34, 52), seed=5):
    m, i = new_layer(name); r = random.Random(seed); t = r.uniform(2, 5)
    while t < T + TAIL - 2:
        add(i, note_of(raga, r.choice(degs), octave), t, 3.0, r.randint(*vel))
        if r.random() < 0.35: add(i, note_of(raga, r.choice(degs), octave), t + r.choice([0.38, 0.55]), 2.5, r.randint(*vel) - 8)
        t += r.uniform(*every)
    return m
def taiko(pattern, step=0.75, vel=(58, 84), seed=7):
    m, i = new_layer("taiko", drum=True); r = random.Random(seed); t = 0.0; k = 0
    while t < T + TAIL:
        if pattern[k % len(pattern)]: add(i, 50 if pattern[k % len(pattern)] == 2 else 47, t, 0.4, r.randint(*vel))
        t += step; k += 1
    i.program = 0
    return m

# ---------------- mixing ----------------
def reverb(st, dec=4.6, pre=0.035, seed=0):
    r = np.random.default_rng(seed); L = int(dec * SR); out = np.zeros((st.shape[0] + L, 2))
    for c in range(2):
        ir = r.standard_normal(L) * np.exp(-np.arange(L) / (SR * dec / 6.9))
        ir = sosfilt(butter(2, 5200, fs=SR, output="sos"), ir)          # dark hall
        ir = np.concatenate([np.zeros(int(pre * SR)), ir])[:L]; ir /= np.sqrt((ir ** 2).sum())
        n = st.shape[0] + L; nf = 1 << (n - 1).bit_length()
        out[:, c] = np.fft.irfft(np.fft.rfft(st[:, c], nf) * np.fft.rfft(ir, nf), nf)[:n]
    return out
def st(mono, pan=0.0): return np.stack([mono * (1 - max(0, pan)), mono * (1 + min(0, pan))], 1)
def lvl(a, target): return a * (target / (np.sqrt((a ** 2).mean()) + 1e-9))

def piece(name, layers):
    """layers: list of (stereo array, rms target, reverb send 0..1)"""
    n = int((T + TAIL) * SR); dry = np.zeros((n, 2)); send = np.zeros((n, 2))
    for a, target, rv in layers:
        a = lvl(a[:n], target); dry[:len(a)] += a * (1 - 0.5 * rv); send[:len(a)] += a * rv
    wet = reverb(send, seed=hash(name) % 1000)[:n]
    mix = dry + wet * 0.9
    loopN = int(T * SR); fade = int(5.0 * SR)
    body = mix[:loopN].copy(); tail = mix[loopN:loopN + fade]
    w = np.linspace(0, 1, fade)[:, None]; body[:fade] = body[:fade] * w + tail * (1 - w)   # seamless loop
    body = sosfilt(butter(2, 30, btype="high", fs=SR, output="sos"), body, axis=0)
    body = sosfilt(butter(2, 8500, fs=SR, output="sos"), body, axis=0)          # soft top: no hiss on phone speakers
    body /= np.abs(body).max() / 0.85
    raw = os.path.join(AUD, name + ".wav")
    ww = wave.open(raw, "wb"); ww.setnchannels(2); ww.setsampwidth(2); ww.setframerate(SR)
    ww.writeframes((body * 32767).astype(np.int16).tobytes()); ww.close()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-codec:a", "libmp3lame", "-b:a", "112k", "-ar", "44100",
                    os.path.join(AUD, name + ".mp3")], check=True)
    os.remove(raw); print(f"{name}: {T:.0f}s loop -> {os.path.getsize(os.path.join(AUD, name + '.mp3')) // 1024} KB")

# LAMENT (Bhairav): dawn after the casting-out. Bansuri over tanpura, warm pad, desert wind.
piece("lament", [
    (st(wind(1, 340)), 0.020, 0.2), (st(tanpura()), 0.030, 0.4),
    (render(low_notes("bhairav", [0, 0, 4, 0]), "lo"), 0.040, 0.5),
    (render(chords("bhairav", [[0, 4, 7], [1, 4, 7], [0, 4, 7], [-2, 1, 4]], "warmpad"), "pad"), 0.055, 0.6),
    (render(phrases("bhairav", "flute", [[0, 1, 2, 1, 0], [4, 5, 4, 2, 1], [2, 3, 4, 3, 2, 1, 0], [-1, 0, 1, 0], [7, 6, 5, 4, 2, 1]], seed=3), "mel"), 0.065, 0.75),
    (render(plucks("bhairav", "harp", [0, 1, 4, 5, 7], every=(6, 11)), "pl"), 0.022, 0.9)])

# SUSPENSE (Marwa): the held breath before a choice. Low strings swell, distant koto, stronger wind. No melody to follow.
piece("suspense", [
    (st(wind(4, 260)), 0.026, 0.25), (st(tanpura(fifth=9)), 0.018, 0.4),
    (render(low_notes("marwa", [0, 1, 0, -1], "cello", every=12.0), "lo"), 0.050, 0.5),
    (render(chords("marwa", [[0, 3], [1, 3], [0, 5], [1, 4]], "slowstr", every=12.0, lo=10, hi=90), "pad"), 0.050, 0.6),
    (render(plucks("marwa", "koto", [5, 6, 7, 8, 9], every=(4, 8), octave=1, seed=9), "pl"), 0.030, 0.9),
    (render(phrases("marwa", "shaku", [[6, 5], [8, 7, 6], [5, 4, 3]], start=14, rest=(12, 18), lens=(2.2, 4.0), octave=0, vel=(45, 60), seed=4), "mel"), 0.040, 0.8)])

# FURY (Bhairav, low): rising anger and armies, but still music to think in. Slow distant taiko, tremolo strings, sitar.
piece("fury", [
    (st(wind(6, 220)), 0.022, 0.2), (st(tanpura()), 0.020, 0.4),
    (render(taiko([2, 0, 1, 0, 0, 1, 0, 0], step=0.6), "pc"), 0.060, 0.45),
    (render(chords("bhairav", [[0, 4], [1, 4], [0, 5], [-2, 1]], "tremolo", every=9.6, octave=-1, lo=20, hi=105), "pad"), 0.060, 0.5),
    (render(phrases("bhairav", "sitar", [[0, 2, 3, 4, 3, 2], [4, 5, 4, 3, 1, 0], [7, 5, 4, 2, 1]], start=4, rest=(5, 9), lens=(0.45, 1.1), octave=0, vel=(60, 82), seed=8), "mel"), 0.060, 0.6),
    (render(low_notes("bhairav", [0, 1, 0, -2], every=9.6, vel=80), "lo"), 0.050, 0.4)])

# VEIL (Todi): the hidden, the performed, the uncertain. Choir pad, pan flute that never resolves, rare celesta.
piece("veil", [
    (st(wind(8, 420)), 0.016, 0.3), (st(tanpura(fifth=6)), 0.020, 0.4),
    (render(chords("todi", [[0, 2, 4], [1, 3, 5], [0, 2, 5], [-1, 1, 3]], "choirpad"), "pad"), 0.060, 0.6),
    (render(phrases("todi", "pan", [[1, 2, 1, 0], [4, 3, 2, 1], [2, 3, 4, 3, 1], [6, 5, 4, 2, 1]], start=5, rest=(8, 13), vel=(44, 62), seed=4), "mel"), 0.055, 0.8),
    (render(plucks("todi", "celesta", [1, 3, 4, 6], every=(7, 13), seed=12), "pl"), 0.020, 0.95)])

# RIVER (Yaman): water, light, the hymn. Gentle harp, halo pad, flute that rises, river ambience.
def river_harp():
    m, i = new_layer("harp"); arp = [0, 2, 4, 7, 9, 7, 4, 2]; t = 0.0; k = 0
    while t < T + TAIL:
        add(i, note_of("yaman", arp[k % 8], 0 if (k // 16) % 2 == 0 else 1), t, 2.2, 40 + 10 * (k % 8 == 0)); t += 0.6; k += 1
    return m
piece("river", [
    (st(water(2)), 0.016, 0.3), (st(tanpura()), 0.022, 0.4),
    (render(river_harp(), "pl"), 0.040, 0.6),
    (render(chords("yaman", [[0, 4, 7], [2, 4, 9], [0, 4, 7], [-3, 0, 4]], "halopad"), "pad"), 0.050, 0.6),
    (render(phrases("yaman", "flute", [[2, 3, 4, 5, 4, 2], [4, 5, 6, 7, 6, 4], [7, 6, 5, 4, 2, 1, 0], [0, 2, 4, 6, 7]], start=7, rest=(6, 10), lens=(1.0, 2.6), vel=(52, 72), seed=6), "mel"), 0.060, 0.75)])
