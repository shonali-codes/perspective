#!/usr/bin/env python3
"""
Kavasha Reborn - scene score (five seamless loops), real sampled instruments.

  tanpura  : plucked-string drone (Karplus-Strong, Sa-Pa / Sa-Ma), synthesised here
  melody   : raga phrases rendered with the General MIDI soundfont (FluidR3_GM):
             bansuri-like flute, sitar, shehnai, strings, choir, harp, taiko
  mix      : hall reverb, loop tail cross-faded into the head (seamless loop)

Needs:  apt-get install fluidsynth fluid-soundfont-gm   and   pip install pretty_midi numpy
Run:    python3 gen_music.py   ->  audio/<mood>.mp3   (lament, suspense, fury, veil, river)
"""
import os, subprocess, random, wave
import numpy as np, pretty_midi as pm

HERE = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.join(HERE, "audio"); os.makedirs(AUD, exist_ok=True)
SF2 = next(p for p in ["/usr/share/sounds/sf2/FluidR3_GM.sf2", "/usr/share/soundfonts/FluidR3_GM.sf2"] if os.path.exists(p))
SR = 44100
SA = 50  # D3 - the tonic
RAGA = {"bhairav": [0, 1, 4, 5, 7, 8, 11], "yaman": [0, 2, 4, 6, 7, 9, 11], "todi": [0, 1, 3, 6, 7, 8, 11]}
GM = {"flute": 73, "pan": 75, "shaku": 77, "sitar": 104, "shehnai": 111, "strings": 49, "cello": 42,
      "contrabass": 43, "tremolo": 44, "harp": 46, "choir": 52, "pad": 89, "taiko": 116, "tom": 117, "timpani": 47}

def note_of(raga, deg, octave=1):
    sc = RAGA[raga]; o, d = divmod(deg, len(sc)); return SA + 12 * (octave + o) + sc[d]

# ---------------- tanpura (Karplus-Strong with a buzzing bridge) ----------------
def ks_string(freq, dur, decay=0.9978, bright=0.5, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR); N = int(SR / freq)
    buf = rng.uniform(-1, 1, N)
    for _ in range(3): buf = 0.5 * (buf + np.roll(buf, 1))   # soften the pluck: low-passed excitation
    out = np.empty(n); idx = 0
    for i in range(n):
        a = buf[idx]; b = buf[(idx + 1) % N]
        v = decay * (bright * a + (1 - bright) * b)
        buf[idx] = 0.997 * v + 0.003 * np.tanh(5 * v)   # gentle jawari-like buzz, no energy gain
        out[i] = a; idx = (idx + 1) % N
    att = int(0.006 * SR); out[:att] *= np.linspace(0, 1, att)  # no click on the attack
    return out / (np.abs(out).max() + 1e-9)
_ks_cache = {}
def ks(freq, dur, seed):
    key = (round(freq, 2), dur, seed)
    if key not in _ks_cache: _ks_cache[key] = ks_string(freq, dur, seed=seed)
    return _ks_cache[key]
def tanpura(T, fifth=7, cycle=4.4, amp=0.22):
    out = np.zeros(int((T + 6) * SR)); f = lambda m: 440 * 2 ** ((m - 69) / 12)
    seq = [SA - 12 + fifth, SA, SA, SA - 12]           # Pa(low) Sa Sa Sa(low) - the classic pattern
    t, k = 0.0, 0
    while t < T + 1:
        for j, m in enumerate(seq):
            s = ks(f(m), 5.0, seed=(k * 4 + j) % 8) * amp
            i = int((t + j * cycle / 4) * SR); out[i:i + len(s)] += s[:len(out) - i]
        t += cycle; k += 1
    return out

# ---------------- MIDI melody -> fluidsynth ----------------
def render_midi(midi, path):
    midi.write(path + ".mid")
    subprocess.run(["fluidsynth", "-ni", "-g", "0.9", "-r", str(SR), "-F", path + ".wav", SF2, path + ".mid"],
                   check=True, capture_output=True)
    w = wave.open(path + ".wav"); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    a = a.reshape(-1, w.getnchannels()); os.remove(path + ".wav"); os.remove(path + ".mid")
    return a
def inst(midi, name, drum=False):
    i = pm.Instrument(program=0 if drum else GM[name], is_drum=drum, name=name); midi.instruments.append(i); return i
def add(i, pitch, t, d, vel=70):
    i.notes.append(pm.Note(velocity=int(max(1, min(127, vel))), pitch=int(pitch), start=t, end=t + d))

def alap(i, raga, T, start=1.5, octave=1, rest=(1.5, 3.5), lens=(1.2, 3.2), vel=(55, 80), seed=1, motifs=None, span=(0, 8)):
    """slow, ornamented phrases that rise and fall back to Sa"""
    r = random.Random(seed); t = start
    while t < T - 3:
        phrase = r.choice(motifs) if motifs else [r.randint(*span) for _ in range(r.randint(3, 6))] + [0]
        for k, deg in enumerate(phrase):
            d = r.uniform(*lens) * (1.6 if k == len(phrase) - 1 else 1)
            if r.random() < 0.35 and k:                     # grace note (kan swar) from above
                add(i, note_of(raga, deg + 1, octave), t, 0.09, r.randint(*vel) - 15); t += 0.08
            add(i, note_of(raga, deg, octave), t, d * 0.97, r.randint(*vel)); t += d
            if t > T - 3: break
        t += r.uniform(*rest)
def pad(i, raga, T, chord_degs, every=8.0, octave=0, vel=42):
    t = 0.0
    while t < T:
        for deg in chord_degs: add(i, note_of(raga, deg, octave), t, every + 0.5, vel)
        t += every

# ---------------- mixing ----------------
rng = np.random.default_rng(7)
def reverb(st, dec=2.6, mix=0.32):
    L = int(dec * SR); out = np.zeros((st.shape[0] + L, 2))
    for c in range(2):
        ir = rng.standard_normal(L) * np.exp(-np.arange(L) / (SR * dec / 6.9))
        k = 9; ir = np.convolve(ir, np.ones(k) / k, "same"); ir /= np.sqrt((ir ** 2).sum())
        n = st.shape[0] + L; nf = 1 << (n - 1).bit_length()
        wet = np.fft.irfft(np.fft.rfft(st[:, c], nf) * np.fft.rfft(ir, nf), nf)[:n]
        out[:, c] = wet * mix * 0.5; out[:st.shape[0], c] += st[:, c] * (1 - mix)
    return out
def to_st(mono, pan=0.0):
    return np.stack([mono * (1 - max(0, pan)), mono * (1 + min(0, pan))], 1)
def finish(name, T, layers):
    n = int((T + 6) * SR); mix = np.zeros((n, 2))
    targets = [0.040, 0.120]                              # tanpura sits under, melody leads
    for a, tr in zip(layers, targets):
        a = a * (tr / (np.sqrt((a ** 2).mean()) + 1e-9)); m = min(n, a.shape[0]); mix[:m] += a[:m]
    mix = reverb(mix)
    loopN = int(T * SR); fade = int(3.0 * SR)
    body = mix[:loopN].copy(); tail = mix[loopN:loopN + fade]
    w = np.linspace(0, 1, fade)[:, None]                 # tail cross-fades into the head -> seamless loop
    body[:fade] = body[:fade] * w + tail[:fade] * (1 - w)
    body /= np.abs(body).max() / 0.85
    raw = os.path.join(AUD, name + ".wav")
    ww = wave.open(raw, "wb"); ww.setnchannels(2); ww.setsampwidth(2); ww.setframerate(SR)
    ww.writeframes((body * 32767).astype(np.int16).tobytes()); ww.close()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-codec:a", "libmp3lame", "-b:a", "112k", "-ar", "44100",
                    os.path.join(AUD, name + ".mp3")], check=True)
    os.remove(raw); print(f"{name}: {T}s -> {os.path.getsize(os.path.join(AUD, name + '.mp3')) // 1024} KB")

def piece(name, T, raga, build, fifth=7, tan_amp=0.22):
    midi = pm.PrettyMIDI(initial_tempo=60); build(midi)
    mel = render_midi(midi, os.path.join(AUD, "_" + name))
    finish(name, T, [to_st(tanpura(T, fifth=fifth, amp=tan_amp)), mel])

# LAMENT - Bhairav at dawn: bansuri alap over tanpura, a breath of slow strings
def lament(m):
    alap(inst(m, "flute"), "bhairav", 40, start=2.0, octave=1, lens=(1.4, 3.0), seed=3,
         motifs=[[0, 1, 2, 1, 0], [4, 5, 4, 2, 1, 0], [2, 3, 4, 3, 2, 1, 0], [-1, 0, 1, 2, 1, 0], [4, 6, 7, 6, 5, 4, 2, 1, 0]])
    pad(inst(m, "strings"), "bhairav", 40, [0, 4, 7], every=10, octave=0, vel=34)
piece("lament", 40, "bhairav", lament)

# SUSPENSE - held breath: low cello/contrabass, sparse high sitar, slow taiko heartbeat
def suspense(m):
    c = inst(m, "contrabass"); [add(c, SA - 12, t, 7.6, 50) for t in np.arange(0, 32, 8)]
    vc = inst(m, "cello"); [add(vc, note_of("bhairav", d, 0), t, 3.8, 40) for t, d in zip(np.arange(2, 32, 4), [1, 0, 1, -1, 1, 0, 2, 1])]
    s = inst(m, "sitar"); r = random.Random(5)
    for t in np.arange(3, 30, 3.2):
        if r.random() < 0.7: add(s, note_of("bhairav", r.choice([6, 7, 8, 9]), 1), t + r.uniform(0, .6), 1.8, r.randint(38, 55))
    d = inst(m, "taiko"); [add(d, 50, t, .4, 52) or add(d, 50, t + .32, .3, 36) for t in np.arange(0, 32, 2.0)]
piece("suspense", 32, "bhairav", suspense, tan_amp=0.16)

# FURY - Bhairav in a low register: driving sitar ostinato, taiko and toms, tremolo strings
def fury(m):
    s = inst(m, "sitar"); pat = [0, 2, 3, 4, 3, 2, 4, 5, 4, 3, 2, 1]; t = 0.0; k = 0
    while t < 28: add(s, note_of("bhairav", pat[k % len(pat)], 0), t, .26, 78 + (12 if k % 4 == 0 else 0)); t += .3; k += 1
    tr = inst(m, "tremolo"); pad(tr, "bhairav", 28, [0, 4], every=4, octave=-1, vel=48)
    tk = inst(m, "taiko"); tm = inst(m, "tom")
    for i, t in enumerate(np.arange(0, 28, .6)):
        add(tk, 50, t, .3, 92 if i % 4 == 0 else 66)
        if i % 2: add(tm, 45 + (i % 3) * 3, t + .3, .2, 55)
    sh = inst(m, "shehnai"); alap(sh, "bhairav", 28, start=4.8, octave=1, lens=(.6, 1.4), rest=(1.8, 3), seed=9,
                                  motifs=[[4, 5, 4, 2, 1, 0], [7, 6, 5, 4, 3, 2], [2, 4, 5, 4, 2]], vel=(60, 78))
piece("fury", 28, "bhairav", fury, tan_amp=0.18)

# VEIL - Todi: choir pad, a lone pan flute that never quite resolves
def veil(m):
    pad(inst(m, "choir"), "todi", 32, [0, 2, 4], every=8, octave=0, vel=40)
    alap(inst(m, "pan"), "todi", 32, start=3.0, octave=1, lens=(1.5, 3.2), rest=(2.5, 4.5), seed=4, vel=(42, 60),
         motifs=[[1, 2, 1, 0], [4, 3, 2, 1], [2, 3, 4, 3, 1], [6, 5, 4, 2, 1]])
piece("veil", 32, "todi", veil, fifth=6, tan_amp=0.15)

# RIVER - Yaman: flowing harp arpeggios, sitar and flute answering, warm pad - water, light
def river(m):
    hp = inst(m, "harp"); arp = [0, 2, 4, 7, 9, 7, 4, 2]; t = 0.0; k = 0
    while t < 36: add(hp, note_of("yaman", arp[k % 8], 0 if k % 16 < 8 else 1), t, .9, 52 + (k % 8 == 0) * 10); t += .375; k += 1
    pad(inst(m, "pad"), "yaman", 36, [0, 4, 7], every=9, octave=0, vel=36)
    alap(inst(m, "flute"), "yaman", 36, start=2.5, octave=1, lens=(.8, 2.0), rest=(1.5, 3), seed=6, vel=(55, 76),
         motifs=[[2, 3, 4, 5, 4, 2], [4, 5, 6, 7, 6, 4], [7, 6, 5, 4, 2, 1, 0], [0, 2, 4, 6, 7]])
    alap(inst(m, "sitar"), "yaman", 36, start=6.0, octave=1, lens=(.35, .8), rest=(3, 5), seed=8, vel=(45, 62),
         motifs=[[4, 5, 6, 7], [7, 6, 4, 2], [2, 4, 5, 4]])
piece("river", 36, "yaman", river, tan_amp=0.17)
