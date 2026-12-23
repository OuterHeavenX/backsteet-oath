#!/usr/bin/env python3
"""BACKSTREET OATH - procedural audio generator.

Synthesizes every music track and sound effect of the game from scratch
(no samples, no third-party material).  All melodies are original
compositions written for this project.

Requirements: Python 3, numpy, ffmpeg (libvorbis) on PATH or /usr/bin.

    python3 tools/audio/gen_audio.py               # build everything
    python3 tools/audio/gen_audio.py --only title,punch_light
    python3 tools/audio/gen_audio.py --music        # music only
    python3 tools/audio/gen_audio.py --sfx          # sfx only

Output:
    game/assets/audio/music/<id>.ogg   44.1 kHz stereo Vorbis q5
    game/assets/audio/sfx/<id>.ogg     44.1 kHz mono   Vorbis q5
    docs/assets/AUDIO_ASSETS.md        asset table + level report

Design notes
------------
* Music is written with a tiny step sequencer (16th-note grid).  The
  16th-note length is rounded to a whole number of samples so a loop of
  N bars is exactly N*16*step samples long.
* Seamless loops: notes are rendered into a buffer of loop body + tail,
  the tail is added back onto the start (wrap), and every effect after
  that (EQ, echo, room reverb, limiter) is applied circularly on the
  loop body (FFT convolution), so the last sample flows into the first.
* Everything is deterministic: random sources are seeded from asset ids.
"""
import argparse
import math
import os
import re
import shutil
import subprocess
import sys
import zlib

import numpy as np

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
MUSIC_DIR = os.path.join(ROOT, 'game', 'assets', 'audio', 'music')
SFX_DIR = os.path.join(ROOT, 'game', 'assets', 'audio', 'sfx')
DOC_PATH = os.path.join(ROOT, 'docs', 'assets', 'AUDIO_ASSETS.md')
FFMPEG = '/usr/bin/ffmpeg' if os.path.exists('/usr/bin/ffmpeg') else (shutil.which('ffmpeg') or 'ffmpeg')
OGG_QUALITY = 5
ORIGIN = 'procedurally synthesized by tools/audio/gen_audio.py, original, project-owned'


# ---------------------------------------------------------------------------
# small utils
# ---------------------------------------------------------------------------
def rng_for(name):
    return np.random.default_rng(zlib.crc32(name.encode('utf-8')))


def db(x):
    return 20.0 * math.log10(max(float(x), 1e-12))


def undb(d):
    return 10.0 ** (d / 20.0)


def secs(n):
    return np.arange(n) / SR


def fit(x, n):
    """Pad with zeros / truncate to length n."""
    if len(x) >= n:
        return x[:n]
    return np.concatenate([x, np.zeros(n - len(x))])


def mix_into(buf, pos, sig, gain=1.0):
    """Add sig into buf at sample pos (clipped to buffer)."""
    if pos >= len(buf) or len(sig) == 0:
        return
    if pos < 0:
        sig = sig[-pos:]
        pos = 0
    end = min(len(buf), pos + len(sig))
    buf[pos:end] += sig[:end - pos] * gain


def fade(x, fin=0.002, fout=0.005):
    x = x.copy()
    a = min(len(x), max(1, int(fin * SR)))
    b = min(len(x), max(1, int(fout * SR)))
    x[:a] *= np.linspace(0, 1, a)
    x[len(x) - b:] *= np.linspace(1, 0, b)
    return x


# ---------------------------------------------------------------------------
# FFT filters (zero phase).  Responses are functions freq->gain.
# ---------------------------------------------------------------------------
def r_lp(fc, order=2):
    return lambda f: 1.0 / np.sqrt(1.0 + (f / fc) ** (2 * order))


def r_hp(fc, order=2):
    return lambda f: 1.0 / np.sqrt(1.0 + (fc / np.maximum(f, 1e-3)) ** (2 * order))


def r_bp(lo, hi, order=2):
    a, b = r_hp(lo, order), r_lp(hi, order)
    return lambda f: a(f) * b(f)


def r_peak(fc, gain_db, width_oct=1.0):
    g = undb(gain_db)
    sig = max(width_oct, 0.05) / 2.0
    return lambda f: 1.0 + (g - 1.0) * np.exp(-0.5 * (np.log2(np.maximum(f, 1.0) / fc) / sig) ** 2)


def r_shelf_hi(fc, gain_db):
    g = undb(gain_db)
    return lambda f: 1.0 + (g - 1.0) / (1.0 + (fc / np.maximum(f, 1e-3)) ** 2)


def r_shelf_lo(fc, gain_db):
    g = undb(gain_db)
    return lambda f: 1.0 + (g - 1.0) / (1.0 + (f / fc) ** 2)


def _fast_len(n):
    p = 1
    while p < n:
        p *= 2
    return p


def filt(x, *resps, circular=False):
    """Zero-phase FFT filter. x: (n,) or (n,ch).  circular=True treats x as a loop."""
    if not resps or len(x) == 0:
        return x
    n = x.shape[0]
    N = n if circular else _fast_len(n + 8192)
    X = np.fft.rfft(x, n=N, axis=0)
    f = np.fft.rfftfreq(N, 1.0 / SR)
    g = np.ones_like(f)
    for r in resps:
        g = g * r(f)
    X *= g[:, None] if x.ndim == 2 else g
    return np.fft.irfft(X, n=N, axis=0)[:n]


def tv_filter(x, resp_at, frame=1024, hop=256):
    """Time-varying zero-phase filter via windowed overlap-add.
    resp_at(t_seconds, freqs) -> gain array."""
    n = len(x)
    win = np.hanning(frame + 1)[:-1]
    pad = frame
    xp = np.concatenate([np.zeros(pad), x, np.zeros(pad + frame)])
    out = np.zeros_like(xp)
    norm = np.zeros_like(xp)
    f = np.fft.rfftfreq(frame, 1.0 / SR)
    for s in range(0, len(xp) - frame, hop):
        tc = (s + frame / 2 - pad) / SR
        seg = xp[s:s + frame] * win
        X = np.fft.rfft(seg) * resp_at(max(tc, 0.0), f)
        out[s:s + frame] += np.fft.irfft(X, n=frame) * win
        norm[s:s + frame] += win * win
    norm[norm < 1e-6] = 1.0
    return (out / norm)[pad:pad + n]


def conv(x, ir, circular=False):
    """FFT convolution of mono x with mono ir."""
    n = len(x)
    if circular:
        if len(ir) > n:
            ir = ir[:n]
        return np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(ir, n=n), n=n)
    N = _fast_len(n + len(ir))
    return np.fft.irfft(np.fft.rfft(x, n=N) * np.fft.rfft(ir, n=N), n=N)[:n + len(ir) - 1]


# ---------------------------------------------------------------------------
# space: echo + room impulse responses
# ---------------------------------------------------------------------------
def echo_ir(delay_s, feedback=0.35, repeats=7, pingpong=True, lp=3200.0, hp=250.0):
    m = int(delay_s * SR * repeats) + 2
    irl = np.zeros(m)
    irr = np.zeros(m)
    for k in range(1, repeats + 1):
        g = feedback ** (k - 1)
        i = int(round(k * delay_s * SR))
        if i >= m:
            break
        if pingpong:
            (irl if k % 2 == 1 else irr)[i] += g
        else:
            irl[i] += g * 0.8
            irr[i] += g * 0.8
    irl = filt(irl, r_lp(lp, 1), r_hp(hp, 1))
    irr = filt(irr, r_lp(lp, 1), r_hp(hp, 1))
    return irl, irr


def room_ir(name, rt60=1.1, predelay=0.012, damp=5500.0, er=True):
    rng = rng_for('room:' + name)
    n = int((predelay + rt60 * 1.1) * SR)
    t = secs(n)
    irs = []
    for ch in range(2):
        nz = rng.standard_normal(n)
        lo = filt(nz, r_lp(damp, 1))
        hi = nz - lo
        tt = np.maximum(t - predelay, 0.0)
        env_lo = 10.0 ** (-3.0 * tt / rt60)
        env_hi = 10.0 ** (-3.0 * tt / (rt60 * 0.45))
        ir = lo * env_lo + 0.5 * hi * env_hi
        ir[t < predelay] = 0.0
        ramp = np.clip((t - predelay) / 0.006, 0, 1)
        ir *= ramp
        if er:
            for k in range(6):
                d = predelay * 0.4 + rng.uniform(0.004, 0.035)
                i = int(d * SR)
                if i < n:
                    ir[i] += rng.uniform(0.6, 1.4) * (0.7 ** k) * (1 if rng.random() > 0.5 else -1) * 3.0
        ir = filt(ir, r_hp(180, 1))
        ir /= math.sqrt(np.sum(ir ** 2)) + 1e-12
        irs.append(ir)
    return irs[0], irs[1]


# ---------------------------------------------------------------------------
# loudness (ITU-R BS.1770 K-weighting, implemented in the frequency domain)
# ---------------------------------------------------------------------------
def _kweight(N):
    f = np.fft.rfftfreq(N, 1.0 / SR)
    z1 = np.exp(-1j * 2 * np.pi * f / SR)
    z2 = z1 * z1
    f0, G, Q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    K = math.tan(math.pi * f0 / SR)
    Vh = 10 ** (G / 20.0)
    Vb = Vh ** 0.4996667741545416
    a0 = 1.0 + K / Q + K * K
    b0 = (Vh + Vb * K / Q + K * K) / a0
    b1 = 2.0 * (K * K - Vh) / a0
    b2 = (Vh - Vb * K / Q + K * K) / a0
    a1 = 2.0 * (K * K - 1.0) / a0
    a2 = (1.0 - K / Q + K * K) / a0
    h1 = (b0 + b1 * z1 + b2 * z2) / (1.0 + a1 * z1 + a2 * z2)
    f0, Q = 38.13547087602444, 0.5003270373238773
    K = math.tan(math.pi * f0 / SR)
    a0 = 1.0 + K / Q + K * K
    a1 = 2.0 * (K * K - 1.0) / a0
    a2 = (1.0 - K / Q + K * K) / a0
    h2 = (1.0 - 2.0 * z1 + z2) / (1.0 + a1 * z1 + a2 * z2)
    return h1 * h2


def _kfilter(x, circular):
    x2 = x if x.ndim == 2 else x[:, None]
    n = x2.shape[0]
    N = n if circular else _fast_len(n + 4096)
    X = np.fft.rfft(x2, n=N, axis=0) * _kweight(N)[:, None]
    return np.fft.irfft(X, n=N, axis=0)[:n if circular else n + 2048]


def _block_loudness(y, block=0.4, step=0.1):
    bl, st = int(block * SR), int(step * SR)
    if y.shape[0] < bl:
        y = np.concatenate([y, np.zeros((bl - y.shape[0], y.shape[1]))])
    p = np.cumsum(np.concatenate([np.zeros((1, y.shape[1])), y ** 2]), axis=0)
    starts = np.arange(0, y.shape[0] - bl + 1, st)
    ms = (p[starts + bl] - p[starts]) / bl
    return -0.691 + 10 * np.log10(np.sum(ms, axis=1) + 1e-20)


def lufs(x, circular=False):
    """Gated integrated loudness."""
    y = _kfilter(x, circular)
    if circular:   # let blocks wrap around the loop
        y = np.concatenate([y, y[:int(0.4 * SR)]])
    lk = _block_loudness(y)
    lk = lk[lk > -70]
    if len(lk) == 0:
        return -70.0
    rel = 10 * np.log10(np.mean(10 ** (lk / 10))) - 10
    lk = lk[lk > rel]
    return float(10 * np.log10(np.mean(10 ** (lk / 10))))


def lufs_momentary_max(x):
    y = _kfilter(x, False)
    return float(np.max(_block_loudness(y, 0.3, 0.02)))


# ---------------------------------------------------------------------------
# dynamics + mastering
# ---------------------------------------------------------------------------
def softclip(x, ceiling=0.84, knee=0.62):
    """Memoryless soft limiter: linear below knee*ceiling, tanh above, never exceeds ceiling."""
    k = knee * ceiling
    a = np.abs(x)
    over = a > k
    y = x.copy()
    y[over] = np.sign(x[over]) * (k + (ceiling - k) * np.tanh((a[over] - k) / (ceiling - k)))
    return y


def normalize_loudness(x, target, ceiling_db=-1.5, circular=False, momentary=False):
    c = undb(ceiling_db)
    g = 1.0
    meas = (lambda y: lufs_momentary_max(y)) if momentary else (lambda y: lufs(y, circular))
    for _ in range(6):
        y = softclip(x * g, c)
        L = meas(y)
        if abs(L - target) < 0.1:
            break
        g *= undb(target - L)
    return softclip(x * g, c)


def master_music(st, target=-16.0, circular=True):
    st = st - st.mean(axis=0, keepdims=True)
    st = filt(st, r_hp(24, 2), circular=circular)
    return normalize_loudness(st, target, -1.5, circular)


# ---------------------------------------------------------------------------
# ogg i/o
# ---------------------------------------------------------------------------
def _encode(path, x, quality):
    ch = 1 if x.ndim == 1 else x.shape[1]
    cmd = [FFMPEG, '-hide_banner', '-loglevel', 'error', '-y',
           '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', 'pipe:0',
           '-c:a', 'libvorbis', '-q:a', str(quality),
           '-fflags', '+bitexact', '-flags:a', '+bitexact', '-map_metadata', '-1',
           path]
    subprocess.run(cmd, input=np.ascontiguousarray(x, dtype='<f4').tobytes(), check=True)


def decode_ogg(path, channels):
    cmd = [FFMPEG, '-hide_banner', '-loglevel', 'error', '-i', path,
           '-f', 'f32le', '-ac', str(channels), '-ar', str(SR), 'pipe:1']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    y = np.frombuffer(raw, dtype='<f4').astype(np.float64)
    return y.reshape(-1, channels) if channels > 1 else y


def write_ogg(path, x, quality=OGG_QUALITY, max_peak_db=-1.0):
    """Encode, decode back, and re-encode quieter if lossy overshoot breaks the ceiling."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    ch = 1 if x.ndim == 1 else x.shape[1]
    for _ in range(5):
        _encode(path, x, quality)
        y = decode_ogg(path, ch)
        pk = float(np.max(np.abs(y))) if len(y) else 0.0
        if db(pk) <= max_peak_db - 0.05:
            return y
        x = x * undb(max_peak_db - 0.25 - db(pk))
    return y


# ---------------------------------------------------------------------------
# pitch helpers
# ---------------------------------------------------------------------------
_NB = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def midi_of(s):
    if isinstance(s, (int, float)):
        return float(s)
    m = re.match(r'^([A-Ga-g])([#b]*)(-?\d+)$', s)
    if not m:
        raise ValueError('bad note ' + s)
    pc = _NB[m.group(1).upper()] + m.group(2).count('#') - m.group(2).count('b')
    return 12 * (int(m.group(3)) + 1) + pc


def hz(m):
    return 440.0 * 2.0 ** ((midi_of(m) - 69) / 12.0)


# ---------------------------------------------------------------------------
# oscillators
# ---------------------------------------------------------------------------
def _phase(freq):
    dt = freq / SR
    ph = np.cumsum(dt) - dt[0]
    return ph, dt


def _blep(t, dt):
    out = np.zeros_like(t)
    m = t < dt
    x = t[m] / dt[m]
    out[m] = x + x - x * x - 1.0
    m = t > 1.0 - dt
    x = (t[m] - 1.0) / dt[m]
    out[m] = x * x + x + x + 1.0
    return out


def osc_saw(freq):
    ph, dt = _phase(freq)
    t = ph % 1.0
    return 2.0 * t - 1.0 - _blep(t, dt)


def osc_pulse(freq, duty=0.5):
    ph, dt = _phase(freq)
    t = ph % 1.0
    duty = np.broadcast_to(duty, t.shape)
    y = np.where(t < duty, 1.0, -1.0)
    y = y + _blep(t, dt) - _blep((t - duty) % 1.0, dt)
    return y - (2.0 * duty - 1.0)       # remove duty DC


def osc_tri(freq, quant=0):
    ph, _ = _phase(freq)
    t = ph % 1.0
    y = 1.0 - 4.0 * np.abs(t - 0.5)
    if quant:
        y = np.round((y + 1.0) * 0.5 * (quant - 1)) / (quant - 1) * 2.0 - 1.0
    return y


def osc_sine(freq):
    ph, _ = _phase(freq)
    return np.sin(2 * np.pi * ph)


_LFSR = {}


def lfsr_table(short=False):
    if short in _LFSR:
        return _LFSR[short]
    reg, out, tap = 1, [], 6 if short else 1
    n = 93 if short else 32767
    for _ in range(n):
        bit = (reg ^ (reg >> tap)) & 1
        reg = (reg >> 1) | (bit << 14)
        out.append(1.0 if reg & 1 else -1.0)
    _LFSR[short] = np.array(out)
    return _LFSR[short]


def osc_lfsr(n, rate, short=False, offset=0):
    """Chip-style noise: LFSR stepped at `rate` Hz (scalar or array)."""
    tab = lfsr_table(short)
    rate = np.broadcast_to(np.asarray(rate, dtype=float), (n,))
    idx = (np.floor(np.cumsum(rate / SR)).astype(np.int64) + offset) % len(tab)
    return tab[idx]


# ---------------------------------------------------------------------------
# envelopes
# ---------------------------------------------------------------------------
def adsr(n_gate, a=0.005, d=0.1, s=0.7, r=0.08):
    a = max(a, 0.0005)
    nr = max(1, int(r * SR))
    tg = secs(n_gate)
    g = np.where(tg < a, tg / a, s + (1.0 - s) * np.exp(-(tg - a) / max(d / 4.0, 1e-4)))
    L = g[-1] if n_gate else 0.0
    x = np.arange(nr) / nr
    rel = L * np.exp(-4.0 * x) * (1.0 - x)
    return np.concatenate([g, rel])


def env_exp(n, tau, attack=0.001):
    t = secs(n)
    e = np.exp(-t / tau)
    na = max(1, int(attack * SR))
    e[:na] *= np.linspace(0, 1, na)
    return e


# ---------------------------------------------------------------------------
# instruments
# ---------------------------------------------------------------------------
INST = {
    # chip leads
    'lead':      dict(wave='pulse', duty=0.25, a=0.004, d=0.18, s=0.72, r=0.09, vib=(16, 5.6, 0.16), gain=0.42),
    'lead12':    dict(wave='pulse', duty=0.125, a=0.003, d=0.15, s=0.65, r=0.08, vib=(14, 5.8, 0.14), gain=0.40),
    'lead50':    dict(wave='pulse', duty=0.5, a=0.005, d=0.2, s=0.7, r=0.1, vib=(12, 5.2, 0.2), gain=0.36),
    'leadpwm':   dict(wave='pulse', duty=(0.12, 0.42, 0.6), a=0.006, d=0.25, s=0.75, r=0.12, vib=(18, 5.4, 0.2), gain=0.40),
    'leadsaw':   dict(wave='saw', a=0.01, d=0.25, s=0.75, r=0.15, vib=(14, 5.3, 0.2), detune=8, gain=0.30),
    'harm':      dict(wave='pulse', duty=0.5, a=0.006, d=0.2, s=0.6, r=0.1, vib=(10, 5.2, 0.2), gain=0.24),
    'clav':      dict(wave='pulse', duty=0.25, a=0.002, d=0.09, s=0.0, r=0.04, gain=0.38),
    'stab':      dict(wave='saw', a=0.003, d=0.12, s=0.25, r=0.06, detune=10, gain=0.22),
    'skank':     dict(wave='pulse', duty=0.33, a=0.002, d=0.07, s=0.0, r=0.03, gain=0.4),
    'arp':       dict(wave='pulse', duty=0.125, a=0.002, d=0.09, s=0.3, r=0.05, gain=0.26),
    'arp25':     dict(wave='pulse', duty=0.25, a=0.002, d=0.1, s=0.35, r=0.05, gain=0.26),
    'pluck':     dict(wave='pluck', a=0.002, d=0.25, s=0.0, r=0.08, bright=0.07, gain=0.32),
    # bass
    'bass':      dict(wave='tri', quant=16, a=0.003, d=0.1, s=0.85, r=0.04, sub=0.35, gain=0.52),
    'bassp':     dict(wave='pulse', duty=0.25, a=0.003, d=0.12, s=0.6, r=0.04, sub=0.55, gain=0.38),
    'bassfunk':  dict(wave='pulse', duty=0.5, a=0.002, d=0.08, s=0.55, r=0.03, sub=0.6, slide=(-1.0, 0.02), gain=0.38),
    'basssaw':   dict(wave='saw', a=0.003, d=0.15, s=0.6, r=0.05, sub=0.6, drive=1.8, gain=0.34),
    'basswalk':  dict(wave='tri', quant=0, a=0.004, d=0.25, s=0.45, r=0.06, sub=0.3, gain=0.80),
    # pads / keys
    'pad':       dict(wave='supersaw', a=0.35, d=0.6, s=0.8, r=0.6, gain=0.11),
    'padsoft':   dict(wave='organ', drawbars=(1, 0.45, 0.25, 0.0, 0.1), a=0.4, d=0.6, s=0.85, r=0.7, trem=(0.12, 4.8), gain=0.15),
    'organ':     dict(wave='organ', drawbars=(1, 0.7, 0.5, 0.25, 0.2), a=0.01, d=0.3, s=0.85, r=0.12, trem=(0.1, 6.2), gain=0.14),
    'choir':     dict(wave='organ', drawbars=(1, 0.35, 0.5, 0.1, 0.05), a=0.5, d=0.8, s=0.8, r=0.9, vib=(10, 4.5, 0.3), trem=(0.15, 3.7), gain=0.14),
    'strings':   dict(wave='supersaw', a=0.18, d=0.4, s=0.85, r=0.4, vib=(8, 5.0, 0.25), gain=0.11),
    'epiano':    dict(wave='fm', ratio=1.0, index=2.2, idec=0.35, a=0.002, d=1.4, s=0.0, r=0.25, gain=0.22),
    'bell':      dict(wave='add', parts=((1, 1, 1.4), (2.76, 0.45, 0.5), (5.4, 0.25, 0.25), (8.93, 0.1, 0.1)),
                      a=0.001, d=2.0, s=0.0, r=0.3, gain=0.22),
    'vibes':     dict(wave='add', parts=((1, 1, 1.6), (4.0, 0.18, 0.35), (10.0, 0.04, 0.09)),
                      a=0.002, d=2.0, s=0.0, r=0.35, trem=(0.25, 5.5), gain=0.30),
    'marimba':   dict(wave='add', parts=((1, 1, 0.35), (4.0, 0.28, 0.07), (9.9, 0.07, 0.02)),
                      a=0.001, d=0.6, s=0.0, r=0.1, gain=0.45),
    'steel':     dict(wave='add', parts=((1, 1, 0.9), (2.0, 0.6, 0.45), (3.0, 0.32, 0.22), (4.02, 0.12, 0.12)),
                      a=0.003, d=1.2, s=0.0, r=0.15, slide=(0.25, 0.02), gain=0.55),
    'timp':      dict(wave='add', parts=((1, 1, 1.1), (1.5, 0.45, 0.7), (1.98, 0.3, 0.5), (2.44, 0.18, 0.35)),
                      a=0.002, d=1.6, s=0.0, r=0.3, pdrop=(0.6, 0.05), noise=0.25, gain=0.55),
    'flute':     dict(wave='tri', quant=0, a=0.06, d=0.3, s=0.8, r=0.2, vib=(14, 5.0, 0.25), breath=0.06, gain=0.42),
    'brass':     dict(wave='saw', a=0.03, d=0.2, s=0.8, r=0.1, vib=(10, 5.5, 0.2), detune=6, slide=(-0.6, 0.04), gain=0.22),
    # dance hall, lamplight pier, hotel lobby (Act IV)
    'piano':     dict(wave='add', parts=((1, 1, 1.0), (2.002, 0.5, 0.6), (3.006, 0.24, 0.38), (4.012, 0.12, 0.25),
                                         (5.02, 0.06, 0.16), (6.03, 0.03, 0.1)),
                      a=0.003, d=2.4, s=0.0, r=0.16, noise=0.05, gain=0.26),
    'clarinet':  dict(wave='add', parts=((1, 1, 99), (2, 0.05, 99), (3, 0.42, 99), (4, 0.05, 99), (5, 0.17, 99), (7, 0.07, 99)),
                      a=0.045, d=0.3, s=0.85, r=0.14, vib=(9, 5.0, 0.35), breath=0.03, gain=0.24),
    'celesta':   dict(wave='add', parts=((1, 1, 0.9), (2.0, 0.12, 0.5), (4.0, 0.22, 0.3), (7.8, 0.05, 0.08)),
                      a=0.001, d=2.0, s=0.0, r=0.4, gain=0.26),
    'glock':     dict(wave='add', parts=((1, 1, 0.8), (2.76, 0.32, 0.22), (5.4, 0.14, 0.07)),
                      a=0.0008, d=1.6, s=0.0, r=0.3, gain=0.24),
    'bandorg':   dict(wave='add', parts=((1, 1, 99), (2, 0.72, 99), (3, 0.5, 99), (4, 0.36, 99), (5, 0.24, 99),
                                         (6, 0.17, 99), (8, 0.09, 99), (10, 0.04, 99)),
                      a=0.013, d=0.1, s=0.93, r=0.05, detune=7, breath=0.04, gain=0.13),
    'orgflute':  dict(wave='add', parts=((1, 1, 99), (2, 0.18, 99), (3, 0.3, 99), (5, 0.07, 99)),
                      a=0.01, d=0.08, s=0.9, r=0.05, breath=0.05, gain=0.15),
    'orgbass':   dict(wave='add', parts=((1, 1, 99), (2, 0.55, 99), (3, 0.42, 99), (4, 0.25, 99), (5, 0.16, 99), (6, 0.1, 99)),
                      a=0.012, d=0.12, s=0.85, r=0.06, gain=0.42),
    'orgreed':   dict(wave='add', parts=((1, 1, 99), (2, 0.9, 99), (3, 0.75, 99), (4, 0.5, 99), (5, 0.42, 99), (6, 0.3, 99),
                                         (7, 0.2, 99), (9, 0.1, 99)),
                      a=0.018, d=0.12, s=0.9, r=0.06, detune=-6, slide=(-0.3, 0.02), gain=0.12),
    # Arthur's strings, a tuba on a record (A Hundred Lamps)
    'pizz':      dict(wave='add', parts=((1, 1, 0.26), (2.003, 0.5, 0.15), (3.01, 0.3, 0.09), (4.02, 0.14, 0.05), (5.03, 0.07, 0.03)),
                      a=0.0025, d=0.6, s=0.0, r=0.07, noise=0.16, gain=0.42),
    'tuba':      dict(wave='add', parts=((1, 1, 99), (2, 0.7, 99), (3, 0.45, 99), (4, 0.24, 99), (5, 0.12, 99), (6, 0.06, 99)),
                      a=0.02, d=0.12, s=0.8, r=0.05, slide=(-0.5, 0.02), gain=0.4),
}


def osc_wave(p, f, t):
    w = p['wave']
    if w == 'pulse':
        duty = p.get('duty', 0.5)
        if isinstance(duty, tuple):
            d0, d1, ts = duty
            duty = d0 + (d1 - d0) * np.clip(t / ts, 0, 1)
        return osc_pulse(f, duty)
    if w == 'saw':
        return osc_saw(f)
    if w == 'tri':
        return osc_tri(f, p.get('quant', 0))
    if w == 'sine':
        return osc_sine(f)
    if w == 'supersaw':
        return (osc_saw(f * 2 ** (-11 / 1200)) + osc_saw(f) * 0.8 + osc_saw(f * 2 ** (12 / 1200))) / 2.2
    if w == 'organ':
        y = np.zeros_like(f)
        ph, _ = _phase(f)
        for h, a in zip((1, 2, 3, 4, 6), p['drawbars']):
            if a and np.max(f) * h < SR / 2.2:
                y += a * np.sin(2 * np.pi * ph * h)
        return y / sum(p['drawbars'])
    if w == 'fm':
        ph, _ = _phase(f)
        idx = p['index'] * np.exp(-t / p['idec']) + p.get('ifloor', 0.15)
        return np.sin(2 * np.pi * ph + idx * np.sin(2 * np.pi * ph * p['ratio']))
    if w == 'add':
        ph, _ = _phase(f)
        y = np.zeros_like(f)
        for r, a, tau in p['parts']:
            if np.max(f) * r < SR / 2.2:
                y += a * np.sin(2 * np.pi * ph * r + r) * np.exp(-t / tau)
        return y
    if w == 'pluck':
        br = np.exp(-t / p.get('bright', 0.08))
        return br * osc_saw(f) + (1 - br) * osc_tri(f) * 0.9
    raise ValueError(w)


def render_note(inst, pitch, dur, vel=1.0, **over):
    """Render one note. pitch: midi number / note name; dur: gate in seconds."""
    p = dict(INST[inst]) if isinstance(inst, str) else dict(inst)
    p.update(over)
    f0 = hz(pitch)
    ng = max(16, int(dur * SR))
    env = adsr(ng, p.get('a', 0.005), p.get('d', 0.1), p.get('s', 0.7), p.get('r', 0.08))
    n = len(env)
    t = secs(n)
    f = np.full(n, f0)
    if 'slide' in p:
        semi, st = p['slide']
        f *= 2.0 ** (semi * np.exp(-t / st) / 12.0)
    if 'pdrop' in p:
        semi, st = p['pdrop']
        f *= 2.0 ** (semi * np.exp(-t / st) / 12.0)
    if 'vib' in p:
        dep, rate, dl = p['vib']
        ramp = np.clip((t - dl) / 0.2, 0, 1)
        f *= 2.0 ** (dep / 1200.0 * np.sin(2 * np.pi * rate * t) * ramp)
    y = osc_wave(p, f, t)
    if p.get('detune'):
        y = 0.6 * y + 0.6 * osc_wave(p, f * 2 ** (p['detune'] / 1200.0), t)
    if p.get('sub'):
        y = y + p['sub'] * osc_sine(f * 0.5 if p.get('suboct') else f)
    if p.get('drive'):
        y = np.tanh(y * p['drive']) / math.tanh(p['drive'])
    if p.get('breath'):
        nz = rng_for('breath%d' % int(f0)).standard_normal(n)
        y = y + p['breath'] * filt(nz, r_bp(f0 * 1.5, f0 * 6, 1))
    if p.get('noise'):
        nz = rng_for('tn%d' % int(f0)).standard_normal(n)
        y = y + p['noise'] * filt(nz, r_bp(200, 2500, 1)) * np.exp(-t / 0.03)
    if 'trem' in p:
        dep, rate = p['trem']
        y = y * (1.0 - dep * 0.5 * (1 + np.sin(2 * np.pi * rate * t)))
    return y * env * vel * p.get('gain', 0.3)


# ---------------------------------------------------------------------------
# a gentle singing voice: a vocalise.  The vowels follow the words of the song, softened
# towards one neutral colour, and there are no consonants, so it sings without pretending to talk.
# ---------------------------------------------------------------------------
VOWELS = {                               # formants of a soft alto in Hz
    'a': (780, 1250, 2700, 3700),        # out, lamps, hang
    'o': (520, 920, 2600, 3600),         # walk, don't
    'u': (400, 900, 2500, 3500),         # to
    'e': (580, 1850, 2750, 3800),        # west, where, late
    'i': (400, 2150, 2900, 3900),        # me, street, sea
    'r': (520, 1300, 2400, 3500),        # the, early, runs
}
VOX_NEUTRAL = (520, 1200, 2650, 3600)
VOX_BAND = ((120, 1.0), (170, 0.55), (260, 0.32), (360, 0.18))     # width in Hz, strength


def _hann_smooth(x, width):
    k = np.hanning(max(3, int(width) | 1) + 2)
    pad = len(k) // 2
    return np.convolve(np.pad(x, pad, mode='edge'), k / k.sum(), mode='valid')


def sing(notes, colour=0.7, vibrato=0.27, breath=0.035, gain=0.34):
    """One breath of a sung line.  notes: (start s, length s, pitch, vowel, level), all legato.
    Additive voice: the pitch glides from note to note, vibrato comes in late and only on long
    notes, every new syllable is a soft dip, and the vowel shapes the harmonics."""
    hop = 128
    n = int((notes[-1][0] + notes[-1][1] + 0.3) * SR)
    m = n // hop + 2
    tc = np.arange(m) * hop / SR
    cr = SR / hop
    semi, lev, vib = np.zeros(m), np.zeros(m), np.zeros(m)
    form = np.zeros((m, 4))
    dip = np.ones(m)
    vowel = notes[0][3]
    rng = rng_for('vox%d%d' % (len(notes), int(notes[0][2])))
    for k, (t0, d, pitch, w, v) in enumerate(notes):
        on = tc >= t0 if k else np.ones(m, bool)
        vowel = w if w != '-' else vowel
        semi[on] = pitch
        form[on] = [ne + colour * (f - ne) for f, ne in zip(VOWELS[vowel], VOX_NEUTRAL)]
        u = np.clip((tc - t0) / d, 0, 1)
        lev[on] = (v * (0.84 + 0.16 * np.sin(np.pi * u ** 0.8)) * (1.0 - 0.12 * u))[on]
        if d > 0.75:                    # late, and never twice the same
            r = np.clip((tc - t0 - 0.36 * rng.uniform(0.75, 1.35)) / 0.6, 0, 1) * (tc < t0 + d)
            vib = np.maximum(vib, r * r * (3 - 2 * r) * min(1.0, d / 1.4) * rng.uniform(0.75, 1.1))
        if k and w != '-':
            dip *= 1.0 - 0.5 * np.exp(-((tc - t0) / 0.024) ** 2)
    semi = _hann_smooth(semi, 0.13 * cr) - 0.7 * np.exp(-tc / 0.055)
    drift = _hann_smooth(rng.standard_normal(m), 0.5 * cr)
    semi += 0.035 * drift / (np.std(drift) + 1e-9)
    vib = _hann_smooth(vib, 0.08 * cr)
    lfo = np.sin(2 * np.pi * np.cumsum(5.2 + 0.35 * drift / (np.std(drift) + 1e-9)) / cr)
    semi += vibrato * vib * lfo
    end = notes[-1][0] + notes[-1][1]
    env = np.clip(tc / 0.09, 0, 1) ** 1.5 * np.clip((end + 0.16 - tc) / 0.3, 0, 1) ** 1.3
    lev = _hann_smooth(lev, 0.12 * cr) * dip * env * (1.0 + 0.05 * vib * lfo)
    form = np.stack([_hann_smooth(form[:, i], 0.12 * cr) for i in range(4)], axis=1)
    f0 = 440.0 * 2.0 ** ((semi - 69.0) / 12.0)
    harm = []
    for k in range(1, int(7500 / f0.min()) + 1):
        f = k * f0
        a = sum(g / np.sqrt(1.0 + ((f - form[:, i]) / bw) ** 2) for i, (bw, g) in enumerate(VOX_BAND))
        harm.append((a + 0.035) * k ** -(1.35 - 0.35 * lev) / (1.0 + (f / 6000.0) ** 6))
    norm = np.sqrt(np.sum(np.square(harm), axis=0)) + 1e-9
    ts = np.arange(n) / hop
    ph = 2 * np.pi * np.cumsum(np.interp(ts, np.arange(m), f0)) / SR
    y = np.zeros(n)
    for k, a in enumerate(harm, 1):
        y += np.interp(ts, np.arange(m), a / norm * lev) * np.sin(k * ph + 0.7 * k)
    air = filt(rng.standard_normal(n), r_bp(1100, 5200, 1))
    y += breath * air * np.interp(ts, np.arange(m), lev)
    return y * gain


def drift_pitch(x, cycles, depth, circular=True):
    """Wow of an old turntable: [(turns over the whole length, depth as a share of speed), ...]."""
    n = x.shape[0]
    p = np.arange(n, dtype=np.float64)
    for c, dep in zip(cycles, depth):
        p += dep * n / (2 * np.pi * c) * np.sin(2 * np.pi * c * np.arange(n) / n + c)
    i = np.floor(p).astype(np.int64)
    u = (p - i)[:, None]
    ix = (lambda k: (i + k) % n) if circular else (lambda k: np.clip(i + k, 0, n - 1))
    a, b, c_, d = x[ix(-1)], x[ix(0)], x[ix(1)], x[ix(2)]
    return b + 0.5 * u * (c_ - a + u * (2 * a - 5 * b + 4 * c_ - d + u * (3 * (b - c_) + d - a)))


def surface_noise(n, name, per_s=7.0, circular=True):
    """Crackle and hiss of a worn disc at unit loudness: many tiny ticks, few larger ones."""
    y = 0.07 * filt(_noise(n, name + 'hiss'), r_bp(400, 3600, 2), circular=circular)
    rng = rng_for(name + 'crackle')
    for k in range(int(per_s * n / SR)):
        m = int(rng.uniform(0.0008, 0.0035) * SR)
        tick = rng.standard_normal(m) * np.exp(-np.arange(m) / (m / 4.0))
        a, at = rng.uniform(0.6, 1.0) * 10 ** rng.uniform(-0.2, 1.0), int(rng.uniform(0, n - m))
        y[at:at + m] += a * tick
    return filt(y, r_bp(500, 4500, 2), circular=circular)


def old_record(x, name, band=(95, 6600), wow=0.0014, width=0.4, noise_db=-39.0, circular=True):
    """A loved 45 from 1959: a slightly narrow band, a little drift, soft crackle, almost mono."""
    n = x.shape[0]
    x = filt(x, r_hp(band[0], 2), r_lp(band[1], 2), r_peak(1500, 1.5, 2.5), circular=circular)
    mid, side = 0.5 * (x[:, 0] + x[:, 1]), 0.5 * (x[:, 0] - x[:, 1]) * width
    x = drift_pitch(np.stack([mid + side, mid - side], axis=1),
                    (max(1, round(0.75 * n / SR)), max(1, round(0.11 * n / SR))), (wow * 0.6, wow), circular)
    dust = surface_noise(n, name, circular=circular)
    level = math.sqrt(np.mean(x ** 2)) * undb(noise_db)
    return x + (dust / math.sqrt(np.mean(dust ** 2)) * level)[:, None]


# ---------------------------------------------------------------------------
# drum kit (all synthesized, cached)
# ---------------------------------------------------------------------------
_DRUM_CACHE = {}


def _sweep_sine(n, f_start, f_end, tau):
    t = secs(n)
    f = f_end + (f_start - f_end) * np.exp(-t / tau)
    return osc_sine(f)


def _noise(n, key):
    return rng_for(key).standard_normal(n)


def _metal(n, base, ratios, amps, taus, key):
    t = secs(n)
    rng = rng_for(key)
    y = np.zeros(n)
    for r, a, tau in zip(ratios, amps, taus):
        y += a * np.sin(2 * np.pi * base * r * t + rng.uniform(0, 6.28)) * np.exp(-t / tau)
    return y


def drum(name):
    if name in _DRUM_CACHE:
        return _DRUM_CACHE[name]
    L = lambda s: int(s * SR)
    if name in ('kick', 'kick_hard', 'kick_soft', 'kick_chip'):
        cfg = {'kick': (165, 50, 0.032, 0.30, 1.2), 'kick_hard': (190, 46, 0.03, 0.30, 2.2),
               'kick_soft': (120, 52, 0.03, 0.22, 1.0), 'kick_chip': (210, 55, 0.025, 0.24, 1.0)}[name]
        n = L(cfg[3] * 2.2)
        y = _sweep_sine(n, cfg[0], cfg[1], cfg[2]) * env_exp(n, cfg[3], 0.0008)
        if name == 'kick_chip':
            y = 0.6 * y + 0.4 * osc_tri(cfg[1] + (cfg[0] - cfg[1]) * np.exp(-secs(n) / cfg[2]), 16) * env_exp(n, cfg[3] * 0.7)
        click = filt(_noise(L(0.006), 'kc' + name), r_hp(1800)) * np.linspace(1, 0, L(0.006))
        y[:len(click)] += click * (0.35 if name != 'kick_soft' else 0.12)
        y = np.tanh(y * cfg[4]) / math.tanh(cfg[4])
    elif name in ('snare', 'snare_chip', 'snare_big', 'snare_gate'):
        dec = {'snare': 0.16, 'snare_chip': 0.13, 'snare_big': 0.32, 'snare_gate': 0.5}[name]
        n = L(dec * 2.5)
        t = secs(n)
        body = _sweep_sine(n, 240, 175, 0.02) * env_exp(n, 0.07)
        if name == 'snare_chip':
            nz = osc_lfsr(n, 15000 - 6000 * np.exp(-t / 0.03))
            nz = filt(nz, r_lp(9000, 1))
        else:
            nz = filt(_noise(n, 'sn' + name), r_bp(900, 9000, 1))
        y = 0.55 * body + 0.65 * nz * env_exp(n, dec)
        if name == 'snare_big':
            y = y + 0.35 * filt(_noise(n, 'snb'), r_bp(300, 2000)) * env_exp(n, 0.12)
        if name == 'snare_gate':
            g = np.clip((0.22 - t) / 0.02, 0, 1)
            y = (0.55 * body + 0.6 * nz * (0.35 + 0.65 * env_exp(n, 0.06))) * g
        y = np.tanh(1.5 * y)
    elif name == 'clap':
        n = L(0.35)
        t = secs(n)
        nz = filt(_noise(n, 'clap'), r_bp(900, 4000, 2))
        e = np.zeros(n)
        for k, d in enumerate((0.0, 0.011, 0.022, 0.031)):
            e += (t >= d) * np.exp(-np.maximum(t - d, 0) / (0.008 if k < 3 else 0.11))
        y = nz * e * 0.8
    elif name == 'rim':
        n = L(0.08)
        t = secs(n)
        y = np.sin(2 * np.pi * 1750 * t) * np.exp(-t / 0.012) + 0.5 * filt(_noise(n, 'rim'), r_bp(2000, 8000)) * np.exp(-t / 0.006)
    elif name in ('hat', 'hat_chip', 'ohat', 'ohat_chip'):
        dec = {'hat': 0.035, 'hat_chip': 0.03, 'ohat': 0.24, 'ohat_chip': 0.2}[name]
        n = L(dec * 4 + 0.01)
        if 'chip' in name:
            nz = osc_lfsr(n, 26000, short=False)
            nz = filt(nz, r_hp(6000, 2))
        else:
            nz = filt(_noise(n, name), r_hp(7000, 2))
            nz = nz + 0.3 * _metal(n, 3400, (1, 1.47, 1.83, 2.41), (1, 0.8, 0.6, 0.5), (0.05,) * 4, name)
            nz = filt(nz, r_hp(6000, 2))
        y = nz * env_exp(n, dec, 0.0005)
    elif name == 'ride':
        n = L(1.2)
        y = 0.6 * filt(_noise(n, 'ride'), r_hp(5000, 2)) * env_exp(n, 0.45)
        y += 0.5 * _metal(n, 2900, (1, 1.34, 1.79, 2.21, 2.66), (1, 0.7, 0.6, 0.4, 0.3), (0.6, 0.5, 0.4, 0.3, 0.25), 'ride')
        y = filt(y, r_hp(1800, 2))
    elif name in ('crash', 'crash_rev'):
        n = L(1.8)
        y = filt(_noise(n, 'crash'), r_hp(3500, 2), r_peak(6000, 4, 1.5)) * env_exp(n, 0.55, 0.002)
        y += 0.25 * _metal(n, 2300, (1, 1.41, 1.93, 2.37, 3.11), (1, 0.8, 0.6, 0.5, 0.4), (0.5,) * 5, 'crash')
        if name == 'crash_rev':
            y = y[::-1] * np.linspace(0.2, 1, n) ** 2
    elif name in ('brush', 'brush_tap'):
        n = L(0.25 if name == 'brush' else 0.09)
        t = secs(n)
        e = (np.minimum(t / 0.05, 1) * np.exp(-t / 0.07)) if name == 'brush' else env_exp(n, 0.025)
        y = filt(_noise(n, name), r_bp(1500, 7000, 1)) * e
    elif name == 'shaker':
        n = L(0.11)
        t = secs(n)
        y = filt(_noise(n, 'shk'), r_hp(5500, 2)) * np.minimum(t / 0.012, 1) * np.exp(-t / 0.03)
    elif name == 'cowbell':
        n = L(0.3)
        t = secs(n)
        y = osc_pulse(np.full(n, 587.0)) + osc_pulse(np.full(n, 845.0))
        y = filt(y, r_bp(550, 2600, 2)) * (0.6 * np.exp(-t / 0.03) + 0.4 * np.exp(-t / 0.12))
    elif name == 'clave':
        n = L(0.08)
        t = secs(n)
        y = np.sin(2 * np.pi * 2450 * t) * np.exp(-t / 0.018)
    elif name in ('timbale_hi', 'timbale_lo', 'tom_hi', 'tom_mid', 'tom_lo', 'tom_chip'):
        f, dec, ring = {'timbale_hi': (440, 0.14, 0.6), 'timbale_lo': (330, 0.16, 0.6), 'tom_hi': (210, 0.24, 0.2),
                        'tom_mid': (155, 0.28, 0.2), 'tom_lo': (105, 0.34, 0.2), 'tom_chip': (180, 0.2, 0.0)}[name]
        n = L(dec * 3)
        t = secs(n)
        if name == 'tom_chip':
            y = osc_tri(f * 0.6 + f * 1.4 * np.exp(-t / 0.05), 16) * env_exp(n, dec)
        else:
            y = _sweep_sine(n, f * 1.5, f, 0.03) * env_exp(n, dec)
            y += ring * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t / dec * 1.5) * 0.4
            y += 0.3 * filt(_noise(n, name), r_bp(1000, 6000)) * np.exp(-t / 0.01)
    elif name == 'anvil':
        n = L(0.7)
        y = _metal(n, 880, (1, 2.76, 5.40, 8.93), (1, 0.6, 0.35, 0.2), (0.35, 0.22, 0.12, 0.06), 'anvil')
        y += 0.5 * filt(_noise(n, 'anv'), r_hp(3000)) * env_exp(n, 0.008)
    elif name == 'clank':
        n = L(0.6)
        y = _metal(n, 410, (1, 2.32, 4.25, 6.63, 9.1), (1, 0.7, 0.5, 0.3, 0.15), (0.3, 0.2, 0.12, 0.08, 0.05), 'clank')
        y += 0.6 * filt(_noise(n, 'clk'), r_bp(1500, 7000)) * env_exp(n, 0.02)
        y = np.tanh(1.6 * y)
    elif name == 'pipe':
        n = L(0.5)
        y = _metal(n, 262, (1, 2.76, 5.40), (1, 0.4, 0.2), (0.4, 0.18, 0.08), 'pipe')
        y += 0.4 * filt(_noise(n, 'pip'), r_bp(800, 4000)) * env_exp(n, 0.015)
    elif name == 'chain':
        n = L(0.3)
        y = np.zeros(n)
        rng = rng_for('chain')
        for k in range(9):
            pos = int(rng.uniform(0, 0.22) * SR)
            m = L(0.05)
            hit = _metal(m, rng.uniform(2500, 4200), (1, 1.6, 2.3), (1, 0.5, 0.3), (0.02, 0.012, 0.008), 'ch%d' % k)
            mix_into(y, pos, hit, rng.uniform(0.4, 1.0))
    elif name == 'hiss':
        n = L(0.9)
        t = secs(n)
        y = filt(_noise(n, 'hiss'), r_bp(2500, 9000, 1)) * np.minimum(t / 0.08, 1) * np.exp(-t / 0.28)
    elif name == 'thunder':
        n = L(3.4)
        t = secs(n)
        nz = filt(_noise(n, 'thunder'), r_lp(260, 2))
        crack = filt(_noise(n, 'thc'), r_bp(400, 3000)) * np.exp(-np.maximum(t - 0.05, 0) / 0.15) * (t > 0.05)
        y = (nz * np.minimum(t / 0.25, 1) * np.exp(-t / 1.1) * 2.5 + 0.35 * crack)
    elif name == 'tick':
        n = L(0.03)
        t = secs(n)
        y = filt(_noise(n, 'tick'), r_bp(3000, 9000)) * np.exp(-t / 0.003) + 0.6 * np.sin(2 * np.pi * 3100 * t) * np.exp(-t / 0.006)
    elif name == 'zap':
        n = L(0.12)
        t = secs(n)
        y = osc_pulse(220 + 1400 * np.exp(-t / 0.018), 0.5) * env_exp(n, 0.04) * 0.6
    elif name == 'heart':
        n = L(0.5)
        y = drum('kick_soft')[:n].copy() if len(drum('kick_soft')) >= n else fit(drum('kick_soft'), n)
        mix_into(y, L(0.17), fit(drum('kick_soft'), n) * 0.6)
        y = filt(y, r_lp(400))
    else:
        raise ValueError('unknown drum ' + name)
    y = fade(np.asarray(y, dtype=np.float64), 0.0003, 0.004)
    y /= (np.max(np.abs(y)) + 1e-9)
    _DRUM_CACHE[name] = y
    return y


# default mixer slot per drum: (bus, pan, gain, room send)
DRUM_MIX = {
    'kick': ('kick', 0.0, 0.62, 0.05), 'kick_hard': ('kick', 0.0, 0.7, 0.06), 'kick_soft': ('kick', 0.0, 0.6, 0.05),
    'kick_chip': ('kick', 0.0, 0.72, 0.05),
    'snare': ('snare', 0.04, 0.55, 0.22), 'snare_chip': ('snare', 0.04, 0.55, 0.2), 'snare_big': ('snare', 0.0, 0.6, 0.35),
    'snare_gate': ('snare', 0.0, 0.55, 0.12), 'clap': ('snare', -0.05, 0.5, 0.3), 'rim': ('perc', -0.2, 0.32, 0.25),
    'hat': ('hats', 0.28, 0.26, 0.05), 'hat_chip': ('hats', 0.28, 0.24, 0.05), 'ohat': ('hats', 0.28, 0.2, 0.1),
    'ohat_chip': ('hats', 0.28, 0.15, 0.1), 'ride': ('cym', -0.3, 0.2, 0.12), 'crash': ('cym', -0.22, 0.24, 0.15),
    'crash_rev': ('cym', 0.22, 0.2, 0.1),
    'brush': ('perc', 0.15, 0.13, 0.15), 'brush_tap': ('perc', 0.15, 0.13, 0.15), 'shaker': ('hats', 0.4, 0.18, 0.05),
    'cowbell': ('perc', -0.35, 0.12, 0.15), 'clave': ('perc', 0.38, 0.16, 0.15),
    'timbale_hi': ('perc', 0.35, 0.3, 0.2), 'timbale_lo': ('perc', -0.3, 0.3, 0.2),
    'tom_hi': ('toms', 0.3, 0.45, 0.2), 'tom_mid': ('toms', 0.0, 0.48, 0.2), 'tom_lo': ('toms', -0.3, 0.52, 0.2),
    'tom_chip': ('toms', 0.15, 0.4, 0.15),
    'anvil': ('metal', 0.35, 0.18, 0.3), 'clank': ('metal', -0.32, 0.25, 0.3), 'pipe': ('metal', 0.1, 0.24, 0.3),
    'chain': ('metal', 0.45, 0.18, 0.25), 'hiss': ('fx', -0.4, 0.12, 0.3), 'thunder': ('fx', 0.0, 0.5, 0.25),
    'tick': ('perc', 0.3, 0.14, 0.1), 'zap': ('perc', -0.3, 0.16, 0.25), 'heart': ('kick', 0.0, 0.8, 0.05),
}


# ---------------------------------------------------------------------------
# harmony helpers
# ---------------------------------------------------------------------------
CHORD_Q = {
    '': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'maj7': (0, 4, 7, 11),
    'dim': (0, 3, 6), 'dim7': (0, 3, 6, 9), 'm7b5': (0, 3, 6, 10), 'aug': (0, 4, 8),
    'sus4': (0, 5, 7), 'sus2': (0, 2, 7), '7sus4': (0, 5, 7, 10), 'add9': (0, 4, 7, 14),
    '6': (0, 4, 7, 9), 'm6': (0, 3, 7, 9), '9': (0, 4, 7, 10, 14), 'm9': (0, 3, 7, 10, 14),
    'maj9': (0, 4, 7, 11, 14), '5': (0, 7), 'madd9': (0, 3, 7, 14), '69': (0, 4, 7, 9, 14),
}
MAJOR = (0, 2, 4, 5, 7, 9, 11)
MINOR = (0, 2, 3, 5, 7, 8, 10)
HMINOR = (0, 2, 3, 5, 7, 8, 11)
MIXO = (0, 2, 4, 5, 7, 9, 10)
DORIAN = (0, 2, 3, 5, 7, 9, 10)


def _pc(s):
    return (_NB[s[0].upper()] + s[1:].count('#') - s[1:].count('b')) % 12


def parse_chord(sym):
    m = re.match(r'^([A-G][#b]?)([^/]*)(?:/([A-G][#b]?))?$', sym)
    if not m or m.group(2) not in CHORD_Q:
        raise ValueError('bad chord ' + sym)
    root = _pc(m.group(1))
    return {'root': root, 'ivs': CHORD_Q[m.group(2)], 'bass': _pc(m.group(3)) if m.group(3) else root, 'sym': sym}


def voicing(ch, center=62):
    out = []
    for iv in ch['ivs']:
        pc = (ch['root'] + iv) % 12
        m = center - 6 + ((pc - (center - 6)) % 12)
        out.append(m)
    return sorted(set(out))


def dia_shift(m, k, root, mode):
    """Move midi note m by k scale degrees in (root pc, mode)."""
    pcs = set((root + i) % 12 for i in mode)
    m = int(round(m))
    while m % 12 not in pcs:
        m -= 1
    d = 1 if k > 0 else -1
    for _ in range(abs(k)):
        m += d
        while m % 12 not in pcs:
            m += d
    return m


# ---------------------------------------------------------------------------
# sequencer
# ---------------------------------------------------------------------------
VEL = {'X': 1.0, 'x': 0.72, 'o': 0.42}


def _max_prime(n):
    p, m, best = 2, n, 1
    while p * p <= m:
        while m % p == 0:
            best, m = p, m // p
        p += 1
    return max(best, m)


def _smooth_step(exact):
    """16th-note length in whole samples; nudged (<0.3%) to an FFT-friendly size."""
    base = int(round(exact))
    cands = sorted(range(base - 16, base + 17), key=lambda s: (_max_prime(s) > 7, _max_prime(s) > 13, abs(s - exact)))
    return cands[0]


class Song:
    dry = False     # True: build the arrangement without rendering audio (metadata only)

    def __init__(self, name, bpm, bars, loop=True, swing8=0.5, swing16=0.5, tail=6.0,
                 echo=(3, 0.3), room=(1.1, 0.014), target=-16.0, key=('C', MAJOR), air=-2.0,
                 beats=4, tempo=None, post=None, exact=False, gain_db=None):
        self.name = name
        # exact: the beat is worth more than a whole number of samples per step (a clock is read from this piece)
        self.step = SR * 15.0 / bpm if exact else _smooth_step(SR * 60.0 / (bpm * 4))
        self.bpm = SR * 60.0 / (self.step * 4)
        self.bpm_nominal = bpm
        self.bars = bars
        self.bar = beats * 4            # 16ths per bar: 16 in 4/4, 12 in a waltz
        self.body = bars * self.bar * self.step
        if exact:
            if self.body != int(self.body):
                raise ValueError('%s: %r samples' % (name, self.body))
            self.body = int(self.body)
        self.gain_db = gain_db          # a fixed gain instead of a loudness: for files that must match sample for sample
        self.score = []                 # every note that was asked for: (bus, instrument, step, steps, pitch, velocity)
        self.loop = loop
        self.n = self.body + int(tail * SR)
        self.swing8, self.swing16 = swing8, swing16
        self.echo, self.room, self.target, self.air = echo, room, target, air
        self.key = (_pc(key[0]), key[1])
        self.key_name = key
        self.buses, self.cfg = {}, {}
        self.timeline = []
        self.post = post                # optional treatment of the finished mix, before mastering
        self.warp = None
        if tempo:                       # rubato: [(bar, relative speed), ...]; a loop keeps its exact length
            x = np.arange(bars * self.bar + 1)
            v = np.interp(x, [b * self.bar for b, _ in tempo], [sp for _, sp in tempo])
            w = np.concatenate([[0.0], np.cumsum(2.0 / (v[1:] + v[:-1]))])
            self.warp = w * (x[-1] / w[-1]) if loop else w

    # -- mixer
    def bus(self, name, pan=0.0, gain=1.0, echo=0.0, verb=0.15, lp=None, hp=None, width=0.0):
        self.cfg[name] = dict(pan=pan, gain=gain, echo=echo, verb=verb, lp=lp, hp=hp, width=width)
        if name not in self.buses:
            self.buses[name] = np.zeros(self.n, dtype=np.float32)

    # -- time
    def pos(self, step):
        b = math.floor(step / 4.0 + 1e-9)
        u = step - 4 * b
        if self.swing8 != 0.5:
            r = self.swing8
            u = u / 2 * 4 * r if u < 2 else 4 * r + (u - 2) / 2 * (4 - 4 * r)
        elif self.swing16 != 0.5:
            r = self.swing16
            e = math.floor(u / 2 + 1e-9) * 2
            v = u - e
            v = v * 2 * r if v < 1 else 2 * r + (v - 1) * (2 - 2 * r)
            u = e + v
        x = 4 * b + u
        if self.warp is not None:
            last = len(self.warp) - 1
            x = float(np.interp(x, np.arange(last + 1), self.warp)) + max(0.0, x - last)
        return int(round(x * self.step))

    def add(self, bus, step, sig, gain=1.0):
        if Song.dry:
            return
        mix_into(self.buses[bus], self.pos(step), sig.astype(np.float32), gain)

    def note(self, bus, inst, step, dur, pitch, vel=1.0, gate=0.92, **over):
        self.score.append((bus, inst, step, dur, midi_of(pitch) if isinstance(pitch, str) else pitch, vel))
        if Song.dry:
            return
        a, b = self.pos(step), self.pos(step + dur)
        sig = render_note(inst, pitch, max(b - a, 32) * gate / SR, vel, **over)
        mix_into(self.buses[bus], a, sig.astype(np.float32))

    # -- melody DSL: "E5:4 D5:2 r:2 | _:4 [C4,E4]:8 ..." durations in 16ths, '_' ties
    def parse(self, text):
        ev, pos, last = [], 0, 4
        for tok in text.split():
            if tok == '|':
                if pos % self.bar:
                    raise ValueError('%s: bar line misaligned at step %d in "%s"' % (self.name, pos, text[:60]))
                continue
            v = 1.0
            if tok.endswith('!'):
                v, tok = 1.18, tok[:-1]
            elif tok.endswith('?'):
                v, tok = 0.62, tok[:-1]
            nm, _, d = tok.partition(':')
            dur = float(d) if d else last
            last = dur
            if nm == 'r':
                pos += dur
                continue
            if nm == '_':
                ev[-1][1] += dur
                pos += dur
                continue
            ev.append([pos, dur, [midi_of(p) for p in nm.strip('[]').split(',')], v])
            pos += dur
        return ev, pos

    def mel(self, bus, inst, bar, text, transpose=0, vel=1.0, gate=0.92, dia=0, **over):
        ev, length = self.parse(text)
        for p, d, ps, v in ev:
            for m in ps:
                mm = self.harmonize(m, bar * self.bar + p, d, dia) if dia else m
                self.note(bus, inst, bar * self.bar + p, d, mm + transpose, vel * v, gate, **over)
        return length

    def sing(self, bus, bar, text, vowels, transpose=0, vel=1.0, lay=0.2, **over):
        """A sung line: one vowel letter per note, '-' keeps the syllable.  A rest in the text is a
        breath.  lay: how far the singer leans back behind the beat, in 16ths."""
        ev, length = self.parse(text)
        vw = vowels.split()
        if len(vw) != len(ev):
            raise ValueError('%s: %d notes, %d vowels' % (self.name, len(ev), len(vw)))
        phrase, end = [], None
        for (p, d, ps, v), w in list(zip(ev, vw)) + [((1e9, 0, [0], 0), '')]:
            if phrase and p > end + 1e-6:
                at = phrase[0][0]
                if not Song.dry:
                    sig = sing([((a - at) / SR, (b - a) / SR, m, w_, v_) for a, b, m, w_, v_ in phrase], **over)
                    mix_into(self.buses[bus], at, sig.astype(np.float32), vel)
                phrase = []
            if w:
                st = bar * self.bar + p + lay
                phrase.append((self.pos(st), self.pos(st + d), ps[0] + transpose, w, v))
                end = p + d
        return length

    def harmonize(self, m, step, dur, k):
        """Harmony voice k scale degrees away; for longer notes snap to the nearest
        chord tone on that side so held harmony notes never clash with the chord."""
        d = dia_shift(m, k, *self.key)
        if dur < 3 or not self.timeline:
            return d
        ch = self.chord_at(step)
        pcs = {(ch['root'] + i) % 12 for i in ch['ivs']}
        if int(round(m)) % 12 not in pcs or d % 12 in pcs:
            return d
        lo, hi = (m - 9, m - 3) if k < 0 else (m + 3, m + 9)
        cands = [x for x in range(int(lo), int(hi) + 1) if x % 12 in pcs]
        if not cands:
            return d
        return min(cands, key=lambda x: abs(x - d))

    # -- chords
    def chords(self, bar, text):
        pos = bar * self.bar
        for tok in text.split():
            if tok == '|':
                continue
            sym, _, beats = tok.partition(':')
            ln = int(float(beats) * 4) if beats else self.bar
            self.timeline.append((pos, ln, parse_chord(sym)))
            pos += ln
        self.timeline.sort(key=lambda e: e[0])
        return pos

    def chord_at(self, step):
        step %= self.bars * self.bar
        cur = self.timeline[0][2]
        for s, ln, ch in self.timeline:
            if s <= step + 1e-6:
                cur = ch
            else:
                break
        return cur

    def next_chord(self, step):
        step %= self.bars * self.bar
        for s, ln, ch in self.timeline:
            if s > step + 1e-6:
                return ch
        return self.timeline[0][2]

    def segments(self, bar0, nbars):
        a, b = bar0 * self.bar, (bar0 + nbars) * self.bar
        out = []
        for s, ln, ch in self.timeline:
            s0, s1 = max(s, a), min(s + ln, b)
            if s1 > s0:
                out.append((s0, s1 - s0, ch))
        return out

    # -- pattern players
    @staticmethod
    def _hits(pat):
        i = 0
        while i < len(pat):
            c = pat[i]
            if c not in '.-':
                j = i + 1
                while j < len(pat) and pat[j] == '-':
                    j += 1
                yield i, j - i, c
                i = j
            else:
                i += 1

    def bassline(self, bus, inst, bar0, nbars, pattern, octave=2, vel=1.0, gate=0.86, **over):
        pats = pattern if isinstance(pattern, (list, tuple)) else [pattern]
        for bi in range(nbars):
            pat = pats[bi % len(pats)]
            for i, ln, c in self._hits(pat):
                st = (bar0 + bi) * self.bar + i
                ch = self.chord_at(st)
                base = 12 * (octave + 1) + ch['bass']
                root = 12 * (octave + 1) + ch['root']
                nxt = self.next_chord(st)
                nroot = 12 * (octave + 1) + nxt['bass']
                if nroot - base > 6:
                    nroot -= 12
                elif base - nroot > 6:
                    nroot += 12
                ivs = ch['ivs']
                m = {'R': base, 'O': base + 12, 'L': base - 12, '5': root + 7, '3': root + ivs[1],
                     '7': root + (ivs[3] if len(ivs) > 3 else 10), '4': root + 5, 'b': root + 1, 'm': root + 3,
                     '6': root + 9, '2': root + 2, 'A': nroot - 1, 'W': nroot - 2, 'U': nroot + 1,
                     'T': root + 6, 'Q': root + 19}.get(c.upper() if c in 'ruowlaq' else c)
                if m is None:
                    continue
                v = vel * (0.7 if c in 'ruowlaq' else 1.0)
                self.note(bus, inst, st, ln, m, v, gate, **over)

    def comp(self, bus, inst, bar0, nbars, rhythm, center=62, vel=1.0, gate=0.8, add_bass=False, **over):
        pats = rhythm if isinstance(rhythm, (list, tuple)) else [rhythm]
        for bi in range(nbars):
            pat = pats[bi % len(pats)]
            for i, ln, c in self._hits(pat):
                st = (bar0 + bi) * self.bar + i
                ch = self.chord_at(st)
                v = vel * VEL.get(c, 0.72)
                for m in voicing(ch, center):
                    self.note(bus, inst, st, ln, m, v, gate, **over)

    def pad(self, bus, inst, bar0, nbars, center=60, vel=1.0, gate=1.0, **over):
        for s, ln, ch in self.segments(bar0, nbars):
            for m in voicing(ch, center):
                self.note(bus, inst, s, ln, m, vel, gate, **over)

    def arp(self, bus, inst, bar0, nbars, pattern='0123', rate=1, center=67, span=2, vel=1.0, gate=0.7,
            accent=4, **over):
        k = 0
        for st in np.arange(bar0 * self.bar, (bar0 + nbars) * self.bar, rate):
            c = pattern[k % len(pattern)]
            k += 1
            if c == '.':
                continue
            ch = self.chord_at(st)
            base = voicing(ch, center)
            tones = [m + 12 * o for o in range(span) for m in base]
            m = tones[int(c, 36) % len(tones)]
            v = vel * (1.0 if (k - 1) % accent == 0 else 0.72)
            self.note(bus, inst, float(st), rate, m, v, gate, **over)

    def beat(self, bar0, nbars, pats, vel=1.0):
        for name, pat in pats.items():
            pat = pat.replace(' ', '').replace('|', '')
            busn, pan, g, verb = DRUM_MIX[name]
            if busn not in self.buses:
                self.bus(busn, pan=pan, verb=verb)
            sig = drum(name)
            nb = max(1, len(pat) // self.bar)
            for bi in range(nbars):
                seg = pat[(bi % nb) * self.bar:(bi % nb) * self.bar + self.bar]
                for i, c in enumerate(seg):
                    if c in VEL:
                        self.add(busn, (bar0 + bi) * self.bar + i, sig, g * vel * VEL[c])
                    elif c == 'f':   # flam / drag: two quick hits
                        self.add(busn, (bar0 + bi) * self.bar + i, sig, g * vel * 0.45)
                        self.add(busn, (bar0 + bi) * self.bar + i + 0.5, sig, g * vel * 0.8)

    def fx(self, bus, step, sig, gain=1.0):
        if bus not in self.buses:
            self.bus(bus, verb=0.2)
        self.add(bus, step, sig, gain)

    # -- render
    def render(self):
        body = self.body
        L = body if self.loop else self.n
        dry = np.zeros((L, 2))
        esend = np.zeros(L)
        vsend = np.zeros((L, 2))
        for name, buf in self.buses.items():
            c = self.cfg[name]
            x = buf.astype(np.float64)
            if self.loop:
                y = x[:body].copy()
                k = body
                while k < len(x):
                    seg = x[k:k + body]
                    y[:len(seg)] += seg
                    k += body
                x = y
            if c['lp'] or c['hp']:
                rs = ([r_lp(c['lp'], 2)] if c['lp'] else []) + ([r_hp(c['hp'], 2)] if c['hp'] else [])
                x = filt(x, *rs, circular=self.loop)
            x *= c['gain']
            th = (c['pan'] + 1.0) * math.pi / 4.0
            gl, gr = math.cos(th) * math.sqrt(2), math.sin(th) * math.sqrt(2)
            xr = x
            if c['width']:
                d = int(c['width'] * SR / 1000.0)
                xr = np.roll(x, d) if self.loop else np.concatenate([np.zeros(d), x[:-d]])
            st = np.stack([x * gl, xr * gr], axis=1)
            dry += st
            esend += (st[:, 0] + st[:, 1]) * 0.5 * c['echo']
            vsend += st * c['verb']
        el, er = echo_ir(self.echo[0] * self.step / SR, self.echo[1])
        rl, rr = room_ir(self.name, self.room[0], self.room[1])
        circ = self.loop
        wet = np.stack([conv(esend, el, circ)[:L], conv(esend, er, circ)[:L]], axis=1)
        vl = conv(vsend[:, 0] + 0.25 * vsend[:, 1], rl, circ)[:L]
        vr = conv(vsend[:, 1] + 0.25 * vsend[:, 0], rr, circ)[:L]
        # echoes also get a little room
        mix = dry + wet + np.stack([vl, vr], axis=1)
        mix = filt(mix, r_shelf_hi(7500, self.air), r_shelf_lo(110, 1.0), circular=circ)
        if not self.loop:
            mix[-int(0.25 * SR):] *= np.linspace(1, 0, int(0.25 * SR))[:, None]
        if self.post:
            mix = self.post(mix)
        if self.gain_db is not None:
            mix = filt(mix - mix.mean(axis=0, keepdims=True), r_hp(24, 2), circular=circ)
            return softclip(mix * undb(self.gain_db), undb(-1.5))
        return master_music(mix, self.target, circular=circ)


# ===========================================================================
# MUSIC  (all melodies are original compositions for BACKSTREET OATH)
# ===========================================================================
def std_mix(s, lead_echo=0.22, pad_gain=1.0, bass_lp=2800):
    s.bus('lead', pan=0.0, gain=1.0, echo=lead_echo, verb=0.18)
    s.bus('lead2', pan=-0.18, gain=0.8, echo=lead_echo, verb=0.2)
    s.bus('harm', pan=0.32, gain=0.75, echo=lead_echo * 0.7, verb=0.2)
    s.bus('bass', pan=0.0, gain=1.0, echo=0.0, verb=0.03, lp=bass_lp)
    s.bus('padL', pan=-0.65, gain=pad_gain, verb=0.3, lp=5200)
    s.bus('padR', pan=0.65, gain=pad_gain, verb=0.3, lp=5200)
    s.bus('comp', pan=-0.3, gain=0.85, echo=0.08, verb=0.15)
    s.bus('arp', pan=0.42, gain=0.8, echo=0.3, verb=0.16)
    s.bus('keys', pan=0.25, gain=0.9, echo=0.1, verb=0.25)


def wide_pad(s, inst, bar0, nbars, center=60, vel=1.0, **kw):
    s.pad('padL', inst, bar0, nbars, center, vel, **kw)
    s.pad('padR', inst, bar0, nbars, center, vel, detune=9, **kw)


FILL_SN = 'X.x.X.xxXxXxXXXX'

# ---- TITLE: D major, 118 BPM -------------------------------------------------
TITLE_A = ('A4:2 D5:2 F#5:4 E5:2 D5:2 E5:4 | F#5:6 D5:2 B4:4 D5:4 | G5:3 F#5:3 E5:2 D5:4 B4:4 | '
           'C#5:4 E5:4 A5:8 | A4:2 D5:2 F#5:4 E5:2 D5:2 A5:4 | A5:3 G5:3 F#5:2 C#5:8 | '
           'B5:4 A5:2 G5:2 F#5:4 E5:4 | E5:2 D5:2 C#5:2 D5:2 E5:8')
TITLE_B = ('B4:4 E5:4 G5:6 F#5:2 | G5:2 A5:2 B5:4 A5:4 G5:4 | F#5:8 A5:4 F#5:4 | E5:12 r:4 | '
           'B4:4 E5:4 G5:4 B5:4 | D6:6 B5:2 G5:4 B5:4 | A5:4 C#6:4 E6:4 C#6:4 | A5:8 G5:2 F#5:2 E5:2 C#5:2')
TITLE_CH_A = 'D Bm G A D F#m G A'
TITLE_CH_B = 'Em G D A Em G A Asus4:2 A:2'


def m_title():
    s = Song('title', 118, 24, key=('D', MAJOR), echo=(3, 0.3), room=(1.2, 0.014))
    std_mix(s)
    s.chords(0, TITLE_CH_A)
    s.chords(8, TITLE_CH_B)
    s.chords(16, TITLE_CH_A)
    # lead
    s.mel('lead', 'lead', 0, TITLE_A)
    s.mel('lead', 'lead', 8, TITLE_B)
    s.mel('lead', 'lead', 16, TITLE_A, vel=1.05)
    s.mel('harm', 'harm', 16, TITLE_A, dia=-2, vel=0.9)
    s.mel('lead2', 'leadsaw', 16, TITLE_A, transpose=-12, vel=0.55)
    s.mel('harm', 'bell', 8, 'D6:16 | B5:16 | A5:16 | C#6:16 | B5:16 | D6:16 | E6:16 | E6:8 C#6:8', vel=0.6)
    # harmony bed
    wide_pad(s, 'pad', 0, 24, 60)
    s.comp('comp', 'brass', 16, 8, 'X-----x-..x-x-..', center=64, vel=0.7)
    s.arp('arp', 'arp', 8, 8, '0123', rate=1, center=72, vel=0.8)
    s.arp('arp', 'arp', 16, 8, '02130213', rate=2, center=74, vel=0.7)
    # bass
    drive = ['R.R.R.R.R.R.O.R.', 'R.R.R.R.R.R.O.R.', 'R.R.R.R.R.R.O.R.', 'R.R.R.R.R.O.R.A.']
    s.bassline('bass', 'bass', 0, 24, drive)
    # drums
    a1 = {'kick_chip': 'X.......X.x.....', 'snare_chip': '....X.......X...', 'hat_chip': 'x.x.x.x.x.x.x.x.'}
    b1 = {'kick_chip': 'X.....x.X.x.....', 'snare_chip': '....X.......X..o', 'hat_chip': 'xxoxxxoxxxoxxxox'}
    a2 = {'kick_chip': 'X...X...X...X...', 'snare_chip': '....X.......X...', 'hat_chip': 'x.x.x.x.x.x.x.x.',
          'ohat_chip': '..o...o...o...o.'}
    for bar0, pat in ((0, a1), (8, b1), (16, a2)):
        s.beat(bar0, 7, pat)
        s.beat(bar0 + 7, 1, {'kick_chip': 'X.......X.......', 'snare_chip': FILL_SN,
                             'tom_chip': '........x.x.x.x.'})
        s.beat(bar0, 1, {'crash': 'X...............'})
    s.beat(12, 1, {'crash': 'x...............'})
    return s


# ---- OLD QUARTER: G mixolydian funk, 112 BPM ---------------------------------
OQ_A = ('r:2 D5:1 F5:1 G5:2 D5:2 F5:2 G5:1 F5:1 D5:4 | C5:2 D5:2 F5:3 A5:3 G5:2 F5:4 | '
        'E5:4 G5:2 E5:2 C5:2 D5:2 E5:4 | D5:12 r:4 | r:2 D5:1 F5:1 G5:2 B5:2 A5:2 G5:1 F5:1 G5:4 | '
        'A5:3 C6:3 A5:2 G5:2 F5:2 D5:4 | E5:2 G5:2 C6:4 B5:2 A5:2 G5:4 | F#5:4 A5:4 D6:6 C6:2')
OQ_A2_END = 'F#5:2 A5:2 C6:2 B5:2 A5:2 F#5:2 D5:4'
OQ_B = ('B5:6 A5:2 G5:4 E5:4 | G5:4 A5:4 C6:4 B5:2 A5:2 | B5:8 G5:4 E5:4 | F#5:8 r:2 D5:2 E5:2 F#5:2 | '
        'G5:6 F#5:2 E5:4 B4:4 | C5:4 E5:4 A5:4 G5:2 E5:2 | G5:4 E5:2 G5:2 C6:4 B5:4 | A5:4 F#5:2 A5:2 C6:4 B5:2 A5:2')
OQ_C = ('G5:1 G5:1 r:2 Bb5:2 G5:2 F5:2 G5:2 r:4 | D5:2 F5:2 G5:2 Bb5:2 B5:1 C6:1 B5:2 G5:4 | '
        'D6:2 C6:2 Bb5:2 F5:2 E5:2 G5:2 C6:4 | A5:4 F#5:4 D5:2 E5:2 F#5:2 A5:2')
OQ_FILL = 'r:12 F5:1 G5:1 Bb5:1 B5:1'   # organ answer in the gaps


def m_old_quarter():
    s = Song('old_quarter', 112, 32, key=('G', MIXO), swing16=0.57, echo=(3, 0.28), room=(0.9, 0.012))
    std_mix(s, lead_echo=0.18)
    s.chords(0, 'G F C G G F C D')
    s.chords(8, 'G F C G G F C D')
    s.chords(16, 'Em7 Am7 Cmaj7 D Em7 Am7 C D7')
    s.chords(24, 'G7 G7 Bb C G7 G7 Bb:2 C:2 D')
    s.mel('lead', 'lead', 0, OQ_A)
    a2 = OQ_A.rsplit('|', 1)[0] + '| ' + OQ_A2_END
    s.mel('lead', 'lead', 8, a2)
    s.mel('lead2', 'lead12', 8, a2, transpose=12, vel=0.4)
    s.mel('lead', 'lead50', 16, OQ_B, vel=0.9)
    s.mel('keys', 'organ', 16, OQ_B, transpose=-12, vel=0.8)
    s.mel('lead', 'lead', 28, OQ_C)
    s.mel('lead2', 'brass', 28, OQ_C, transpose=-12, vel=0.55)
    for b in (3, 11):
        s.mel('keys', 'organ', b, OQ_FILL, vel=0.9)
    # comping
    clav = ['..x...x...x..x.x', '..x...x..x..x.x.']
    s.comp('comp', 'clav', 0, 16, clav, center=65, vel=0.9)
    s.pad('keys', 'organ', 16, 8, 60, vel=0.55)
    s.comp('comp', 'clav', 16, 8, '..x...x...x...x.', center=67, vel=0.6)
    s.comp('comp', 'stab', 24, 8, 'X..x..X.........', center=64, vel=0.9)
    s.comp('comp', 'clav', 26, 6, '..x...x..x..x.x.', center=65, vel=0.8)
    wide_pad(s, 'padsoft', 0, 32, 57, vel=0.7)
    # bass
    s.bassline('bass', 'bassfunk', 0, 16, ['R-.r..O.R.5.7.O.', 'R-.r..O.R..oR.5A'])
    s.bassline('bass', 'bassfunk', 16, 8, ['R-..R-.5R-..3-5-', 'R-..R-.5R-.oR-5A'])
    s.bassline('bass', 'bassfunk', 24, 8, ['R-.R.R-7.R-O.5.4', 'R-.R.R-7.RO.7.5A'])
    # drums
    groove = {'kick': 'X..x..x...X..x..', 'snare': '....X..o.o..X..o', 'hat': 'XxoxXxoxXxoxXxox'}
    groove2 = {'kick': 'X..x..x...X..x..', 'snare': '....X..o.o..X.o.', 'hat': 'XxoxXxoxXxoxXx..', 'ohat': '..............x.'}
    for b0 in (0, 8, 16):
        s.beat(b0, 3, groove)
        s.beat(b0 + 3, 1, groove2)
        s.beat(b0 + 4, 3, groove)
        s.beat(b0 + 7, 1, {'kick': 'X..x..x...X.....', 'snare': '....X..o..xxXxXX', 'hat': 'XxoxXxoxXx......'})
    s.beat(0, 1, {'crash': 'X...............'})
    s.beat(16, 1, {'crash': 'X...............'})
    s.beat(24, 2, {'kick': 'X.........X.....', 'snare': '....X.......X...', 'hat': 'x.x.x.x.x.x.x.x.'})
    s.beat(26, 5, groove)
    s.beat(26, 1, {'crash': 'x...............'})
    s.beat(31, 1, {'kick': 'X..x..x...X..x..', 'snare': '....X..o..x.XxXX', 'hat': 'XxoxXxoxXxox....', 'ohat': '............x...'})
    s.beat(16, 8, {'cowbell': '..o...o...o...o.'})
    return s


# ---- CANAL MARKET: F major calypso/ska, 124 BPM ------------------------------
CM_A = ('C5:2 F5:3 A5:3 G5:2 F5:2 A5:4 | Bb5:3 A5:3 G5:2 F5:2 D5:2 F5:4 | E5:3 G5:3 Bb5:2 A5:2 G5:2 E5:4 | '
        'F5:6 A5:2 C6:4 r:4 | C6:3 A5:3 F5:2 G5:2 A5:2 C6:4 | D6:3 C6:3 Bb5:2 A5:2 G5:2 Bb5:4 | '
        'A5:3 G5:3 E5:2 C5:2 E5:2 G5:4 | F5:8 r:2 C5:2 D5:2 E5:2')
CM_B = ('A5:2 A5:2 r:2 A5:2 G5:2 F5:2 D5:4 | Bb5:2 Bb5:2 r:2 Bb5:2 A5:2 G5:2 D5:4 | C6:3 Bb5:3 G5:2 E5:2 G5:2 C6:4 | '
        'A5:12 r:4 | F5:2 A5:2 D6:4 C6:2 A5:2 F5:4 | G5:2 Bb5:2 D6:4 C6:2 Bb5:2 G5:4 | '
        'D6:3 C6:3 Bb5:2 C6:3 Bb5:3 G5:2 | A5:4 F5:4 C5:4 r:4')


def m_canal_market():
    s = Song('canal_market', 124, 32, key=('F', MAJOR), echo=(3, 0.25), room=(0.8, 0.01), air=-1.5)
    std_mix(s, lead_echo=0.14)
    s.bus('steel', pan=0.08, gain=1.0, echo=0.14, verb=0.22)
    s.bus('mar', pan=-0.35, gain=0.9, echo=0.05, verb=0.2)
    ca = 'F Bb C7 F F Bb C7 F'
    s.chords(0, ca)
    s.chords(8, ca)
    s.chords(16, 'Dm Gm C7 F Dm Gm Bb:2 C7:2 F')
    s.chords(24, ca)
    s.mel('steel', 'steel', 0, CM_A)
    s.mel('steel', 'steel', 8, CM_A)
    s.mel('mar', 'marimba', 8, CM_A, dia=-2, vel=0.8)
    s.mel('steel', 'steel', 16, CM_B)
    s.mel('lead', 'flute', 16, CM_B, transpose=-12, vel=0.55)
    s.mel('steel', 'steel', 24, CM_A, vel=1.05)
    s.mel('lead2', 'lead12', 24, CM_A, transpose=12, vel=0.3, gate=0.6)
    s.mel('mar', 'marimba', 24, CM_A, dia=-2, vel=0.7)
    # skank + organ bubble
    s.comp('comp', 'skank', 0, 32, '..x...x...x...x.', center=67, vel=0.9)
    s.comp('keys', 'organ', 16, 8, '.x.x.x.x.x.x.x.x', center=60, vel=0.5, gate=0.5)
    wide_pad(s, 'padsoft', 0, 32, 58, vel=0.55)
    s.arp('arp', 'marimba', 0, 8, '0.1.2.1.0.2.1.3.', rate=1, center=72, vel=0.4)
    # calypso bass
    s.bassline('bass', 'bass', 0, 32, ['R--5--R-R--5--3-', 'R--5--R-R--5--3-', 'R--5--R-R--5--3-', 'R--5--R-R-3-5-A-'])
    # drums
    g = {'kick': 'X...X...X...X...', 'snare_chip': '....X.......X..o', 'shaker': 'xoxoxoxoxoxoxoxo',
         'clave': 'X..X..X...X.X...'}
    for b0 in (0, 8, 16, 24):
        s.beat(b0, 7, g)
        s.beat(b0 + 7, 1, {'kick': 'X...X...X...X...', 'shaker': 'xoxoxoxoxoxoxoxo',
                           'timbale_hi': '........x.x.xxx.', 'timbale_lo': '..........x...xX'})
        s.beat(b0, 1, {'crash': 'x...............'})
    s.beat(16, 8, {'cowbell': 'x.o.x.o.x.o.x.o.'})
    s.beat(24, 8, {'ohat': '..o...o...o...o.'})
    return s


# ---- IRONWORKS: E minor industrial, 100 BPM ----------------------------------
IW_A = ('E5:6 F#5:2 G5:4 F#5:4 | E5:4 D5:4 B4:8 | C5:4 E5:4 G5:6 F#5:2 | F#5:8 D5:4 A4:4 | '
        'E5:6 F#5:2 G5:4 B5:4 | A5:4 G5:4 F#5:4 E5:4 | G5:6 E5:2 C5:4 E5:4 | D#5:8 F#5:4 B4:4')
IW_B = ('A5:8 C6:4 B5:4 | G5:8 E5:8 | F5:4 A5:4 C6:4 A5:4 | B5:12 r:4 | '
        'E6:6 D6:2 C6:4 A5:4 | B5:6 A5:2 G5:4 E5:4 | F5:4 A5:4 C6:4 E6:4 | D#6:8 B5:4 F#5:4')


def m_ironworks():
    s = Song('ironworks', 100, 28, key=('E', MINOR), echo=(4, 0.3), room=(1.5, 0.02), air=-2.5)
    std_mix(s, lead_echo=0.2, bass_lp=2200)
    s.bus('metal', pan=0.0, gain=1.0, verb=0.3, echo=0.12)
    s.bus('kick', gain=0.45, verb=0.06, hp=36)
    s.bus('lead', gain=1.7, echo=0.2, verb=0.2)
    s.bus('bass', gain=1.7, verb=0.03, lp=2200, hp=36)
    ca = 'Em Em C D Em Em C B'
    s.chords(0, ca)
    s.chords(8, 'Am Em F Em Am Em F B7')
    s.chords(16, 'E5 E5 E5 E5')
    s.chords(20, ca)
    s.mel('lead', 'leadsaw', 0, IW_A, vel=0.95)
    s.mel('lead2', 'lead12', 0, IW_A, transpose=12, vel=0.25)
    s.mel('lead', 'leadsaw', 8, IW_B)
    s.mel('harm', 'lead50', 8, IW_B, transpose=-12, vel=0.5)
    s.mel('lead', 'leadsaw', 20, IW_A)
    s.mel('harm', 'harm', 20, IW_A, dia=-2, vel=0.75)
    wide_pad(s, 'choir', 0, 8, 55, vel=0.8)
    wide_pad(s, 'strings', 8, 8, 57, vel=0.85)
    wide_pad(s, 'choir', 16, 12, 55, vel=0.8)
    s.mel('keys', 'bell', 16, 'E5:8 B4:8 | G5:8 F#5:8 | E5:8 B4:8 | D#5:16', vel=0.55)
    # bass riff
    em1, em2 = 'R-R.R-.bR-.O-5.m', 'R-R.R-.bR-.Om.5R'
    oth, end = 'R-R.R-R.R-.O-5.R', 'R-R.R-R.R-.O5.AW'
    s.bassline('bass', 'basssaw', 0, 8, [em1, em2, oth, oth, em1, em2, oth, end], octave=1, sub=0.25)
    s.bassline('bass', 'basssaw', 8, 8, ['R-R.R-R.R-.O-5.R'] * 7 + [end], octave=1, sub=0.25)
    s.bassline('bass', 'basssaw', 16, 4, ['R-..R-..R-..R-..', 'R-..R-..R-.bR-.b'], octave=1, sub=0.25)
    s.bassline('bass', 'basssaw', 20, 8, [em1, em2, oth, oth, em1, em2, oth, end], octave=1, sub=0.25)
    # drums: heavy half-time + metal shop
    half = {'kick_hard': 'X.....x.X.x.....', 'snare_big': '........X.......', 'hat_chip': 'x.x.x.x.x.x.x.x.',
            'anvil': '..x.......x..x..', 'clank': '......X.......x.'}
    full = {'kick_hard': 'X.x...x.X.x...x.', 'snare_big': '....X.......X...', 'hat_chip': 'xxxxxxxxxxxxxxxx',
            'anvil': '..x.......x.....', 'clank': '......X.....X...', 'pipe': 'x...............'}
    s.beat(0, 7, half)
    s.beat(7, 1, {'kick_hard': 'X.....x.X.......', 'snare_big': '........X.X.XXXX', 'clank': 'x...x...........'})
    s.beat(8, 7, full)
    s.beat(15, 1, {'kick_hard': 'X.x...x.X.......', 'snare_big': '....X...X.XXXXXX', 'tom_lo': '..........x.x...'})
    s.beat(16, 4, {'kick_hard': 'X.......X.......', 'clank': 'X.....x...x.....', 'anvil': '....x.....x..x.x',
                   'pipe': '..x.......x.....', 'chain': '........X.......'})
    s.beat(18, 2, {'hat_chip': 'x.x.x.x.x.x.x.x.'})
    s.beat(19, 1, {'snare_big': '........x.x.XXXX'})
    s.beat(20, 7, dict(half, ohat_chip='......o.......o.'))
    s.beat(27, 1, {'kick_hard': 'X.....x.X.......', 'snare_big': '........X.X.XXXX', 'clank': 'x...x...........'})
    for b in (0, 8, 16, 20):
        s.beat(b, 1, {'crash': 'X...............'})
    for b in (2, 10, 18, 24):
        s.beat(b, 1, {'chain': '........x.......'})
    for b in (3, 11, 17, 23):
        s.beat(b, 1, {'hiss': '............x...'})
    return s


# ---- NEON MILE: A minor synth-pop, 124 BPM -----------------------------------
NM_A = ('E5:4 A5:4 C6:3 B5:3 A5:2 | G5:6 A5:2 E5:8 | E5:2 G5:2 C6:4 B5:2 A5:2 G5:4 | D5:4 G5:4 B5:8 | '
        'A5:3 C6:3 E6:2 D6:4 C6:4 | C6:6 B5:2 A5:4 E5:4 | F5:4 A5:4 D6:4 C6:2 B5:2 | G#5:8 B5:4 E5:4')
NM_B = ('A5:2 C6:2 F6:4 E6:4 C6:4 | D6:6 B5:2 G5:8 | G5:2 B5:2 E6:4 D6:4 B5:4 | C6:12 A5:4 | '
        'A5:2 C6:2 F6:4 G6:4 F6:2 E6:2 | D6:8 B5:4 D6:4 | A5:8 G#5:8 | B5:4 G#5:4 E5:4 D6:4')


def m_neon_mile():
    s = Song('neon_mile', 124, 32, key=('A', MINOR), echo=(3, 0.38), room=(1.4, 0.016), air=-1.5)
    std_mix(s, lead_echo=0.3)
    ca = 'Am Fmaj7 C G Am Fmaj7 Dm E'
    s.chords(0, ca)
    s.chords(8, ca)
    s.chords(16, 'F G Em Am F G Esus4:2 E:2 E')
    s.chords(24, ca)
    s.mel('lead', 'lead50', 0, NM_A, vel=0.8)
    s.mel('lead', 'leadpwm', 8, NM_A)
    s.mel('lead2', 'leadsaw', 8, NM_A, transpose=-12, vel=0.45)
    s.mel('lead', 'leadpwm', 16, NM_B)
    s.mel('harm', 'harm', 16, NM_B, dia=-2, vel=0.7)
    s.mel('lead', 'leadpwm', 24, NM_A, vel=1.05)
    s.mel('harm', 'harm', 24, NM_A, dia=-2, vel=0.8)
    s.mel('lead2', 'leadsaw', 24, NM_A, transpose=-12, vel=0.45)
    wide_pad(s, 'pad', 0, 32, 60, vel=0.9)
    s.arp('arp', 'arp', 0, 32, '0124', rate=1, center=69, vel=0.85)
    s.arp('keys', 'pluck', 16, 8, '0.2.1.3.', rate=1, center=60, vel=0.6)
    s.bassline('bass', 'bassp', 0, 32, ['R.O.R.O.R.O.R.O.', 'R.O.R.O.R.O.R.O.', 'R.O.R.O.R.O.R.O.', 'R.O.R.O.R.O.O.A.'])
    g = {'kick': 'X...X...X...X...', 'snare_gate': '....X.......X...', 'hat': '..x...x...x...x.',
         'shaker': 'oxoooxoooxoooxoo'}
    s.beat(0, 7, {'kick': 'X...X...X...X...', 'hat': '..x...x...x...x.', 'shaker': 'oxoooxoooxoooxoo'})
    s.beat(7, 1, {'kick': 'X...X...X...X...', 'snare_gate': '........x.x.XXXX'})
    for b0 in (8, 16, 24):
        s.beat(b0, 7, g)
        s.beat(b0 + 7, 1, {'kick': 'X...X...X...X...', 'snare_gate': '....X.......X...',
                           'tom_hi': '........X.x.....', 'tom_mid': '..........X.x...', 'tom_lo': '............X.X.'})
    s.beat(16, 8, {'clap': '....X.......X...'})
    s.beat(24, 8, {'ohat': '..o...o...o...o.'})
    for b in range(1, 32, 2):
        s.beat(b, 1, {'zap': '...............x'})
    for b in (0, 8, 16, 24):
        s.beat(b, 1, {'crash': 'X...............'})
    return s


# ---- FLOODGATE: D minor storm, 132 BPM ---------------------------------------
FG_A = ('D5:2 F5:2 A5:4 G5:2 F5:2 E5:2 F5:2 | D5:8 Bb4:4 D5:4 | E5:2 G5:2 C6:4 Bb5:2 A5:2 G5:2 E5:2 | '
        'F5:8 A5:4 D5:4 | D6:4 C6:2 A5:2 F5:4 A5:4 | Bb5:4 A5:2 F5:2 D5:8 | G5:4 Bb5:4 D6:4 C6:2 Bb5:2 | '
        'A5:8 C#6:4 E6:4')
FG_B = ('Bb5:6 A5:2 G5:8 | A5:6 G5:2 F5:8 | F5:4 G5:4 Bb5:4 D6:4 | C#6:12 r:4 | D6:6 C6:2 Bb5:4 G5:4 | '
        'A5:6 F5:2 D5:4 F5:4 | G5:4 Bb5:4 Eb6:8 | E6:4 C#6:4 A5:4 E5:4')


def m_floodgate():
    s = Song('floodgate', 132, 36, key=('D', HMINOR), echo=(3, 0.3), room=(1.3, 0.016), air=-2.0)
    std_mix(s, lead_echo=0.2)
    s.bus('timp', pan=-0.15, gain=1.0, verb=0.3)
    ca = 'Dm Bb C Dm Dm Bb Gm A'
    s.chords(0, ca)
    s.chords(8, ca)
    s.chords(16, 'Gm Dm Bb A Gm Dm Eb A')
    s.chords(24, 'Dm Dm Bb A')
    s.chords(28, ca)
    s.mel('lead', 'lead', 0, FG_A)
    s.mel('lead', 'lead', 8, FG_A)
    s.mel('lead2', 'leadsaw', 8, FG_A, transpose=-12, vel=0.5)
    s.mel('lead', 'lead50', 16, FG_B)
    s.mel('lead2', 'brass', 16, FG_B, transpose=-12, vel=0.6)
    s.mel('lead', 'lead', 28, FG_A, vel=1.05)
    s.mel('harm', 'harm', 28, FG_A, dia=-2, vel=0.8)
    # tremolo strings + pads
    s.comp('comp', 'arp25', 0, 36, 'xoxoxoxoxoxoxoxo', center=62, vel=0.55, gate=0.6)
    wide_pad(s, 'strings', 0, 36, 57, vel=0.8)
    s.arp('arp', 'arp', 24, 4, '0123456789abcdef', rate=1, center=62, span=3, vel=0.8)
    # bass gallop
    gal = 'R-RRR-RRR-RRR-RR'
    s.bassline('bass', 'bassp', 0, 36, [gal, gal, gal, 'R-RRR-RRR-RRO-5A'], octave=2)
    # timpani on downbeats
    for b in range(0, 36, 2):
        ch = s.chord_at(b * 16)
        s.note('timp', 'timp', b * 16, 8, 36 + ch['root'] + (12 if ch['root'] < 2 else 0), 0.9)
    g = {'kick': 'X...X...X...X.x.', 'snare': '....X.......X...', 'hat': 'xxoxxxoxxxoxxxox'}
    for b0, nb in ((0, 8), (8, 8), (16, 8), (28, 8)):
        s.beat(b0, nb - 1, g)
        s.beat(b0 + nb - 1, 1, {'kick': 'X...X...X...X...', 'snare': FILL_SN, 'tom_hi': '........x.......',
                                'tom_lo': '..........x.x...'})
        s.beat(b0, 1, {'crash': 'X...............'})
    s.beat(24, 4, {'kick': 'X.......X.......', 'snare': 'o.o.o.o.o.o.o.o.', 'hat': 'x.x.x.x.x.x.x.x.'})
    s.beat(26, 1, {'snare': 'x.x.x.x.x.x.x.x.'})
    s.beat(27, 1, {'snare': 'xxxxxxxxXXXXXXXX', 'kick': 'X...X...X...X...'})
    s.fx('cym', 28 * 16 - len(drum('crash_rev')) / s.step, drum('crash_rev'), 0.25)
    for b in (0, 16, 28):
        s.fx('fx', b * 16, drum('thunder'), 0.35)
    return s


# ---- WAREHOUSE: C minor, dark pulse, 110 BPM ---------------------------------
WH_A = ('G5:4 Ab5:4 G5:4 D5:4 | Eb5:12 r:4 | C5:4 Eb5:4 Ab5:4 G5:4 | F5:8 Eb5:8 | '
        'C6:4 Ab5:4 F5:8 | Ab5:6 G5:2 F5:8 | G5:4 B4:4 D5:4 F5:4 | Ab5:8 G5:8')
WH_B = ('C6:6 Bb5:2 G5:8 | Ab5:6 F5:2 Db6:8 | C6:4 Eb6:4 D6:4 C6:4 | Db6:12 r:4 | '
        'Eb6:6 C6:2 Ab5:8 | F6:4 Eb6:4 C6:4 Ab5:4 | F5:4 Ab5:4 C6:8 | B5:8 D6:4 F6:4')
WH_BELL = 'G5:4 Ab5:4 G5:8 | r:16 | C5:4 Eb5:4 Ab5:8 | r:16 | C6:4 Ab5:4 F5:8 | r:16 | G5:4 B4:4 D5:8 | r:16'


def m_warehouse():
    s = Song('warehouse', 110, 32, key=('C', HMINOR), echo=(3, 0.42), room=(1.8, 0.025), air=-3.0)
    std_mix(s, lead_echo=0.32, bass_lp=1400)
    s.bus('metal', pan=0.0, gain=0.9, verb=0.4, echo=0.2)
    ca = 'Cm Cm Ab Ab Fm Fm G G'
    s.chords(0, ca)
    s.chords(8, ca)
    s.chords(16, 'Cm Db Cm Db Ab Fm Dbmaj7 G')
    s.chords(24, ca)
    eerie = dict(vib=(28, 4.6, 0.25))
    s.mel('keys', 'bell', 0, WH_BELL, vel=0.7)
    s.mel('lead', 'lead12', 8, WH_A, **eerie)
    s.mel('lead2', 'flute', 8, WH_A, transpose=-12, vel=0.5)
    s.mel('lead', 'leadsaw', 16, WH_B, vel=0.9)
    s.mel('harm', 'lead12', 16, WH_B, transpose=-12, vel=0.4, **eerie)
    s.mel('lead', 'lead12', 24, WH_A, vel=1.05, **eerie)
    s.mel('lead2', 'leadsaw', 24, WH_A, transpose=-12, vel=0.5)
    s.mel('keys', 'bell', 24, WH_BELL, transpose=12, vel=0.4)
    wide_pad(s, 'choir', 0, 16, 55, vel=0.9)
    wide_pad(s, 'strings', 16, 8, 57, vel=0.9)
    wide_pad(s, 'choir', 24, 8, 55, vel=0.9)
    s.arp('arp', 'arp', 24, 8, '0.1.2.1.', rate=1, center=60, vel=0.6)
    s.bassline('bass', 'bassp', 0, 32, ['R.r.R.r.R.r.R.r.', 'R.r.R.r.R.r.R.rA'], octave=2)
    s.bassline('bass', 'basssaw', 16, 8, ['R-------R-------'], octave=1, vel=0.5, sub=0.15)
    heart = {'kick_soft': 'X..x............', 'hat': 'o.o.o.o.o.o.o.o.'}
    full = {'kick': 'X..x......X.....', 'snare_big': '........X.......', 'hat': 'o.x.o.x.o.x.o.x.',
            'rim': '......o.......o.'}
    s.beat(0, 8, heart)
    s.beat(8, 7, {'kick_soft': 'X..x......X.....', 'snare_big': '........X.......', 'hat': 'o.o.o.o.o.o.o.o.'})
    s.beat(15, 1, {'kick_soft': 'X..x............', 'snare_big': '........x...x.xx'})
    s.beat(16, 8, full)
    s.beat(24, 7, dict(full, ohat='..............o.'))
    s.beat(31, 1, {'kick': 'X..x............', 'tom_lo': '........X..X..X.', 'tom_mid': '..........X..X..'})
    for b in range(0, 32, 4):
        s.beat(b, 1, {'pipe': 'x...............'})
    for b in range(2, 32, 4):
        s.beat(b, 1, {'clank': '..........o.....', 'chain': '....o...........'})
    for b in (8, 16, 24):
        s.beat(b, 1, {'crash': 'x...............'})
    return s


# ---- UNDERLINE: D minor subway tunnels, 96 BPM -------------------------------
UL_A = ('D5:6 F5:2 A5:8 | G5:4 F5:4 E5:8 | D5:6 C5:2 A4:8 | r:8 E5:4 F5:4 | '
        'D5:6 F5:2 A5:6 C6:2 | Bb5:4 A5:4 G5:8 | F5:4 E5:4 D5:4 C5:4 | D5:16')
UL_B = ('F5:4 A5:4 C6:8 | Bb5:6 A5:2 G5:8 | A5:4 C6:4 E6:8 | D6:12 r:4 | '
        'Bb5:4 D6:4 F6:8 | E6:6 D6:2 C6:8 | Bb5:4 A5:4 G5:4 E5:4 | A5:16')
UL_BELL = 'D6:8 A5:8 | F5:16 | D6:8 A5:8 | E5:16 | D6:8 A5:8 | G5:16 | F5:8 E5:8 | D5:16'


def m_underline():
    s = Song('underline', 96, 32, key=('D', MINOR), echo=(3, 0.48), room=(2.2, 0.03), air=-3.5)
    std_mix(s, lead_echo=0.38, bass_lp=1200)
    s.bus('metal', pan=0.0, gain=0.85, verb=0.55, echo=0.25)
    ca = 'Dm Dm Bb Bb Gm Gm A A'
    s.chords(0, ca)
    s.chords(8, ca)
    s.chords(16, 'Bb C Dm Dm Gm A Dm A')
    s.chords(24, ca)
    drip = dict(vib=(24, 4.2, 0.22))
    s.mel('keys', 'bell', 0, UL_BELL, vel=0.65)
    s.mel('lead', 'flute', 8, UL_A, vel=0.85, **drip)
    s.mel('keys', 'bell', 8, UL_BELL, transpose=12, vel=0.35)
    s.mel('lead', 'lead12', 16, UL_B, vel=0.95, **drip)
    s.mel('harm', 'flute', 16, UL_B, transpose=-12, vel=0.4)
    s.mel('lead', 'leadsaw', 24, UL_A, vel=0.9)
    s.mel('lead2', 'lead12', 24, UL_A, transpose=-12, vel=0.45, **drip)
    wide_pad(s, 'choir', 0, 8, 50, vel=0.8)
    wide_pad(s, 'strings', 8, 16, 50, vel=0.75)
    wide_pad(s, 'choir', 24, 8, 50, vel=0.85)
    s.arp('arp', 'arp', 16, 16, '0.2.1.2.', rate=1, center=62, vel=0.5)
    s.bassline('bass', 'bassp', 0, 32, ['R...R.r.R...R.r.', 'R...R.r.R.r.R.rA'], octave=2)
    s.bassline('bass', 'basssaw', 16, 8, ['R-------R-------'], octave=1, vel=0.45, sub=0.2)
    rumble = {'kick_soft': 'X.......X..x....', 'hat': '..o...o...o...o.'}
    groove = {'kick': 'X.....x...X.....', 'snare_big': '....X.......X...', 'hat': 'o.x.o.x.o.x.o.xo',
              'rim': '..........o.....'}
    s.beat(0, 8, rumble)
    s.beat(8, 7, dict(rumble, snare_big='....x.......x...'))
    s.beat(15, 1, {'kick_soft': 'X...............', 'tom_lo': '........X..X.XX.'})
    s.beat(16, 8, groove)
    s.beat(24, 7, dict(groove, ohat='......o.......o.'))
    s.beat(31, 1, {'kick': 'X..x............', 'tom_mid': '....X..X..X..X..', 'tom_lo': '..X..X..X..X..X.'})
    for b in range(0, 32, 2):
        s.beat(b, 1, {'pipe': '..........x.....'})
    for b in range(1, 32, 4):
        s.beat(b, 1, {'clank': '......o.........', 'chain': '..............o.'})
    for b in (8, 16, 24):
        s.beat(b, 1, {'crash': 'x...............'})
    return s


# ---- SAFE HUB: F major jazzy diner, 92 BPM, swung ----------------------------
SH_A = ('A5:4 C6:2 E6:6 D6:2 C6:2 | A5:6 F5:2 D5:8 | Bb5:2 A5:2 G5:2 F5:2 D5:4 F5:4 | E5:8 r:2 G5:2 Bb5:2 C6:2 | '
        'A5:4 C6:2 E6:4 G6:2 F6:4 | E6:4 D6:2 C6:2 A5:8 | Bb5:4 D6:2 F6:2 E6:4 D6:4 | C6:8 r:8')
SH_A2_END = 'C6:4 Bb5:2 G5:2 E5:8'
SH_B = ('D6:6 C6:2 A5:4 F5:4 | Db6:6 C6:2 G5:8 | C6:4 E6:4 G6:4 E6:4 | F#6:8 D6:4 C6:4 | '
        'Bb5:6 A5:2 G5:4 F5:4 | E5:4 G5:4 Bb5:4 D6:4 | C6:6 A5:2 F#5:4 A5:4 | Bb5:4 G5:4 E5:4 C5:4')


def m_safe_hub():
    s = Song('safe_hub', 92, 24, key=('F', MAJOR), swing8=0.64, echo=(6, 0.22), room=(1.0, 0.012),
             air=-3.0, target=-17.0)
    std_mix(s, lead_echo=0.12, bass_lp=1800)
    s.bus('keys', pan=-0.25, gain=1.0, echo=0.05, verb=0.22)
    s.bus('bass', gain=0.75, verb=0.04, lp=1800)
    ca = 'Fmaj7 Dm7 Gm7 C7 Fmaj7 Dm7 Gm7 C7'
    s.chords(0, ca)
    s.chords(8, ca)
    s.chords(16, 'Bbmaj7 Bbm6 Am7 D7 Gm7 C7 Fmaj7:2 D7:2 Gm7:2 C7:2')
    s.mel('lead', 'vibes', 0, SH_A)
    a2 = SH_A.rsplit('|', 1)[0] + '| ' + SH_A2_END
    s.mel('lead', 'vibes', 8, a2)
    s.mel('lead2', 'flute', 8, a2, transpose=-12, vel=0.35)
    s.mel('lead', 'vibes', 16, SH_B)
    s.mel('harm', 'lead50', 16, SH_B, transpose=-12, vel=0.3, gate=0.7)
    s.comp('keys', 'epiano', 0, 24, ['x-----x---......', '..x-....x-----..'], center=60, vel=0.8)
    wide_pad(s, 'padsoft', 0, 24, 55, vel=0.45)
    walk = ['R---3---5---A---', 'R---5---6---A---', 'R---O---5---W---', 'R---3---5---A---']
    s.bassline('bass', 'basswalk', 0, 16, walk, octave=2)
    s.bassline('bass', 'basswalk', 16, 6, walk, octave=2)
    s.bassline('bass', 'basswalk', 22, 2, ['R---5---R---A---'], octave=2)
    g = {'ride': 'o...X.o.o...X.o.', 'hat': '....x.......x...', 'brush': 'o...o...o...o...',
         'kick_soft': 'o.......o.......'}
    s.beat(0, 7, g)
    s.beat(7, 1, dict(g, brush_tap='..........x.x.xx'))
    s.beat(8, 16, dict(g, rim='............x...'))
    s.beat(15, 1, {'brush_tap': '..........x..xx.'})
    s.beat(23, 1, {'brush_tap': '........x.x.x.xx'})
    return s


# ---- BOSS: F minor gang-boss fight, 150 BPM ----------------------------------
BOSS_RIFF = ('F4:2 F4:1 F4:1 Ab4:2 F4:2 B4:2 C5:2 Eb5:2 C5:2 | '
             'F4:2 F4:1 F4:1 Ab4:2 F4:2 Db5:2 C5:2 Bb4:2 G4:2')
BOSS_A = ('C6:4 Ab5:2 F5:2 C6:2 Db6:2 C6:4 | Ab5:6 F5:2 Db5:8 | Eb5:2 G5:2 Bb5:4 Eb6:4 Db6:2 C6:2 | E5:4 G5:4 C6:8 | '
          'F6:4 Eb6:2 C6:2 Ab5:4 C6:4 | Db6:6 C6:2 Ab5:8 | Bb5:2 C6:2 Db6:4 F6:4 Eb6:2 Db6:2 | C6:4 Bb5:2 G5:2 E5:4 G5:4')
BOSS_B = ('F5:2 F5:2 Bb5:4 Db6:4 C6:4 | Ab5:2 Ab5:2 C6:4 F6:4 Eb6:4 | Db6:4 Bb5:4 Gb5:4 Bb5:4 | C6:4 E6:4 G6:8 | '
          'F6:6 Db6:2 Bb5:8 | C6:6 Ab5:2 F5:8 | Ab5:4 Db6:4 F6:4 Ab6:4 | G6:4 E6:4 C6:4 Bb5:4')


def m_boss():
    s = Song('boss', 150, 36, key=('F', HMINOR), echo=(3, 0.25), room=(1.0, 0.012), air=-2.0)
    std_mix(s, lead_echo=0.15, bass_lp=2600)
    s.chords(0, 'Fm Fm Fm Fm')
    s.chords(4, 'Fm Db Eb C Fm Db Bbm C7')
    s.chords(12, 'Bbm Fm Gb C Bbm Fm Db C7')
    s.chords(20, 'Fm Db Eb C Fm Db Bbm C7')
    s.chords(28, 'Fm Fm Fm Fm')
    s.chords(32, 'Db Eb C C7')
    for b in (0, 2, 28, 30):
        s.mel('lead', 'lead', b, BOSS_RIFF, vel=0.9)
        s.mel('bass', 'basssaw', b, BOSS_RIFF, transpose=-24)
        s.mel('lead2', 'stab', b, BOSS_RIFF, transpose=-12, vel=0.7)
    s.mel('lead', 'lead', 4, BOSS_A)
    s.mel('lead2', 'leadsaw', 4, BOSS_A, transpose=-12, vel=0.4)
    s.mel('lead', 'leadpwm', 12, BOSS_B)
    s.mel('harm', 'brass', 12, BOSS_B, transpose=-12, vel=0.55)
    s.mel('lead', 'lead', 20, BOSS_A, vel=1.05)
    s.mel('harm', 'harm', 20, BOSS_A, dia=-2, vel=0.75)
    s.mel('lead', 'brass', 32, 'Ab5:4 r:2 Ab5:2 Ab5:4 F5:4 | Bb5:4 r:2 Bb5:2 Bb5:4 G5:4 | '
                               'C6:4 r:2 C6:2 C6:4 E5:4 | G5:4 Bb5:4 C6:4 E6:4', vel=0.9)
    wide_pad(s, 'strings', 4, 32, 58, vel=0.75)
    s.arp('arp', 'arp', 12, 8, '0123', rate=1, center=72, vel=0.7)
    drive = ['RrOrRrOrRrOrRrOr', 'RrOrRrOrRrOrRrOA']
    s.bassline('bass', 'bassp', 4, 24, drive)
    s.bassline('bass', 'bassp', 32, 4, ['R.R.R.R.R.R.R.R.', 'R.R.R.R.R.R.RRAA'])
    rock = {'kick': 'X.x...x.X.x...x.', 'snare': '....X.......X...', 'hat': 'x.x.x.x.x.x.x.x.'}
    riffbeat = {'kick': 'X..X..X.X..X..X.', 'snare': '....X.......X...', 'hat': 'x.x.x.x.x.x.x.x.'}
    s.beat(0, 4, riffbeat)
    s.beat(28, 4, riffbeat)
    for b0 in (4, 12, 20):
        s.beat(b0, 7, rock)
        s.beat(b0 + 7, 1, {'kick': 'X.x...x.X.......', 'snare': FILL_SN, 'tom_hi': '........x.......',
                           'tom_mid': '..........x.....', 'tom_lo': '............x.x.'})
        s.beat(b0, 1, {'crash': 'X...............'})
    s.beat(12, 8, {'ohat': '..............o.'})
    s.beat(32, 3, {'kick': 'X...X...X...X...', 'snare': '....X.......X.x.', 'hat': 'xxxxxxxxxxxxxxxx'})
    s.beat(35, 1, {'kick': 'X...X...X...X...', 'snare': 'xxxxxxxxXXXXXXXX'})
    s.beat(0, 1, {'crash': 'X...............'})
    s.beat(28, 1, {'crash': 'X...............'})
    s.fx('cym', 36 * 16 - len(drum('crash_rev')) / s.step, drum('crash_rev'), 0.25)
    return s


# ---- ROOK: B minor final boss, 140 BPM ---------------------------------------
ROOK_A = ('B4:4 D5:4 F#5:6 E5:2 | D5:4 C#5:4 B4:8 | G5:4 F#5:2 E5:2 D5:4 B4:4 | C#5:4 E5:4 F#5:8 | '
          'G5:4 B5:4 E6:6 D6:2 | D6:4 B5:4 G5:8 | A#5:4 C#6:4 F#6:6 E6:2 | E6:4 C#6:4 A#5:4 F#5:4')
ROOK_B = ('F#5:6 A5:2 D6:8 | C#6:6 B5:2 A5:8 | B5:4 D6:4 F#6:4 E6:2 D6:2 | C#6:12 A5:4 | '
          'B5:6 D6:2 G6:8 | F#6:6 E6:2 D6:8 | E6:4 D6:4 B5:4 G5:4 | A#5:8 C#6:4 F#6:4')
ROOK_COUNTER = 'D5:16 | C#5:16 | B4:16 | A4:16 | B4:16 | A4:16 | G4:16 | A#4:16'
ROOK_RIFF = ('B3:2 B3:1 B3:1 D4:2 B3:2 F#4:2 E4:2 D4:2 C#4:2 | '
             'C4:2 C4:1 C4:1 E4:2 C4:2 G4:2 E4:2 D4:2 C#4:2')
ROOK_C_TOP = 'r:16 | r:16 | r:16 | r:16 | B5:16 | A#5:16 | G5:8 B5:8 | A#5:4 C#6:4 E6:4 F#6:4'


def m_rook():
    s = Song('rook', 140, 44, key=('B', HMINOR), echo=(3, 0.28), room=(1.7, 0.02), air=-2.0)
    std_mix(s, lead_echo=0.2, bass_lp=2400)
    s.bus('timp', pan=-0.2, gain=1.0, verb=0.35)
    s.bus('bells', pan=0.3, gain=0.8, verb=0.4, echo=0.1)
    s.bus('choirL', pan=-0.5, gain=1.0, verb=0.4)
    s.bus('choirR', pan=0.5, gain=1.0, verb=0.4)
    ca = 'Bm Bm/A G F# Em G F# F#7'
    s.chords(0, 'Bm G Em F#')
    s.chords(4, ca)
    s.chords(12, ca)
    s.chords(20, 'D A Bm F#m G D Em F#')
    s.chords(28, 'Bm C Bm C G F# Em F#7')
    s.chords(36, ca)
    # intro toll
    s.mel('bells', 'bell', 0, 'B5:16 | B5:16 | G5:16 | F#5:16')
    s.mel('bells', 'bell', 0, 'F#5:16 | D5:16 | B4:16 | A#4:16', vel=0.7)
    # themes
    s.mel('lead', 'lead', 4, ROOK_A)
    s.mel('lead2', 'leadsaw', 4, ROOK_A, transpose=-12, vel=0.4)
    s.mel('lead', 'leadpwm', 12, ROOK_A)
    s.mel('harm', 'brass', 12, ROOK_A, transpose=-12, vel=0.5)
    s.mel('lead', 'lead', 20, ROOK_B)
    s.mel('harm', 'brass', 20, ROOK_COUNTER, vel=0.7)
    s.mel('lead2', 'leadsaw', 20, ROOK_B, transpose=-12, vel=0.4)
    for b in (28, 30, 32, 34):
        s.mel('bass', 'basssaw', b, ROOK_RIFF, transpose=-12)
        s.mel('lead2', 'stab', b, ROOK_RIFF, vel=0.8)
    s.mel('lead', 'leadsaw', 28, ROOK_C_TOP)
    s.mel('lead', 'lead', 36, ROOK_A, vel=1.05)
    s.mel('harm', 'harm', 36, ROOK_A, dia=-2, vel=0.8)
    s.mel('lead2', 'brass', 36, ROOK_A, transpose=-12, vel=0.5)
    s.mel('bells', 'bell', 36, 'B5:16 | A5:16 | G5:16 | F#5:16 | E5:16 | G5:16 | F#5:16 | A#5:16', vel=0.5)
    # beds
    s.pad('choirL', 'choir', 0, 44, 57)
    s.pad('choirR', 'choir', 0, 44, 57, detune=8)
    wide_pad(s, 'strings', 12, 16, 62, vel=0.75)
    wide_pad(s, 'strings', 36, 8, 62, vel=0.8)
    s.pad('keys', 'organ', 28, 8, 60, vel=0.6)
    s.arp('arp', 'arp', 12, 8, '0124', rate=1, center=70, vel=0.7)
    s.arp('arp', 'arp', 36, 8, '0124', rate=1, center=70, vel=0.8)
    for b in range(0, 44, 2):
        ch = s.chord_at(b * 16)
        s.note('timp', 'timp', b * 16, 8, 36 + ch['root'] + (0 if ch['root'] >= 4 else 12), 0.85)
    # bass
    drive = ['R.RoR.RoR.RoR.Ro', 'R.RoR.RoR.RoO.5A']
    s.bassline('bass', 'bassp', 4, 24, drive)
    s.bassline('bass', 'bassp', 36, 8, drive)
    s.bassline('bass', 'bass', 0, 4, ['R---------------'], octave=1)
    # drums
    g = {'kick': 'X..x..X.X..x..X.', 'snare': '....X.......X...', 'hat': 'xxoxxxoxxxoxxxox'}
    s.beat(0, 3, {'tom_lo': 'x...............'})
    s.beat(3, 1, {'tom_lo': 'x.x.x.x.xxxxXXXX', 'tom_mid': '........x.x.x.x.'})
    for b0, nb in ((4, 8), (12, 8), (20, 8), (36, 8)):
        s.beat(b0, nb - 1, g)
        s.beat(b0 + nb - 1, 1, {'kick': 'X..x..X.X.......', 'snare': FILL_SN, 'tom_hi': '........X.......',
                                'tom_mid': '..........X.....', 'tom_lo': '............X.X.'})
        s.beat(b0, 1, {'crash': 'X...............'})
    s.beat(36, 8, {'ohat': '..o...o...o...o.'})
    s.beat(28, 7, {'kick': 'X.X.X.X.X.X.X.X.', 'snare': '....X.......X...', 'hat': 'x.x.x.x.x.x.x.x.'})
    s.beat(35, 1, {'kick': 'X.X.X.X.X.......', 'snare': 'xxxxxxxxXXXXXXXX'})
    s.beat(28, 1, {'crash': 'X...............'})
    s.fx('cym', 4 * 16 - len(drum('crash_rev')) / s.step, drum('crash_rev'), 0.22)
    return s


# ---- SETBACK: G minor, somber, 76 BPM ----------------------------------------
SB_M = ('D5:8 Bb4:4 G4:4 | G4:6 Bb4:2 Eb5:8 | D5:4 C5:4 Eb5:4 G4:4 | F#4:12 r:4 | '
        'D5:8 G5:4 F5:2 D5:2 | Eb5:8 Bb4:8 | C5:6 Eb5:2 G5:8 | F#5:8 r:8 | '
        'G5:6 F5:2 Eb5:8 | Eb5:6 D5:2 C5:8 | Bb4:8 D5:8 | C5:4 A4:4 F#4:8')


def m_setback():
    s = Song('setback', 76, 12, key=('G', HMINOR), echo=(6, 0.3), room=(1.9, 0.02), air=-2.0, target=-18.0)
    std_mix(s, lead_echo=0.25, bass_lp=900)
    s.chords(0, 'Gm Eb Cm D Gm Eb Am7b5 D Eb Cm Gm/D D7')
    s.mel('lead', 'flute', 0, SB_M)
    s.mel('harm', 'flute', 8, SB_M.split('|', 8)[-1], dia=-2, vel=0.5)
    s.arp('keys', 'epiano', 0, 12, '0121', rate=2, center=60, vel=0.75, gate=1.0)
    s.mel('arp', 'bell', 4, 'D6:8 r:8 | G5:8 r:8 | Eb6:8 r:8 | D6:16 | G6:8 r:8 | Eb6:8 r:8 | D6:8 r:8 | A5:16', vel=0.35)
    wide_pad(s, 'strings', 0, 12, 52, vel=0.6)
    s.bassline('bass', 'basswalk', 0, 12, ['R-------R-------', 'R-------5-------'], octave=2, vel=0.8, gate=0.98)
    s.beat(0, 12, {'heart': 'X.......X.......', 'tick': 'X.x.X.x.X.x.X.x.'}, vel=0.8)
    s.beat(3, 1, {'tom_lo': '............o...'})
    s.beat(7, 1, {'tom_lo': '........o...o...'})
    s.beat(11, 1, {'tom_lo': '........o.o.x.x.'})
    return s


# ---- ENDING: D major credits, 96 BPM (reprises the title theme) --------------
END_B = ('D5:4 G5:4 B5:6 A5:2 | A5:4 E5:4 C#5:8 | C#5:4 F#5:4 A5:6 B5:2 | F#5:12 D5:4 | '
         'G5:4 B5:4 E6:6 D6:2 | C#6:4 B5:4 A5:8 | F#5:4 A5:4 D6:8 | C6:8 A5:4 F#5:4')
END_C = ('B5:6 A5:2 G5:4 D5:4 | Bb5:6 A5:2 G5:4 E5:4 | F#5:4 A5:4 D6:4 C#6:2 B5:2 | A5:12 F#5:4 | '
         'G5:4 B5:4 D6:4 E6:4 | C#6:6 B5:2 A5:4 G5:4 | F#5:8 E5:4 D5:4 | E5:4 G5:4 A5:4 C#6:4')


def m_ending():
    s = Song('ending', 96, 32, key=('D', MAJOR), echo=(3, 0.28), room=(1.5, 0.018), air=-2.5)
    std_mix(s, lead_echo=0.2)
    s.chords(0, TITLE_CH_A)
    s.chords(8, 'G A F#m Bm Em A D D7')
    s.chords(16, 'G Gm6 D/F# Bm7 Em7 A7 D A7')
    s.chords(24, TITLE_CH_B)
    # S1: triumphant title reprise
    s.mel('lead', 'brass', 0, TITLE_A, vel=1.0)
    s.mel('lead2', 'lead', 0, TITLE_A, transpose=12, vel=0.35)
    s.mel('harm', 'harm', 0, TITLE_A, dia=-2, vel=0.7)
    # S2: credits melody
    s.mel('lead', 'lead50', 8, END_B)
    s.mel('lead2', 'flute', 8, END_B, transpose=-12, vel=0.4)
    # S3: warm
    s.mel('lead', 'vibes', 16, END_C)
    s.mel('lead2', 'flute', 16, END_C, vel=0.45)
    # S4: title bridge, building back to the reprise
    s.mel('lead', 'lead', 24, TITLE_B)
    s.mel('harm', 'brass', 24, TITLE_B, transpose=-12, vel=0.55)
    s.mel('keys', 'bell', 24, 'D6:16 | B5:16 | A5:16 | C#6:16 | B5:16 | D6:16 | E6:16 | E6:8 C#6:8', vel=0.5)
    wide_pad(s, 'strings', 0, 32, 60, vel=0.8)
    s.comp('comp', 'brass', 0, 8, 'X-----x-..x-x-..', center=62, vel=0.55)
    s.comp('keys', 'epiano', 8, 16, ['x-----x---......', '..x-....x-----..'], center=62, vel=0.7)
    s.arp('arp', 'arp', 24, 8, '02130213', rate=2, center=74, vel=0.7)
    s.bassline('bass', 'bass', 0, 8, ['R.R.R.R.R.R.O.R.'] * 3 + ['R.R.R.R.R.O.R.A.'])
    s.bassline('bass', 'bass', 8, 8, ['R--R--O-R--5--O-', 'R--R--O-R--5-.A-'])
    s.bassline('bass', 'basswalk', 16, 8, ['R---5---3---A---'])
    s.bassline('bass', 'bass', 24, 8, ['R.R.R.R.R.R.O.R.'] * 3 + ['R.R.R.R.R.O.R.A.'])
    full = {'kick': 'X.......X.x.....', 'snare': '....X.......X...', 'hat': 'x.x.x.x.x.x.x.x.'}
    soft = {'kick_soft': 'X.....x...x.....', 'rim': '....x.......x...', 'hat': 'x.xox.xox.xox.xo'}
    warm = {'ride': 'o...x.o.o...x.o.', 'brush': 'o...o...o...o...', 'kick_soft': 'o.......o.......'}
    for b0, pat in ((0, full), (8, soft), (16, warm), (24, full)):
        s.beat(b0, 7, pat)
        s.beat(b0, 1, {'crash': 'X...............' if pat is full else 'o...............'})
    s.beat(7, 1, {'kick': 'X.......X.......', 'snare': FILL_SN, 'tom_lo': '..........x.x...'})
    s.beat(15, 1, {'kick_soft': 'X.....x.........', 'rim': '....x...x.x.x.x.'})
    s.beat(23, 1, {'brush_tap': '........x.x.x.xx', 'kick_soft': 'o...............'})
    s.beat(31, 1, {'kick': 'X.......X.......', 'snare': FILL_SN, 'tom_hi': '........x.......', 'tom_lo': '..........x.x...'})
    s.beat(24, 8, {'ohat': '..o...o...o...o.'})
    return s


# ---- ACT IV: "WALK ME WEST" (in the story: words and music by W. Moss, 1959) --
# The title theme as a waltz.  Every version shares this setting, one note per syllable ("-" holds
# the syllable over a second note).  Both times the word "west" is the F#5, the major third.
#
#   up-beat     | 1               | 2              | 3         | 4
#   Walk  me    | WEST  where the | STREET  runs   | OUT -     |      Where the
#   A4    D5    | F#5   E5    D5  | E5      F#5    | D5  B4    |      G5    F#5
#               | LAMPS   lean    | DOWN  to   the | SEA       |      If    you're
#               | E5      D5      | B4    C#5  E5  | A5        |      A4    D5
#               | EAR-  ly  don't | HANG  a- -     | BOUT      |      If    you're
#               | F#5   E5  D5    | A5    G5 F#5   | C#5       |      D5    G5
#               | LATE    walk -  | WEST    to     | ME - - - -       (first time: left open)
#               | B5      A5 G5   | F#5     E5     | E5 D5 C#5 D5 E5
#                                                  | D5               (second time: home)
WMW_UP = 'r:4 A4:4 D5:4 | '
WMW_LINES = ('F#5:8 E5:2 D5:2 | E5:8 F#5:4 | D5:8 B4:4 | _:4 G5:4 F#5:4 | '
             'E5:8 D5:4 | B4:8 C#5:2 E5:2 | A5:12 | _:4 A4:4 D5:4 | '
             'F#5:8 E5:2 D5:2 | A5:8 G5:2 F#5:2 | C#5:12 | r:4 D5:4 G5:4 | '
             'B5:8 A5:2 G5:2 | F#5:8 E5:4 | ')
WMW_OPEN = 'E5:2 D5:2 C#5:2 D5:2 E5:4 | '
WMW_HOME = 'D5:12 | '
WMW_VOWELS = 'o i e e r i r a -  e r a i a u r i  i o r i o a r - a  i o e o - e u '
WMW_CH = 'D A/C# Bm7 Bm7/A:1 G/A:2 G6 E7/G# A A7:1 A7sus4:2 D F#m F#m/C# D7/C:1 D7sus4/C:2 '
WMW_CH_OPEN = 'G/B D/A A7 A7'
WMW_CH_HOME = 'G/B:2 Gm6/Bb:1 D/A:2 A7:1 D:2 Gm6/D:1 D69'      # the bass walks down C# C B Bb A, and home
WMW_LOW = 'D3 C#3 B2 A2 G2 G#2 A2 A2 D3 F#2 C#3 C3 B2 A2 A2 A2'
WMW_BASS = ('D3:8 A2:4 | C#3:8 A2:4 | B2:8 F#2:4 | A2:8 A2:4 | G2:8 D3:4 | G#2:8 B2:4 | A2:8 E2:4 | A2:4 E2:4 A2:4 | '
            'D3:8 A2:4 | F#2:8 A2:4 | C#3:8 F#2:4 | C3:8 A2:4 | ')
WMW_MID = ('G5:6 F#5:2 G5:2 A5:2 | B5:6 A5:2 G5:4 | F#5:8 A5:4 | F#5:4 B4:4 E5:4 | '
           'G5:4 B5:4 D6:4 | D6:6 Bb5:2 G5:4 | F#5:8 G#5:4 | A5:4 r:8')
WMW_MID_CLAR = ('r:4 B4:4 D5:4 | C#5:8 E5:4 | A4:4 C#5:4 A4:4 | B4:8 r:4 | '
                'B4:8 D5:4 | Bb4:8 D5:4 | B4:8 D5:4 | C#5:4 D5:8')
WMW_VIBES = ('r:12 | r:12 | r:4 F#5:2 B5:2 D6:4 | A5:4 r:8 | r:12 | r:12 | r:4 E5:2 A5:2 C#6:4 | G5:4 r:8 | '
             'r:12 | r:12 | r:4 A5:2 C#6:2 E6:4 | C6:8 A5:4 | r:12 | r:12 | r:12 | r:4 B4:4 E5:4')
WMW_STRINGS = ('A5:12 | E5:12 | r:4 F#5:4 A5:4 | B5:8 A5:4 | G5:12 | G#5:12 | A5:4 C#6:4 E6:4 | _:4 C#6:4 G5:4 | '
               'F#5:12 | A5:12 | r:4 A5:4 C#6:4 | D6:12 | D6:8 E6:4 | F#6:8 G6:4 | F#6:8 E6:4 | D6:12')
WMW_BREATHS = (WMW_UP + WMW_LINES).replace('_:4', '_:2 r:2')


def rolled(s, bus, inst, bar, notes, vel=0.6, spread=0.45, dur=None):
    """A chord rolled from the bottom to the top."""
    for k, p in enumerate(notes.split()):
        s.note(bus, inst, bar * s.bar + spread * k, (dur or s.bar) - spread * k, p, vel * (1.0 + 0.05 * k), 1.0)


def dance_band(s):
    s.bus('lead', pan=0.0, gain=1.0, echo=0.05, verb=0.3)
    s.bus('lead2', pan=0.06, gain=0.8, echo=0.04, verb=0.3)
    s.bus('vib', pan=-0.34, gain=0.62, echo=0.08, verb=0.32)
    s.bus('pno', pan=0.3, gain=1.0, verb=0.22, lp=4200)
    s.bus('clar', pan=0.42, gain=0.6, verb=0.32)
    s.bus('vln', pan=0.24, gain=0.85, verb=0.42, lp=6000, width=11)
    s.bus('bass', gain=0.84, verb=0.05, lp=1500)
    s.bus('padL', pan=-0.65, gain=1.15, verb=0.4, lp=4200)
    s.bus('padR', pan=0.65, gain=1.15, verb=0.4, lp=4200)


def m_walk_me_west():
    s = Song('walk_me_west', 84, 44, beats=3, key=('D', MAJOR), swing8=0.6, echo=(4, 0.16), room=(1.6, 0.018),
             air=-0.5, target=-17.0, post=lambda x: old_record(x, 'walk_me_west'),
             tempo=[(0, 1.0), (37.5, 1.0), (39, 0.94), (40, 0.86), (41.5, 0.84), (43, 0.93), (44, 1.0)])
    dance_band(s)
    s.chords(0, 'D A7:1 A7sus4:2')
    s.chords(2, WMW_CH + WMW_CH_OPEN)
    s.chords(18, 'Em7 A9 F#m7/D Bm7 G Gm6 E9/G# A7:1 A7sus4:2')
    s.chords(26, WMW_CH + WMW_CH_HOME)
    s.chords(42, 'D69 D69')
    # the voice: verse, a rest while the vibraphone sings, verse and home
    s.sing('lead', 1, WMW_BREATHS + WMW_OPEN + '_:4 r:8', WMW_VOWELS + 'i - - - -', transpose=-12, vel=0.82)
    s.sing('lead', 25, WMW_BREATHS + WMW_HOME + '_:8 r:4', WMW_VOWELS + 'i', transpose=-12, vel=0.88)
    s.mel('lead2', 'flute', 1, WMW_BREATHS + WMW_OPEN + '_:4 r:8', transpose=-12, vel=0.13)
    s.mel('lead2', 'flute', 25, WMW_BREATHS + WMW_HOME + '_:8 r:4', transpose=-12, vel=0.15)
    # vibraphone: opens, answers at the ends of the lines, leads the middle, shadows the second verse
    s.mel('vib', 'vibes', 0, 'A5:4 F#5:4 D5:4 | E5:4 r:8', vel=1.1)
    s.mel('vib', 'vibes', 2, WMW_VIBES, vel=1.15, gate=1.4)
    s.mel('vib', 'vibes', 18, WMW_MID, vel=2.4, gate=1.2)
    s.mel('clar', 'clarinet', 18, WMW_MID_CLAR, vel=0.75, gate=0.98)
    s.mel('vib', 'vibes', 25, WMW_UP + WMW_LINES + WMW_HOME, vel=0.6, gate=1.2)
    s.mel('vib', 'vibes', 42, 'A5:4 D6:4 F#6:4 | E6:12', vel=1.0, gate=1.6)
    # strings from the middle on
    s.mel('vln', 'strings', 26, WMW_STRINGS, vel=1.55, gate=1.02)
    wide_pad(s, 'strings', 22, 4, 57, vel=0.5)
    wide_pad(s, 'strings', 26, 15, 57, vel=0.62)
    wide_pad(s, 'padsoft', 2, 24, 57, vel=0.36)
    wide_pad(s, 'strings', 41, 3, 57, vel=0.5)
    # piano on two and three, bass on one
    s.comp('pno', 'piano', 0, 41, ['....x---o---', '....x---x---', '....x---o---', '....x---o-o-'], center=59, vel=0.62, gate=0.7)
    rolled(s, 'pno', 'piano', 41, 'D3 A3 D4 F#4 B4 E5', vel=0.62, dur=24)
    s.mel('bass', 'basswalk', 0, 'D3:8 A2:4 | A2:4 E2:4 A2:4 | ' + WMW_BASS +
          'B2:8 G2:4 | A2:8 A2:4 | A2:8 E2:4 | A2:8 B2:4', vel=0.95)
    s.mel('bass', 'basswalk', 18, 'E2:8 B2:4 | A2:8 E2:4 | D3:8 A2:4 | B2:8 F#2:4 | G2:8 D3:4 | G2:8 Bb2:4 | '
                                  'G#2:8 B2:4 | A2:4 E2:4 A2:4', vel=0.95)
    s.mel('bass', 'basswalk', 26, WMW_BASS + 'B2:8 Bb2:4 | A2:8 A2:4 | D3:8 D2:4 | D2:12 | r:12 | A2:8 A2:4')
    # brushes
    brushes = {'brush': 'x.......o...', 'brush_tap': '....x...x.o.', 'kick_soft': 'o...........', 'hat': '....o...o...'}
    s.beat(0, 41, brushes, vel=1.7)
    s.beat(18, 23, {'ride': 'o...o...o.o.'}, vel=0.75)
    for b in (9, 17, 25, 33):
        s.beat(b, 1, {'brush_tap': '........x.xx'})
    s.beat(26, 1, {'crash': 'o...........'}, vel=0.35)
    s.beat(41, 1, {'ride': 'x...........', 'brush': 'x...........', 'kick_soft': 'o...........'})
    s.beat(43, 1, {'brush_tap': '....o...o.o.'})
    return s


def m_walk_me_west_piano():
    """Walter plays it himself, on the white grand in the lift: two hands, no band, no crackle."""
    s = Song('walk_me_west_piano', 84, 44, beats=3, key=('D', MAJOR), swing8=0.6, echo=(4, 0.1), room=(1.25, 0.01),
             air=0.8, target=-17.5,
             tempo=[(0, 0.96), (1, 0.9), (2, 1.0), (9, 1.0), (9.8, 0.93), (10.2, 1.0), (17, 0.95), (18, 1.02), (25, 0.93), (26, 1.0),
                    (37.5, 1.0), (39, 0.94), (40, 0.86), (41.5, 0.82), (43, 0.9), (44, 0.96)])
    s.bus('rh', pan=0.16, gain=1.0, verb=0.2)
    s.bus('rin', pan=0.05, gain=0.8, verb=0.24)
    s.bus('lh', pan=-0.18, gain=0.92, verb=0.18, lp=5200)
    s.bus('low', pan=-0.1, gain=1.0, verb=0.12, lp=3000)
    strings = dict(detune=1.6)                      # two strings to a key, never quite in tune with each other
    s.chords(0, 'D A7:1 A7sus4:2')
    s.chords(2, WMW_CH + WMW_CH_OPEN)
    s.chords(18, 'Em7 A9 F#m7/D Bm7 G Gm6 E9/G# A7:1 A7sus4:2')
    s.chords(26, WMW_CH + WMW_CH_HOME)
    s.chords(42, 'D69 D69')
    # right hand: alone at first, in sixths and octaves when it comes back
    s.mel('rh', 'piano', 0, 'A5:4 F#5:4 D5:4 | E5:4 r:8', vel=0.8, gate=1.5, **strings)
    s.mel('rh', 'piano', 1, WMW_UP + WMW_LINES + WMW_OPEN + '_:4 r:8', vel=1.0, gate=1.12, **strings)
    s.mel('rin', 'piano', 2, WMW_VIBES, vel=0.42, gate=1.5)
    s.mel('rh', 'piano', 18, WMW_MID, vel=0.92, gate=1.2, **strings)
    s.mel('rh', 'piano', 18, WMW_MID, transpose=-12, vel=0.5, gate=1.1)
    s.mel('rin', 'piano', 18, WMW_MID_CLAR, vel=0.5, gate=1.0)
    s.mel('rh', 'piano', 25, WMW_UP + WMW_LINES + WMW_HOME + '_:8 r:4', vel=1.0, gate=1.12, **strings)
    s.mel('rh', 'piano', 25, WMW_UP + WMW_LINES + WMW_HOME + '_:8 r:4', transpose=12, vel=0.4, gate=1.1)
    s.mel('rin', 'piano', 25, WMW_UP + WMW_LINES + WMW_HOME, vel=0.42, gate=1.0, dia=-2)
    s.mel('rh', 'piano', 42, 'A5:4 D6:4 F#6:4 | E6:12', vel=0.62, gate=1.8)
    # left hand: one low note, two chords
    low = ' | '.join(p + ':12' for p in WMW_LOW.split())
    s.mel('low', 'piano', 0, 'D3:12 | A2:12 | ' + low, transpose=-12, vel=0.95, gate=0.96)
    s.mel('low', 'piano', 18, 'E2:12 | A2:12 | D3:12 | B2:12 | G2:12 | G2:12 | G#2:12 | A2:12', transpose=-12, vel=0.95, gate=0.96)
    s.mel('low', 'piano', 26, low.rsplit(' | ', 4)[0] + ' | B2:8 Bb2:4 | A2:12 | D3:12 | D2:12', transpose=-12, vel=1.0, gate=0.96)
    s.comp('lh', 'piano', 0, 41, ['....x---o---', '....x---x---', '....x---o---', '....x---o-o-'], center=56, vel=0.62, gate=0.8)
    for b in (2, 10, 26, 34):
        rolled(s, 'lh', 'piano', b, 'D3 A3 F#4' if b in (2, 26) else 'D3 F#3 A3', vel=0.34, dur=8)
    rolled(s, 'lh', 'piano', 41, 'D3 A3 D4 F#4 B4 E5', vel=0.62, dur=30)
    return s


# ---- THE BAND ORGAN: the same song on the pier, broken and whole -------------
DEAD_PIPES = (78, 81)       # F#5 ("west") and A5 ("sea"): silent on the dark pier, back on the night of the fair


def oom(notes, form='%s:4 r:8'):
    """One low note per bar -> bass line, e.g. 'D3 C#3' -> 'D3:4 r:8 | C#3:4 r:8'."""
    return ' | '.join(form.replace('%s', x) for x in notes.split())


def ring(s, bar, text, pitches, vel=0.8, up=12):
    """A bell on top of the tune wherever it touches one of these pitches."""
    for p, d, ps, _ in s.parse(text)[0]:
        if ps[0] in pitches:
            s.note('glock', 'glock', bar * s.bar + p, max(d, 6), ps[0] + up, vel)


def pipe_air(pitch, dur):
    """A dead pipe: the valve opens, only the wind comes out."""
    n = int((dur + 0.12) * SR)
    t, f0 = secs(n), hz(pitch)
    y = 1.6 * filt(_noise(n, 'dead%d' % pitch), r_bp(f0 * 0.93, f0 * 1.08, 2)) + 0.32 * filt(_noise(n, 'deadair'), r_bp(1800, 6500, 1))
    return y * np.minimum(t / 0.03, 1) * (0.45 + 0.55 * np.exp(-t / 0.12)) * np.clip((dur + 0.1 - t) / 0.12, 0, 1)


def worn_pipes(s, bus, inst, bar, text, transpose=0, vel=1.0, air=0.2, **over):
    """The organ after a long time at sea: every pipe is a little sour, always by the same amount,
    and the dead ones only breathe."""
    for p, d, ps, v in s.parse(text)[0]:
        st = bar * s.bar + p
        for m in ps:
            m = int(m) + transpose
            if m in DEAD_PIPES:
                if not Song.dry:
                    s.fx('air', st, pipe_air(m, (s.pos(st + d) - s.pos(st)) / SR), air * v)
            else:
                s.note(bus, inst, st, d, m + rng_for('pipe%d' % m).uniform(-0.17, 0.13), vel * v, 0.9, **over)


FAIR_B = ('G5:8 F#5:4 | G5:2 A5:2 B5:8 | A5:4 G5:4 F#5:4 | A5:8 F#5:4 | E5:12 | _:12 | E5:4 F#5:4 G5:4 | F#5:4 B4:4 E5:4 | '
          'G5:8 B5:4 | D6:8 B5:4 | G5:4 B5:4 D6:4 | A5:4 C#6:4 E6:4 | E6:8 C#6:4 | A5:12 | G5:4 F#5:4 E5:4 | F#5:8 r:4')
FAIR_B_CH = 'Em G D D/F# A A/C# A7/E B7 Em G G/B A A/C# A7 A7/E D7'
FAIR_B_LOW = 'E3 G2 D3 F#2 A2 C#3 E3 B2 E3 G2 B2 A2 C#3 A2 E3 D3'
FAIR_TENOR = ('D4:4 F#4:4 A4:4 | C#4:4 E4:4 A4:4 | B3:4 D4:4 F#4:4 | B4:4 A4:4 F#4:4 | G4:4 B4:4 G4:4 | G#4:4 B4:4 D5:4 | '
              'C#5:4 B4:4 A4:4 | G4:4 F#4:4 E4:4 | F#4:4 A4:4 D5:4 | C#5:4 A4:4 F#4:4 | F#4:4 A4:4 C#5:4 | C5:4 B4:4 A4:4 | '
              'G4:4 B4:4 D5:4 | A4:4 F#4:4 G4:4 | F#4:4 A4:4 D5:4 | E5:4 C#5:4 A4:4')
FAIR_B_TENOR = ('B4:12 | D5:8 B4:4 | A4:12 | D5:8 A4:4 | C#5:4 A4:4 C#5:4 | E5:4 C#5:4 A4:4 | G4:12 | A4:8 B4:4 | '
                'B4:12 | B4:8 G4:4 | D5:12 | C#5:12 | A4:8 C#5:4 | E5:4 C#5:4 A4:4 | C#5:4 A4:8 | A4:4 C5:8')
FAIR_TRIO = ' | '.join(WMW_LINES.split(' | ')[:7]) + ' | _:12'


def m_fair():
    s = Song('fair', 168.75, 64, beats=3, key=('D', MAJOR), echo=(4, 0.12), room=(1.2, 0.015), air=-4.0)
    s.bus('org', pan=-0.08, gain=1.5, echo=0.04, verb=0.18)
    s.bus('org2', pan=0.2, gain=1.2, verb=0.2, width=7)
    s.bus('reed', pan=-0.24, gain=1.15, verb=0.18)
    s.bus('pah', pan=0.26, gain=0.8, verb=0.14)
    s.bus('bass', gain=0.95, verb=0.06, lp=2600)
    s.bus('glock', pan=0.28, gain=0.7, echo=0.06, verb=0.22)
    s.chords(0, 'A A/C# A7/E A7:1 A7sus4:2')
    s.chords(4, WMW_CH + 'G/B D/A A7 A7')
    s.chords(20, FAIR_B_CH)
    s.chords(36, 'G D/F# Em7 Em7/D C6 A7/C# D D7 Em7 A7 A7/C# A7:1 A7sus4:2')
    s.chords(48, WMW_CH + 'G/B D/A:2 A7:1 D A7')
    # fanfare
    fan = 'A4:4 C#5:4 E5:4 | A5:8 E5:4 | C#6:4 B5:4 A5:4 | G5:4 A4:4 D5:4 | '
    s.mel('org', 'bandorg', 0, fan)
    s.mel('org2', 'bandorg', 0, 'E4:4 A4:4 C#5:4 | E5:8 C#5:4 | E5:4 G5:4 E5:4 | C#5:4 r:8', vel=0.8)
    s.mel('reed', 'orgreed', 0, 'A3:12 | C#4:12 | E4:12 | C#4:4 r:8', vel=0.8)
    # the song, all pipes speaking; the bells ring out the two notes the dark pier could not play
    first = WMW_LINES + WMW_OPEN + '_:4 B4:4 E5:4'
    s.mel('org', 'bandorg', 4, first)
    s.mel('org2', 'orgflute', 4, first, transpose=12, vel=0.4)
    ring(s, 4, first, DEAD_PIPES, vel=1.35)
    s.mel('reed', 'orgreed', 12, ' | '.join(FAIR_TENOR.split(' | ')[8:14]) + ' | A4:4 G4:4 E4:4 | C#4:12', vel=0.55, gate=0.8)
    # middle part
    s.mel('org', 'bandorg', 20, FAIR_B)
    s.mel('org2', 'bandorg', 20, FAIR_B, dia=-2, vel=0.55)
    s.mel('reed', 'orgreed', 20, FAIR_B_TENOR, vel=0.75)
    s.mel('glock', 'glock', 24, 'A5:2 C#6:2 E6:2 A6:2 E6:2 C#6:2 | A6:4 E6:4 A6:4 | G6:4 E6:4 C#6:4 | D#6:4 F#6:4 B6:4', vel=0.7)
    s.arp('glock', 'glock', 28, 7, '012345', rate=2, center=79, vel=0.42, accent=6)
    # trio in G: the big reeds take the tune, the small pipes run above them
    s.mel('reed', 'orgreed', 35, WMW_UP + FAIR_TRIO, transpose=-7, vel=1.25)
    s.mel('org2', 'orgflute', 35, WMW_UP + FAIR_TRIO, transpose=-7, vel=0.8)
    s.arp('glock', 'glock', 36, 8, '012343', rate=2, center=84, vel=0.5, accent=6)
    s.arp('org', 'orgflute', 36, 8, '012343', rate=2, center=77, vel=0.4, accent=6)
    s.mel('org', 'bandorg', 44, 'G4:4 B4:4 E5:4 | A4:4 C#5:4 E5:4 | C#5:4 E5:4 G5:4 | A5:4 A4:4 D5:4')
    s.mel('org2', 'bandorg', 44, 'E4:4 G4:4 B4:4 | E4:4 A4:4 C#5:4 | A4:4 C#5:4 E5:4 | G5:4 r:8', vel=0.7)
    # everything
    last = WMW_LINES + WMW_HOME + 'A5:4 G5:4 E5:4'
    s.mel('org', 'bandorg', 48, last, vel=1.05)
    s.mel('org2', 'bandorg', 48, last, dia=-2, vel=0.62)
    s.mel('org2', 'orgflute', 48, last, transpose=12, vel=0.5)
    s.mel('reed', 'orgreed', 48, FAIR_TENOR, vel=0.8, gate=0.85)
    ring(s, 48, last, DEAD_PIPES, vel=1.4)
    s.arp('glock', 'glock', 50, 2, '012345', rate=2, center=81, vel=0.5, accent=6)
    s.arp('glock', 'glock', 54, 2, '543210', rate=2, center=81, vel=0.5, accent=6)
    s.arp('glock', 'glock', 58, 2, '012345', rate=2, center=81, vel=0.5, accent=6)
    s.arp('glock', 'glock', 62, 2, '543210', rate=2, center=81, vel=0.5, accent=6)
    # oom, pah, pah
    s.comp('pah', 'orgflute', 0, 64, ['....x...x...', '....x...x...', '....x...x...', '....x...x.x.'], center=64, vel=0.85, gate=0.5)
    s.mel('bass', 'orgbass', 0, oom('A2 C#3 E3 A2 ' + WMW_LOW + ' ' + FAIR_B_LOW + ' G2 F#2 E3 D3 C3 C#3 D3 D3 E3 A2 C#3 A2 '
                                    + WMW_LOW.replace('A2 A2 A2', 'A2 D3 A2')))
    # drums of the pier band
    march = {'kick': 'X...........', 'snare': '....x...x.o.', 'hat': '....x...x...'}
    lift = {'kick': 'X.......o...', 'snare': '....x.o.x.xx', 'hat': '..x.x.x.x.x.', 'shaker': 'x.o.x.o.x.o.'}
    soft = {'kick_soft': 'X...........', 'rim': '....x...x...', 'tick': 'x.o.x.o.x.o.', 'shaker': '..o...o...o.'}
    full = {'kick': 'X.......x...', 'snare': '....X.o.X.xx', 'hat': 'x.x.x.x.x.x.', 'ohat': '....o...o...'}
    s.beat(0, 3, {'kick': 'X...........', 'snare': 'x.xxx.xxx.xx'}, vel=0.68)
    s.beat(3, 1, {'kick': 'X...X.......', 'snare': 'X...X.oooxxX'}, vel=0.68)
    for b0, nb, pat in ((4, 16, march), (20, 16, lift), (36, 8, soft), (48, 16, full)):
        for k in range(b0, b0 + nb, 8):
            s.beat(k, 7, pat, vel=0.68)
            s.beat(k + 7, 1, {'kick': 'X.......x...', 'snare': 'x.o.x.xxXxXX'} if pat is not soft else
                   {'kick_soft': 'X...........', 'rim': '....x.x.xxx.'}, vel=0.68)
            s.beat(k, 1, {'crash': 'X...........' if pat is not soft else 'o...........'}, vel=0.68)
    s.beat(44, 2, {'kick': 'X...........', 'snare': 'oooooooooooo'}, vel=0.68)
    s.beat(46, 1, {'kick': 'X...X...X...', 'snare': 'oxoxoxxxxxxx'}, vel=0.68)
    s.beat(47, 1, {'kick': 'X...X...X...', 'snare': 'xxxxXxXXXXXX', 'tom_hi': '....X.......', 'tom_lo': '........X...'}, vel=0.68)
    return s


BW_CH = 'D5 Am/C G/B Gm/Bb Am7 Em7 A5 A7sus4/G D5 Dm/F A/C# Am7/C G/B Dm/A:2 A7:1 A7 A7'
BW_LOW = 'D3 C3 B2 Bb2 A2 E2 A2 G2 D3 F2 C#3 C3 B2 A2 A2 A2'
BW_B = ('Bb4:8 A4:2 G4:2 | A4:8 F4:4 | G4:8 E4:4 | C#5:4 D4:4 G4:4 | Bb4:8 C5:2 D5:2 | D5:8 A4:4 | '
        'F5:4 E5:4 D5:4 | E5:4 A4:4 D5:4')
BW_PULSE = '%s:5 r:1 %s:3 r:1 %s:2'


def m_boardwalk():
    s = Song('boardwalk', 126, 48, beats=3, key=('D', MINOR), echo=(8, 0.24), room=(2.3, 0.024), air=-3.0)
    s.bus('org', pan=-0.14, gain=1.9, echo=0.12, verb=0.42, hp=330, lp=6500)
    s.bus('air', pan=-0.05, gain=1.0, echo=0.1, verb=0.4)
    s.bus('pah', pan=0.34, gain=1.25, echo=0.06, verb=0.35, hp=260, lp=3000)
    s.bus('low', pan=0.3, gain=1.5, verb=0.4, lp=2600)
    s.bus('bass', gain=0.52, verb=0.06, lp=1300)
    s.bus('choirL', pan=-0.6, gain=0.8, verb=0.5, lp=2600)
    s.bus('choirR', pan=0.6, gain=0.8, verb=0.5, lp=2600)
    s.bus('sea', gain=1.0, verb=0.0)
    s.chords(0, 'D5 D5 Gm/D D5')
    s.chords(4, BW_CH)
    s.chords(20, 'Gm Dm/F Em7b5 A7:1 A7sus4:2 Gm Dm/F Bb A7:1 A7sus4:2')
    s.chords(28, BW_CH)
    s.chords(44, 'D5 Gm/D D5 A7sus4')
    # the tune.  With the F# pipe dead the D chords have no third: neither major nor minor
    tune = WMW_LINES.replace('_:4', 'r:4', 1) + WMW_OPEN + '_:4 '
    slow = dict(a=0.035, slide=(-0.35, 0.035))
    worn_pipes(s, 'org', 'bandorg', 3, WMW_UP + tune + 'D4:4 G4:4', vel=0.85, **slow)
    worn_pipes(s, 'low', 'orgreed', 20, BW_B, vel=0.95, a=0.04)
    worn_pipes(s, 'org', 'orgflute', 20, BW_B, transpose=12, vel=0.4, **slow)
    worn_pipes(s, 'org', 'bandorg', 28, tune + 'r:8', vel=1.0, **slow)
    worn_pipes(s, 'low', 'orgreed', 28, 'D4:12 | C4:12 | B3:8 D4:4 | Bb3:8 D4:4 | C4:12 | B3:12 | A3:8 E4:4 | D4:12 | D4:12 | F4:12 | '
                                        'E4:8 C#4:4 | E4:8 C4:4 | D4:8 B3:4 | D4:8 C#4:4 | C#4:12 | E4:12', vel=0.42, a=0.05)
    # breath and pulse of the machine
    s.comp('pah', 'orgflute', 4, 16, ['....x...o...', '....x...o...', '....x...o...', '....x.......'], center=62, vel=0.7, gate=0.45, detune=11)
    s.comp('pah', 'orgflute', 28, 16, '....x...x...', center=62, vel=0.8, gate=0.45, detune=11)
    s.pad('choirL', 'choir', 20, 28, 58, vel=0.7)
    s.pad('choirR', 'choir', 20, 28, 58, vel=0.7, detune=9)
    s.pad('choirL', 'choir', 0, 4, 58, vel=0.5)
    s.pad('choirR', 'choir', 0, 4, 58, vel=0.5, detune=9)
    low = 'D3 D3 D3 D3 ' + BW_LOW + ' G2 F2 E2 A2 G2 F2 Bb2 A2 ' + BW_LOW + ' D3 D3 D3 A2'
    s.mel('bass', 'bass', 0, oom(low, BW_PULSE), transpose=-12, vel=0.8)
    s.mel('bass', 'basswalk', 0, oom(low, BW_PULSE), vel=0.5)
    # three against two: the pulse limps under the waltz
    walk = {'kick_soft': 'x.....o.....', 'tick': 'X.x.X.x.X.x.', 'rim': '........X...', 'shaker': 'x.o.X.o.x.X.'}
    chase = {'kick': 'x.....x...o.', 'tick': 'X.x.X.x.X.x.', 'brush_tap': 'x.X.X.X.X.X.', 'rim': '....X...X...',
             'shaker': 'X.x.X.x.X.x.', 'tom_lo': '......o...x.'}
    s.beat(0, 4, {'kick_soft': 'X.....x.....', 'tick': 'o...o...o...'})
    s.beat(4, 16, walk)
    s.beat(20, 8, dict(walk, tom_lo='..........o.', tom_mid='........o...'))
    s.beat(28, 16, chase)
    s.beat(44, 4, {'kick_soft': 'X.....x.....', 'tick': 'x.o.x.o.x.o.', 'tom_lo': '..........o.'})
    for b in (7, 15, 23, 31, 35, 39, 43, 47):
        s.beat(b, 1, {'chain': '........o...', 'tom_mid': '......x.x...', 'tom_lo': '..........x.'}, vel=0.8)
    for b in (3, 19, 27, 45):
        s.beat(b, 1, {'pipe': '....o.......'}, vel=0.7)
    s.beat(28, 1, {'crash': 'o...........'}, vel=0.7)
    if not Song.dry:            # the sea under the boards, wind across the open pipes
        n = s.body
        swell = 0.5 + 0.32 * _lfo(n, 6) + 0.18 * _lfo(n, 11, 1.3)
        s.fx('sea', 0, _loop_noise(n, 'bwsea', r_bp(60, 420, 1)) * swell, 0.062)
        s.fx('sea', 0, _loop_noise(n, 'bwfoam', r_bp(1200, 6000, 1)) * np.clip(_lfo(n, 6, -0.8), 0, 1) ** 2, 0.026)
        s.fx('sea', 0, _loop_noise(n, 'bwwind', r_bp(560, 640, 2)) * (0.5 + 0.5 * _lfo(n, 5, 2.0)) * (0.7 + 0.3 * _lfo(n, 17)), 0.09)
    return s


# ---- UPTOWN: the title theme, bought and polished; E flat, 112 BPM bossa ------
UP_CH = 'Gm7/Eb Cm7 Fm7/Ab Dm7b5/Bb Gm7/Eb Gm7 Cm7/Ab Fm7:2 Dm7b5/Bb:2'      # ninth chords, roots left to the bass
UP_GUIDE = 'D5:16 | C5:16 | C5:16 | C5:8 D5:8 | D5:16 | F5:8 D5:8 | Eb5:16 | Eb5:8 D5:8'
UP_ROOTS = 'Eb2,Bb2 C2,G2 Ab2,Eb2 Bb2,F2 Eb2,Bb2 G2,D3 Ab2,Eb2 F2,Bb2'
UP_ROOK = ' | '.join(ROOK_A.split(' | ')[:4])       # their own man, humming along downstairs
UP_CLIMB = ' | '.join(TITLE_B.split(' | ')[4:])


def m_uptown():
    s = Song('uptown', 112, 32, key=('Eb', MAJOR), echo=(6, 0.18), room=(1.6, 0.02), air=-1.6)
    std_mix(s, lead_echo=0.08, bass_lp=2000)
    s.bus('strL', pan=-0.34, gain=2.0, verb=0.28, lp=6500)
    s.bus('strR', pan=0.34, gain=2.0, verb=0.28, lp=6500)
    s.bus('bass', gain=0.72, verb=0.03, lp=2000)
    s.bus('cel', pan=0.2, gain=0.85, echo=0.22, verb=0.38)
    s.bus('keys', pan=-0.28, gain=0.85, echo=0.06, verb=0.22)
    s.bus('timp', gain=0.8, verb=0.4)
    s.chords(0, UP_CH)
    s.chords(8, UP_CH)
    s.chords(16, 'Cm Cm/Bb Fm7/Ab G7 Fm7 Fm7/Ab Dm7b5/Bb Bb7sus4:2 Dm7b5/Bb:2')
    s.chords(24, UP_CH)

    def strings(bar, text, transpose=1, vel=1.0):
        s.mel('strL', 'strings', bar, text, transpose=transpose, vel=vel, gate=1.05, a=0.09)
        s.mel('strR', 'strings', bar, text, transpose=transpose, vel=vel, gate=1.05, a=0.09, detune=8)
    # A: strings have the tune, the celesta tidies up after them
    strings(0, TITLE_A, vel=1.15)
    s.mel('cel', 'celesta', 3, 'r:8 F6:2 D6:2 Bb5:2 F5:2 | r:16 | r:8 D6:2 Bb5:2 G5:2 D5:2 | r:16 | r:8 C6:2 D6:2 F6:2 Bb6:2', vel=0.6)
    # A2: celesta an octave up, strings on two smooth notes
    s.mel('cel', 'celesta', 8, TITLE_A, transpose=13, vel=1.35)
    s.mel('lead2', 'vibes', 8, TITLE_A, transpose=1, vel=1.2)
    strings(8, UP_GUIDE, 0, 0.45)
    # C: a door opens for a moment and the man downstairs can be heard
    s.mel('keys', 'epiano', 16, UP_ROOK, transpose=-11, vel=1.15)
    s.mel('lead2', 'clarinet', 16, UP_ROOK, transpose=1, vel=0.8)
    s.mel('cel', 'celesta', 16, 'r:12 G6:2 Eb6:2 | r:12 D6:2 G6:2 | r:12 C6:2 G6:2 | F6:2 D6:2 B5:2 D6:2 G6:8', vel=0.55)
    strings(16, 'G4:16 | G4:16 | Ab4:8 F4:8 | F4:8 B4:8', 0, 0.75)
    strings(20, UP_CLIMB, vel=1.05)
    s.mel('cel', 'celesta', 20, UP_CLIMB, transpose=13, vel=0.4)
    # A3: the full brochure
    strings(24, TITLE_A, vel=1.1)
    strings(24, TITLE_A, transpose=-11, vel=0.7)
    s.mel('cel', 'celesta', 24, TITLE_A, transpose=13, vel=0.8)
    s.mel('harm', 'clarinet', 24, UP_GUIDE, vel=0.6, gate=1.0)
    s.pad('padL', 'choir', 24, 8, 58, vel=0.8)
    s.pad('padR', 'choir', 24, 8, 58, vel=0.8, detune=9)
    wide_pad(s, 'padsoft', 0, 24, 58, vel=0.6)
    s.comp('keys', 'epiano', 0, 16, ['x..x..x---x..x..', 'x..x..x---..x...'], center=61, vel=0.6, gate=0.7)
    s.comp('keys', 'epiano', 20, 12, ['x..x..x---x..x..', 'x..x..x---..x...'], center=61, vel=0.65, gate=0.7)
    # clipped bass, bossa brushes; the second half presses a little
    def clipped(bar, roots, form, vel=1.0):
        s.mel('bass', 'bassp', bar, ' | '.join(form.replace('R', a).replace('F', b) for a, b in
                                               (x.split(',') for x in roots.split())), vel=vel, gate=0.5)
    calm, press = 'R:4 r:2 R:2 F:4 r:2 F:2', 'R:3 R:3 R:2 F:3 F:3 F:2'
    clipped(0, UP_ROOTS + ' ' + UP_ROOTS, calm)
    clipped(16, 'C2,C2 Bb1,Bb1 Ab1,Ab1 G1,G1', press, 1.05)
    clipped(20, 'F2,C2 Ab2,Eb2 Bb2,F2 Bb2,D2 ' + UP_ROOTS, press)
    bossa = {'shaker': 'x.o.x.o.x.o.x.o.', 'rim': 'x..x..x...x..x..', 'kick_soft': 'x.....o.x.....o.', 'brush': '....x.......x...'}
    s.beat(0, 16, bossa)
    s.beat(16, 4, {'kick': 'x..o..o.x..o..o.', 'rim': '....x.......x...', 'hat': 'o.o.o.o.o.o.o.o.', 'tick': 'x..x..x...x..x..'})
    s.beat(20, 12, dict(bossa, kick='x.....o.x.....o.', kick_soft='................', hat='o.x.o.x.o.x.o.x.', brush_tap='....x..o....x.oo'))
    for b in (7, 15, 23, 31):
        s.beat(b, 1, {'brush_tap': '........x.x.xxxx', 'tom_hi': '..........o.....', 'tom_mid': '............o.o.'})
    for b in (16, 18):
        s.note('timp', 'timp', b * 16, 8, 36 + s.chord_at(b * 16)['bass'], 0.7)
    s.beat(24, 1, {'crash': 'x...............'}, vel=0.7)
    s.beat(0, 1, {'crash': 'o...............'}, vel=0.6)
    return s


# ---- CRANE: the wrecking ball on the pier.  D minor, in three: the ball swings on one --------
CRANE_RIFF = 'D3:2 D3:1 D3:1 F3:2 D3:2 Ab3:2 G3:2 | D3:2 D3:1 D3:1 Eb3:2 D3:2 C#3:2 C3:2'
CRANE_A = ('D6:8 A5:4 | F5:8 A5:4 | Bb5:4 D6:4 F6:4 | E6:8 C#6:4 | D6:8 A5:4 | F5:4 A5:4 D6:4 | Eb6:8 Bb5:4 | C#6:4 A5:4 E5:4 | '
           'G5:4 Bb5:4 D6:4 | G6:8 F6:2 Eb6:2 | F6:8 D6:4 | A5:12 | Bb5:4 F5:4 D6:4 | Bb5:4 G5:4 Eb6:4 | E6:8 C#6:4 | G5:4 C#6:4 E6:4')
CRANE_CH = 'Dm Dm Bb A Dm Dm Eb A Gm Gm Dm Dm Bb Eb A A7'
CRANE_PUSH = '%s:2 %s:1 %s:1 %s:2 %s:2 %s:2 %s:2'
CRANE_ANSWER = {        # in the gaps of the song the machine answers, in the song's own harmony
    2: 'B2:2 B2:1 B2:1 D3:2 B2:2 F#3:2 E3:2 | A2:2 A2:1 A2:1 B2:2 A2:2 G2:2 A2:2',
    6: 'A2:2 A2:1 A2:1 C#3:2 A2:2 E3:2 D3:2 | A2:2 A2:1 A2:1 D3:2 A2:2 G2:2 E2:2',
    10: 'C#3:2 C#3:1 C#3:1 F#3:2 C#3:2 A3:2 F#3:2 | C3:2 C3:1 C3:1 D3:2 C3:2 A2:2 A2:2',
    14: 'D3:2 D3:1 D3:1 F#3:2 D3:2 A3:2 F#3:2 | A2:2 A2:1 A2:1 C#3:2 A2:2 G2:2 E2:2'}


def m_crane():
    s = Song('crane', 176.4, 72, beats=3, key=('D', HMINOR), echo=(4, 0.2), room=(1.7, 0.02), air=-3.0, target=-15.5)
    std_mix(s, lead_echo=0.14, bass_lp=2600)
    s.bus('org', pan=-0.08, gain=1.05, echo=0.05, verb=0.25)
    s.bus('glock', pan=0.4, gain=0.7, verb=0.3)
    s.bus('timp', pan=-0.15, gain=1.0, verb=0.35)
    s.bus('ball', gain=1.0, verb=0.3)
    s.bus('choirL', pan=-0.5, gain=1.0, verb=0.4)
    s.bus('choirR', pan=0.5, gain=1.0, verb=0.4)
    s.chords(0, 'Dm Dm Dm Dm Dm Dm Eb A7')
    s.chords(8, CRANE_CH)
    s.chords(24, 'Dm Dm Eb Eb Gm Gm Eb A7')
    s.chords(32, 'A5 A5 A7 A7:1 A7sus4:2')
    s.chords(36, WMW_CH + 'G/B D/A:2 A7:1 D A7')
    s.chords(52, CRANE_CH)
    s.chords(68, 'Eb Eb A A7')

    def machine(bar, k=0, vel=1.0):
        s.mel('bass', 'basssaw', bar, CRANE_RIFF, transpose=k - 12, vel=vel)
        s.mel('lead2', 'stab', bar, CRANE_RIFF, transpose=k, vel=0.8 * vel)
    # the machine starts
    for b in (0, 2, 4):
        machine(b, vel=1.25)
    machine(6, 1)
    s.mel('harm', 'brass', 4, 'A4:12 | F4:12 | G4:12 | [E4,C#5]:12', vel=0.7)
    # its theme is the song's first three notes upside down: the fall of the ball
    drive = ['R.rrR.r.R.r.', 'R.rrR.r.R.A.']
    for b0, v in ((8, 1.7), (52, 1.75)):
        s.mel('lead', 'leadsaw', b0, CRANE_A, vel=v)
        s.mel('harm', 'brass', b0, CRANE_A, transpose=-12, vel=1.5)
        s.bassline('bass', 'bassp', b0, 16, drive, vel=1.05)
        wide_pad(s, 'strings', b0, 16, 58, vel=0.8)
    s.mel('lead', 'lead', 52, CRANE_A, vel=0.6)
    s.arp('arp', 'arp', 16, 8, '0121', rate=1, center=74, vel=0.7)
    s.arp('arp', 'arp', 52, 16, '0121', rate=1, center=74, vel=0.75)
    # riff, higher each time
    for b, k in ((24, 0), (26, 1), (28, 5), (30, 1)):
        machine(b, k)
    s.mel('lead', 'brass', 24, 'r:12 | r:4 A5:4 D6:4 | Eb6:12 | r:4 Bb5:4 G5:4 | Bb5:12 | r:4 G5:4 D6:4 | Eb6:8 G6:4 | E6:12', vel=1.6)
    s.mel('harm', 'brass', 24, 'r:12 | r:4 F4:4 A4:4 | G4:12 | r:4 G4:4 Eb4:4 | D4:12 | r:4 Bb3:4 G4:4 | G4:12 | [C#4,G4]:12', vel=1.2)
    # one breath, then the people answer with their song, in D major
    s.mel('bass', 'basssaw', 32, 'A2:12 | r:12 | A2:12 | r:4 A2:4 A2:4', transpose=-12, vel=0.9)
    song = WMW_UP + WMW_LINES + WMW_HOME + 'r:12'
    s.mel('org', 'bandorg', 35, song, vel=2.1)
    s.mel('lead', 'brass', 35, song, vel=1.1)
    s.mel('harm', 'brass', 35, song, transpose=-12, vel=1.1)
    s.mel('org', 'orgflute', 35, song, transpose=12, vel=0.9)
    ring(s, 35, song, DEAD_PIPES, vel=1.0)
    s.comp('comp', 'brass', 36, 16, ['....x...x...'], center=62, vel=0.42, gate=0.5)
    wide_pad(s, 'strings', 36, 16, 62, vel=0.75)
    low = WMW_LOW.split()
    for k in range(0, 16, 4):
        s.mel('bass', 'bassp', 36 + k, oom(' '.join(low[k:k + 2]), CRANE_PUSH), vel=1.05)
        s.mel('bass', 'basssaw', 38 + k, CRANE_ANSWER[k + 2], vel=0.95)
        s.mel('lead2', 'stab', 38 + k, CRANE_ANSWER[k + 2], vel=0.75)
    s.mel('bass', 'bass', 36, oom(WMW_LOW), transpose=-12, vel=0.6)
    # the fight: the ball's theme again, but the song keeps calling between its blows
    s.mel('org', 'bandorg', 55, 'r:4 A4:4 C#5:4 | F5:8 E5:2 D5:2 | r:12 | r:12 | r:4 C#5:4 G5:4 | Bb5:8 A5:2 G5:2 | r:12 | r:12 | '
                                'r:4 A4:4 D5:4 | F5:8 E5:2 D5:2 | G5:12 | A5:12 | r:4 A5:4 C#6:4', vel=1.4)
    s.mel('lead', 'brass', 68, 'G5:4 r:2 G5:2 G5:4 | Bb5:4 r:2 Bb5:2 Bb5:4 | A5:4 r:2 A5:2 A5:4 | C#6:4 E6:4 G6:4', vel=0.95)
    machine(68, 1)
    s.mel('bass', 'basssaw', 70, oom('A2 A2', CRANE_PUSH), transpose=-12)
    for b0, nb in ((4, 32), (52, 20)):
        s.pad('choirL', 'choir', b0, nb, 57)
        s.pad('choirR', 'choir', b0, nb, 57, detune=8)
    # iron
    if not Song.dry:
        blow = impact(1.1, 105, 33, 0.05, 0.34, 160, 2200, 0.035, 'crane', 2.4, 0.55, 0.9)
        for b in [0, 4] + list(range(8, 32, 4)) + [32, 34] + list(range(36, 72, 4)):
            s.fx('ball', b * 12, blow, 0.62)
    for b in range(0, 72, 4):
        if not 36 <= b < 52:
            s.note('timp', 'timp', b * 12, 8, 36 + s.chord_at(b * 12)['bass'], 0.9)
    iron = {'anvil': 'X...........|......x.....', 'clank': '....x.......|....x...x...', 'chain': '........x.x.|..x.......x.'}
    grind = {'kick': 'X.x...x.....|X...x.x.....', 'snare_big': '........X...|........X...', 'hat': 'x.x.x.x.x.x.|x.x.x.xxx.x.'}
    s.beat(0, 8, iron)
    s.beat(0, 4, {'kick': 'X...........|X.......x...', 'tick': 'x.x.x.x.x.x.'})
    s.beat(4, 4, {'kick': 'X.x...x.....|X...x.x.....', 'hat': 'x.x.x.x.x.x.|x.x.x.xxx.x.'})
    for b0, nb in ((8, 8), (16, 8), (24, 8), (52, 8), (60, 8)):
        s.beat(b0, nb - 1, grind)
        s.beat(b0, nb, iron, vel=0.85)
        s.beat(b0 + nb - 1, 1, {'kick': 'X...X...X...', 'snare': 'x.xxX.xxXXXX', 'tom_hi': 'X...........', 'tom_mid': '....X.......',
                                'tom_lo': '........X.X.'})
        s.beat(b0, 1, {'crash': 'X...........'})
    s.beat(52, 16, {'ohat': '......x.....'})
    s.beat(32, 4, {'chain': 'x.....x.x...', 'heart': 'X...........'})
    s.beat(35, 1, {'snare': '....x.xxxXXX', 'kick': '....X...X...'})
    for b0 in (36, 44):
        s.beat(b0, 7, {'kick': 'X.....x.x...', 'snare': '....X...X.xx', 'hat': 'x.x.x.x.x.x.', 'ohat': '....o...o...'})
        s.beat(b0 + 7, 1, {'kick': 'X...X...X...', 'snare': 'X.xxX.xxXxXX'})
        s.beat(b0, 1, {'crash': 'X...........'})
    for b in (38, 42, 46, 50):
        s.beat(b, 2, {'anvil': 'X.....x.....', 'clank': '....x...x...'})
    s.beat(68, 3, {'kick': 'X...X...X...', 'snare': '....X...X.x.', 'hat': 'xxxxxxxxxxxx', 'anvil': 'X...........'})
    s.beat(71, 1, {'kick': 'X...X...X...', 'snare': 'xxxxXXXXXXXX'})
    s.fx('cym', 72 * 12 - len(drum('crash_rev')) / s.step, drum('crash_rev'), 0.24)
    s.fx('cym', 36 * 12 - len(drum('crash_rev')) / s.step, drum('crash_rev'), 0.2)
    return s


# ---- STINGERS ----------------------------------------------------------------
def m_victory():
    s = Song('victory', 150, 2, loop=False, tail=0.75, key=('C', MAJOR), echo=(3, 0.2), room=(1.2, 0.012))
    std_mix(s, lead_echo=0.12)
    s.chords(0, 'C:2 F:1 G:1 C')
    s.mel('lead', 'lead', 0, 'G4:2 C5:2 E5:2 G5:4 E5:2 G5:4 | C6:12 r:4', gate=0.9)
    s.mel('lead2', 'brass', 0, 'G4:2 C5:2 E5:2 G5:4 E5:2 G5:4 | C6:12 r:4', transpose=-12, vel=0.7)
    s.mel('harm', 'harm', 0, 'E4:2 G4:2 C5:2 E5:4 C5:2 D5:4 | E5:12 r:4', vel=0.8)
    s.comp('comp', 'brass', 0, 2, ['X-------x---x---', 'X-----------....'], center=60, vel=0.8)
    s.mel('keys', 'bell', 1, 'C6:2 E6:2 G6:2 C7:10', vel=0.5)
    s.bassline('bass', 'bass', 0, 2, ['R-R-R-R-R---R---', 'R-----------....'])
    s.beat(0, 1, {'snare': 'X.x.X.x.XxXxXXXX', 'kick': 'X.......X...X...'})
    s.beat(1, 1, {'crash': 'X...............', 'kick': 'X...............', 'tom_lo': 'X...............'})
    return s


def m_defeat():
    s = Song('defeat', 120, 2, loop=False, tail=0.0, key=('A', MINOR), echo=(3, 0.25), room=(1.6, 0.015),
             target=-18.0)
    std_mix(s, lead_echo=0.2)
    s.chords(0, 'Am:1 F:1 Dm:1 E:1 Am')
    s.mel('lead', 'lead50', 0, 'E5:4 D5:4 C5:4 B4:4 | A4:11 r:5', vel=0.9, gate=0.95, vib=(22, 4.5, 0.25))
    s.mel('lead2', 'flute', 0, 'C5:4 A4:4 A4:4 G#4:4 | E4:11 r:5', vel=0.6, gate=0.95)
    s.pad('padL', 'padsoft', 0, 2, 57, vel=0.9, gate=0.8)
    s.pad('padR', 'padsoft', 0, 2, 57, vel=0.9, gate=0.8, detune=9)
    s.bassline('bass', 'basswalk', 0, 2, ['R---R---R---R---', 'R----------.....'], octave=2)
    s.beat(0, 1, {'tom_lo': 'x...x...x...x...'}, vel=0.6)
    s.beat(1, 1, {'kick_soft': 'X...............', 'crash': 'o...............'}, vel=0.6)
    return s


# ---- A HUNDRED LAMPS: five pieces out of the four moves of the song, and one that has nothing to do with it --------
# Up a fourth, up a third, two steps down.  None of them comes home by itself: that is kept for the train.
LINE_A = ('r:4 F#4:4 B4:4 | D5:8 C#5:2 B4:2 | C#5:8 D5:4 | B4:8 F#4:4 | _:4 E5:4 D5:4 | C#5:8 B4:4 | A4:8 B4:4 | F#4:12')
LINE_CH = 'Bm A G Em7 A D/F# F#m7 F#7sus4'
LINE_B = ('G5:6 F#5:2 G5:2 A5:2 | B5:6 A5:2 G5:4 | F#5:8 E5:4 | D5:12 | E5:6 D5:2 E5:2 F#5:2 | G5:6 F#5:2 E5:4 | F#5:12 | _:12')
LINE_B_CH = 'G Em D/A Bm Em A F#7sus4 F#7'
# D, C sharp, B: the bass goes the way of the song and never takes the last step to A
LINE_BASS_SLOW = ('D3:8 B2:4 | C#3:8 A2:4 | B2:8 G2:4 | B2:8 E2:4 | C#3:8 E3:4 | F#2:8 D3:4 | F#2:8 C#3:4 | F#2:12')
LINE_BASS = ('D3:4 B2:4 F#2:4 | C#3:4 A2:4 E2:4 | B2:4 D3:4 G2:4 | B2:4 G2:4 E2:4 | C#3:4 E3:4 C#3:4 | F#2:4 A2:4 D3:4 | '
             'F#2:4 C#3:4 E3:4 | F#2:4 B2:4 C#3:4')
LINE_BASS_B = ('G2:4 B2:4 D3:4 | E2:4 G2:4 B2:4 | A2:4 D3:4 F#3:4 | B2:4 F#2:4 D3:4 | E3:4 D3:4 B2:4 | C#3:4 E3:4 A2:4 | '
               'F#2:4 B2:4 C#3:4 | F#2:4 A#2:4 C#3:4')
WHEEL_STEPS = ((0, 1.0), (1, 0.68), (6, 0.86), (7, 0.58))       # two double clicks a bar: the joints of the rail


def top_off(fc):
    """What nobody hears above the last instrument costs a quarter of the file."""
    return lambda x: filt(x, r_lp(fc, 8), circular=True)


def wheel_click():
    """One wheel over one joint: a soft drum with a little iron on top."""
    y = np.concatenate([np.zeros(64), 0.42 * drum('kick_soft')])
    rim = drum('rim')
    k = 1750 / hz(midi_of('F#5'))
    low = np.interp(np.arange(int(k * len(rim))) / k, np.arange(len(rim)), rim)      # the rim, deeper: iron, not a click, on the F sharp that stays open
    mix_into(y, 64, low, 1.15)
    return fade(filt(y, r_lp(2100, 1))[64:], 0.0015, 0.02)


def m_line():
    """Heard longer than anything else in the game: soft attacks, no lead above the staff, and a hole in the middle."""
    s = Song('line', 96, 48, beats=3, key=('B', MINOR), echo=(4, 0.2), room=(1.9, 0.022), air=-4.0, target=-17.0, exact=True, post=top_off(7500))
    s.bus('vib', pan=-0.2, gain=1.0, echo=0.14, verb=0.36, lp=3600)
    s.bus('vib2', pan=0.34, gain=0.8, echo=0.2, verb=0.46, lp=2800)
    s.bus('clar', pan=0.16, gain=0.78, echo=0.06, verb=0.36, lp=2100)
    s.bus('bass', gain=0.56, verb=0.05, lp=1300)
    s.bus('wheelL', pan=-0.22, gain=0.44, verb=0.2)
    s.bus('wheelR', pan=0.22, gain=0.44, verb=0.2)
    s.bus('perc', pan=0.2, gain=1.0, verb=0.18, lp=5200)
    s.bus('bell', pan=-0.36, gain=0.62, echo=0.16, verb=0.6, lp=2800)
    s.bus('choirL', pan=-0.6, gain=0.55, verb=0.5, lp=1700)
    s.bus('choirR', pan=0.6, gain=0.55, verb=0.5, lp=1700)
    s.chords(0, LINE_CH + ' ' + LINE_CH + ' ' + LINE_B_CH + ' Bm A G G ' + LINE_CH + ' ' + LINE_CH + ' Bm Bm Bm Bm')
    soft = dict(a=0.014, trem=(0.2, 4.6))
    lay = 0.014                                 # the players lean back a hair; the wheels do not
    # 1 to 8: the vibraphone.  9 to 16: with brushes, and a second mallet under the tune
    s.mel('vib', 'vibes', 0 + lay, LINE_A, vel=1.15, gate=1.25, **soft)
    s.mel('vib', 'vibes', 8 + lay, LINE_A, vel=1.12, gate=1.2, **soft)
    s.comp('vib2', 'vibes', 8, 8, ['....o-------', '........o---'], center=57, vel=0.7, gate=1.1, **soft)
    # 17 to 24: the clarinet with the middle part of the song
    s.mel('clar', 'clarinet', 16 + lay, LINE_B, vel=0.95, gate=0.99, a=0.08, r=0.24)
    s.comp('vib2', 'vibes', 16, 8, ['....o-------', '....o---o---'], center=57, vel=0.72, gate=1.1, **soft)
    # 25 to 28: wheels and bass.  29 to 36: the clarinet an octave lower, the vibraphone answers one beat late
    s.mel('clar', 'clarinet', 28 + lay, LINE_A, transpose=-12, vel=0.95, gate=0.99, a=0.09, r=0.26)
    s.mel('vib2', 'vibes', 28, 'r:12 | r:4 D5:8 | r:4 C#5:8 | r:4 B4:8 | r:8 E5:4 | r:4 C#5:8 | r:4 A4:8 | r:4 F#4:4 B4:4',
          vel=0.62, gate=1.4, **soft)
    # 37 to 44: a bell and a choir, very soft.  45 to 48: the wheels
    s.mel('bell', 'celesta', 36, 'r:12 | D5:12 | C#5:8 D5:4 | B4:12 | r:4 E5:4 D5:4 | C#5:12 | A4:8 B4:4 | F#4:12', vel=0.8, gate=1.3, a=0.01)
    s.pad('choirL', 'choir', 36, 8, 57, vel=0.62, a=0.7)
    s.pad('choirR', 'choir', 36, 8, 57, vel=0.62, a=0.7, detune=8)
    low = dict(a=0.014, r=0.1)
    s.mel('bass', 'basswalk', 0, LINE_BASS_SLOW, vel=0.85, gate=0.98, **low)
    s.mel('bass', 'basswalk', 8, LINE_BASS, vel=0.85, gate=0.94, **low)
    s.mel('bass', 'basswalk', 16, LINE_BASS_B, vel=0.85, gate=0.94, **low)
    s.mel('bass', 'basswalk', 24, 'D3:8 F#2:4 | C#3:8 E2:4 | B2:12 | r:12', vel=0.9, gate=0.98, **low)
    s.mel('bass', 'basswalk', 28, LINE_BASS, vel=0.8, gate=0.94, **low)
    s.mel('bass', 'basswalk', 36, LINE_BASS_SLOW, vel=0.7, gate=0.98, **low)
    brushes = {'brush': 'x.......o...', 'brush_tap': '....o...o...'}
    s.beat(8, 16, brushes, vel=1.25)
    s.beat(28, 8, brushes, vel=0.95)
    click = wheel_click()
    for b in range(48):
        for k, (st, g) in enumerate(WHEEL_STEPS):
            s.fx('wheelL' if k < 2 else 'wheelR', b * s.bar + st, click, g * (1.0 if b % 2 == 0 else 0.92))
    return s


# The same line on Arthur's board.  Two bars of 5/4 are one minute (300 ticks of the game), and the tenth beat is empty.
TIME_A = ('D5:8 C#5:2 B4:2 _:8 | C#5:8 D5:4 _:4 r:4 | B4:8 F#4:4 _:8 | _:4 E5:4 D5:4 _:4 r:4 | '
          'C#5:8 B4:4 _:8 | A4:8 B4:4 _:4 r:4 | F#4:12 _:8 | r:4 F#4:4 B4:4 _:4 r:4')
TIME_CH = 'Bm A G Em7 A D/F# F#7sus4 F#7sus4'
TIME_B = ('G5:6 F#5:2 G5:2 A5:2 _:8 | B5:6 A5:2 G5:4 _:4 r:4 | F#5:8 E5:4 _:8 | D5:12 _:4 r:4 | '
          'E5:6 D5:2 E5:2 F#5:2 _:8 | G5:6 F#5:2 E5:4 _:4 r:4 | F#5:12 _:8 | _:12 _:4 r:4')
TIME_WATCH = ('r:12 F#5:2 r:2 F#5:2 r:2 | r:12 E5:2 r:6 | r:12 D5:2 r:2 D5:2 r:2 | r:12 B4:2 r:6 | '
              'r:12 E5:2 r:2 E5:2 r:2 | r:12 F#5:2 r:6 | r:12 E5:2 r:2 E5:2 r:2 | r:12 C#5:2 r:6')


def m_timetable():
    s = Song('timetable', 120, 36, beats=5, key=('B', MINOR), echo=(4, 0.1), room=(0.55, 0.01), air=-2.5, target=-16.5, exact=True, post=top_off(8500))
    s.bus('pz', pan=-0.14, gain=1.0, verb=0.2)
    s.bus('pz2', pan=0.3, gain=0.8, verb=0.24)
    s.bus('horn', pan=0.18, gain=1.0, verb=0.26, lp=1700, hp=260)
    s.bus('horn2', pan=-0.34, gain=0.8, verb=0.26, lp=1500, hp=240)
    s.bus('bass', gain=0.95, verb=0.08, lp=1500)
    s.bus('clock', pan=0.04, gain=0.42, verb=0.12)
    s.bus('kick', gain=0.8, verb=0.06)
    s.chords(0, TIME_CH + ' ' + TIME_CH + ' ' + LINE_B_CH + ' ' + TIME_CH + ' Em7 F#7sus4 F#7sus4 F#7sus4')
    # pizzicato: the tune three times, the second and third time with the look at the watch
    for b, v, low in ((0, 1.0, 0.0), (8, 1.0, 0.55), (24, 1.05, 0.7)):
        s.mel('pz', 'pizz', b, TIME_A, vel=v, gate=0.9)
        if low:
            s.mel('pz', 'pizz', b, TIME_A, transpose=-12, vel=low, gate=0.9)
            s.mel('pz2', 'pizz', b, TIME_WATCH, transpose=12, vel=0.42)
    s.mel('pz2', 'pizz', 16, TIME_WATCH.replace('F#5', 'D5').replace('E5', 'B4'), vel=0.5)
    s.comp('pz2', 'pizz', 0, 16, '....x...x...........', center=62, vel=0.62, gate=0.5)
    s.comp('pz2', 'pizz', 16, 16, ['....x.o.x.o.........', '....x...x...o.......'], center=62, vel=0.62, gate=0.5)
    # the muted brass comes in at bar 17 with the middle part, an octave down, then stands behind the strings
    s.mel('horn', 'brass', 16, TIME_B, transpose=-12, vel=1.2, gate=0.93)
    s.mel('horn2', 'brass', 16, TIME_B, transpose=-12, dia=-2, vel=0.6, gate=0.93)
    s.mel('horn2', 'brass', 24, 'F#4:12 _:4 r:4 | E4:12 r:8 | D4:12 _:4 r:4 | D4:12 r:8 | E4:12 _:4 r:4 | F#4:12 r:8 | E4:12 _:4 r:4 | E4:12 r:8', vel=0.8)
    s.mel('horn', 'brass', 24, 'D4:12 _:4 r:4 | C#4:12 r:8 | B3:12 _:4 r:4 | B3:12 r:8 | C#4:12 _:4 r:4 | D4:12 r:8 | C#4:12 _:4 r:4 | B3:12 r:8', vel=0.8)
    # 33 to 36: he looks at the clock
    s.mel('pz', 'pizz', 32, 'B4:4 r:16 | r:4 F#4:4 B4:4 r:8 | F#4:4 r:16 | r:4 F#4:4 B4:4 r:8', vel=0.8)
    s.bassline('bass', 'pizz', 0, 32, ['R-------5---R-------', 'R-------5---R---....'], octave=2, vel=1.15, gate=0.8, d=0.9)
    s.bassline('bass', 'pizz', 32, 4, ['R-------....R-------', 'R-------....r---....'], octave=2, vel=1.0, gate=0.8, d=0.9)
    if not Song.dry:                    # the clock: tick, tock (a fourth, like the song), nine beats, and one that everybody waits for
        tick, tock = fade(wood_knock(0.12, hz(midi_of('B5')), 'clk1'), 0.0012), fade(wood_knock(0.12, hz(midi_of('F#5')), 'clk2'), 0.0012)
        full = 0.9 * fade(wood_knock(0.2, hz(midi_of('F#4')), 'clk3'), 0.0012) + 0.7 * fit(tick, S(0.2))
        for beat in range(180):
            if beat % 10 == 9:
                continue
            s.fx('clock', beat * 4, full if beat % 10 == 0 else tick if beat % 2 == 0 else tock,
                 1.35 if beat % 10 == 0 else (0.8 if beat % 5 else 1.0))
    s.beat(0, 36, {'kick_soft': 'X...................|....................'}, vel=0.6)
    s.beat(16, 16, {'tom_lo': 'x...........o.......|x...................'}, vel=0.5)
    return s


BIG_A = ('G5:3 F#5:1 G5:2 A5:2 | B5:3 A5:1 G5:4 | E5:3 D5:1 E5:2 F#5:2 | G5:4 D5:4 | '
         'C6:3 B5:1 A5:2 G5:2 | F#5:3 E5:1 D5:4 | A5:2 F#5:2 D5:2 F#5:2 | G5:4 _:4')
BIG_A_CH = 'G G/B C G/D Am D7 D7 G'
BIG_A2 = ('G5:3 F#5:1 G5:2 A5:2 | B5:3 A5:1 G5:4 | E5:3 D5:1 E5:2 G5:2 | C#6:3 B5:1 A5:2 G5:2 | '
          'F#5:2 G5:2 A5:2 B5:2 | C6:2 A5:2 F#5:2 D5:2 | G5:2 r:6 | r:8')
BIG_A2_CH = 'G G/B C A7/C# D7 D7 G G'
BIG_B = ('E5:6 F#5:2 | G5:4 B4:4 | A5:3 G5:1 F#5:4 | B4:8 | G5:6 A5:2 | B5:4 E5:4 | A5:3 G5:1 F#5:2 D#5:2 | E5:8 | '
         'C6:3 B5:1 A5:2 G5:2 | F#5:4 D5:4 | B5:3 A5:1 G5:2 F#5:2 | E5:4 B4:4 | A5:3 G5:1 F#5:2 E5:2 | D5:4 A5:4 | F#5:2 r:6 | r:8')
BIG_B_CH = 'Em Em/G B7/F# B7 Em G B7 Em Am D7 G Em A7 D7 D7 D7'
# the first line of the song, a whole tone lower, one long note after the other
BIG_TRIO = ('G4:8 | C5:8 | E5:8 | _:8 | D5:8 | C5:8 | D5:8 | E5:8 | C5:8 | _:8 | A4:8 | _:8 | F5:8 | E5:8 | D5:2 r:6 | r:8 | '
            'D5:8 | C5:8 | A4:8 | _:8 | B4:8 | D5:8 | G5:8 | _:8 | G4:8 | C5:8 | E5:8 | _:8 | D5:8 | _:8 | D5:2 r:6 | r:8')
BIG_TRIO_CH = 'C C C C/E G/B C G7 C/E Am Am F F Dm7 C/E G7 G7 G7 C F F G7 G7/D C/E C C Am C/G Am7 D7/F# D7 D7 D7'
BIG_OUT = ('E5:3 D5:1 E5:2 G5:2 | D5:3 C5:1 B4:4 | C5:2 E5:2 A5:2 C6:2 | B5:2 A5:2 F#5:2 D5:2 | G5:3 A5:1 B5:4 | A5:3 B5:1 C6:4 | '
           'D6:4 A5:4 | D5:4 r:4')
BIG_OUT_CH = 'C G/B Am7 D7 G D7 D7 D7'
BIG_BREAKS = (22, 38, 54, 78, 94, 110)          # two bars each: the band stops, the drums answer (or nobody does)
FINGERS = ('4...3...2...', '4.2.3...2...', '4...3...2.1.', '4...1.2.3...', '4...3...2...', '4.2.3...2...', '4...1.2.3...', '4...3...4...')
FINGER_BREAK = ''.join({'4': 'X', '3': 'x', '2': 'x', '1': 'o', '.': '.'}[c] for c in FINGERS[1] + FINGERS[7][:4])     # 16 steps: two bars of 2/4
BIG_GAIN = -6.8         # dB, the same for both files, so that nothing jumps when the drummer sits in


def big_top(drums):
    """One take, two files: the name, the room and the gain are the same, the drums are the only difference."""
    s = Song('bigtop', 150, 120, beats=2, key=('G', MAJOR), echo=(3, 0.12), room=(1.15, 0.016), air=-2.5, gain_db=BIG_GAIN, post=top_off(11000))
    s.bus('rh', pan=-0.2, gain=1.0, verb=0.18, lp=5600)
    s.bus('lh', pan=-0.08, gain=0.8, verb=0.16, lp=3400)
    s.bus('tpt', pan=0.24, gain=0.9, echo=0.05, verb=0.28, lp=3600)
    s.bus('bass', pan=0.05, gain=0.72, verb=0.05, lp=1600)
    s.chords(0, 'G G/B D7/A D7 G C D7 D7')
    s.chords(8, BIG_A_CH + ' ' + BIG_A2_CH + ' ' + BIG_A_CH + ' ' + BIG_A2_CH + ' ' + BIG_B_CH + ' ' + BIG_A_CH)
    s.chords(64, BIG_TRIO_CH)
    s.chords(96, BIG_A_CH + ' ' + BIG_A2_CH + ' ' + BIG_OUT_CH)
    key = dict(detune=2.2)                      # an upright that travels with a circus
    # intro: up a fourth, up a third, two steps down, as a fanfare
    fan = 'D4:4 G4:4 | B4:8 | A4:2 G4:2 A4:4 | D5:8 | D4:4 G4:4 | C5:4 E5:4 | D5:2 C5:2 A4:4 | '
    s.mel('tpt', 'brass', 0, fan + 'F#4:4 r:4', vel=0.95, gate=0.88)
    s.mel('rh', 'piano', 0, fan + 'D5:1 E5:1 F#5:1 G5:1 A5:1 B5:1 C6:1 D6:1', transpose=12, vel=0.42, **key)
    # the tune: piano alone, then with the trumpet a sixth below, and again after the middle part
    for b in (8, 24, 96):
        s.mel('rh', 'piano', b, BIG_A + ' | ' + BIG_A2, vel=1.0, gate=0.9, **key)
        s.mel('rh', 'piano', b, BIG_A + ' | ' + BIG_A2, transpose=-12, vel=0.5, gate=0.85)
    s.mel('tpt', 'brass', 24, BIG_A + ' | ' + BIG_A2, dia=-5, vel=0.5, gate=0.7)
    s.mel('tpt', 'brass', 96, BIG_A + ' | ' + BIG_A2, vel=0.7, gate=0.75)
    s.mel('rh', 'piano', 56, BIG_A, vel=1.0, gate=0.9, **key)
    s.mel('tpt', 'brass', 56, 'B4:8 | D5:8 | C5:8 | B4:8 | E5:8 | D5:8 | C5:8 | B4:8', vel=0.55)
    # middle part in E minor: the trumpet
    s.mel('tpt', 'brass', 40, BIG_B, vel=0.85, gate=0.85)
    s.comp('rh', 'piano', 40, 14, ['x...o.o.', 'x.o.o...'], center=72, vel=0.42, gate=0.6)
    # trio in C: the song, over the horses
    s.mel('tpt', 'brass', 64, BIG_TRIO, vel=0.95, gate=0.97, a=0.05)
    for b in (64, 80):
        s.arp('rh', 'piano', b, 14, '0.122.12', rate=1, center=72, vel=0.6, gate=0.9)
    # out
    s.mel('rh', 'piano', 112, BIG_OUT, vel=1.0, gate=0.9, **key)
    s.mel('tpt', 'brass', 112, BIG_OUT, dia=-2, vel=0.6, gate=0.75)
    # left hand and plucked bass: oom, pah; both keep still when the drums have the word
    b = 0
    for stop in BIG_BREAKS + (119,):
        s.bassline('bass', 'basswalk', b, stop - b, ['R---5---', 'R---O---'], vel=1.0, gate=0.6)
        s.comp('lh', 'piano', b, stop - b, '..x...x.', center=60, vel=0.62, gate=0.7)
        s.bassline('bass', 'basswalk', stop, 1, 'R-......', vel=1.1, gate=0.8)
        if stop == 119:
            s.comp('lh', 'piano', stop, 1, 'X-......', center=60, vel=0.8, gate=0.9)
        else:                                       # the chord stays in the air while nobody, or somebody, plays
            for m in voicing(s.chord_at(stop * s.bar), 60) + [36 + s.chord_at(stop * s.bar)['bass']]:
                s.note('lh', 'piano', stop * s.bar, 15, m, 0.8, 1.0, r=0.1)
        b = stop + 2
    if drums:
        s.beat(0, 8, {'kick': 'x.......', 'snare': '..o...o.', 'brush_tap': 'x.x.x.xx'}, vel=0.7)
        b = 8
        for stop in BIG_BREAKS + (119,):
            full = b in (96, 112)
            s.beat(b, stop - b, {'kick': 'x...o...' if full else 'x.......', 'snare': '..x...x.|..x...xo', 'brush': 'x...o...', 'brush_tap': '..x.x.xx'}, vel=0.72)
            s.beat(b, 1, {'crash': 'x.......'}, vel=0.6)
            if stop != 119:
                s.beat(stop, 2, {'snare': FINGER_BREAK, 'kick': 'x.......|....x...'}, vel=1.2)
            b = stop + 2
        s.beat(64, 1, {'crash': 'x.......'}, vel=0.5)
        s.beat(119, 1, {'kick': 'X...X...', 'snare': 'o...X...', 'brush': '....X...'}, vel=1.0)      # the one beat his fingers always leave out
    return s


def m_bigtop():
    return big_top(False)


def m_bigtop_drums():
    return big_top(True)


LATE_UP = 'r:4 A4:4 D5:4 | F#5:12 | _:4 E5:4 D5:4 | E5:12 | _:8 F#5:4 | D5:12 | _:8 B4:4 | _:12'
LATE_MID = 'r:4 G5:4 F#5:4 | E5:12 | _:8 D5:4 | B4:12 | _:4 C#5:4 E5:4 | A5:12 | _:12 | r:12'
LATE_WAIT = 'r:4 A4:4 D5:4 | F#5:12 | _:4 G5:4 F#5:4 | E5:12 | _:8 B4:4 | E5:12 | D5:12 | _:12'
LATE_CH = 'D D A/C# A/C# Bm7 Bm7 G G Em7 Em7 E7/G# E7/G# A A A7/G A7/G D D/F# G Em7 Bm7 Em7 A7sus4 A7sus4'
LATE_TENTHS = ('D3 F#4 D3 F#4 C#3 E4 C#3 E4 B2 D4 B2 D4 G2 B3 G2 B3 E3 G4 E3 G4 G#2 B3 G#2 B3 '
               'A2 C#4 A2 C#4 G2 C#4 G2 C#4 D3 F#4 F#2 A3 G2 B3 E3 G4 B2 D4 E3 G4 A2 D4 A2 D4')


def m_late_piano():
    """After the show, off the air: somebody looks for the song on the piano and stops before the end."""
    s = Song('late_piano', 60, 24, beats=3, key=('D', MAJOR), echo=(2, 0.1), room=(1.5, 0.014), air=-3.0, target=-18.5, post=top_off(7000))
    s.bus('rh', pan=0.14, gain=1.0, verb=0.26, lp=2500)
    s.bus('lh', pan=-0.16, gain=0.9, verb=0.22, lp=1500)
    s.bus('air', gain=1.0, verb=0.0)
    s.bus('chair', pan=-0.3, gain=1.0, verb=0.35, lp=2600)
    s.chords(0, LATE_CH)
    una = dict(a=0.011, r=0.5, noise=0.02, detune=1.4)
    for b, text in ((0, LATE_UP), (8, LATE_MID), (16, LATE_WAIT)):
        s.mel('rh', 'piano', b + 0.01, text, vel=0.85, gate=1.3, **una)
    t = LATE_TENTHS.split()
    for b in range(24):                         # the low note, and the tenth above it when the hand has got there
        s.note('lh', 'piano', b * 12, 12, t[2 * b], 0.62 if b % 2 == 0 else 0.42, 1.05, a=0.01, r=0.4)
        s.note('lh', 'piano', b * 12 + (1.0 if b % 2 == 0 else 4), 8, t[2 * b + 1], 0.4 if b % 2 == 0 else 0.34, 1.2, a=0.012, r=0.4)
    if not Song.dry:
        n = s.body
        s.fx('air', 0, _loop_noise(n, 'latehiss', r_bp(900, 7000, 1)) * (0.92 + 0.08 * _lfo(n, 9)), 0.0021)
        for st, k, g in ((14.6 * 12, 0, 0.05), (23.4 * 12, 1, 0.035)):
            s.fx('chair', st, _squeal(0.42, lambda u: 210 + 70 * math.sin(math.pi * u), 'chair%d' % k, 260, 2200, 0.03), g)
            s.fx('chair', st + 1.6, wood_knock(0.14, 170, 'chairk%d' % k), g * 1.4)
    return s


def needle_jump(x, at=4.42, back=0.4):
    """The needle hops one groove back, plays the last word again, and finds its place."""
    a, m, f = S(at), S(back), S(0.003)
    y = x.copy()
    y[a:a + m] = x[a - m:a]
    ramp = np.linspace(0, 1, f)[:, None]
    for i, was in ((a, x[a:a + f]), (a + m, x[a:a + f])):         # no step in the wave where the grooves meet
        y[i:i + f] = was * (1 - ramp) + y[i:i + f] * ramp
    pk = np.max(np.abs(x))
    for i in (a, a + m):
        tick = filt(_noise(S(0.03), 'needle%d' % (i % 7)), r_bp(300, 3500, 1)) * np.exp(-secs(S(0.03)) / 0.004)
        y[i:i + len(tick)] += (tick / np.max(np.abs(tick)) * 0.75 * pk)[:, None]
    return y


def m_polka():
    """Eight bars nobody asked for.  It has nothing to do with the song, and that is why she takes it off."""
    s = Song('polka', 120, 8, loop=False, tail=0.0, beats=2, key=('G', MAJOR), echo=(2, 0.1), room=(0.5, 0.01), air=-1.0, exact=True,
             target=-17.0, post=lambda x: needle_jump(old_record(x, 'polka', band=(170, 4600), wow=0.003, width=0.15, noise_db=-27.0, circular=False)))
    s.bus('clar', pan=0.1, gain=1.0, verb=0.12)
    s.bus('pah', pan=0.2, gain=0.8, verb=0.12)
    s.bus('tuba', pan=-0.1, gain=1.0, verb=0.08, lp=1400)
    s.chords(0, 'G Am D7 G G C D7 G')
    s.mel('clar', 'clarinet', 0, 'B4:2 D5:2 G5:2 D5:2 | E5:2 C5:2 A4:4 | A4:2 C5:2 F#5:2 C5:2 | D5:2 B4:2 G4:4 | '
          'B4:1 C5:1 D5:2 G5:4 | E5:1 F#5:1 G5:2 C5:4 | F#5:2 E5:2 D5:2 F#5:2 | G5:4 r:4', vel=1.15, gate=0.72, a=0.015, r=0.05)
    s.comp('pah', 'clarinet', 0, 7, '..x...x.', center=62, vel=0.5, gate=0.4, a=0.01, r=0.04)
    s.bassline('tuba', 'tuba', 0, 7, 'R---5---', vel=1.0, gate=0.5)
    s.mel('tuba', 'tuba', 7, 'G2:2 D2:2 G1:3 r:1', vel=1.0, gate=0.8)
    return s


MUSIC = [
    ('title', m_title, 'Anthemic, hopeful title theme; pulse lead over driving octave bass, harmony lift in the reprise'),
    ('old_quarter', m_old_quarter, 'Home-district street funk; swung 16ths, clav stabs, organ answers, slap-style bass'),
    ('canal_market', m_canal_market, 'Sunny calypso/ska bounce; steel-pan lead, offbeat skank, clave and timbales'),
    ('ironworks', m_ironworks, 'Heavy industrial half-time groove; anvil, pipe and chain percussion, saw lead'),
    ('neon_mile', m_neon_mile, 'Night-time synth-pop; 16th arpeggios, gated snare, PWM lead with echo'),
    ('floodgate', m_floodgate, 'Tense storm chase; galloping bass, tremolo pulses, timpani and thunder'),
    ('warehouse', m_warehouse, 'Dark pulsing infiltration; heartbeat kick, eerie vibrato lead, metallic hits'),
    ('underline', m_underline, 'Subterranean tunnel groove; dripping bell echoes, sub bass, pipe and chain percussion'),
    ('safe_hub', m_safe_hub, 'Relaxed swung diner/shop jazz; vibes lead, e-piano comping, walking bass, brushes'),
    ('boss', m_boss, 'Intense gang-boss fight; chromatic unison riff, 16th bass, brass alarm stabs'),
    ('rook', m_rook, 'Dramatic final boss; bell toll intro, choir, timpani, Neapolitan riff break, layered climax'),
    ('setback', m_setback, 'Somber, tense workshop-attacked cue; heartbeat, ticking clock, flute over e-piano'),
    ('ending', m_ending, 'Credits: triumphant title reprise, new warm credits melody, jazzy interlude, title bridge'),
    ('walk_me_west', m_walk_me_west, 'Our song, the record from 1959: slow dance-hall waltz on the title theme; a singing lead, '
                                    'vibraphone, piano, upright bass and brushes, strings in the second verse, soft crackle'),
    ('walk_me_west_piano', m_walk_me_west_piano, 'Our song on a grand piano in a lift, played by the man who wrote it: two hands, '
                                                 'no band, no crackle'),
    ('fair', m_fair, 'The same song whole and bright on the band organ of the lit pier; glockenspiel, oom-pah-pah, snare'),
    ('boardwalk', m_boardwalk, 'The same organ in the dark: sour pipes, two of them dead (F#5 "west", A5 "sea"), wind, sea and a '
                               'limping pulse'),
    ('uptown', m_uptown, 'The title theme taken over by a bank: too smooth strings and celesta over a clipped bossa'),
    ('crane', m_crane, 'The wrecking ball on the pier: grinding waltz in D minor with iron and chains; in the middle the song '
                       'answers in D major'),
    ('victory', m_victory, 'Short brass/pulse fanfare after a boss win'),
    ('defeat', m_defeat, 'Short sad descending jingle'),
    ('line', m_line, 'Line 4 under the harbor: our song in B minor, never home; vibraphone, clarinet, brushes, a walking bass, and the wheels '
                     'of a train for a drum'),
    ('timetable', m_timetable, 'The same line on Arthur\'s board, 5/4: pizzicato, a wooden clock, muted brass from bar 17; two bars are one '
                               'minute, the last beat before every full minute is empty'),
    ('bigtop', m_bigtop, 'A galop for the circus ring out of the middle of our song: piano, plucked bass, trumpet; the band leaves room for a '
                         'drummer who is not there'),
    ('bigtop_drums', m_bigtop_drums, 'The same take, sample for sample, with the drummer: he answers every 16 bars and has the last beat'),
    ('late_piano', m_late_piano, 'Off the air: the first line of our song a note at a time, left hand in tenths, waiting on A7 with the fourth'),
    ('polka', m_polka, 'Eight bars of a polka from an old record, tuba and clarinet; the needle jumps in bar 5'),
]


# ===========================================================================
# SOUND EFFECTS
# ===========================================================================
def S(d):
    return int(round(d * SR))


def buf(d):
    return np.zeros(S(d))


def place(b, t, sig, gain=1.0):
    mix_into(b, S(t), sig, gain)
    return b


def place_wrap(b, pos, sig, gain=1.0):
    """Circular placement for seamless loops."""
    n = len(b)
    pos %= n
    k = 0
    while k < len(sig):
        seg = sig[k:k + (n - pos)]
        b[pos:pos + len(seg)] += seg * gain
        k += len(seg)
        pos = 0


def drop_curve(n, f0, f1, tau):
    return f1 + (f0 - f1) * np.exp(-secs(n) / tau)


def sweep_curve(n, f0, f1):
    return f0 * (f1 / f0) ** (np.arange(n) / max(n - 1, 1))


def thump(d, f0, f1, tau_p, tau_a, wave='sine'):
    n = S(d)
    f = drop_curve(n, f0, f1, tau_p)
    y = osc_sine(f) if wave == 'sine' else osc_tri(f, 16) if wave == 'tri' else osc_pulse(f, 0.5)
    return y * env_exp(n, tau_a, 0.0005)


def crack(d, lo, hi, tau, key, attack=0.0005):
    n = S(d)
    return filt(_noise(n, key), r_bp(lo, hi, 2)) * env_exp(n, tau, attack)


def grit(x, drive=2.0):
    return np.tanh(x * drive) / math.tanh(drive)


def crush(x, rate):
    idx = (np.floor(np.arange(len(x)) * rate / SR) * SR / rate).astype(int)
    return x[np.minimum(idx, len(x) - 1)]


def bell_tone(f, d, parts=((1, 1, 0.5), (2.0, 0.35, 0.25), (3.0, 0.2, 0.12), (4.2, 0.1, 0.06)), attack=0.001):
    n = S(d)
    t = secs(n)
    y = np.zeros(n)
    for r, a, tau in parts:
        if f * r < SR / 2.2:
            y += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / tau)
    na = max(1, S(attack))
    y[:na] *= np.linspace(0, 1, na)
    return y


def blip(f0, f1, d, duty=0.25, tau=None, wave='pulse'):
    n = S(d)
    f = sweep_curve(n, f0, f1) if f1 != f0 else np.full(n, float(f0))
    y = osc_pulse(f, duty) if wave == 'pulse' else osc_tri(f) if wave == 'tri' else osc_sine(f)
    e = env_exp(n, tau, 0.001) if tau else np.ones(n)
    return fade(y * e, 0.001, min(0.01, d / 3))


def whoosh(d, f_path, q_oct=1.2, key='wh', amp_shape=None):
    """Band-pass noise sweep; f_path(t_frac)->centre Hz."""
    n = S(d)
    nz = _noise(n, key)

    def resp(t, f):
        fc = f_path(min(t / d, 1.0))
        lo, hi = fc * 2 ** (-q_oct / 2), fc * 2 ** (q_oct / 2)
        return r_bp(lo, hi, 2)(f)
    y = tv_filter(nz, resp)
    tt = np.linspace(0, 1, n)
    e = amp_shape(tt) if amp_shape else np.sin(np.pi * tt) ** 1.5
    return y * e


def shards(d, count, key, lo=2200, hi=7500, spread=0.25):
    b = buf(d)
    rng = rng_for(key)
    for k in range(count):
        t0 = abs(rng.normal(0, spread / 2.5))
        f = rng.uniform(lo, hi)
        dur = rng.uniform(0.05, 0.25)
        s_ = bell_tone(f, dur, ((1, 1, dur / 4), (2.71, 0.4, dur / 8)))
        place(b, min(t0, d - 0.05), s_, rng.uniform(0.2, 0.8))
    return b


def wood_knock(d, f, key):
    n = S(d)
    t = secs(n)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.035) + 0.5 * np.sin(2 * np.pi * f * 2.37 * t) * np.exp(-t / 0.02)
    y += 0.6 * filt(_noise(n, key), r_bp(f * 0.8, f * 4)) * np.exp(-t / 0.012)
    return y


def impact(d, f0, f1, tau_p, tau_a, crack_lo, crack_hi, crack_tau, key, drive=2.0, crack_gain=0.6, sub=0.0):
    b = thump(d, f0, f1, tau_p, tau_a)
    b += crack_gain * fit(crack(min(d, crack_tau * 8), crack_lo, crack_hi, crack_tau, key), len(b))
    if sub:
        b += sub * thump(d, f1 * 1.4, f1 * 0.9, 0.05, tau_a * 1.8)
    slap = filt(_noise(S(0.004), key + 's'), r_hp(2500)) * np.linspace(1, 0, S(0.004))
    b[:len(slap)] += slap * 0.5
    return grit(b, drive)


# ---- combat -----------------------------------------------------------------
def sfx_punch_light():
    return impact(0.25, 190, 72, 0.018, 0.05, 1500, 6500, 0.014, 'pl', 1.6, 0.55)


def sfx_punch_heavy():
    b = impact(0.45, 140, 44, 0.035, 0.11, 800, 5200, 0.03, 'ph', 2.4, 0.7, sub=0.6)
    b += 0.35 * fit(crush(crack(0.2, 300, 2500, 0.05, 'phc'), 9000), len(b))
    return b


def sfx_kick_light():
    b = impact(0.28, 160, 62, 0.022, 0.06, 1000, 4500, 0.02, 'kl', 1.7, 0.5)
    return b + 0.25 * fit(whoosh(0.08, lambda u: 1800 - 800 * u, key='klw'), len(b))


def sfx_kick_heavy():
    b = impact(0.5, 120, 40, 0.045, 0.14, 700, 4200, 0.035, 'kh', 2.4, 0.65, sub=0.7)
    b += 0.3 * fit(crush(crack(0.25, 250, 2000, 0.06, 'khc'), 8000), len(b))
    return b


def sfx_whiff():
    return whoosh(0.22, lambda u: 600 + 2200 * math.sin(math.pi * min(u * 1.1, 1.0)) ** 2, 1.0, 'whiff',
                  lambda tt: np.sin(np.pi * tt ** 0.7) ** 2)


def sfx_block():
    b = buf(0.16)
    place(b, 0, crack(0.06, 900, 3500, 0.008, 'blk'), 0.8)
    place(b, 0, bell_tone(1240, 0.12, ((1, 1, 0.025), (2.37, 0.6, 0.015))), 0.45)
    place(b, 0, thump(0.1, 160, 90, 0.01, 0.025), 0.7)
    return grit(b, 1.4)


def sfx_perfect_guard():
    b = buf(0.9)
    place(b, 0, crack(0.03, 3000, 10000, 0.004, 'pg'), 0.6)
    for f, g in ((1760, 1.0), (2637, 0.6), (3520, 0.35), (5274, 0.15)):
        place(b, 0.004, bell_tone(f, 0.85, ((1, 1, 0.3), (2.0, 0.2, 0.1))), g)
    sp = blip(2000, 6000, 0.25, wave='sine', tau=0.08)
    place(b, 0.01, sp, 0.15)
    return b


def sfx_hurt_player():
    n = S(0.34)
    t = secs(n)
    f = sweep_curve(n, 640, 170) * (1 + 0.06 * np.sin(2 * np.pi * 28 * t))
    y = osc_pulse(f, 0.25) * env_exp(n, 0.12, 0.002)
    y = 0.7 * crush(y, 11000) + 0.35 * crack(0.34, 400, 3000, 0.04, 'hp')
    return grit(y, 1.8)


def sfx_hurt_enemy():
    n = S(0.28)
    t = secs(n)
    f = sweep_curve(n, 430, 110) * (1 + 0.08 * np.sin(2 * np.pi * 35 * t))
    y = osc_pulse(f, 0.5) * env_exp(n, 0.09, 0.002)
    y = 0.7 * crush(y, 8000) + 0.4 * crack(0.28, 300, 2500, 0.035, 'he')
    return grit(y, 2.4)


def sfx_fall():
    b = buf(0.6)
    place(b, 0, thump(0.4, 95, 38, 0.04, 0.12), 1.0)
    place(b, 0, filt(_noise(S(0.5), 'fall'), r_lp(700)) * env_exp(S(0.5), 0.12), 0.6)
    place(b, 0.19, thump(0.25, 80, 40, 0.03, 0.06), 0.45)
    place(b, 0.19, crack(0.1, 300, 1500, 0.02, 'fall2'), 0.2)
    return grit(b, 1.6)


def sfx_land():
    b = thump(0.2, 130, 58, 0.02, 0.045)
    b += 0.45 * crack(0.2, 300, 2200, 0.035, 'land')
    return grit(b, 1.4)


def _step(key, f):
    b = thump(0.09, f * 1.4, f, 0.01, 0.02) * 0.6
    b += crack(0.09, 250, 1900, 0.018, key, 0.002) * 0.8
    return b


def sfx_footstep_a():
    return _step('fsa', 105)


def sfx_footstep_b():
    return _step('fsb', 92)


def sfx_jump():
    n = S(0.24)
    y = osc_pulse(drop_curve(n, 720, 260, 0.06)[::-1], 0.25) * env_exp(n, 0.1, 0.002)
    return 0.6 * y + 0.35 * whoosh(0.24, lambda u: 700 + 1500 * u, key='jmp')


def sfx_grab():
    b = whoosh(0.16, lambda u: 2200 - 1400 * u, 1.4, 'grab', lambda tt: np.exp(-tt * 5) * np.minimum(tt * 30, 1))
    b = fit(b, S(0.25))
    place(b, 0.02, thump(0.12, 150, 80, 0.015, 0.03), 0.6)
    return b


def sfx_slam():
    b = buf(0.65)
    place(b, 0, thump(0.6, 100, 34, 0.05, 0.18), 1.0)
    place(b, 0, crack(0.3, 400, 4000, 0.04, 'slam'), 0.6)
    place(b, 0, filt(_noise(S(0.6), 'slr'), r_lp(400)) * env_exp(S(0.6), 0.2), 0.8)
    return grit(b, 2.6)


def sfx_shockwave():
    n = S(1.0)
    b = thump(1.0, 90, 30, 0.12, 0.35)
    b += 0.7 * whoosh(1.0, lambda u: 3000 * (1 - u) ** 2 + 200, 1.6, 'shock', lambda tt: np.exp(-tt * 3.5) * np.minimum(tt * 40, 1))
    b += 0.5 * filt(_noise(n, 'shr'), r_lp(250)) * env_exp(n, 0.3)
    return grit(b, 1.8)


def sfx_ko():
    b = buf(1.25)
    place(b, 0, sfx_punch_heavy(), 1.0)
    place(b, 0, thump(1.0, 70, 30, 0.1, 0.35), 0.7)
    place(b, 0.06, bell_tone(1318, 1.1, ((1, 1, 0.45), (2.76, 0.3, 0.2))), 0.35)
    ech = fit(sfx_punch_heavy(), S(0.5)) * 0.25
    place(b, 0.28, filt(ech, r_lp(1500)), 1.0)
    place(b, 0.56, filt(ech, r_lp(900)), 0.5)
    return b


def sfx_dizzy():
    n = S(1.2)
    t = secs(n)
    y = np.zeros(n)
    for k, (base, ph) in enumerate(((1700, 0.0), (2150, 2.1), (2600, 4.2))):
        f = base + 380 * np.sin(2 * np.pi * 6.5 * t + ph)
        am = 0.5 + 0.5 * np.sin(2 * np.pi * 3.2 * t + ph)
        y += osc_tri(f) * am ** 2
    e = np.minimum(t / 0.05, 1) * np.clip((1.2 - t) / 0.4, 0, 1)
    return y * e * 0.4


def sfx_guard_break():
    b = buf(0.75)
    place(b, 0, impact(0.4, 150, 50, 0.03, 0.1, 1200, 7000, 0.03, 'gb', 2.2, 0.7), 1.0)
    place(b, 0.01, shards(0.6, 14, 'gbs', 1800, 6500, 0.2), 0.6)
    n = S(0.5)
    place(b, 0.05, osc_pulse(sweep_curve(n, 900, 140), 0.25) * env_exp(n, 0.2), 0.3)
    return b


def sfx_charge():
    n = S(1.0)
    t = secs(n)
    f = sweep_curve(n, 140, 880)
    rate = 6 + 26 * t
    trem = 0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(rate) / SR)
    y = (0.5 * osc_saw(f) + 0.5 * osc_pulse(f * 1.005, 0.3)) * trem
    y = filt(y, r_lp(4000, 1))
    y += 0.4 * whoosh(1.0, lambda u: 500 + 5000 * u ** 2, 1.0, 'chg', lambda tt: tt ** 2)
    return y * np.minimum(t / 0.05, 1) * np.clip((1.0 - t) / 0.04, 0, 1) * (0.4 + 0.6 * t)


# ---- weapons / objects ------------------------------------------------------
def sfx_weapon_hit_blunt():
    b = impact(0.4, 170, 70, 0.02, 0.07, 900, 4000, 0.02, 'wb', 1.8, 0.45)
    b += 0.7 * fit(wood_knock(0.25, 620, 'wbk'), len(b))
    return grit(b, 1.3)


def sfx_weapon_hit_metal():
    b = impact(0.6, 160, 60, 0.02, 0.06, 1500, 8000, 0.015, 'wm', 1.5, 0.6)
    b += 0.6 * fit(_metal(S(0.6), 520, (1, 2.32, 4.25, 6.63, 8.9), (1, 0.7, 0.5, 0.35, 0.2), (0.35, 0.25, 0.15, 0.1, 0.06), 'wm'), len(b))
    return grit(b, 1.4)


def sfx_weapon_hit_chain():
    b = impact(0.5, 160, 65, 0.02, 0.06, 1200, 6000, 0.02, 'wc', 1.6, 0.5)
    b += 0.9 * fit(drum('chain'), len(b))
    place(b, 0.09, drum('chain')[:S(0.2)], 0.5)
    return b


def sfx_weapon_swing():
    b = whoosh(0.3, lambda u: 350 + 1100 * math.sin(math.pi * u), 1.3, 'wsw', lambda tt: np.sin(np.pi * tt ** 0.8) ** 2)
    n = len(b)
    b += 0.25 * osc_sine(sweep_curve(n, 120, 70)) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    return b


def sfx_throw():
    b = whoosh(0.25, lambda u: 500 + 2400 * u, 1.1, 'thr', lambda tt: np.sin(np.pi * tt) ** 2 * (1 - tt * 0.5))
    place(b, 0.0, crack(0.02, 1500, 5000, 0.004, 'thrc'), 0.4)
    return b


def sfx_bottle_break():
    b = buf(0.75)
    place(b, 0, thump(0.08, 400, 200, 0.01, 0.015), 0.5)
    place(b, 0, crack(0.4, 2000, 12000, 0.06, 'bb'), 0.7)
    place(b, 0.005, shards(0.7, 28, 'bbs', 2500, 8000, 0.3), 0.8)
    return b


def sfx_crate_break():
    b = buf(0.75)
    place(b, 0, thump(0.3, 120, 50, 0.03, 0.08), 0.9)
    rng = rng_for('crate')
    for k in range(9):
        t0 = abs(rng.normal(0, 0.08))
        place(b, t0, wood_knock(0.15, rng.uniform(380, 900), 'ck%d' % k), rng.uniform(0.3, 0.8))
    place(b, 0, crack(0.5, 800, 6000, 0.09, 'cks'), 0.45)
    return grit(b, 1.6)


def sfx_crate_fall():
    b = buf(0.85)
    place(b, 0, whoosh(0.25, lambda u: 400 + 800 * u, 1.2, 'cfw', lambda tt: tt ** 2), 0.3)
    place(b, 0.24, thump(0.35, 110, 48, 0.03, 0.09), 1.0)
    place(b, 0.24, wood_knock(0.2, 480, 'cf1'), 0.8)
    place(b, 0.24, crack(0.25, 600, 4000, 0.04, 'cf2'), 0.4)
    place(b, 0.46, wood_knock(0.15, 540, 'cf3'), 0.35)
    place(b, 0.46, thump(0.2, 100, 60, 0.02, 0.04), 0.4)
    return grit(b, 1.5)


def sfx_metal_clang():
    n = S(0.85)
    b = _metal(n, 300, (1, 2.32, 4.25, 6.63, 9.1, 11.8), (1, 0.8, 0.6, 0.4, 0.25, 0.12),
               (0.6, 0.45, 0.3, 0.2, 0.12, 0.08), 'mclang')
    b += 0.6 * crack(0.85, 1500, 8000, 0.01, 'mcl')
    b += 0.5 * thump(0.85, 140, 70, 0.02, 0.05)
    return grit(b, 1.5)


def sfx_tire_bounce():
    n = S(0.42)
    t = secs(n)
    f = 95 + 110 * np.exp(-t / 0.05) * np.cos(2 * np.pi * 9 * t) ** 2 + 40 * np.exp(-t / 0.2)
    b = osc_sine(f) * env_exp(n, 0.12, 0.002)
    b += 0.3 * osc_tri(f * 2) * env_exp(n, 0.06)
    b += 0.3 * crack(0.42, 200, 1200, 0.02, 'tire')
    return grit(b, 1.5)


def sfx_drop():
    b = buf(0.32)
    place(b, 0, thump(0.15, 220, 90, 0.015, 0.035), 0.8)
    place(b, 0, crack(0.08, 800, 4000, 0.012, 'drp'), 0.5)
    place(b, 0.11, thump(0.1, 200, 110, 0.01, 0.025), 0.35)
    place(b, 0.11, crack(0.05, 900, 4000, 0.008, 'drp2'), 0.25)
    return b


def sfx_door():
    b = buf(0.85)
    place(b, 0, crack(0.04, 2000, 7000, 0.006, 'dk'), 0.5)
    place(b, 0.012, bell_tone(1900, 0.05, ((1, 1, 0.01),)), 0.3)
    n = S(0.42)
    t = secs(n)
    rng = rng_for('creak')
    jit = np.repeat(rng.uniform(-1, 1, n // 400 + 2), 400)[:n]
    f = 190 + 70 * np.sin(np.pi * t / 0.42) + 25 * filt(jit, r_lp(30))
    cr = filt(osc_saw(f), r_bp(700, 3000, 2)) * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.2
    place(b, 0.06, cr, 0.45)
    place(b, 0.52, thump(0.3, 110, 60, 0.02, 0.06), 0.9)
    place(b, 0.52, wood_knock(0.15, 300, 'dthd'), 0.6)
    return b


def sfx_bus_horn():
    n = S(0.9)
    t = secs(n)
    f = 1 - 0.015 * t
    y = osc_saw(311.1 * f) + osc_saw(370.0 * f) + 0.5 * osc_saw(466.2 * f)
    y = filt(y, r_bp(250, 2500, 2), r_peak(900, 6, 1.0))
    e = np.minimum(t / 0.03, 1) * np.clip((0.8 - t) / 0.12, 0, 1)
    return np.tanh(1.5 * y * e) * (1 + 0.04 * np.sin(2 * np.pi * 7 * t))


def sfx_alarm():
    n = S(2.4)
    t = secs(n)
    hi = (np.floor(t / 0.3) % 2) == 0
    f = np.where(hi, 950.0, 720.0)
    f = filt(f, r_lp(60, 1))
    y = osc_pulse(f, 0.5) * 0.7 + osc_tri(f * 2) * 0.3
    y = filt(y, r_bp(500, 4000, 1))
    e = np.minimum(t / 0.02, 1) * np.clip((2.4 - t) / 0.1, 0, 1)
    return y * e


def sfx_whistle():
    n = S(0.8)
    t = secs(n)
    trill = 1 + 0.035 * np.sign(np.sin(2 * np.pi * 26 * t)) * (t > 0.08)
    f = filt(2800 * trill, r_lp(300, 1))
    y = osc_sine(f) + 0.2 * osc_sine(2 * f)
    y += 0.35 * filt(_noise(n, 'whis'), r_bp(2000, 6000))
    e = np.minimum(t / 0.02, 1) * np.clip((0.75 - t) / 0.06, 0, 1)
    return y * e


def sfx_dog_bark():
    b = buf(0.55)
    for t0, f0, g, d in ((0.0, 330, 1.0, 0.18), (0.24, 300, 0.7, 0.14)):
        n = S(d)
        t = secs(n)
        f = f0 * (1 + 0.25 * np.exp(-t / 0.02)) * (1 - 0.3 * t / d)
        src = osc_pulse(f, 0.3) + 0.4 * _noise(n, 'dog%d' % int(f0))
        y = filt(src, r_peak(700, 12, 0.8), r_peak(1600, 9, 0.7), r_bp(250, 4000, 1))
        y *= np.minimum(t / 0.006, 1) * np.exp(-t / (d * 0.45))
        place(b, t0, grit(y, 2.0), g)
    return b


def sfx_splash():
    b = buf(0.85)
    place(b, 0, thump(0.15, 260, 100, 0.02, 0.04), 0.6)
    nz = _noise(S(0.8), 'spl')
    y = tv_filter(nz, lambda t, f: r_lp(6000 * math.exp(-t / 0.25) + 600, 2)(f) * r_hp(250)(f))
    place(b, 0.005, y * env_exp(S(0.8), 0.2, 0.004), 0.8)
    rng = rng_for('bub')
    for k in range(10):
        n = S(rng.uniform(0.03, 0.07))
        f0 = rng.uniform(500, 1400)
        place(b, rng.uniform(0.08, 0.6), osc_sine(sweep_curve(n, f0, f0 * 1.8)) * env_exp(n, 0.02), rng.uniform(0.1, 0.3))
    return b


def sfx_crowd_cheer():
    d = 2.8
    n = S(d)
    t = secs(n)
    y = np.zeros(n)
    for k, (f1, f2) in enumerate(((650, 1150), (720, 1250), (550, 1000), (800, 1350))):
        nz = _noise(n, 'crowd%d' % k)
        am = 0.6 + 0.4 * filt(_noise(n, 'cam%d' % k), r_lp(5, 1)) * 3
        y += filt(nz, r_peak(f1, 14, 0.5), r_peak(f2, 10, 0.5), r_peak(2600, 6, 0.6), r_bp(250, 5000, 1)) * am
    rng = rng_for('claps')
    for k in range(70):
        place(y, rng.uniform(0.15, d - 0.2), drum('clap')[:S(0.08)] * 0.15, rng.uniform(0.2, 1.0))
    for k in range(2):
        tt0 = rng.uniform(0.5, 1.8)
        m = S(0.5)
        place(y, tt0, osc_sine(sweep_curve(m, 1500, 2600) ** 1.0) * np.sin(np.pi * np.linspace(0, 1, m)) * 0.12)
    e = np.minimum(t / 0.5, 1) ** 2 * np.clip((d - t) / 0.9, 0, 1)
    return y * e


# ---- pickups / economy / feedback --------------------------------------------
def sfx_pickup():
    b = buf(0.24)
    place(b, 0, blip(1318.5, 1318.5, 0.06, 0.25, 0.04), 0.6)
    place(b, 0.06, blip(1975.5, 1975.5, 0.17, 0.25, 0.07), 0.6)
    return b


def _coin(f1, f2, gap=0.07, d=0.4):
    b = buf(d + gap)
    parts = ((1, 1, 0.12), (2.0, 0.3, 0.06), (3.0, 0.12, 0.03))
    place(b, 0, bell_tone(f1, 0.1, parts), 0.7)
    place(b, gap, bell_tone(f2, d, ((1, 1, 0.22), (2.0, 0.3, 0.1), (3.0, 0.12, 0.05))), 0.8)
    return b


def sfx_cash():
    return _coin(1975.5, 2637.0)


def sfx_cash_big():
    b = buf(1.0)
    rng = rng_for('cashbig')
    for k in range(7):
        place(b, k * 0.06 + rng.uniform(0, 0.015), _coin(rng.choice([1760, 1975.5, 2217.5]), 2637.0, 0.05, 0.25), 0.45)
    place(b, 0.45, _coin(2637.0, 3520.0, 0.08, 0.45), 0.8)
    return b


def sfx_purchase():
    b = buf(0.6)
    place(b, 0, crack(0.03, 2000, 8000, 0.005, 'reg'), 0.5)
    place(b, 0.03, wood_knock(0.08, 900, 'reg2'), 0.3)
    place(b, 0.08, _coin(1568.0, 2093.0, 0.08, 0.4), 0.9)
    place(b, 0.1, thump(0.15, 140, 80, 0.02, 0.04), 0.35)
    return b


def sfx_deny():
    b = buf(0.3)
    place(b, 0, blip(220, 220, 0.11, 0.5, 0.2), 0.5)
    place(b, 0.14, blip(185, 185, 0.15, 0.5, 0.2), 0.5)
    return filt(b, r_lp(3500, 1))


def sfx_eat():
    b = buf(0.48)
    for k, t0 in enumerate((0.0, 0.15, 0.3)):
        n = S(0.1)
        y = crack(0.1, 900, 5000, 0.025, 'eat%d' % k, 0.004) + 0.5 * thump(0.1, 220, 140, 0.01, 0.02)
        place(b, t0, crush(y, 14000), 1.0 - 0.15 * k)
    return b


def sfx_drink():
    b = buf(0.6)
    for k, t0 in enumerate((0.0, 0.19, 0.38)):
        n = S(0.13)
        t = secs(n)
        f = 260 + 300 * (t / 0.13) ** 0.7
        y = osc_sine(f) * np.sin(np.pi * t / 0.13) ** 2
        y += 0.2 * filt(_noise(n, 'drk%d' % k), r_bp(400, 1500)) * np.sin(np.pi * t / 0.13)
        place(b, t0, y, 0.8)
    return b


def _arp(freqs, step, d, inst='bell', gain=0.6):
    b = buf(d)
    for k, f in enumerate(freqs):
        if inst == 'bell':
            sig = bell_tone(f, min(0.6, d - k * step))
        else:
            sig = blip(f, f, min(0.25, d - k * step), 0.25, 0.1)
        place(b, k * step, sig, gain)
    return b


def sfx_heal():
    b = _arp([1046.5, 1318.5, 1568.0, 2093.0], 0.07, 0.9)
    nz = _noise(S(0.9), 'heal')
    b += 0.12 * filt(nz, r_bp(4000, 12000)) * np.sin(np.pi * np.linspace(0, 1, S(0.9))) ** 2
    return b


def sfx_level_up():
    notes = [523.3, 659.3, 784.0, 1046.5, 1318.5, 1568.0, 2093.0]
    b = _arp(notes, 0.06, 1.2, inst='pulse', gain=0.5)
    for f in (1046.5, 1318.5, 1568.0):
        place(b, 0.42, bell_tone(f, 0.75, ((1, 1, 0.35), (2.0, 0.25, 0.15))), 0.3)
    return b


def sfx_quest_update():
    b = buf(0.65)
    place(b, 0, bell_tone(783.99, 0.4, ((1, 1, 0.25), (2.0, 0.3, 0.1), (3.0, 0.1, 0.05))), 0.6)
    place(b, 0.12, bell_tone(1046.5, 0.5, ((1, 1, 0.3), (2.0, 0.3, 0.12), (3.0, 0.1, 0.05))), 0.7)
    return b


def sfx_quest_complete():
    b = buf(1.3)
    for k, f in enumerate((783.99, 987.77, 1174.66)):
        place(b, k * 0.1, bell_tone(f, 0.5), 0.55)
    for f in (1567.98, 1975.5, 2349.3):
        place(b, 0.32, bell_tone(f, 0.95, ((1, 1, 0.45), (2.0, 0.25, 0.18), (3.0, 0.08, 0.06))), 0.4)
    n = S(0.9)
    pad = (osc_saw(np.full(n, 392.0)) + osc_saw(np.full(n, 493.9)) + osc_saw(np.full(n, 587.3))) / 3
    pad = filt(pad, r_lp(2500, 1)) * np.sin(np.pi * np.linspace(0, 1, n) ** 0.6) ** 2
    place(b, 0.3, pad, 0.25)
    return b


def sfx_save():
    b = _arp([880.0, 1108.7, 1318.5, 1760.0], 0.09, 0.9, gain=0.5)
    n = S(0.8)
    pad = (osc_sine(np.full(n, 440.0)) + osc_sine(np.full(n, 659.3))) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    place(b, 0.05, pad, 0.18)
    return b


def sfx_boss_intro():
    d = 2.7
    b = buf(d)
    hit = 1.05
    rs = whoosh(hit, lambda u: 300 + 5000 * u ** 2, 1.4, 'riser', lambda tt: tt ** 2.5)
    place(b, 0, rs, 0.55)
    place(b, hit - 1.0, drum('crash_rev')[-S(1.0):], 0.35)
    place(b, hit, thump(1.4, 80, 32, 0.08, 0.5), 1.0)
    place(b, hit, crack(0.6, 300, 4000, 0.06, 'bi'), 0.5)
    n = S(d - hit)
    t = secs(n)
    brass = np.zeros(n)
    for f in (61.7, 123.5, 146.8, 185.0, 246.9):     # B minor cluster, low brass
        brass += osc_saw(f * (1 + 0.003 * np.sin(2 * np.pi * 5 * t)))
    brass = filt(brass, r_lp(1800, 2)) * np.minimum(t / 0.02, 1) * np.exp(-t / 0.7)
    place(b, hit, np.tanh(brass * 0.5), 0.7)
    gong = _metal(n, 110, (1, 1.48, 2.03, 2.71, 3.6), (1, 0.8, 0.6, 0.4, 0.25), (1.2, 0.9, 0.7, 0.5, 0.3), 'gong')
    place(b, hit, gong, 0.35)
    e = np.ones(len(b))
    e[-S(0.3):] = np.linspace(1, 0, S(0.3))
    return b * e


# ---- UI -----------------------------------------------------------------------
def sfx_ui_move():
    b = blip(1760, 1760, 0.045, 0.25, 0.012)
    return b + 0.5 * bell_tone(3520, 0.045, ((1, 1, 0.008),))


def sfx_ui_confirm():
    b = buf(0.11)
    place(b, 0, blip(1046.5, 1046.5, 0.04, 0.25, 0.03), 0.6)
    place(b, 0.04, blip(1568.0, 1568.0, 0.07, 0.25, 0.03), 0.6)
    return b


def sfx_ui_cancel():
    b = buf(0.1)
    place(b, 0, blip(784.0, 784.0, 0.04, 0.5, 0.03), 0.5)
    place(b, 0.04, blip(523.3, 523.3, 0.06, 0.5, 0.025), 0.5)
    return filt(b, r_lp(3000, 1))


def sfx_ui_open():
    return blip(520, 1250, 0.1, 0.25, 0.05)


def sfx_ui_close():
    return blip(1250, 520, 0.09, 0.25, 0.045)


def sfx_dialogue_blip():
    return blip(880, 830, 0.035, 0.5, 0.012)


def sfx_countdown_tick():
    b = buf(0.12)
    place(b, 0, drum('tick'), 0.6)
    place(b, 0, blip(1000, 1000, 0.08, 0.5, 0.03, wave='sine'), 0.5)
    return b


# ---- Act IV: the pier ----------------------------------------------------------
def _swell(n, rise, hold, fall):
    """0..1 envelope of one wave: quick up, short crest, long way out (seconds)."""
    t = secs(n)
    return np.clip(t / rise, 0, 1) ** 1.6 * np.exp(-np.maximum(t - rise - hold, 0) / fall)


def ring_out(y, d=0.3):
    """Let a bell or a hum die away instead of being cut off."""
    n = len(y)
    return y * np.clip((n - np.arange(n)) / S(d), 0, 1) ** 1.5


def sfx_surf():
    d = 3.6
    n = S(d)
    t = secs(n)
    body = filt(_noise(n, 'surf1'), r_bp(110, 620, 2)) * _swell(n, 0.8, 0.12, 0.42)
    crest = filt(_noise(n, 'surf2'), r_bp(500, 2300, 2)) * _swell(n, 1.0, 0.12, 0.4)
    foam = tv_filter(_noise(n, 'surf3'), lambda tt, f: r_bp(1300 + 700 * tt, 3300 + 700 * tt, 2)(f)) * _swell(n, 1.35, 0.25, 0.75)
    y = 3.2 * body + 1.15 * crest + 0.42 * foam
    rng = rng_for('pebbles')
    for k in range(60):         # small stones follow the water out
        t0 = rng.uniform(1.5, 3.2)
        place(y, t0, bell_tone(rng.uniform(1800, 4200), 0.03, ((1, 1, 0.004),)), rng.uniform(0.02, 0.1) * (3.5 - t0))
    return y * np.clip((d - t) / 0.7, 0, 1)


def sfx_gulls():
    b = buf(2.9)
    for k, (t0, d, f, g) in enumerate(((0.05, 0.42, 1500, 0.8), (0.55, 0.36, 1580, 1.0), (0.95, 0.3, 1540, 0.75),
                                       (1.3, 0.26, 1500, 0.5), (1.85, 0.5, 1290, 0.35))):
        n = S(d)
        u = np.linspace(0, 1, n)
        path = f * (0.72 + 0.42 * np.sin(np.pi * np.minimum(u * 1.5, 1) ** 0.8) - 0.12 * u)      # kee-ow
        path *= 1 + 0.012 * np.sin(2 * np.pi * 27 * secs(n))
        cry = osc_saw(path) + 0.5 * osc_sine(path * 2)
        cry = filt(cry, r_peak(2700, 9, 0.7), r_bp(900, 5200, 1)) + 0.12 * filt(_noise(n, 'gull%d' % k), r_bp(1500, 5000, 1))
        place(b, t0, cry * np.sin(np.pi * u ** 0.7) ** 1.2, g)
        place(b, t0 + 0.17, filt(cry, r_lp(1900, 1)) * np.sin(np.pi * u ** 0.7), 0.14 * g)
    return b


def sfx_applause():
    """Some twenty people who mean it: everybody claps in a tempo of their own and stops when they like."""
    d = 2.95
    b = buf(d)
    rng = rng_for('applause')
    for who in range(22):
        beat, f = rng.uniform(0.19, 0.29), rng.uniform(700, 1500)
        t0, stop, loud = rng.uniform(0.0, 0.45), rng.uniform(1.7, 2.8), rng.uniform(0.35, 1.0)
        n = S(0.07)
        hand = filt(_noise(n, 'hand%d' % who), r_bp(f * 0.75, f * 1.7, 2)) * np.exp(-secs(n) / rng.uniform(0.006, 0.013))
        while t0 < stop:
            fall = min(1.0, (stop - t0) / 0.7)
            place(b, t0, hand, loud * (0.35 + 0.65 * fall) * rng.uniform(0.75, 1.0))
            t0 += beat * rng.uniform(0.92, 1.08)
    ir = np.exp(-secs(S(0.18)) / 0.045) * _noise(S(0.18), 'appl_room') * 0.025
    return b + fit(conv(b, ir), len(b))


def sfx_striker_bell():
    d = 1.95
    b = buf(d)
    place(b, 0, crack(0.05, 1200, 6000, 0.006, 'puck'), 0.8)
    place(b, 0, thump(0.12, 240, 120, 0.01, 0.03), 0.6)
    place(b, 0.004, bell_tone(1046.5, d - 0.01, ((1, 0.8, 0.75), (2.0, 1.0, 0.6), (2.41, 0.5, 0.4), (3.0, 0.35, 0.3), (4.17, 0.3, 0.16),
                                                 (5.43, 0.18, 0.08))), 0.7)
    place(b, 0.004, bell_tone(1049.8, d - 0.01, ((1, 0.8, 0.7), (2.0, 0.6, 0.5))), 0.35)
    return ring_out(b, 0.5)


def sfx_ride_motor():
    d = 3.4
    n = S(d)
    t = secs(n)
    speed = 1.0 - np.exp(-np.maximum(t - 0.18, 0) / 0.95)           # the belt slips, then grips
    f = 19 + 39 * speed
    hum = filt(osc_saw(f) + 0.6 * osc_saw(f * 2.01) + 0.4 * osc_pulse(f * 3.0, 0.3), r_bp(40, 900, 1)) * (0.3 + 0.7 * speed) * (t > 0.16)
    y = 0.6 * hum
    ph = np.cumsum((2.2 + 9.0 * speed) / SR)
    for k in np.flatnonzero(np.diff(np.floor(ph)) > 0):             # gear teeth, faster and faster
        place(y, k / SR, wood_knock(0.06, 520, 'gear') + 0.5 * bell_tone(1750, 0.06, ((1, 1, 0.01),)), 0.22 * (k / SR > 0.2))
    sq = S(0.5)
    squeal = filt(osc_saw(sweep_curve(sq, 900, 1350) * (1 + 0.01 * np.sin(2 * np.pi * 19 * secs(sq)))), r_bp(800, 3500, 2))
    place(y, 0.3, squeal * np.sin(np.pi * np.linspace(0, 1, sq)) ** 1.5, 0.12)
    place(y, 0, thump(0.3, 130, 55, 0.02, 0.07) + 0.6 * fit(crack(0.05, 900, 5000, 0.006, 'relay'), S(0.3)), 0.9)
    return ring_out(grit(y, 1.2), 0.9)


def sfx_chain_rattle():
    d = 1.15
    b = buf(d)
    rng = rng_for('chainr')
    for k in range(34):
        t0 = min(abs(rng.normal(0, 0.36)) + 0.02 * rng.random(), d - 0.12)
        m = S(0.1)
        f = rng.uniform(900, 2700)
        link = _metal(m, f, (1, 1.61, 2.37, 3.9), (1, 0.6, 0.4, 0.2), (0.026, 0.018, 0.011, 0.006), 'link%d' % k)
        place(b, t0, link + 0.35 * crack(0.1, 1500, 7000, 0.003, 'lk%d' % (k % 5)), rng.uniform(0.3, 1.0) * (1.15 - 0.7 * t0))
    place(b, 0.0, thump(0.15, 170, 90, 0.015, 0.04), 0.5)
    return b


def sfx_ball_thud():
    """Two tons of iron against an oak pile: enormous, but over at once."""
    d = 1.35
    b = impact(d, 170, 36, 0.045, 0.2, 180, 2600, 0.045, 'ball', 3.2, 1.7, 0.6)
    place(b, 0.0, _metal(S(0.7), 148, (1, 2.32, 4.25, 6.1), (1, 0.6, 0.35, 0.2), (0.26, 0.17, 0.1, 0.06), 'ballring'), 0.6)
    rng = rng_for('splinter')
    for k in range(14):
        place(b, rng.uniform(0.03, 0.45), wood_knock(0.08, rng.uniform(260, 900), 'spl%d' % (k % 4)), rng.uniform(0.25, 0.7))
    return grit(b, 2.6) * np.clip((d - secs(len(b))) / 0.45, 0, 1)


def sfx_lamp_on():
    d = 1.25
    n = S(d)
    t = secs(n)
    b = buf(d)
    hum = sum(a * np.sin(2 * np.pi * 120 * h * t) for h, a in ((1, 1.0), (2, 0.5), (3, 0.3), (5, 0.18), (8, 0.08)))
    b += 0.2 * hum * np.clip((t - 0.03) / 0.25, 0, 1) * np.exp(-np.maximum(t - 0.35, 0) / 0.3) * (1 + 0.25 * np.sin(2 * np.pi * 13 * t) * np.exp(-t / 0.2))
    place(b, 0, thump(0.16, 210, 95, 0.015, 0.035) + 0.7 * fit(crack(0.05, 1000, 5500, 0.005, 'lampsw'), S(0.16)), 1.0)
    place(b, 0.045, bell_tone(3350, 0.5, ((1, 1, 0.12), (1.52, 0.4, 0.06))), 0.09)          # the filament
    return ring_out(grit(b, 1.8), 0.35)


def sfx_lamp_off():
    b = buf(0.3)
    place(b, 0, crack(0.03, 1100, 4500, 0.004, 'lampoff'), 0.7)
    place(b, 0, thump(0.1, 190, 120, 0.01, 0.02), 0.6)
    place(b, 0.03, bell_tone(2900, 0.25, ((1, 1, 0.05),)), 0.05)
    return b


def sfx_organ_wheeze():
    """The bellows fill and the pipes find their pitch from below."""
    d = 1.7
    n = S(d)
    t = secs(n)
    wind = filt(_noise(n, 'bellows'), r_bp(350, 2600, 1), r_peak(900, 6, 1.0)) * np.clip(t / 0.5, 0, 1) ** 1.5 * np.exp(-np.maximum(t - 0.7, 0) / 0.45)
    y = 0.5 * wind
    for k, m in enumerate(('D4', 'A4', 'D5', 'E5')):
        f = hz(m) * 2.0 ** ((-1.7 * np.exp(-np.maximum(t - 0.25, 0) / 0.16) + (0.1, -0.12, 0.07, -0.05)[k]) / 12.0)
        ph, _ = _phase(f)
        pipe = sum(a * np.sin(2 * np.pi * h * ph) for h, a in ((1, 1), (2, 0.5), (3, 0.35), (4, 0.2), (5, 0.1)))
        y += 0.16 * pipe * np.clip((t - 0.2 - 0.05 * k) / 0.35, 0, 1) * np.clip((d - 0.1 - 0.08 * k - t) / 0.5, 0, 1) ** 1.4
    place(y, 0.02, wood_knock(0.12, 210, 'pallet'), 0.35)
    return ring_out(y, 0.3)


def sfx_barrel_roll():
    d = 1.5
    n = S(d)
    t = secs(n)
    u = t / d
    near = np.exp(-((u - 0.45) / 0.24) ** 2)
    y = filt(_noise(n, 'roll'), r_bp(70, 520, 1)) * (0.65 + 0.35 * np.sin(2 * np.pi * 7.5 * t) ** 2) * near * 1.3
    rng = rng_for('staves')
    t0 = 0.04
    while t0 < d - 0.12:                # staves and hoops over the gaps in the planks
        g = float(np.exp(-((t0 / d - 0.45) / 0.26) ** 2))
        place(y, t0, wood_knock(0.1, rng.uniform(150, 260), 'stave%d' % (int(t0 * 50) % 4)), 0.75 * g * rng.uniform(0.6, 1.0))
        t0 += 0.092 * rng.uniform(0.85, 1.15)
    y += 0.06 * near * filt(_noise(n, 'hoop'), r_bp(2200, 4200, 2)) * (np.sin(2 * np.pi * 7.5 * t) ** 8)
    return y * np.clip((d - t) / 0.2, 0, 1) * np.clip(t / 0.05, 0, 1)


def sfx_foghorn():
    d = 3.7
    n = S(d)
    t = secs(n)
    env = np.clip(t / 0.5, 0, 1) ** 1.3 * np.clip((2.35 - t) / 0.5, 0, 1)
    f = 87.3 * 2.0 ** ((-0.5 * np.exp(-t / 0.25) - 0.35 * np.clip((t - 1.9) / 0.45, 0, 1)) / 12.0)
    y = filt(osc_saw(f) + 0.7 * osc_saw(f * 1.498) + 0.4 * osc_saw(f * 2.003), r_lp(620, 2), r_peak(300, 5, 1.4)) * env
    far = buf(d)
    for dl, g, lp in ((0.0, 1.0, 900), (0.38, 0.35, 500), (0.81, 0.2, 380), (1.3, 0.11, 300)):       # across the water
        place(far, dl, filt(y, r_lp(lp, 1)), g)
    return far * np.clip((d - t) / 0.8, 0, 1)


# ---- Act IV: the hotel ----------------------------------------------------------
def sfx_desk_bell():
    b = buf(1.25)
    place(b, 0, crack(0.02, 2500, 9000, 0.002, 'deskb'), 0.5)
    place(b, 0.002, bell_tone(2349.3, 1.2, ((1, 1, 0.42), (2.72, 0.35, 0.16), (5.2, 0.12, 0.05))), 0.7)
    place(b, 0.002, bell_tone(2356.0, 1.2, ((1, 1, 0.38),)), 0.25)
    place(b, 0.055, crack(0.02, 1200, 4000, 0.003, 'deskp'), 0.12)
    return ring_out(b[:S(1.2)], 0.4)


def sfx_stamp():
    b = buf(0.34)
    place(b, 0, crack(0.03, 1800, 6000, 0.004, 'stspring'), 0.25)
    place(b, 0.045, thump(0.16, 165, 68, 0.014, 0.045), 1.0)
    place(b, 0.045, wood_knock(0.1, 330, 'stamp'), 0.6)
    place(b, 0.047, crack(0.06, 900, 5000, 0.012, 'stpaper'), 0.45)
    place(b, 0.19, filt(crack(0.08, 1500, 6000, 0.02, 'stlift', 0.01), r_lp(5000)), 0.16)
    return grit(b, 3.0)


def sfx_intercom():
    """Two polite notes from a loudspeaker in the ceiling."""
    d = 1.45
    b = buf(d)
    for t0, m in ((0.0, 'G5'), (0.34, 'Eb5')):
        place(b, t0, bell_tone(hz(m), d - t0 - 0.02, ((1, 1, 0.38), (2.0, 0.3, 0.2), (3.0, 0.12, 0.1)), 0.006), 0.6)
    speaker = filt(b, r_bp(420, 3200, 2), r_peak(1100, 4, 1.0))
    lobby = np.exp(-secs(S(0.5)) / 0.13) * _noise(S(0.5), 'lobby') * 0.012
    speaker += fit(conv(speaker, lobby), len(speaker))
    return ring_out(speaker + 0.006 * filt(_noise(len(b), 'spkhiss'), r_bp(600, 3000, 1)), 0.35)


def sfx_camera_flash():
    b = buf(1.1)
    place(b, 0, crack(0.03, 2200, 8000, 0.003, 'shutter'), 0.7)
    place(b, 0.0, bell_tone(1450, 0.05, ((1, 1, 0.008),)), 0.3)
    place(b, 0.03, thump(0.14, 260, 80, 0.012, 0.035) + 0.9 * fit(crack(0.12, 700, 9000, 0.018, 'flashpop'), S(0.14)), 0.9)
    m = S(0.95)
    whine = osc_sine(2100 + 5200 * (1 - np.exp(-secs(m) / 0.4))) * np.clip(secs(m) / 0.1, 0, 1) * np.clip((0.95 - secs(m)) / 0.4, 0, 1)
    place(b, 0.12, whine, 0.045)
    return grit(b, 3.0)


def sfx_paper_slide():
    d = 1.5
    n = S(d)
    t = secs(n)
    rail = filt(_noise(n, 'rail'), r_bp(110, 700, 1)) * np.clip(t / 0.12, 0, 1) * np.clip((0.75 - t) / 0.06, 0, 1)
    y = 0.8 * rail * (0.75 + 0.25 * np.sin(2 * np.pi * 21 * t))
    place(y, 0.72, thump(0.25, 140, 62, 0.02, 0.06) + 0.7 * fit(wood_knock(0.12, 240, 'shelf'), S(0.25)), 1.0)
    rng = rng_for('sheets')
    for k in range(46):                 # sheets come down one over the other
        t0 = 0.55 + abs(rng.normal(0, 0.3))
        m = S(rng.uniform(0.03, 0.11))
        sheet = filt(_noise(m, 'sheet%d' % (k % 9)), r_bp(1200, 5200, 2)) * np.sin(np.pi * np.linspace(0, 1, m)) ** 2
        place(y, min(t0, d - 0.13), sheet, rng.uniform(0.1, 0.42))
    return y * np.clip((d - t) / 0.25, 0, 1)


# ---- small noises of the scenes of Act IV: tools, doors, switches, paper
def _room(y, tau, gain, key, d=0.45, lp=3500):
    """The same noise with the room it happens in."""
    ir = np.exp(-secs(S(d)) / tau) * filt(_noise(S(d), key), r_lp(lp)) * gain
    ir[0] = 1.0
    return fit(conv(y, ir), len(y))


def _squeal(d, f, key, lo=900, hi=5200, rough=0.035, wave='saw'):
    """Dry wood or iron that gives way: a tone that sticks and slips. f(u) in Hz, u = 0..1."""
    n = S(d)
    u = np.linspace(0, 1, n)
    rng = rng_for(key)
    jit = filt(np.repeat(rng.uniform(-1, 1, n // 300 + 2), 300)[:n], r_lp(60))
    fr = np.interp(u, u[::64], [f(v) for v in u[::64]])
    fr = fr * (1 + rough * 6 * jit)
    y = (osc_saw(fr) if wave == 'saw' else osc_sine(fr))
    grain = 0.55 + 0.45 * np.clip(filt(np.repeat(rng.uniform(-1, 1, n // 520 + 2), 520)[:n], r_lp(90)) * 2.4, -1, 1)
    return filt(y, r_bp(lo, hi, 2)) * grain * np.sin(np.pi * u ** 0.8) ** 0.7


def sfx_hammer():
    b = buf(0.5)
    place(b, 0, thump(0.16, 210, 88, 0.01, 0.04), 1.0)
    place(b, 0, wood_knock(0.16, 420, 'ham'), 0.8)
    place(b, 0, crack(0.04, 1800, 7000, 0.004, 'hamc'), 0.6)
    place(b, 0.001, _metal(S(0.3), 2130, (1, 1.47, 2.09, 2.9), (1, 0.6, 0.4, 0.2), (0.06, 0.04, 0.025, 0.015), 'hamn'), 0.42)
    return _room(grit(b, 1.8), 0.05, 0.02, 'hamr')


def sfx_hammer_far():
    b = buf(1.45)
    one = filt(sfx_hammer(), r_bp(260, 1700, 2))
    for t0, g in ((0.0, 1.0), (0.42, 0.8), (0.83, 0.95)):
        place(b, t0, one, g)
        place(b, t0 + 0.17, filt(one, r_lp(900)), 0.3 * g)
    return ring_out(_room(b, 0.16, 0.03, 'hamfar', 0.6, 1500), 0.25)


def sfx_nail():
    b = buf(0.5)
    for t0, g in ((0.0, 1.0), (0.13, 0.5), (0.21, 0.28), (0.26, 0.15)):
        place(b, t0, _metal(S(0.2), 4100 * (1 + 0.04 * t0), (1, 1.36, 2.2), (1, 0.5, 0.3), (0.05, 0.03, 0.015), 'nl%d' % int(t0 * 100)), g)
        place(b, t0, crack(0.02, 3000, 9000, 0.002, 'nlc'), 0.3 * g)
    return b


def sfx_nail_squeal():
    b = buf(0.62)
    place(b, 0, _squeal(0.46, lambda u: 980 + 900 * u + 260 * math.sin(9 * u), 'nsq', 1100, 6800), 0.8)
    place(b, 0.44, crack(0.05, 900, 5000, 0.008, 'nsqp') + fit(wood_knock(0.05, 520, 'nsqk'), S(0.05)), 0.7)
    return grit(b, 1.3)


def sfx_board():
    b = buf(0.7)
    for t0, g, f in ((0.0, 1.0, 230), (0.11, 0.55, 262), (0.19, 0.28, 248)):
        place(b, t0, wood_knock(0.22, f, 'brd%d' % int(f)), g)
        place(b, t0, thump(0.14, 150, 82, 0.012, 0.035), 0.55 * g)
        place(b, t0, crack(0.05, 700, 3600, 0.008, 'brdc'), 0.35 * g)
    return grit(b, 1.6)


def _sheet(d, key, lo=1300, hi=6200):
    m = S(d)
    rng = rng_for(key)
    env = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, 13), np.concatenate([[0], rng.uniform(0.15, 1, 11), [0]]))
    return filt(_noise(m, key), r_bp(lo, hi, 2)) * env ** 1.5


def sfx_paper():
    b = buf(0.42)
    place(b, 0, _sheet(0.34, 'ppr'), 1.0)
    for k in range(7):
        place(b, 0.03 + 0.04 * k, crack(0.02, 2500, 9000, 0.002, 'ppc%d' % k), 0.24)
    return b


def sfx_page_turn():
    b = buf(0.46)
    m = S(0.4)
    u = np.linspace(0, 1, m)
    place(b, 0, _sheet(0.4, 'pgt', 900, 5200) * (0.4 + 0.6 * np.sin(np.pi * u) ** 2), 1.0)
    place(b, 0.3, thump(0.1, 240, 130, 0.01, 0.02), 0.22)
    return b


def sfx_cloth():
    """A sheet pulled off something large."""
    d = 0.8
    b = buf(d)
    m = S(0.7)
    u = np.linspace(0, 1, m)
    rng = rng_for('clothf')
    flap = 0.6 + 0.4 * np.interp(u, np.linspace(0, 1, 24), rng.uniform(0, 1, 24))
    place(b, 0, filt(_noise(m, 'cloth'), r_bp(260, 2600, 1)) * np.sin(np.pi * u ** 0.6) ** 1.3 * flap, 1.0)
    place(b, 0.46, thump(0.2, 120, 70, 0.03, 0.05), 0.5)
    return b


def sfx_creak():
    b = buf(0.62)
    place(b, 0, _squeal(0.56, lambda u: 210 + 90 * math.sin(math.pi * u) + 30 * math.sin(13 * u), 'crk', 500, 2600), 1.0)
    place(b, 0.05, wood_knock(0.12, 210, 'crkk'), 0.25)
    return b


def sfx_door_creak():
    b = buf(1.1)
    place(b, 0, crack(0.03, 1500, 6000, 0.005, 'dcl'), 0.4)
    place(b, 0.05, _squeal(0.98, lambda u: 150 + 120 * u + 40 * math.sin(7 * u), 'dcr', 380, 2300), 1.0)
    return b


def sfx_door_slam():
    b = buf(0.7)
    place(b, 0, thump(0.45, 128, 44, 0.03, 0.1), 1.0)
    place(b, 0, wood_knock(0.25, 205, 'dsl'), 0.9)
    place(b, 0.004, crack(0.07, 700, 4600, 0.012, 'dslc'), 0.6)
    place(b, 0.05, _metal(S(0.2), 1720, (1, 1.5, 2.3), (1, 0.5, 0.3), (0.04, 0.03, 0.02), 'dslm'), 0.2)
    return _room(grit(b, 1.8), 0.09, 0.025, 'dslr')


def sfx_gate_squeal():
    b = buf(1.45)
    place(b, 0, _squeal(0.62, lambda u: 620 + 380 * u ** 2, 'gsq', 900, 5200, 0.03), 0.8)
    place(b, 0.6, _squeal(0.6, lambda u: 930 - 330 * u, 'gsr', 900, 4800, 0.03), 0.6)
    place(b, 1.18, _metal(S(0.26), 392, (1, 2.31, 3.9, 5.7), (1, 0.7, 0.5, 0.3), (0.12, 0.08, 0.05, 0.03), 'gsb'), 0.7)
    place(b, 1.18, thump(0.16, 170, 84, 0.012, 0.04), 0.7)
    return ring_out(grit(b, 1.3), 0.2)


def sfx_bolt_drop():
    b = buf(0.9)
    for t0, g, f in ((0.0, 1.0, 640), (0.17, 0.5, 668), (0.27, 0.27, 652), (0.33, 0.14, 660)):
        place(b, t0, _metal(S(0.4), f, (1, 1.83, 2.71, 4.4), (1, 0.7, 0.4, 0.3), (0.13, 0.08, 0.05, 0.03), 'bdr'), g)
        place(b, t0, thump(0.1, 190, 110, 0.008, 0.025), 0.6 * g)
    return b


def sfx_gate_fold():
    """A folding brass gate runs shut."""
    b = buf(0.85)
    for k in range(13):
        t0 = 0.045 * k * (1 - 0.018 * k)
        place(b, t0, _metal(S(0.08), 1500 + 90 * (k % 5), (1, 1.6, 2.6), (1, 0.6, 0.3), (0.018, 0.012, 0.008), 'gfl%d' % (k % 5)), 0.35 + 0.03 * k)
    place(b, 0.52, _metal(S(0.3), 880, (1, 1.52, 2.4), (1, 0.7, 0.4), (0.09, 0.06, 0.03), 'gfe'), 0.8)
    place(b, 0.52, thump(0.12, 200, 110, 0.01, 0.03), 0.6)
    return b


def sfx_car_door():
    b = buf(0.5)
    place(b, 0, crack(0.03, 1600, 6000, 0.004, 'cdr'), 0.5)
    place(b, 0.09, thump(0.2, 140, 66, 0.015, 0.05), 1.0)
    place(b, 0.09, _metal(S(0.18), 700, (1, 1.7, 2.6), (1, 0.6, 0.4), (0.05, 0.03, 0.02), 'cdm'), 0.5)
    return grit(b, 1.5)


def sfx_car_bell():
    b = buf(1.3)
    for t0 in (0.0, 0.26):
        place(b, t0, crack(0.02, 2500, 8000, 0.002, 'cbl'), 0.35)
        place(b, t0, bell_tone(1174.7, 0.95, ((1, 1, 0.3), (2.41, 0.5, 0.16), (4.1, 0.22, 0.08), (5.9, 0.1, 0.04))), 0.8)
    return ring_out(b, 0.4)


def sfx_car_jerk():
    b = buf(0.8)
    place(b, 0, thump(0.32, 96, 44, 0.03, 0.09), 1.0)
    place(b, 0.02, _metal(S(0.3), 310, (1, 2.2, 3.7, 5.2), (1, 0.6, 0.4, 0.2), (0.09, 0.06, 0.04, 0.02), 'cjk'), 0.45)
    place(b, 0.14, _squeal(0.5, lambda u: 300 - 90 * u, 'cjs', 500, 2600), 0.4)
    place(b, 0.3, thump(0.2, 80, 48, 0.02, 0.06), 0.45)
    return grit(b, 1.5)


def sfx_car_pass():
    d = 1.45
    n = S(d)
    u = np.linspace(0, 1, n)
    hump = np.exp(-((u - 0.45) / 0.2) ** 2)
    b = filt(_noise(n, 'cps'), r_bp(120, 1500, 1)) * hump
    b += 0.35 * osc_saw(np.interp(u, (0, 0.45, 0.6, 1), (96, 92, 80, 78))) * hump * 0.5
    for k in range(9):
        t0 = 0.12 + 0.13 * k
        place(b, t0, thump(0.09, 150, 90, 0.01, 0.025) + 0.5 * fit(crack(0.05, 900, 4200, 0.006, 'cpk'), S(0.09)), float(np.interp(t0 / d, u[::2000], hump[::2000])) * 0.8)
    return b


def _diesel(t, f, key):
    """an old bus engine under its floor: firing order, loose panels"""
    n = len(t)
    beat = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR))
    y = filt(osc_saw(f) + 0.7 * osc_pulse(f * 2.0, 0.3) + 0.35 * osc_saw(f * 3.02), r_bp(45, 900, 1))
    return 0.8 * y + 0.10 * filt(_noise(n, key), r_bp(900, 3000, 1)) * beat


def sfx_bus_arrive():
    """The 6:15 comes down the street, takes its foot off, the brakes sing, and it stands there shaking."""
    d = 5.2
    t = secs(S(d))
    speed = np.interp(t, (0, 1.4, 4.2, d), (1.0, 0.9, 0.0, 0.0))
    y = _diesel(t, 25 + 24 * speed, 'busa') + 0.5 * filt(_noise(len(t), 'bust'), r_bp(180, 1300, 1)) * speed
    y *= np.interp(t, (0, 3.0, 4.2, 4.5, d), (0.10, 1.0, 0.60, 0.42, 0.0))
    q = S(1.0)
    squeal = filt(osc_saw(sweep_curve(q, 1180, 820) * (1 + 0.006 * np.sin(2 * np.pi * 23 * secs(q)))), r_bp(700, 3000, 2))
    place(y, 3.15, squeal * np.sin(np.pi * np.linspace(0, 1, q)) ** 2, 0.07)
    return grit(y, 1.1)


def sfx_bus_door():
    """Air out of the brakes, then the two leaves of the door fold away."""
    b = buf(1.25)
    q = S(0.7)
    t = secs(q)
    place(b, 0, filt(_noise(q, 'busd'), r_bp(1500, 7000, 1)) * np.minimum(t / 0.02, 1) * np.exp(-t / 0.20), 0.55)
    place(b, 0.42, thump(0.16, 190, 90, 0.012, 0.04) + 0.4 * fit(crack(0.05, 500, 2600, 0.006, 'busl'), S(0.16)), 0.8)
    place(b, 0.60, thump(0.18, 150, 70, 0.012, 0.05) + 0.4 * fit(crack(0.05, 400, 2200, 0.006, 'busm'), S(0.18)), 1.0)
    return b


def sfx_bus_leave():
    """First gear, and it goes without anybody."""
    d = 4.6
    t = secs(S(d))
    f = np.interp(t, (0, 0.35, 1.9, 2.15, 3.8, d), (25, 31, 56, 36, 54, 57))      # it changes up once
    y = _diesel(t, f, 'busg') + 0.4 * filt(_noise(len(t), 'busw'), r_bp(180, 1300, 1)) * np.interp(t, (0, 3.0, d), (0, 1, 1))
    y *= np.interp(t, (0, 0.3, 1.2, 2.4, d), (0.0, 0.7, 1.0, 0.75, 0.0))
    return grit(y, 1.1)


def sfx_click():
    b = buf(0.09)
    place(b, 0, crack(0.02, 1900, 7000, 0.0025, 'clk'), 0.8)
    place(b, 0.001, bell_tone(1650, 0.05, ((1, 1, 0.008),)), 0.4)
    return b


def sfx_lock_click():
    b = buf(0.24)
    place(b, 0, sfx_click(), 0.7)
    place(b, 0.09, thump(0.08, 260, 150, 0.008, 0.018), 0.9)
    place(b, 0.09, _metal(S(0.1), 1320, (1, 1.8, 2.7), (1, 0.5, 0.3), (0.025, 0.015, 0.01), 'lkc'), 0.55)
    return b


def sfx_clack():
    b = buf(0.14)
    place(b, 0, wood_knock(0.1, 980, 'clack'), 0.9)
    place(b, 0, crack(0.02, 1500, 6500, 0.003, 'clackc'), 0.6)
    return b


def sfx_finger_snap():
    b = buf(0.2)
    place(b, 0, bell_tone(1720, 0.08, ((1, 1, 0.012), (1.6, 0.5, 0.008))), 0.8)
    place(b, 0, crack(0.05, 1200, 6500, 0.006, 'fsn'), 0.9)
    return _room(b, 0.05, 0.03, 'fsnr', 0.18)


def sfx_knock():
    b = buf(0.75)
    for t0, g in ((0.0, 0.85), (0.19, 0.8), (0.38, 1.0)):
        place(b, t0, wood_knock(0.18, 265, 'knk'), g)
        place(b, t0, thump(0.12, 165, 105, 0.01, 0.03), 0.6 * g)
    return _room(b, 0.06, 0.02, 'knkr')


def sfx_door_bell():
    """The little bell on a spring above a shop door."""
    b = buf(1.1)
    for k, (t0, g) in enumerate(((0.0, 1.0), (0.11, 0.6), (0.2, 0.75), (0.31, 0.4), (0.4, 0.45), (0.53, 0.22))):
        place(b, t0, bell_tone(2793 if k % 2 else 2637, 0.55, ((1, 1, 0.16), (2.66, 0.4, 0.07), (4.9, 0.15, 0.03))), g)
    return ring_out(b, 0.3)


def sfx_lift_bell():
    b = buf(1.35)
    place(b, 0, crack(0.02, 2500, 8000, 0.002, 'lbl'), 0.3)
    place(b, 0, bell_tone(1568, 1.3, ((1, 1, 0.5), (2.0, 0.3, 0.3), (2.76, 0.3, 0.16), (5.4, 0.1, 0.05))), 0.8)
    return ring_out(_room(b, 0.14, 0.012, 'lblr', 0.5), 0.5)


def sfx_lift_button():
    b = buf(0.34)
    place(b, 0, sfx_click(), 0.6)
    place(b, 0.03, bell_tone(1046.5, 0.28, ((1, 1, 0.08), (2.0, 0.2, 0.05))), 0.45)
    return b


def sfx_phone_ring():
    """One ring of an old telephone with two bells."""
    d = 1.4
    n = S(d)
    t = secs(n)
    gate = np.clip(t / 0.01, 0, 1) * np.where(t < 0.85, 1.0, np.exp(-(t - 0.85) / 0.16))
    ham = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 21 * t))
    y = sum(g * np.sin(2 * np.pi * f * t) for f, g in ((1396.9, 1.0), (1661.2, 0.9), (3720, 0.3), (4430, 0.25)))
    return y * gate * filt(ham, r_lp(300)) * 0.4 + 0.06 * filt(_noise(n, 'phr'), r_bp(1500, 6000, 1)) * gate


def sfx_phone_click():
    b = buf(0.4)
    place(b, 0, sfx_click(), 0.8)
    place(b, 0.05, thump(0.1, 230, 140, 0.01, 0.025), 0.7)
    place(b, 0.055, bell_tone(1396.9, 0.3, ((1, 1, 0.09),)), 0.12)
    return b


def _static(d, key, voice=0.0):
    n = S(d)
    rng = rng_for(key)
    hiss = filt(_noise(n, key), r_bp(700, 4200, 1))
    wob = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 40), rng.uniform(0.35, 1.0, 40))
    y = hiss * wob
    for k in range(int(26 * d)):
        place(y, rng.uniform(0, d - 0.02), crack(0.015, 1500, 7000, 0.0015, 'stc%d' % (k % 6)), rng.uniform(0.4, 1.5))
    if voice:
        f = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 18), rng.uniform(320, 900, 18))
        y += voice * filt(osc_pulse(f, 0.4), r_bp(500, 2200, 2)) * np.clip(np.sin(np.linspace(0, 1, n) * 40) * 2, 0, 1)
    return y


def sfx_radio():
    d = 1.1
    y = _static(d, 'rad', 0.35)
    t = secs(len(y))
    y *= np.where(t < 0.62, 1.0, np.exp(-(t - 0.62) / 0.12))
    place(y, 0, sfx_click(), 3.0)
    return y


def sfx_radio_static():
    d = 1.2
    y = _static(d, 'rst')
    t = secs(len(y))
    return y * np.clip(t / 0.08, 0, 1) * np.clip((d - t) / 0.4, 0, 1)


TAPE_KEY = 13.0        # seconds: the word "Click." of the captions `a4_tape` (2.4 + 2.8 + 2.4 + 3.0 + 2.4)


def sfx_tape_runout():
    """The song is over and the tape runs on: hiss, a room, one soft tick a turn; then somebody presses the key."""
    d = TAPE_KEY + 0.32
    n = S(d)
    t = secs(n)
    y = 0.055 * filt(_noise(n, 'tro'), r_bp(1800, 6800, 1)) + 0.09 * filt(_noise(n, 'trr'), r_bp(70, 420, 1))
    y *= 1.0 + 0.12 * np.sin(2 * np.pi * 0.27 * t) + 0.06 * np.sin(2 * np.pi * 1.9 * t)     # the tape is old
    y *= np.clip(t / 0.5, 0, 1)
    rng = rng_for('tapeturns')
    at = 0.55
    while at < TAPE_KEY - 0.5:           # the record behind it still turns, at 45
        place(y, at, 0.6 * crack(0.03, 500, 3800, 0.004, 'trt%d' % (int(at) % 3)), rng.uniform(0.28, 0.4))
        place(y, at + 0.42, crack(0.02, 900, 4500, 0.003, 'trtb'), 0.12)
        at += 60.0 / 45.0
    y[S(TAPE_KEY + 0.03):] *= np.exp(-secs(n - S(TAPE_KEY + 0.03)) / 0.012)
    place(y, TAPE_KEY, wood_knock(0.1, 420, 'tapebtn'), 0.8)
    place(y, TAPE_KEY, crack(0.03, 1500, 6500, 0.004, 'tapebtn2'), 0.7)
    place(y, TAPE_KEY + 0.075, thump(0.12, 190, 90, 0.012, 0.03), 0.7)
    place(y, TAPE_KEY + 0.08, crack(0.03, 900, 5000, 0.006, 'tapebtn3'), 0.45)
    return y


def sfx_breaker():
    b = buf(0.95)
    place(b, 0, _metal(S(0.3), 520, (1, 1.9, 2.8, 4.3), (1, 0.7, 0.5, 0.3), (0.08, 0.05, 0.03, 0.02), 'brk'), 0.7)
    place(b, 0, thump(0.2, 180, 72, 0.014, 0.05), 1.0)
    place(b, 0.01, crack(0.12, 1200, 9000, 0.02, 'brkz'), 0.8)
    m = S(0.85)
    t = secs(m)
    hum = sum(a * np.sin(2 * np.pi * 120 * h * t) for h, a in ((1, 1.0), (2, 0.6), (3, 0.3), (5, 0.15)))
    place(b, 0.05, hum * np.clip(t / 0.1, 0, 1) * np.exp(-t / 0.28), 0.22)
    return grit(b, 1.6)


def sfx_breaker_off():
    b = buf(0.8)
    place(b, 0, _metal(S(0.25), 430, (1, 1.9, 2.8), (1, 0.6, 0.4), (0.06, 0.04, 0.02), 'brf'), 0.6)
    place(b, 0, thump(0.22, 150, 58, 0.015, 0.06), 1.0)
    m = S(0.7)
    t = secs(m)
    place(b, 0.02, osc_saw(120 * np.exp(-t / 0.35)) * np.exp(-t / 0.16), 0.22)
    return grit(b, 1.4)


def sfx_valve():
    b = buf(0.75)
    place(b, 0, _squeal(0.3, lambda u: 700 + 200 * u, 'vlv', 900, 4600), 0.6)
    m = S(0.6)
    t = secs(m)
    place(b, 0.13, filt(_noise(m, 'vlh'), r_bp(1800, 7500, 1)) * np.clip(t / 0.05, 0, 1) * np.exp(-t / 0.16), 0.6)
    return b


def sfx_jet_shimmer():
    """A jet of water stands up: a rush that ends in glitter."""
    d = 1.15
    n = S(d)
    t = secs(n)
    y = filt(_noise(n, 'jsh'), r_bp(900, 6500, 1)) * np.clip(t / 0.35, 0, 1) ** 1.6 * np.exp(-np.maximum(t - 0.45, 0) / 0.25)
    rng = rng_for('jshd')
    for k in range(22):
        place(y, rng.uniform(0.35, 1.0), blip(rng.uniform(1500, 2600), rng.uniform(2700, 4200), 0.035, wave='sine', tau=0.012), rng.uniform(0.1, 0.35))
    return y * np.clip((d - t) / 0.2, 0, 1)


def sfx_fountain_cough():
    b = buf(1.1)
    rng = rng_for('fcg')
    for t0, g in ((0.0, 1.0), (0.24, 0.7), (0.56, 0.5)):
        m = S(0.2)
        place(b, t0, filt(_noise(m, 'fcg%d' % int(t0 * 10)), r_bp(260, 2400, 1)) * np.sin(np.pi * np.linspace(0, 1, m)) ** 1.5, g)
        place(b, t0 + 0.04, thump(0.16, 210, 90, 0.03, 0.04), 0.6 * g)
        for k in range(5):
            place(b, t0 + rng.uniform(0.05, 0.25), blip(rng.uniform(380, 620), rng.uniform(800, 1300), 0.05, wave='sine', tau=0.02), 0.3 * g)
    return b


def sfx_golf_hit():
    b = buf(0.4)
    place(b, 0, crack(0.02, 2500, 9000, 0.002, 'glf'), 0.8)
    place(b, 0, bell_tone(2250, 0.12, ((1, 1, 0.022), (1.9, 0.4, 0.012))), 0.7)
    place(b, 0.02, whoosh(0.3, lambda u: 3200 - 1900 * u, 1.4, 'glfw', lambda tt: np.exp(-tt * 5)), 0.35)
    return b


def sfx_ball_stops():
    b = buf(0.8)
    place(b, 0, thump(0.3, 120, 60, 0.02, 0.08), 0.9)
    place(b, 0, _metal(S(0.5), 236, (1, 2.32, 4.25, 6.1), (1, 0.6, 0.35, 0.2), (0.16, 0.1, 0.07, 0.04), 'bst'), 0.7)
    for k in range(6):
        place(b, 0.06 + 0.05 * k, _metal(S(0.07), 1300 + 170 * (k % 3), (1, 1.6, 2.4), (1, 0.5, 0.3), (0.02, 0.012, 0.008), 'bsk%d' % (k % 3)), 0.4 * 0.8 ** k)
    return grit(b, 1.7)


def _forty(key, up):
    """Forty switches in the same second; almost the same."""
    b = buf(0.55)
    rng = rng_for(key)
    for k in range(40):
        place(b, abs(rng.normal(0.05, 0.03)), crack(0.02, 1500, 7000, 0.002, '%s%d' % (key, k % 7)), rng.uniform(0.2, 0.5))
    place(b, 0.05, thump(0.12, 190 if up else 150, 120 if up else 80, 0.01, 0.03), 0.8)
    if up:
        place(b, 0.07, bell_tone(1318.5, 0.4, ((1, 1, 0.1), (1.5, 0.5, 0.08))), 0.14)
    return b


def sfx_windows_on():
    return _forty('wion', True)


def sfx_windows_off():
    return _forty('wiof', False)


def sfx_bottle_clink():
    b = buf(0.55)
    for t0, f, g in ((0.0, 2480, 1.0), (0.05, 2950, 0.6), (0.14, 2620, 0.35)):
        place(b, t0, bell_tone(f, 0.35, ((1, 1, 0.07), (2.3, 0.5, 0.035), (3.9, 0.25, 0.018))), g)
        place(b, t0, crack(0.015, 3000, 10000, 0.0015, 'btc'), 0.4 * g)
    return b


def sfx_tin_hit():
    """A tin duck falls over."""
    b = buf(0.5)
    place(b, 0, _metal(S(0.3), 940, (1, 1.38, 2.1, 3.3), (1, 0.8, 0.5, 0.4), (0.05, 0.04, 0.025, 0.015), 'tin'), 1.0)
    place(b, 0, crack(0.03, 1500, 7000, 0.004, 'tinc'), 0.6)
    place(b, 0.16, _metal(S(0.2), 820, (1, 1.38, 2.1), (1, 0.7, 0.4), (0.03, 0.02, 0.012), 'tinf'), 0.45)
    return b


def sfx_shred():
    """A sheet goes through the teeth of the big shredder."""
    d = 0.9
    b = buf(d)
    m = S(0.78)
    u = np.linspace(0, 1, m)
    t = secs(m)
    motor = filt(osc_saw(96 + 10 * np.sin(np.pi * u)) + 0.5 * osc_pulse(np.full(m, 193.0), 0.3), r_bp(80, 1400, 1))
    teeth = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 47 * t))
    rip = filt(_noise(m, 'shr'), r_bp(1400, 7500, 2)) * (0.35 + 0.65 * teeth)
    env = np.clip(u / 0.06, 0, 1) * np.clip((1 - u) / 0.18, 0, 1)
    place(b, 0, 0.42 * motor * env, 1.0)
    place(b, 0.03, rip * env, 0.9)
    place(b, 0.0, thump(0.12, 160, 80, 0.012, 0.03), 0.5)
    return grit(b, 1.5)


def sfx_bat_crack():
    """An aluminium bat meets a ball: bright, hollow, and gone."""
    b = buf(0.6)
    place(b, 0, _metal(S(0.5), 1480, (1, 1.52, 2.27, 3.1), (1, 0.55, 0.35, 0.2), (0.12, 0.07, 0.04, 0.02), 'batc'), 0.7)
    place(b, 0, crack(0.05, 1500, 9000, 0.005, 'batk'), 1.0)
    place(b, 0, thump(0.12, 300, 140, 0.008, 0.03), 0.9)
    return _room(grit(b, 1.8), 0.09, 0.02, 'batr')


def sfx_bat_tap():
    b = buf(0.26)
    place(b, 0, _metal(S(0.2), 1240, (1, 1.52, 2.27), (1, 0.5, 0.3), (0.05, 0.03, 0.015), 'batt'), 0.7)
    place(b, 0, wood_knock(0.1, 340, 'battw'), 0.6)
    return b


def sfx_plates():
    """A rack of china plates goes down, one takes its time."""
    d = 1.35
    b = buf(d)
    rng = rng_for('plates')
    for k in range(6):
        t0 = 0.045 * k + rng.uniform(0, 0.02)
        f = rng.uniform(1500, 2500)
        place(b, t0, bell_tone(f, 0.18, ((1, 1, 0.03), (2.4, 0.6, 0.018), (4.2, 0.3, 0.01))), rng.uniform(0.5, 0.9))
        place(b, t0, crack(0.1, 1600, 9000, 0.014, 'plt%d' % k), 0.6)
    place(b, 0.02, shards(0.7, 20, 'plts', 2000, 7000, 0.22), 0.7)
    for k in range(9):                                              # the last one spins on its rim, faster and faster
        t0 = 0.52 + 0.62 * (1 - 0.78 ** k)
        place(b, t0, bell_tone(1830 + 14 * k, 0.09, ((1, 1, 0.02), (2.7, 0.4, 0.012))), 0.34 * 0.9 ** k)
    return b


def sfx_siren():
    """The little hand siren of a stall: it wins, it winds down."""
    d = 1.45
    n = S(d)
    u = np.linspace(0, 1, n)
    f = 380 + 520 * np.sin(np.pi * np.clip(u * 1.15, 0, 1) ** 0.75)
    y = filt(osc_pulse(f, 0.42) + 0.5 * osc_saw(f * 1.006), r_bp(350, 4200, 2))
    y = y * np.clip(u / 0.05, 0, 1) * np.clip((1 - u) / 0.22, 0, 1)
    return _room(grit(y, 1.3), 0.12, 0.012, 'sirr')


def sfx_wood_knock():
    b = buf(0.2)
    place(b, 0, wood_knock(0.16, 300, 'wkn'), 1.0)
    place(b, 0, thump(0.1, 180, 110, 0.008, 0.025), 0.4)
    return b


def sfx_coin():
    b = _coin(2637, 3136, 0.05, 0.3)
    place(b, 0, crack(0.012, 4000, 12000, 0.0012, 'cnk'), 0.3)
    return b


def sfx_slippers():
    """Felt soles over a pavement, in no hurry."""
    b = buf(0.3)
    m = S(0.2)
    u = np.linspace(0, 1, m)
    place(b, 0, filt(_noise(m, 'slip'), r_bp(500, 3200, 1)) * np.sin(np.pi * u ** 0.7) ** 1.4, 1.0)
    place(b, 0.14, thump(0.1, 150, 95, 0.012, 0.025), 0.5)
    return b


def sfx_cabin_creak():
    """The gondola of the wheel sways on its bolt."""
    b = buf(1.2)
    place(b, 0, _squeal(0.5, lambda u: 330 + 130 * math.sin(math.pi * u), 'cbc', 600, 3400, 0.02, 'sine'), 0.8)
    place(b, 0.6, _squeal(0.52, lambda u: 290 + 90 * math.sin(math.pi * u), 'cbd', 550, 3000, 0.02, 'sine'), 0.6)
    place(b, 0.02, wood_knock(0.12, 190, 'cbk'), 0.25)
    return _room(b, 0.12, 0.02, 'cbr')


def sfx_cart():
    """Two dodgems meet: rubber, then the frame rattles."""
    b = buf(0.8)
    place(b, 0, thump(0.3, 150, 62, 0.03, 0.09), 1.0)
    place(b, 0.0, filt(_noise(S(0.2), 'crt'), r_bp(180, 1300, 1)) * np.exp(-secs(S(0.2)) / 0.04), 0.7)
    for k, t0 in enumerate((0.05, 0.11, 0.2, 0.33)):
        place(b, t0, _metal(S(0.16), 760 + 130 * k, (1, 1.43, 2.2), (1, 0.6, 0.3), (0.03, 0.02, 0.012), 'crt%d' % k), 0.4 * 0.72 ** k)
    return grit(b, 1.4)


def sfx_chain_rise():
    """The crane winds its chain in: link after link over the wheel, a motor behind it."""
    d = 1.4
    n = S(d)
    t = secs(n)
    u = np.linspace(0, 1, n)
    y = 0.3 * filt(osc_saw(52 + 16 * u) + 0.5 * osc_saw((52 + 16 * u) * 2.02), r_bp(40, 700, 1)) * np.clip(u / 0.08, 0, 1) * np.clip((1 - u) / 0.15, 0, 1)
    k, t0 = 0, 0.04
    while t0 < d - 0.14:
        place(y, t0, _metal(S(0.12), 620 + 90 * (k % 3), (1, 1.61, 2.37, 3.6), (1, 0.6, 0.4, 0.2), (0.035, 0.024, 0.014, 0.008), 'chr%d' % (k % 4)), 0.55)
        place(y, t0, thump(0.08, 190, 110, 0.008, 0.02), 0.4)
        t0 += 0.094 - 0.02 * t0
        k += 1
    return grit(y, 1.5)


def sfx_whoosh():
    b = buf(0.42)
    m = S(0.4)
    u = np.linspace(0, 1, m)
    lo = filt(_noise(m, 'wsh'), r_bp(300, 1300, 1)) * np.sin(np.pi * u) ** 2
    hi = filt(_noise(m, 'wsi'), r_bp(1200, 4800, 1)) * np.sin(np.pi * u ** 1.6) ** 3
    place(b, 0, lo + 0.6 * hi, 1.0)
    return b


def sfx_ours():
    """The one word at the end: a rubber stamp the size of a street, and the band's chord behind it."""
    d = 1.5
    b = buf(d)
    place(b, 0, thump(0.4, 170, 58, 0.03, 0.12), 1.0)
    place(b, 0, wood_knock(0.16, 240, 'ourw'), 0.7)
    place(b, 0.004, filt(_noise(S(0.12), 'ourp'), r_bp(700, 4200, 1)) * np.exp(-secs(S(0.12)) / 0.02), 0.6)
    for k, f in enumerate((261.6, 392.0, 523.3, 659.3, 784.0, 1046.5)):   # C major, from the bottom up, bells on brass
        m = S(d - 0.06 - 0.03 * k)
        u = np.linspace(0, 1, m)
        horn = filt(osc_saw(np.full(m, f)) + osc_saw(np.full(m, f * 1.004)), r_lp(min(5 * f, 3800))) * np.clip(u / 0.05, 0, 1) * (1 - u) ** 1.6
        place(b, 0.05 + 0.03 * k, horn, 0.15)
        place(b, 0.05 + 0.03 * k, bell_tone(f * 2, d - 0.1 - 0.03 * k, ((1, 1, 0.45), (2.0, 0.3, 0.2), (3.0, 0.12, 0.1))), 0.2)
    return ring_out(b, 0.35)


# ---- ambient loops (seamless: circular filtering, integer-cycle LFOs, wrapped events)
def _loop_noise(n, key, *resps):
    return filt(_noise(n, key), *resps, circular=True)


def _lfo(n, cycles, phase=0.0):
    return np.sin(2 * np.pi * cycles * np.arange(n) / n + phase)


def sfx_rain_loop():
    d = 10.0
    n = S(d)
    hiss = _loop_noise(n, 'rain', r_bp(500, 9000, 1), r_peak(3500, 3, 1.5))
    body = _loop_noise(n, 'rain2', r_bp(150, 900, 1))
    y = hiss * (0.85 + 0.15 * _lfo(n, 3) * _lfo(n, 7, 1.0)) + 0.45 * body * (0.8 + 0.2 * _lfo(n, 2, 0.5))
    rng = rng_for('drops')
    for k in range(260):
        m = S(rng.uniform(0.006, 0.02))
        f = rng.uniform(1800, 6000)
        drop_ = np.sin(2 * np.pi * f * secs(m)) * np.exp(-secs(m) / (m / SR / 4))
        place_wrap(y, int(rng.uniform(0, n)), drop_, rng.uniform(0.05, 0.35))
    for k in range(40):     # gutter drips
        m = S(0.05)
        f0 = rng.uniform(700, 1300)
        place_wrap(y, int(rng.uniform(0, n)), osc_sine(sweep_curve(m, f0, f0 * 1.6)) * env_exp(m, 0.015), rng.uniform(0.05, 0.15))
    return y


def sfx_street_loop():
    d = 10.0
    n = S(d)
    traffic = _loop_noise(n, 'traffic', r_bp(50, 600, 1)) * (0.7 + 0.3 * _lfo(n, 1) * _lfo(n, 3, 0.7))
    murmur = np.zeros(n)
    for k, (f1, f2) in enumerate(((550, 1100), (700, 1300), (480, 950))):
        nz = _loop_noise(n, 'mur%d' % k, r_peak(f1, 10, 0.6), r_peak(f2, 8, 0.6), r_bp(250, 3000, 1))
        syl = 0.5 + 0.5 * _lfo(n, 41 + 7 * k, k) * _lfo(n, 13 + 3 * k, 2 * k)
        murmur += nz * syl
    y = 1.0 * traffic + 0.18 * murmur
    rng = rng_for('cars')
    for k in range(3):     # passing cars (doppler-ish swell)
        m = S(3.0)
        t = secs(m)
        sw = np.exp(-((t - 1.5) / 0.7) ** 2)
        car = filt(_noise(m, 'car%d' % k), r_bp(80, 1500, 1)) * sw
        car += 0.3 * osc_saw(95 * (1.08 - 0.16 * (t / 3.0))) * sw
        place_wrap(y, int(rng.uniform(0, n)), filt(car, r_lp(1800)), rng.uniform(0.4, 0.7))
    m = S(0.5)
    horn = filt(osc_saw(np.full(m, 350.0)) + osc_saw(np.full(m, 440.0)), r_bp(300, 1500)) * np.sin(np.pi * np.linspace(0, 1, m)) ** 0.5
    place_wrap(y, S(6.3), horn, 0.06)
    return filt(y, r_lp(5000, 1), circular=True)


def sfx_industrial_loop():
    d = 10.0
    n = S(d)
    t = secs(n)
    hum = sum(a * np.sin(2 * np.pi * 60 * h * t) for h, a in ((1, 1.0), (2, 0.5), (3, 0.35), (5, 0.15)))
    y = 0.25 * hum * (0.9 + 0.1 * _lfo(n, 2))
    y += 0.4 * _loop_noise(n, 'ind', r_bp(80, 2500, 1)) * (0.8 + 0.2 * _lfo(n, 5, 0.3))
    for k in range(8):          # press thump every 1.25 s
        p = S(k * 1.25)
        place_wrap(y, p, thump(0.5, 90, 40, 0.04, 0.12) + 0.4 * crack(0.5, 300, 3000, 0.03, 'pr%d' % (k % 2)), 0.9)
        place_wrap(y, p + S(0.62), drum('pipe') * 0.5, 0.25)
    for k in range(2):          # steam vents
        place_wrap(y, S(2.6 + 5.0 * k), drum('hiss'), 0.5)
    rng = rng_for('clinks')
    for k in range(10):
        place_wrap(y, int(rng.uniform(0, n)), drum('anvil') * 0.5, rng.uniform(0.04, 0.12))
    return y


def sfx_neon_buzz_loop():
    d = 6.0
    n = S(d)
    t = secs(n)
    buzz = osc_saw(np.full(n, 120.0))
    buzz = filt(buzz, r_bp(150, 3000, 1), r_peak(1200, 5, 1.0), circular=True)
    y = 0.6 * buzz * (0.85 + 0.15 * _lfo(n, 3) * _lfo(n, 11, 0.4))
    y += 0.08 * _loop_noise(n, 'nhiss', r_hp(3000))
    rng = rng_for('flicker')
    for k in range(9):          # flicker crackles
        m = S(rng.uniform(0.03, 0.12))
        cr = _noise(m, 'fl%d' % k) * (rng.random(m) > 0.7) * env_exp(m, m / SR / 2)
        place_wrap(y, int(rng.uniform(0, n)), filt(cr, r_bp(1000, 8000)), rng.uniform(0.2, 0.5))
    return y


def sfx_surf_loop():
    """A gentle sea under a pier: three unequal waves, water slapping at the piles."""
    d = 12.0
    n = S(d)
    wave, foam = np.zeros(n), np.zeros(n)
    for t0, g in ((0.6, 1.0), (4.9, 0.65), (8.3, 0.85)):
        place_wrap(wave, S(t0), _swell(S(7.0), 1.5, 0.3, 1.3), g)
        place_wrap(foam, S(t0 + 1.0), _swell(S(7.0), 0.9, 0.2, 1.1), g)
    y = 1.0 * _loop_noise(n, 'sl1', r_bp(80, 480, 2)) * (0.3 + 0.7 * wave)
    y += 0.62 * _loop_noise(n, 'sl2', r_bp(380, 1700, 2)) * (0.05 + 0.95 * wave ** 1.4)
    y += 0.24 * _loop_noise(n, 'sl3', r_bp(1500, 4200, 2)) * (0.03 + 0.97 * foam ** 1.3)
    rng = rng_for('piles')
    for k in range(16):
        m = S(0.12)
        f0 = rng.uniform(190, 420)
        place_wrap(y, int(rng.uniform(0, n)), osc_sine(sweep_curve(m, f0, f0 * 1.7)) * env_exp(m, 0.03, 0.008), rng.uniform(0.1, 0.35))
    return y


def sfx_fountain_loop():
    """Large, and a little too perfect: every jet rises exactly on time."""
    d = 10.0
    n = S(d)
    pulse = np.clip(0.5 + 0.9 * _lfo(n, 8), 0, 1)               # one jet every 1.25 s
    y = 0.5 * _loop_noise(n, 'fo1', r_bp(600, 4600, 2), r_peak(2000, 4, 1.4)) * (0.55 + 0.45 * pulse)
    y += 0.5 * _loop_noise(n, 'fo2', r_bp(180, 1000, 2)) * (0.75 + 0.25 * pulse)
    rng = rng_for('fountain')
    for k in range(8):
        for j in range(26):             # the jet falls back into the basin
            m = S(rng.uniform(0.008, 0.03))
            f0 = rng.uniform(600, 2400)
            place_wrap(y, S(k * 1.25 + 0.62 + abs(rng.normal(0, 0.16))), osc_sine(sweep_curve(m, f0, f0 * 1.5)) * env_exp(m, m / SR / 3),
                       rng.uniform(0.08, 0.4))
    return y


def sfx_wind_loop():
    """Ninety feet up: wind around an open gondola."""
    d = 10.0
    n = S(d)
    y = 0.7 * _loop_noise(n, 'wi0', r_bp(70, 420, 1)) * (0.65 + 0.35 * _lfo(n, 2, 0.4))
    for k, (f, c, ph) in enumerate(((360, 3, 0.0), (520, 2, 2.1), (760, 5, 4.0))):
        y += 0.9 * _loop_noise(n, 'wi%d' % (k + 1), r_bp(f * 0.86, f * 1.16, 2)) * np.clip(0.3 + 0.7 * _lfo(n, c, ph), 0, 1) ** 1.5
    return y + 0.05 * _loop_noise(n, 'wi9', r_bp(1500, 5000, 1)) * (0.5 + 0.5 * _lfo(n, 3, 1.0))


def sfx_tell_heavy():
    """Wind-up cue for a slow heavy attack that CAN be guarded: one short rising whoosh."""
    n = S(0.3)
    t = secs(n)
    y = 0.8 * whoosh(0.3, lambda u: 500 + 2600 * u ** 1.5, 0.9, 'tellh', lambda tt: tt ** 1.5)
    y = fit(y, n) + 0.35 * osc_tri(sweep_curve(n, 320, 760)) * np.minimum(t / 0.02, 1)
    return y * np.clip((0.3 - t) / 0.05, 0, 1)


def sfx_tell_unblock():
    """Wind-up cue for an attack that CANNOT be guarded: a low double thump with a growl under it."""
    b = buf(0.4)
    for t0, g in ((0.0, 1.0), (0.13, 0.85)):
        n = S(0.16)
        t = secs(n)
        f = 62 + 70 * np.exp(-t / 0.03)
        place(b, t0, (osc_sine(f) + 0.3 * osc_tri(2 * f)) * env_exp(n, 0.055, 0.003), g)
    n2 = S(0.36)
    t2 = secs(n2)
    growl = filt(osc_saw(92 + 6 * np.sin(2 * np.pi * 31 * t2)), r_lp(520, 2))
    place(b, 0.0, growl * np.minimum(t2 / 0.03, 1) * np.clip((0.36 - t2) / 0.1, 0, 1), 0.35)
    return b


def sfx_tell_break():
    """Wind-up cue for a guard-breaking attack: a bright rising metallic ring with a click."""
    n = S(0.32)
    t = secs(n)
    f = sweep_curve(n, 1100, 2600)
    y = 0.6 * osc_pulse(f, 0.3) + 0.5 * osc_sine(f * 1.5) + 0.3 * osc_sine(f * 2.01)
    y = filt(y, r_hp(700, 2), r_lp(7500, 1))
    y *= np.minimum(t / 0.004, 1) * np.exp(-t / 0.16)
    click = filt(_noise(n, 'tellb'), r_bp(2500, 8000)) * env_exp(n, 0.008)
    return y + 0.6 * click


# ---- A HUNDRED LAMPS: the ring, the line under the harbor, the people who ring at night ----------------------------
def _ir_room(d, tau, key, lo=200, hi=3500, pre=0.0):
    """The sound of a room alone, at unit energy."""
    ir = filt(_noise(S(d), key), r_bp(lo, hi, 1)) * np.exp(-secs(S(d)) / tau) * np.clip((d - secs(S(d))) / (0.2 * d), 0, 1)
    ir = np.concatenate([np.zeros(S(pre)), ir])
    return ir / math.sqrt(np.sum(ir ** 2))


def sfx_crowd_murmur_loop():
    """A tent full of people before it begins: forty voices, none of them says a word, one coughs, one moves a chair."""
    n = S(8.0)
    y = np.zeros(n)
    rng = rng_for('murmur')
    for who in range(40):
        pitch = rng.choice((44, 46, 48, 51, 53, 56, 58)) + rng.uniform(-1.2, 1.2)
        t0, notes = 0.0, []
        for _ in range(int(rng.integers(5, 11))):           # a sentence: short syllables that fall a little at the end
            d = rng.uniform(0.11, 0.3)
            notes.append((t0, d, pitch + rng.uniform(-1.6, 2.2) - 0.18 * len(notes), 'aoueir'[int(rng.integers(0, 6))], rng.uniform(0.4, 1.0)))
            t0 += d
        voice = filt(sing(notes, colour=0.9, vibrato=0.0, breath=0.05), r_bp(200, 900, 2))
        voice /= math.sqrt(np.mean(voice ** 2)) + 1e-9
        place_wrap(y, int(n * (who + rng.uniform(-0.4, 0.4)) / 40), voice, 0.05 * rng.uniform(0.45, 1.0))
    c = S(0.16)
    for t0, g in ((2.62, 0.4), (2.86, 0.3)):                 # a cough
        place_wrap(y, S(t0), filt(_noise(c, 'cough%d' % int(t0 * 100)), r_peak(520, 9, 0.8), r_bp(260, 1500, 1)) * env_exp(c, 0.045, 0.006), g)
    place_wrap(y, S(6.05), _squeal(0.3, lambda u: 260 + 60 * u, 'murchair', 300, 1500, 0.03), 0.16)
    place_wrap(y, S(6.36), wood_knock(0.12, 180, 'murwood'), 0.28)
    return conv(y, _ir_room(0.9, 0.22, 'tent', 180, 1400), circular=True) * 0.35 + y


def sfx_crowd_clap_loop():
    """They clap along: two beats a second, sixty people, nobody quite on it."""
    n = S(4.0)
    y = np.zeros(n)
    rng = rng_for('clapalong')
    hands = [fade(crack(0.05, f * 0.7, f * 1.9, tau, 'hnd%d' % k), 0.0003, 0.01)
             for k, (f, tau) in enumerate(zip(rng.uniform(650, 1600, 12), rng.uniform(0.005, 0.011, 12)))]
    who = [(int(rng.integers(0, 12)), rng.uniform(-0.02, 0.02), rng.uniform(0.3, 1.0)) for _ in range(60)]
    for beat in range(8):
        for h, late, loud in who:
            place_wrap(y, S(beat * 0.5) + int((late + rng.uniform(-0.004, 0.004)) * SR), hands[h], loud * rng.uniform(0.7, 1.0))
    return y + 0.5 * conv(y, _ir_room(0.45, 0.09, 'tentclap', 250, 2600), circular=True)


def sfx_crowd_ooh():
    """The whole tent, up a third, with an open mouth."""
    b = buf(1.2)
    rng = rng_for('ooh')
    for who in range(14):
        p = (48, 50, 52, 55, 57, 60, 62, 64)[who % 8] + rng.uniform(-0.5, 0.5)
        t0, up = rng.uniform(0.0, 0.08), rng.uniform(0.3, 0.4)
        v = sing([(0, up, p, 'u', rng.uniform(0.5, 0.7)), (up, 0.42, p + 3.6, 'o', 1.0)], colour=1.0, vibrato=0.1, breath=0.09)
        place(b, t0, v, rng.uniform(0.6, 1.0))
    return ring_out(_room(b, 0.11, 0.02, 'oohr', 0.4, 2600), 0.25)


def sfx_drum_roll():
    """Behind the curtain: a roll that swells, and stops dead."""
    d, end = 3.2, 3.02
    b = buf(d)
    rng = rng_for('roll32')
    stick = [filt(drum('snare'), r_lp(5200 + 500 * k, 1)) for k in range(3)]
    t0, k = 0.0, 0
    while t0 < end - 0.01:
        u = t0 / end
        place(b, t0, stick[k % 3], (0.16 + 0.84 * u ** 2.2) * (1.0 if k % 2 else 0.84) * rng.uniform(0.88, 1.0))
        t0 += 0.041 * rng.uniform(0.94, 1.06)
        k += 1
    b *= np.clip((end + 0.012 - secs(len(b))) / 0.012, 0, 1)            # two hands on the skin
    place(b, end, thump(0.12, 190, 150, 0.01, 0.02), 0.3)
    return b


def sfx_tuna_slap():
    """A fish, sideways."""
    b = buf(0.35)
    place(b, 0, thump(0.24, 140, 60, 0.03, 0.07), 0.7)
    place(b, 0.0, crack(0.09, 700, 3600, 0.014, 'tuna'), 1.5)
    place(b, 0.012, filt(_noise(S(0.14), 'wet'), r_bp(380, 1700, 1)) * env_exp(S(0.14), 0.035, 0.004), 1.1)
    rng = rng_for('wetdrops')
    for k in range(7):
        m, f0 = S(0.03), rng.uniform(700, 1700)
        place(b, 0.05 + rng.uniform(0, 0.2), osc_sine(sweep_curve(m, f0, f0 * 1.7)) * env_exp(m, 0.008, 0.002), rng.uniform(0.08, 0.2))
    return grit(b, 1.8)


WHITE = [m for m in range(60, 97) if m % 12 in MAJOR]


def sfx_piano_run():
    """All the white keys down and up again under a thumb nail."""
    b = buf(1.0)
    keys = [m for m in WHITE if 67 <= m <= 91]
    run = keys[::-1] + keys[1:]
    for k, m in enumerate(run):
        u = k / (len(run) - 1)
        t0 = 0.02 + 0.74 * (u + 0.07 * math.sin(2 * math.pi * u))
        place(b, t0, render_note('piano', m, 0.09, 0.7 + 0.3 * math.sin(math.pi * u), r=0.2), 1.0)
        place(b, t0, crack(0.01, 1600, 4200, 0.0012, 'nail%d' % (k % 5)), 0.05)
    return ring_out(b, 0.15)


def sfx_piano_drop():
    """An upright from the second floor: wood, eleven strings, and one that takes its time."""
    b = buf(2.4)
    place(b, 0, impact(1.0, 130, 44, 0.05, 0.16, 280, 2600, 0.04, 'pdrop', 2.2, 0.7, 0.4), 1.0)
    rng = rng_for('strings11')
    for k, m in enumerate((33, 36, 39, 42, 45, 49, 52, 56, 59, 63, 68)):
        place(b, rng.uniform(0.0, 0.05), render_note('piano', m + rng.uniform(-0.35, 0.35), 1.3, 1.0, r=0.6, detune=9), 0.55)
    for k in range(9):
        place(b, 0.06 + 0.055 * k + rng.uniform(0, 0.04), wood_knock(0.1, rng.uniform(200, 620), 'plank%d' % k), 0.5 * 0.82 ** k)
    place(b, 1.62, render_note('piano', 88, 0.35, 1.0, r=0.4), 1.15)
    return ring_out(b, 0.3)


def sfx_spring():
    """Up you go."""
    d = 0.6
    n = S(d)
    t = secs(n)
    f = sweep_curve(n, 180, 520) * (1 + 0.16 * np.sin(2 * np.pi * 14 * t) * (1 - 0.5 * t / d))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.14 * np.sin(3 * ph)
    y *= env_exp(n, 0.24, 0.004) * np.clip((d - t) / 0.12, 0, 1)
    place(y, 0, thump(0.1, 160, 90, 0.01, 0.03), 0.6)
    return y


def sfx_gong_soft():
    """The end of a stop, with a felt beater."""
    d = 4.0
    n = S(d)
    t = secs(n)
    ratios = (1, 1.004, 1.52, 2.03, 2.56, 3.19, 4.27, 5.41)
    y = _metal(n, 92.0, ratios, (0.8, 0.5, 0.6, 0.8, 0.7, 0.6, 0.45, 0.25), (1.7, 1.6, 1.2, 1.3, 1.0, 0.8, 0.55, 0.35), 'gong')
    y += 0.2 * filt(_noise(n, 'gongair'), r_bp(300, 1500, 1)) * np.exp(-t / 0.4)
    return ring_out(y * np.clip(t / 0.08, 0, 1) ** 1.3, 1.6)


def sfx_flap_board():
    """The board turns its letters over: slowly, fast, slowly."""
    b = buf(0.9)
    rng = rng_for('flaps')
    flaps = [filt(wood_knock(0.05, f, 'flap%d' % k) + 0.7 * crack(0.05, 1300, 4200, 0.004, 'flapc%d' % k), r_lp(4200, 1))
             for k, f in enumerate((620, 700, 760, 840))]
    for k in range(24):
        u = k / 23.0
        t0 = 0.01 + 0.82 * (u + 0.75 / (2 * math.pi) * math.sin(2 * math.pi * u))
        place(b, t0, flaps[int(rng.integers(0, 4))], rng.uniform(0.6, 0.9) if k < 23 else 1.15)
    return b


def sfx_door_iron():
    """A roller door goes up and finds its stop."""
    d, stop = 0.8, 0.56
    b = buf(d)
    k, t0 = 0, 0.0
    while t0 < stop - 0.02:
        u = t0 / stop
        place(b, t0, _metal(S(0.08), 330 + 260 * u + 25 * (k % 3), (1, 1.63, 2.41, 3.7), (1, 0.6, 0.4, 0.2), (0.022, 0.016, 0.01, 0.006), 'dir%d' % (k % 5)), 0.3 + 0.25 * u)
        t0 += 0.036 - 0.012 * u
        k += 1
    m = S(stop)
    b[:m] += 0.35 * filt(_noise(m, 'dirn'), r_bp(180, 1500, 1)) * np.linspace(0.4, 1, m)
    place(b, stop, thump(0.22, 170, 75, 0.02, 0.06), 1.0)
    place(b, stop, _metal(S(0.24), 285, (1, 2.32, 3.86, 5.9), (1, 0.6, 0.35, 0.15), (0.09, 0.06, 0.03, 0.015), 'dirs'), 0.7)
    return grit(b, 1.5)


def sfx_shutter_rise():
    """Five slats over a chain, a brass stop.  The first 0.9 s alone are a shutter that jams."""
    b = buf(2.4)
    for k in range(5):
        t0 = 0.05 + 0.39 * k
        m = S(0.33)
        u = np.linspace(0, 1, m)
        place(b, t0, filt(_noise(m, 'slat%d' % k), r_bp(160, 1200 + 120 * k, 1)) * np.sin(np.pi * u) ** 0.8, 0.32)
        for j in range(5):
            place(b, t0 + 0.03 + 0.056 * j, _metal(S(0.06), 900 + 70 * (j % 3), (1, 1.61, 2.37), (1, 0.5, 0.3), (0.012, 0.009, 0.006), 'link%d' % (j % 3)), 0.16)
        place(b, t0 + 0.34, thump(0.16, 185, 88, 0.015, 0.045), 0.75)
        place(b, t0 + 0.34, _metal(S(0.2), 230 + 22 * k, (1, 2.32, 3.9, 6.1), (1, 0.6, 0.35, 0.15), (0.07, 0.05, 0.026, 0.012), 'slt%d' % k), 0.6)
    place(b, 2.02, bell_tone(1046.5, 0.36, ((1, 1, 0.1), (2.76, 0.4, 0.05), (5.4, 0.15, 0.02))), 0.5)
    place(b, 2.02, thump(0.2, 150, 70, 0.02, 0.05), 0.8)
    return grit(b, 1.4)


def sfx_tube_whoosh():
    """A capsule goes past in a brass tube."""
    d = 1.4
    air = whoosh(d, lambda u: 300 * 6.0 ** (u / 0.5) if u < 0.5 else 1800 * (400 / 1800.0) ** ((u - 0.5) / 0.5), 1.5, 'tube',
                 lambda tt: np.sin(np.pi * tt) ** 1.2)
    lag = SR / 170.0                                    # the pipe answers on 170 Hz and all its overtones
    ir = np.zeros(int(lag * 14) + 2)
    for k in range(14):
        ir[int(round(k * lag))] = 0.8 ** k
    y = fit(conv(air, ir), S(d))
    y = filt(y, r_lp(3800, 1)) + 0.3 * filt(_noise(S(d), 'tuberoll'), r_bp(150, 420, 2)) * np.sin(np.pi * np.linspace(0, 1, S(d))) ** 2 * 0.4
    return fade(y, 0.02, 0.08)


def sfx_ticket_punch():
    b = buf(0.12)
    for t0, f, g in ((0.0, 1500, 0.8), (0.035, 1050, 1.0)):
        place(b, t0, wood_knock(0.05, f, 'pun%d' % f), 0.7 * g)
        place(b, t0, crack(0.03, 1600, 6000, 0.003, 'puc%d' % f), 0.9 * g)
    place(b, 0.035, thump(0.05, 240, 150, 0.006, 0.012), 0.5)
    return b


def sfx_handcar_loop():
    """One bar of `line`: the wheels where the piece has them, and one squeak of the lever."""
    n = S(1.875)
    step = 90.0 / 576
    y = 0.05 * _loop_noise(n, 'hcroll', r_bp(90, 520, 1)) * (0.8 + 0.2 * _lfo(n, 2))
    click = wheel_click()
    iron = fade(_metal(S(0.1), 540, (1, 1.7, 2.6), (1, 0.5, 0.25), (0.025, 0.018, 0.01), 'hciron'), 0.002)
    for st, g in WHEEL_STEPS:
        place_wrap(y, S(st * step), click, 0.9 * g)
        place_wrap(y, S(st * step), iron, 0.16 * g)
    place_wrap(y, S(9.3 * step), _squeal(0.24, lambda u: 620 + 240 * math.sin(math.pi * u), 'hcsq', 500, 2400, 0.012, 'sine'), 0.16)
    return y


def sfx_salt_step():
    n = S(0.18)
    y = 0.4 * filt(_noise(n, 'salt'), r_bp(900, 2600, 2)) * env_exp(n, 0.04, 0.006)
    rng = rng_for('grains')
    for k in range(26):
        place(y, abs(rng.normal(0.03, 0.035)), crack(0.012, 900, 2600, rng.uniform(0.0015, 0.004), 'grain%d' % (k % 7)), rng.uniform(0.3, 1.0))
    place(y, 0, thump(0.08, 140, 90, 0.01, 0.02), 0.35)
    return y


def sfx_icicle():
    """It lets go, it falls with a thin whistle, and one of the pieces is an A."""
    b = buf(0.9)
    place(b, 0, crack(0.05, 1500, 6500, 0.005, 'icecrack'), 1.0)
    m = S(0.3)
    u = np.linspace(0, 1, m)
    place(b, 0.03, osc_sine(sweep_curve(m, 2700, 1350)) * np.sin(np.pi * u ** 0.6), 0.14)
    place(b, 0.34, crack(0.1, 1300, 7000, 0.012, 'icefall'), 0.8)
    place(b, 0.34, thump(0.08, 220, 120, 0.01, 0.02), 0.5)
    place(b, 0.34, shards(0.5, 18, 'iceshards', 1900, 5200, 0.2), 0.45)
    place(b, 0.35, bell_tone(880.0, 0.55, ((1, 1, 0.16), (2.76, 0.3, 0.07), (5.4, 0.1, 0.03))), 0.75)
    return ring_out(b, 0.2)


BUCKETS = ('A4', 'D5', 'F#5', 'E5')                    # up a fourth, up a third, one step down: the song, in four buckets


def sfx_water_low():
    """Slow water under a vault, and a drop for each of four buckets, every eight seconds."""
    d = 16.0
    n = S(d)
    y = 1.1 * _loop_noise(n, 'wl1', r_bp(60, 400, 2)) * (0.6 + 0.25 * _lfo(n, 3) + 0.15 * _lfo(n, 5, 1.1))
    y += 0.35 * _loop_noise(n, 'wl2', r_bp(180, 400, 2)) * np.clip(0.4 + 0.6 * _lfo(n, 7, 2.0), 0, 1)
    rng = rng_for('laps')
    for k in range(14):
        m, f0 = S(0.16), rng.uniform(130, 260)
        place_wrap(y, int(rng.uniform(0, n)), osc_sine(sweep_curve(m, f0, f0 * 1.5)) * env_exp(m, 0.045, 0.01), rng.uniform(0.15, 0.4))
    drops = np.zeros(n)
    for rnd, loud in ((0, 1.0), (1, 0.85)):
        for k, p in enumerate(BUCKETS):
            f, at = hz(midi_of(p)), S(8.0 * rnd + (1.0, 2.35, 3.4, 5.1)[k])
            m = S(0.03)
            place_wrap(drops, at, osc_sine(sweep_curve(m, f * 0.6, f)) * np.sin(np.pi * np.linspace(0, 1, m)), 0.5 * loud)
            place_wrap(drops, at + S(0.02), bell_tone(f, 0.9, ((1, 1, 0.17), (2.0, 0.16, 0.07), (3.0, 0.05, 0.03)), 0.004), loud)
    wet = conv(drops, _ir_room(2.4, 0.6, 'vault', 250, 2600, 0.03), circular=True)
    return y + 0.34 * drops + 0.4 * wet


def sfx_whale():
    """Something large asks a question on the other side of the wall."""
    d = 5.0
    n = S(d)
    t = secs(n)
    u = np.clip(t / 2.9, 0, 1)
    shake = 1 + 0.018 * np.sin(2 * np.pi * 3.1 * t) * np.clip(t / 0.8, 0, 1)
    e = np.sin(np.pi * np.clip(t / 3.0, 0, 1) ** 0.8) ** 1.2
    low = osc_sine((60 - 12 * u) * shake)
    high = osc_sine((120 + 30 * u ** 1.4) * (1 + 0.022 * np.sin(2 * np.pi * 2.3 * t + 1.0)))
    y = grit((0.8 * low + 1.0 * high) * e, 1.7)
    y += (0.5 * osc_sine(2 * (120 + 30 * u ** 1.4) * shake) + 0.2 * osc_sine(3 * (120 + 30 * u ** 1.4) * shake)) * e ** 1.5       # a tablet plays nothing below this
    y = 0.5 * y + 0.85 * fit(conv(y, _ir_room(3.6, 1.1, 'bore', 60, 900, 0.06)), n)
    return ring_out(y, 1.2)


def sfx_train_horn():
    """Number 9: D, F sharp, A.  It is the chord `line` has been walking toward."""
    d = 2.2
    b = buf(d)
    for f, t0, g in ((146.83, 0.0, 0.7), (293.66, 0.02, 1.0), (369.99, 0.075, 0.9), (440.0, 0.13, 0.85)):
        m = S(1.62 - t0)
        t = secs(m)
        fr = f * (1 - 0.035 * np.exp(-t / 0.05)) * (1 + 0.0025 * np.sin(2 * np.pi * 5.1 * t + f))
        air = filt(osc_saw(fr) + 0.6 * osc_pulse(fr * 1.003, 0.4), r_bp(130, 2100, 1), r_peak(900, 4, 1.2))
        place(b, t0, air * np.clip(t / 0.07, 0, 1) * np.clip((m / SR - t) / 0.16, 0, 1), g)
    b += 0.06 * fit(filt(_noise(S(1.6), 'hornair'), r_bp(700, 3000, 1)), len(b))
    return ring_out(b + 0.45 * fit(conv(b, _ir_room(1.4, 0.4, 'hornroom', 150, 2200, 0.04)), len(b)), 0.3)


FINGER_BEAT = 60.0 / 132
FINGER_LAST = 23 * FINGER_BEAT + 0.012          # the last beat: the short version stops at 10.45 s and must not hear it


def sfx_fingers():
    """Four fingers on wood, eight bars of a waltz, all of it.  Stopped at 10.45 s the last beat is missing."""
    b = buf(10.9)
    tip = {'1': (345, 0.42), '2': (300, 0.62), '3': (262, 0.78), '4': (222, 1.0)}       # little finger to thumb side
    rng = rng_for('fingers')
    for bar, pat in enumerate(FINGERS):
        for i, c in enumerate(pat):
            if c == '.':
                continue
            f, g = tip[c]
            last = bar == 7 and i == 8
            at = FINGER_LAST if last else (bar * 3 + i / 4.0) * FINGER_BEAT + (abs(rng.normal(0, 0.004)) if i else 0.0)
            m = 'fg%s%d' % (c, bar % 3)
            hit = 0.9 * wood_knock(0.14, f, m) + 0.35 * fit(thump(0.1, f * 0.55, f * 0.42, 0.01, 0.03), S(0.14))
            place(b, at, filt(hit, r_lp(3200, 1)), g * (1.0 if last else rng.uniform(0.86, 1.0)) * (1.12 if i == 0 else 1.0))
    ir = _ir_room(0.12, 0.022, 'table', 180, 1800)
    return b + 0.3 * fit(conv(b, ir), len(b)) if len(b) else b


def sfx_beat_last():
    """One brush on one snare, close.  He has waited nineteen years for it."""
    d = 0.7
    n = S(d)
    t = secs(n)
    brush = filt(_noise(n, 'blast'), r_bp(900, 6500, 1)) * np.minimum(t / 0.012, 1) * (0.75 * np.exp(-t / 0.05) + 0.25 * np.exp(-t / 0.16))
    skin = _sweep_sine(n, 215, 172, 0.02) * env_exp(n, 0.1, 0.002) + 0.35 * np.sin(2 * np.pi * 318 * t) * env_exp(n, 0.06, 0.002)
    wires = filt(_noise(n, 'wires'), r_bp(1800, 5200, 1)) * np.exp(-t / 0.12) * np.clip(t / 0.006, 0, 1)
    return ring_out(0.8 * brush + 0.6 * skin + 0.3 * wires, 0.25)


def sfx_meow():
    """One syllable, down a fifth.  It has been waiting for some time."""
    d = 0.6
    n = S(d)
    t = secs(n)
    u = t / d
    f = np.interp(u, (0, 0.14, 0.34, 1.0), (560, 690, 690, 460))
    f = np.convolve(np.pad(f, 900, mode='edge'), np.ones(1801) / 1801, mode='valid') * (1 + 0.006 * np.sin(2 * np.pi * 7 * t))
    src = osc_saw(f) + 0.12 * _noise(n, 'meowair') * 0.4

    def mouth(tt, fr):                              # mi - a - u
        v = tt / d
        f1 = np.interp(v, (0, 0.2, 0.45, 1), (420, 700, 1050, 520))
        f2 = np.interp(v, (0, 0.2, 0.45, 1), (2500, 2300, 1650, 950))
        return 1.0 / np.sqrt(1 + ((fr - f1) / 170) ** 2) + 0.6 / np.sqrt(1 + ((fr - f2) / 230) ** 2) + 0.02
    y = tv_filter(src, mouth)
    return filt(y, r_bp(350, 4500, 1)) * np.clip(u / 0.12, 0, 1) * np.clip((1 - u) / 0.35, 0, 1) ** 0.8


def sfx_purr():
    """Twenty-five times a second: in, and out."""
    n = S(2.0)
    rng = rng_for('purr')
    y = np.zeros(n)
    breath = 0.72 + 0.28 * _lfo(n, 1, -1.2)
    for k in range(50):
        at = k * n // 50
        m = S(0.036)
        t = secs(m)
        f = 150 if breath[at] > 0.72 else 128
        puff = 0.6 * np.sin(2 * np.pi * f * t) + 0.7 * np.sin(2 * np.pi * f * 2.02 * t + 1) + 1.3 * filt(_noise(m, 'purr%d' % (k % 9)), r_bp(240, 760, 1))
        place_wrap(y, at, puff * np.sin(np.pi * np.minimum(t / 0.034, 1)) ** 1.5, breath[at] * rng.uniform(0.85, 1.0))
    return filt(y, r_lp(900, 1), circular=True) + 0.035 * _loop_noise(n, 'purrair', r_bp(500, 1800, 1)) * breath


def sfx_tuba_blat():
    """B flat, and then the lips give way."""
    d = 0.8
    n = S(d)
    t = secs(n)
    u = t / d
    f = hz(midi_of('Bb1')) * (1 - 0.05 * np.exp(-t / 0.03)) * (1 - 0.13 * np.clip((u - 0.55) / 0.45, 0, 1) ** 1.5)
    f = f * (1 + 0.03 * np.clip((u - 0.5) * 2, 0, 1) * np.sin(2 * np.pi * 17 * t))
    y = filt(osc_saw(f) + 0.6 * osc_saw(f * 1.004), r_lp(1700, 1), r_hp(110, 1), r_peak(330, 9, 1.2), r_peak(560, 7, 0.8))
    flap = 1 - 0.75 * np.clip((u - 0.5) * 2.4, 0, 1) * (0.5 + 0.5 * np.sin(2 * np.pi * 21 * t))
    y = grit(y, 1.6) * flap * np.clip(t / 0.02, 0, 1) * np.clip((d - t) / 0.12, 0, 1)
    return y + 0.07 * filt(_noise(n, 'blat'), r_bp(300, 1800, 1)) * np.clip((u - 0.4) * 2, 0, 1) * np.clip((d - t) / 0.12, 0, 1)


def sfx_tunnel_radio():
    """A small loudspeaker in a tiled hall, before anybody speaks out of it: hiss, the mains, the tiles."""
    n = S(4.0)
    t = secs(n)
    hiss = _loop_noise(n, 'trhiss', r_bp(500, 3400, 2), r_peak(1500, 4, 1.4)) * (0.94 + 0.06 * _lfo(n, 3))
    hum = sum(a * np.sin(2 * np.pi * 60 * h * t + h) for h, a in ((1, 1.0), (2, 0.7), (3, 0.42), (5, 0.12)))
    dust = np.zeros(n)
    rng = rng_for('trdust')
    for k in range(9):
        place_wrap(dust, int(rng.uniform(0, n)), crack(0.015, 700, 3200, 0.002, 'trd%d' % (k % 4)), rng.uniform(0.3, 1.0))
    small = 0.24 * hiss + 0.8 * dust
    tiles = conv(small, _ir_room(1.7, 0.42, 'tiles', 350, 3800, 0.012), circular=True)
    late = np.roll(small, S(0.09))                      # the next loudspeaker, 90 ms further down the platform
    return small + 0.75 * tiles + 0.3 * late + 0.15 * hum


# id -> (function, loudness target, description)
#   target: momentary-max LUFS for one-shots, integrated LUFS for loops
SFX = [
    ('punch_light', sfx_punch_light, -13, 'Light jab impact: low thump, noise crack, pitch drop'),
    ('punch_heavy', sfx_punch_heavy, -11, 'Heavy punch: deeper thump, sub boom, crunchy crack'),
    ('kick_light', sfx_kick_light, -13, 'Light kick impact with short air slap'),
    ('kick_heavy', sfx_kick_heavy, -11, 'Heavy kick: long low thump and crunch'),
    ('whiff', sfx_whiff, -18, 'Missed attack: band-passed noise sweep'),
    ('block', sfx_block, -15, 'Blocked hit: short leathery/metallic click'),
    ('perfect_guard', sfx_perfect_guard, -14, 'Perfect guard: bright ringing ping'),
    ('hurt_player', sfx_hurt_player, -14, 'Player hurt: gritty downward pitch blip (abstract, no voice)'),
    ('hurt_enemy', sfx_hurt_enemy, -15, 'Enemy hurt: lower, grittier downward blip'),
    ('fall', sfx_fall, -13, 'Body hits the ground with a small bounce'),
    ('land', sfx_land, -17, 'Landing from a jump: short thud with grit'),
    ('footstep_a', sfx_footstep_a, -24, 'Soft footstep scuff (variant A)'),
    ('footstep_b', sfx_footstep_b, -24, 'Soft footstep scuff (variant B)'),
    ('jump', sfx_jump, -18, 'Jump: rising chip blip with air'),
    ('pickup', sfx_pickup, -17, 'Item pickup: two quick rising chip notes'),
    ('drop', sfx_drop, -18, 'Item dropped: small thud and bounce'),
    ('cash', sfx_cash, -16, 'Money pickup: bright two-note coin chime'),
    ('cash_big', sfx_cash_big, -15, 'Big money pickup: coin cascade and final chime'),
    ('purchase', sfx_purchase, -15, 'Shop purchase: register click and chime'),
    ('deny', sfx_deny, -17, 'Not allowed / cannot afford: low two-note buzz'),
    ('eat', sfx_eat, -16, 'Eating: three crunchy bites'),
    ('drink', sfx_drink, -17, 'Drinking: three gulps'),
    ('heal', sfx_heal, -16, 'Health restored: rising sparkle arpeggio'),
    ('level_up', sfx_level_up, -14, 'Level up: rising pulse arpeggio with bell chord'),
    ('weapon_hit_blunt', sfx_weapon_hit_blunt, -12, 'Bat/pipe-wood blunt hit: thock and thump'),
    ('weapon_hit_metal', sfx_weapon_hit_metal, -12, 'Metal weapon hit: clang over impact'),
    ('weapon_hit_chain', sfx_weapon_hit_chain, -12, 'Chain hit: rattling links and impact'),
    ('weapon_swing', sfx_weapon_swing, -17, 'Heavy weapon swing whoosh'),
    ('throw', sfx_throw, -18, 'Throw release whoosh'),
    ('bottle_break', sfx_bottle_break, -13, 'Glass bottle shatter'),
    ('crate_break', sfx_crate_break, -12, 'Wooden crate smashed to splinters'),
    ('metal_clang', sfx_metal_clang, -13, 'Big ringing metal clang (barrels, poles)'),
    ('tire_bounce', sfx_tire_bounce, -14, 'Rubber tire bounce'),
    ('ui_move', sfx_ui_move, -22, 'Menu cursor move tick'),
    ('ui_confirm', sfx_ui_confirm, -20, 'Menu confirm: rising two-note blip'),
    ('ui_cancel', sfx_ui_cancel, -21, 'Menu cancel: falling two-note blip'),
    ('ui_open', sfx_ui_open, -21, 'Menu open: upward blip sweep'),
    ('ui_close', sfx_ui_close, -21, 'Menu close: downward blip sweep'),
    ('door', sfx_door, -16, 'Door: latch click, creak, close thump'),
    ('dialogue_blip', sfx_dialogue_blip, -24, 'Dialogue text blip (per character)'),
    ('quest_update', sfx_quest_update, -17, 'Quest updated: two-note chime'),
    ('quest_complete', sfx_quest_complete, -15, 'Quest complete: chime triad with warm swell'),
    ('boss_intro', sfx_boss_intro, -12, 'Boss intro: riser into low boom, brass cluster and gong'),
    ('ko', sfx_ko, -11, 'Knockout: heavy hit, boom, echoes and bell ring'),
    ('dizzy', sfx_dizzy, -19, 'Dizzy/stunned: warbling circling tones'),
    ('grab', sfx_grab, -17, 'Grab: cloth swish and soft thud'),
    ('slam', sfx_slam, -11, 'Body slam: very heavy thump and rumble'),
    ('shockwave', sfx_shockwave, -12, 'Shockwave: low boom with expanding whoosh'),
    ('whistle', sfx_whistle, -17, 'Trilling whistle (police/referee style)'),
    ('crate_fall', sfx_crate_fall, -14, 'Crate falls and lands with a bounce'),
    ('alarm', sfx_alarm, -17, 'Two-tone alarm siren'),
    ('dog_bark', sfx_dog_bark, -15, 'Stylized synth dog bark (two woofs)'),
    ('splash', sfx_splash, -15, 'Water splash with bubbles'),
    ('crowd_cheer', sfx_crowd_cheer, -16, 'Abstract crowd cheer swell with claps'),
    ('countdown_tick', sfx_countdown_tick, -19, 'Countdown tick beep'),
    ('bus_horn', sfx_bus_horn, -16, 'City bus horn honk'),
    ('save', sfx_save, -17, 'Game saved: soft rising chime'),
    ('guard_break', sfx_guard_break, -12, 'Guard broken: shatter, thump, falling tone'),
    ('charge', sfx_charge, -16, 'Charging power: rising tremolo sweep'),
    ('tell_heavy', sfx_tell_heavy, -18, 'Tell: slow heavy attack that can be guarded (one rising whoosh)'),
    ('tell_unblock', sfx_tell_unblock, -13, 'Tell: attack that cannot be guarded (low double thump with a growl)'),
    ('tell_break', sfx_tell_break, -15, 'Tell: guard-breaking attack (bright rising metallic ring)'),
    ('surf', sfx_surf, -18, 'One wave: rises, breaks, runs out over small stones'),
    ('gulls', sfx_gulls, -21, 'Gulls: three cries and a farther one'),
    ('applause', sfx_applause, -17, 'A small crowd that means it: about twenty people clapping, each in their own tempo'),
    ('striker_bell', sfx_striker_bell, -14, 'The bell at the top of the high striker'),
    ('ride_motor', sfx_ride_motor, -16, 'Old carousel starts to turn: relay, belt, gears picking up speed'),
    ('chain_rattle', sfx_chain_rattle, -15, 'Heavy chain rattles and settles'),
    ('ball_thud', sfx_ball_thud, -9, 'The wrecking ball hits a pier: enormous but short'),
    ('lamp_on', sfx_lamp_on, -17, 'A big old bulb comes on: clunk, filament, hum'),
    ('lamp_off', sfx_lamp_off, -23, 'A string of lamps goes out: one soft click'),
    ('organ_wheeze', sfx_organ_wheeze, -18, 'The band organ draws breath, the pipes slide up to pitch'),
    ('barrel_roll', sfx_barrel_roll, -14, 'A wooden barrel rolls past over planks'),
    ('foghorn', sfx_foghorn, -19, 'Foghorn, far away and warm, with echoes across the water'),
    ('desk_bell', sfx_desk_bell, -17, 'Hotel reception bell, one crisp tap'),
    ('stamp', sfx_stamp, -14, 'Rubber stamp on paper'),
    ('intercom', sfx_intercom, -19, 'Two polite notes from a lobby loudspeaker'),
    ('camera_flash', sfx_camera_flash, -15, 'Photo booth: shutter, flash bulb, charging whine'),
    ('paper_slide', sfx_paper_slide, -15, 'Rolling archive shelf stops hard, sheets of paper come down'),
    ('hammer', sfx_hammer, -14, 'Hammer drives a nail into wood, near'),
    ('hammer_far', sfx_hammer_far, -24, 'Three hammer blows some streets away'),
    ('nail', sfx_nail, -24, 'A nail falls on stone'),
    ('nail_squeal', sfx_nail_squeal, -18, 'A nail is pulled out of old wood'),
    ('board', sfx_board, -15, 'A loose board lands on others'),
    ('paper', sfx_paper, -22, 'A sheet of paper is taken or handed over'),
    ('page_turn', sfx_page_turn, -22, 'A page is turned'),
    ('cloth', sfx_cloth, -18, 'A dust sheet is pulled off something large'),
    ('creak', sfx_creak, -20, 'Old wood creaks'),
    ('door_creak', sfx_door_creak, -20, 'A door opens slowly'),
    ('door_slam', sfx_door_slam, -13, 'A door falls shut'),
    ('gate_squeal', sfx_gate_squeal, -17, 'The iron gate of the Midway opens after nine years'),
    ('bolt_drop', sfx_bolt_drop, -17, 'An iron bolt falls on boards'),
    ('gate_fold', sfx_gate_fold, -18, 'A folding brass gate runs shut'),
    ('car_door', sfx_car_door, -17, 'The door of the incline car closes'),
    ('car_bell', sfx_car_bell, -19, 'The conductor rings twice'),
    ('car_jerk', sfx_car_jerk, -14, 'The incline car starts with a jerk'),
    ('car_pass', sfx_car_pass, -16, 'The other car goes by'),
    ('bus_arrive', sfx_bus_arrive, -17, 'The 6:15 comes down Kettle Street and stops'),
    ('bus_door', sfx_bus_door, -19, 'Its door folds open, or shut'),
    ('bus_leave', sfx_bus_leave, -17, 'It pulls away without anybody'),
    ('click', sfx_click, -24, 'A small switch'),
    ('lock_click', sfx_lock_click, -20, 'A lock turns'),
    ('clack', sfx_clack, -20, 'Wood on wood, small'),
    ('finger_snap', sfx_finger_snap, -19, 'Somebody snaps their fingers'),
    ('knock', sfx_knock, -17, 'Three knocks on a door'),
    ('door_bell', sfx_door_bell, -20, 'The bell above a shop door'),
    ('lift_bell', sfx_lift_bell, -19, 'The lift has arrived'),
    ('lift_button', sfx_lift_button, -23, 'A lift button lights up'),
    ('phone_ring', sfx_phone_ring, -18, 'One ring of an old telephone'),
    ('phone_click', sfx_phone_click, -21, 'The receiver is put down'),
    ('radio', sfx_radio, -22, 'A radio is switched on and finds its station'),
    ('radio_static', sfx_radio_static, -22, 'Static swallows the programme'),
    ('breaker', sfx_breaker, -12, 'A big switch in a breaker box is thrown: spark and hum'),
    ('breaker_off', sfx_breaker_off, -14, 'The current goes away'),
    ('valve', sfx_valve, -20, 'A valve is opened: squeal and hiss'),
    ('jet_shimmer', sfx_jet_shimmer, -19, 'A jet of the fountain stands up'),
    ('fountain_cough', sfx_fountain_cough, -17, 'The fountain coughs three times'),
    ('golf_hit', sfx_golf_hit, -16, 'A golf ball leaves'),
    ('ball_stops', sfx_ball_stops, -13, 'The wrecking ball is held by its chain'),
    ('windows_on', sfx_windows_on, -20, 'Forty lamps go on in the same second'),
    ('windows_off', sfx_windows_off, -21, 'Forty lamps go off in the same second'),
    ('bottle_clink', sfx_bottle_clink, -19, 'Milk bottles knock together'),
    ('tin_hit', sfx_tin_hit, -16, 'A tin duck falls over'),
    ('shred', sfx_shred, -17, 'A sheet of paper goes through the shredder'),
    ('bat_crack', sfx_bat_crack, -13, 'An aluminium bat meets a ball'),
    ('bat_tap', sfx_bat_tap, -21, 'The bat taps the boards'),
    ('plates', sfx_plates, -15, 'A rack of china plates goes down, the last one spins'),
    ('siren', sfx_siren, -18, 'The hand siren of a fair stall: somebody has won'),
    ('wood_knock', sfx_wood_knock, -19, 'A ladder is set down on boards'),
    ('coin', sfx_coin, -21, 'A coin changes hands'),
    ('slippers', sfx_slippers, -23, 'Felt slippers on a pavement'),
    ('cabin_creak', sfx_cabin_creak, -23, 'A gondola of the wheel sways on its bolt'),
    ('cart', sfx_cart, -15, 'Two dodgems bump into each other'),
    ('chain_rise', sfx_chain_rise, -16, 'The crane winds its chain in'),
    ('whoosh', sfx_whoosh, -20, 'Something light goes through the air'),
    ('tape_runout', sfx_tape_runout, -20, 'The tape runs on after the song, and somebody presses the key'),
    ('ours', sfx_ours, -14, 'A stamp the size of a street, and a warm chord'),
    ('surf_loop', sfx_surf_loop, -27, 'Seamless gentle sea under a pier: three unequal waves, water at the piles'),
    ('fountain_loop', sfx_fountain_loop, -27, 'Seamless large fountain, a little too perfect: every jet exactly on time'),
    ('wind_loop', sfx_wind_loop, -28, 'Seamless wind around the top of the wheel'),
    ('rain_loop', sfx_rain_loop, -26, 'Seamless rain ambience loop with drips'),
    ('street_loop', sfx_street_loop, -27, 'Seamless city ambience: distant traffic, murmur, passing cars'),
    ('industrial_loop', sfx_industrial_loop, -25, 'Seamless factory ambience: hum, press thumps, steam, clinks'),
    ('neon_buzz_loop', sfx_neon_buzz_loop, -28, 'Seamless neon-sign hum with flicker crackles'),
    ('crowd_murmur_loop', sfx_crowd_murmur_loop, -28, 'Seamless murmur of a tent full of people, a cough, a chair'),
    ('crowd_clap_loop', sfx_crowd_clap_loop, -24, 'Seamless: sixty people clap along, two beats a second'),
    ('crowd_ooh', sfx_crowd_ooh, -17, 'The whole tent says ooh, up a third'),
    ('drum_roll', sfx_drum_roll, -17, 'A snare roll that swells and stops dead'),
    ('tuna_slap', sfx_tuna_slap, -13, 'A blow with a wet fish'),
    ('piano_run', sfx_piano_run, -18, 'A thumb nail over all the white keys, down and up'),
    ('piano_drop', sfx_piano_drop, -11, 'A piano comes down; one high string takes its time'),
    ('spring', sfx_spring, -17, 'A trampoline'),
    ('gong_soft', sfx_gong_soft, -18, 'A gong with a felt beater: the end of a stop'),
    ('flap_board', sfx_flap_board, -20, 'The letters of a station board turn over'),
    ('door_iron', sfx_door_iron, -15, 'An iron door rattles up to its stop'),
    ('shutter_rise', sfx_shutter_rise, -16, 'A shutter goes up: five slats, a chain, a brass stop; the first 0.9 s are the jam'),
    ('tube_whoosh', sfx_tube_whoosh, -19, 'A capsule in a brass tube'),
    ('ticket_punch', sfx_ticket_punch, -20, 'A ticket is punched'),
    ('salt_step', sfx_salt_step, -24, 'A step on salt'),
    ('icicle', sfx_icicle, -17, 'An icicle of salt lets go, falls and breaks; one piece is an A'),
    ('whale', sfx_whale, -20, 'Something large on the other side of the tunnel wall'),
    ('train_horn', sfx_train_horn, -15, 'The horn of Number 9: a D major chord, not quite together'),
    ('fingers', sfx_fingers, -21, 'Four fingers on wood, eight bars of 3/4 at 132, complete; stopped at 10.45 s the last beat is missing'),
    ('beat_last', sfx_beat_last, -17, 'One brush on one snare: the last beat'),
    ('meow', sfx_meow, -17, 'One cat, offended'),
    ('tuba_blat', sfx_tuba_blat, -16, 'A tuba whose lips give way'),
    ('handcar_loop', sfx_handcar_loop, -26, 'Seamless handcar on rails: exactly one bar of `line`'),
    ('water_low', sfx_water_low, -28, 'Seamless slow water under a vault; four drops in four buckets every 8 s'),
    ('purr', sfx_purr, -26, 'Seamless purring; slower it snores'),
    ('tunnel_radio', sfx_tunnel_radio, -30, 'Seamless air of a small loudspeaker in a tiled hall: hiss, mains, a second speaker 90 ms away'),
]
SFX_LOOPS = {'rain_loop', 'street_loop', 'industrial_loop', 'neon_buzz_loop', 'surf_loop', 'fountain_loop', 'wind_loop',
             'crowd_murmur_loop', 'crowd_clap_loop', 'handcar_loop', 'water_low', 'purr', 'tunnel_radio'}
# one-shots may last 1.5 s; these need longer by their nature (seconds)
SFX_LONG = {'bus_arrive': 5.2, 'bus_leave': 4.6, 'boss_intro': 3.0, 'crowd_cheer': 3.0, 'alarm': 3.0, 'surf': 3.6, 'gulls': 2.9, 'applause': 3.0,
            'striker_bell': 2.0, 'ride_motor': 3.4, 'organ_wheeze': 1.7, 'foghorn': 3.7,
            'tape_runout': 13.4,
            'drum_roll': 3.2, 'piano_drop': 2.4, 'gong_soft': 4.0, 'shutter_rise': 2.4, 'whale': 5.0, 'train_horn': 2.2, 'fingers': 10.9}


def master_sfx(x, target, loop=False):
    x = np.asarray(x, dtype=np.float64)
    x = x - x.mean()
    c = undb(-1.5)
    if loop:
        x = filt(x, r_hp(30, 2), circular=True)
        return normalize_loudness(x, target, -1.5, circular=True)
    x = fade(filt(x, r_hp(30, 2)), 0.0003, 0.008)
    g = 1.0
    for _ in range(4):
        pk = np.max(np.abs(x * g)) + 1e-12
        L = lufs_momentary_max(softclip(x * g, c))
        g *= undb(target - L)
        g = min(g, 1.25 * c / (np.max(np.abs(x)) + 1e-12))   # keep limiting gentle
        if abs(target - L) < 0.2:
            break
    return softclip(x * g, c)


# ===========================================================================
# build / verify / document
# ===========================================================================
MODE_NAMES = {MAJOR: 'major', MINOR: 'minor', HMINOR: 'harmonic minor', MIXO: 'mixolydian', DORIAN: 'dorian'}


def music_meta(fn):
    Song.dry = True
    try:
        s = fn()
    finally:
        Song.dry = False
    root, mode = s.key_name
    return {'bpm': s.bpm, 'bpm_nominal': s.bpm_nominal, 'bars': s.bars, 'loop': s.loop, 'step': s.step,
            'body': s.body, 'bar': s.bar, 'key': '%s %s' % (root, MODE_NAMES.get(mode, ''))}


def probe(path):
    out = subprocess.run([FFMPEG.replace('ffmpeg', 'ffprobe'), '-v', 'error', '-show_entries',
                          'stream=codec_name,sample_rate,channels,duration_ts:format=duration', '-of', 'default=nw=1',
                          path],
                         capture_output=True, text=True, check=True).stdout
    d = {}
    for line in out.split():
        k, _, v = line.partition('=')
        d[k] = v
    return d


def analyse(path, channels, loop):
    pr = probe(path)
    y = decode_ogg(path, channels)
    # The container's final granule position is the authoritative length (what Godot plays).
    # ffmpeg's ogg demuxer is sloppy about end trimming on very short single-page files,
    # so trim/measure against duration_ts rather than the raw decoded sample count.
    n = int(pr.get('duration_ts', len(y)))
    if loop and len(y) != n:
        raise RuntimeError('%s: decoded %d samples, container says %d' % (path, len(y), n))
    y = y[:n]
    yy = y if y.ndim == 2 else y[:, None]
    pk = float(np.max(np.abs(yy)))
    rms = float(np.sqrt(np.mean(yy ** 2)))
    L = lufs(y, circular=loop) if loop else lufs_momentary_max(y)
    seam = None
    if loop:
        jump = float(np.max(np.abs(yy[0] - yy[-1])))
        typ = float(np.percentile(np.abs(np.diff(yy, axis=0)), 99.0))
        seam = jump / max(typ, 1e-9)
    return {'codec': pr.get('codec_name'), 'sr': int(pr.get('sample_rate', 0)), 'ch': int(pr.get('channels', 0)),
            'samples': n, 'dur': n / SR, 'peak': db(pk), 'rms': db(rms), 'lufs': L,
            'seam': seam, 'bytes': os.path.getsize(path)}


def build(selected, do_music, do_sfx):
    t_all = __import__('time').time()
    if do_music:
        for mid, fn, _ in MUSIC:
            if selected and mid not in selected:
                continue
            t0 = __import__('time').time()
            s = fn()
            y = s.render()
            if s.loop:
                assert y.shape[0] == s.body, (mid, y.shape, s.body)
            write_ogg(os.path.join(MUSIC_DIR, mid + '.ogg'), y)
            print('music %-14s %6.2fs  %2d bars @ %.2f bpm  (%.1fs)' % (
                mid, y.shape[0] / SR, s.bars, s.bpm, __import__('time').time() - t0), flush=True)
    if do_sfx:
        for sid, fn, target, _ in SFX:
            if selected and sid not in selected:
                continue
            x = master_sfx(fn(), target, loop=sid in SFX_LOOPS)
            write_ogg(os.path.join(SFX_DIR, sid + '.ogg'), x)
            print('sfx   %-16s %5.2fs' % (sid, len(x) / SR), flush=True)
    print('build time %.1fs' % (__import__('time').time() - t_all))


def one_shots_in_game():
    """The tracks audio_service.gd plays without looping."""
    with open(os.path.join(ROOT, 'game', 'scripts', 'autoload', 'audio_service.gd')) as f:
        m = re.search(r'const JINGLES := \[([^\]]*)\]', f.read())
    return set(re.findall(r'"(\w+)"', m.group(1))) if m else set()


ONE_SHOT_SECONDS = {'victory': (2.0, 6.0), 'defeat': (2.0, 6.0), 'polka': (8.0, 8.0)}


def verify_and_document(write_doc=True):
    problems = []
    rows_m, rows_s = [], []
    shots = {mid for mid, fn, _ in MUSIC if not music_meta(fn)['loop']}
    if shots != one_shots_in_game():
        problems.append('one-shot tracks %s, but audio_service.gd stops %s' % (sorted(shots), sorted(one_shots_in_game())))
    for mid, fn, desc in MUSIC:
        path = os.path.join(MUSIC_DIR, mid + '.ogg')
        if not os.path.exists(path):
            problems.append('missing ' + path)
            continue
        meta = music_meta(fn)
        a = analyse(path, 2, meta['loop'])
        if a['ch'] != 2 or a['sr'] != SR or a['codec'] != 'vorbis':
            problems.append('%s: bad format %s' % (mid, a))
        if meta['loop']:
            bars = a['samples'] / (meta['bar'] * meta['step'])
            if a['samples'] != meta['body'] or abs(bars - round(bars)) > 1e-9:
                problems.append('%s: loop length %d != %d (%.4f bars)' % (mid, a['samples'], meta['body'], bars))
            if a['seam'] > 3.0:
                problems.append('%s: loop seam jump %.2fx typical' % (mid, a['seam']))
        else:
            lo, hi = ONE_SHOT_SECONDS[mid]
            if not lo <= a['dur'] <= hi:
                problems.append('%s: %.2fs, a one-shot of %g to %g s expected' % (mid, a['dur'], lo, hi))
        if a['peak'] > -1.0:
            problems.append('%s: peak %.2f dBFS' % (mid, a['peak']))
        rows_m.append((mid, desc, meta, a))
    for sid, fn, target, desc in SFX:
        path = os.path.join(SFX_DIR, sid + '.ogg')
        if not os.path.exists(path):
            problems.append('missing ' + path)
            continue
        loop = sid in SFX_LOOPS
        a = analyse(path, 1, loop)
        if a['ch'] != 1 or a['sr'] != SR or a['codec'] != 'vorbis':
            problems.append('%s: bad format %s' % (sid, a))
        lim = SFX_LONG.get(sid, 1.5)
        if not loop and a['dur'] > lim + 0.01:
            problems.append('%s: too long %.2fs' % (sid, a['dur']))
        if sid.startswith('ui_') and a['dur'] > 0.12:
            problems.append('%s: ui sound longer than 120 ms' % sid)
        if sid == 'dialogue_blip' and a['dur'] > 0.04:
            problems.append('dialogue_blip longer than 40 ms')
        if loop and a['seam'] > 3.0:
            problems.append('%s: loop seam jump %.2fx typical' % (sid, a['seam']))
        if a['peak'] > -1.0:
            problems.append('%s: peak %.2f dBFS' % (sid, a['peak']))
        rows_s.append((sid, desc, loop, a))

    total = sum(r[3]['bytes'] for r in rows_m) + sum(r[3]['bytes'] for r in rows_s)
    print('\n%-16s %7s %5s %6s %7s %7s %7s %6s %7s' % ('id', 'dur', 'loop', 'bars', 'peak', 'rms', 'lufs', 'seam', 'KB'))
    for mid, _, meta, a in rows_m:
        print('%-16s %7.2f %5s %6s %7.2f %7.2f %7.2f %6s %7.0f' % (
            mid, a['dur'], 'yes' if meta['loop'] else 'no', meta['bars'] if meta['loop'] else '-', a['peak'], a['rms'],
            a['lufs'], '%.2f' % a['seam'] if a['seam'] is not None else '-', a['bytes'] / 1024))
    for sid, _, loop, a in rows_s:
        print('%-16s %7.3f %5s %6s %7.2f %7.2f %7.2f %6s %7.0f' % (
            sid, a['dur'], 'yes' if loop else 'no', '-', a['peak'], a['rms'], a['lufs'],
            '%.2f' % a['seam'] if a['seam'] is not None else '-', a['bytes'] / 1024))
    print('\nfiles: %d music + %d sfx, total %.2f MB' % (len(rows_m), len(rows_s), total / 1048576.0))
    if problems:
        print('PROBLEMS:\n  ' + '\n  '.join(problems))
    else:
        print('all checks passed')
    if write_doc:
        write_docs(rows_m, rows_s, total, problems)
    return problems


def write_docs(rows_m, rows_s, total, problems):
    L = []
    L.append('# BACKSTREET OATH - Audio Assets\n')
    L.append('All music and sound effects are **%s**. No samples, recordings or third-party material are used; '
             'every melody is an original composition written for this game.\n' % ORIGIN)
    L.append('Rebuild everything with `python3 tools/audio/gen_audio.py` (Python 3 + numpy + ffmpeg/libvorbis). '
             'Output is deterministic. Use `--only id1,id2` to rebuild single assets and `--verify` to re-run the checks '
             'and regenerate this file.\n')
    L.append('## Format\n')
    L.append('- Music: `game/assets/audio/music/<id>.ogg`, Ogg Vorbis q%d, 44.1 kHz **stereo**.' % OGG_QUALITY)
    L.append('- SFX: `game/assets/audio/sfx/<id>.ogg`, Ogg Vorbis q%d, 44.1 kHz **mono**.' % OGG_QUALITY)
    L.append('- Looping music is an exact whole number of bars; the file length *is* the loop. In Godot import the looping '
             'files with **Loop = on, Loop Offset = 0** (AudioStreamOggVorbis `loop = true`). `victory`, `defeat` '
             ', `polka` and `tape` are one-shots. The `*_loop` SFX also loop with offset 0.')
    L.append('- Seamless loops: the arrangement is rendered past the loop end and the tail is wrapped onto the start; '
             'echo, room reverb, EQ and limiting are applied circularly, so the last sample flows into the first.')
    L.append('- Levels: music is normalised to about -16 LUFS integrated (BS.1770 K-weighting; `safe_hub` and '
             '`walk_me_west` -17, `line`, `timetable` and `polka` about -17, `setback`/`defeat`/`tape`/`late_piano` -18 for their quieter mood, `crane` -15.5; `bigtop` and '
             '`bigtop_drums` share one fixed gain so that they can be crossfaded) with a soft limiter, peaks below -1 dBFS after encoding. '
             'One-shot SFX are normalised by momentary loudness per category (impacts loudest, UI and footsteps soft); '
             'ambient loops sit at -25..-28 LUFS so they can play under music.\n')
    L.append('Total size of all OGG files: **%.2f MB** (%d files).\n' % (total / 1048576.0, len(rows_m) + len(rows_s)))
    L.append('## Music\n')
    L.append('| id | file | duration | loop | bars | BPM | key | description | origin |')
    L.append('|---|---|---|---|---|---|---|---|---|')
    for mid, desc, meta, a in rows_m:
        L.append('| `%s` | `music/%s.ogg` | %.2f s | %s | %s | %.2f | %s | %s | %s |' % (
            mid, mid, a['dur'], 'yes' if meta['loop'] else 'no', meta['bars'] if meta['loop'] else '-',
            meta['bpm'], meta['key'], desc, ORIGIN))
    L.append('\nBPM values are exact: the 16th-note is a whole number of samples (nominal tempo nudged by < 0.3 %). '
             'In `line`, `timetable` and `polka` the tempo itself is exact instead: 90.000, 90.000 and 8.000 s; two bars of `timetable` are 300 ticks of the game.\n')
    L.append('## Sound effects\n')
    L.append('| id | file | duration | loop | description | origin |')
    L.append('|---|---|---|---|---|---|')
    for sid, desc, loop, a in rows_s:
        L.append('| `%s` | `sfx/%s.ogg` | %.3f s | %s | %s | %s |' % (sid, sid, a['dur'], 'yes' if loop else 'no', desc, ORIGIN))
    L.append('\n## Level report (measured from the decoded OGG files)\n')
    L.append('Peak = sample peak dBFS, RMS = whole-file RMS dBFS, LUFS = integrated loudness for loops / '
             'max momentary (300 ms) loudness for one-shots, Seam = |last-first sample| jump divided by the '
             '99th-percentile sample-to-sample step (values around 1 or below mean the loop point is inaudible).\n')
    L.append('| id | type | peak dBFS | RMS dBFS | LUFS | seam | size KB |')
    L.append('|---|---|---|---|---|---|---|')
    for mid, _, meta, a in rows_m:
        L.append('| `%s` | music | %.2f | %.2f | %.1f | %s | %.0f |' % (
            mid, a['peak'], a['rms'], a['lufs'], '%.2f' % a['seam'] if a['seam'] is not None else '-', a['bytes'] / 1024))
    for sid, _, loop, a in rows_s:
        L.append('| `%s` | sfx | %.2f | %.2f | %.1f | %s | %.0f |' % (
            sid, a['peak'], a['rms'], a['lufs'], '%.2f' % a['seam'] if a['seam'] is not None else '-', a['bytes'] / 1024))
    L.append('\nVerification: %s\n' % ('all checks passed (format, channels, sample rate, whole-bar loop lengths, '
                                        'loop seams, peaks <= -1 dBFS, SFX length limits).' if not problems
                                        else 'issues: ' + '; '.join(problems)))
    os.makedirs(os.path.dirname(DOC_PATH), exist_ok=True)
    with open(DOC_PATH, 'w') as f:
        f.write('\n'.join(L))
    print('wrote', DOC_PATH)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--only', default='', help='comma separated asset ids')
    ap.add_argument('--music', action='store_true', help='music only')
    ap.add_argument('--sfx', action='store_true', help='sfx only')
    ap.add_argument('--verify', action='store_true', help='skip building; verify files and rewrite the doc')
    ap.add_argument('--no-doc', action='store_true', help='do not rewrite docs/assets/AUDIO_ASSETS.md')
    a = ap.parse_args()
    sel = set(x for x in a.only.split(',') if x)
    known = {m[0] for m in MUSIC} | {s_[0] for s_ in SFX}
    if sel - known:
        sys.exit('unknown ids: ' + ', '.join(sorted(sel - known)))
    if not a.verify:
        do_m = not a.sfx or a.music
        do_s = not a.music or a.sfx
        build(sel, do_m, do_s)
    probs = verify_and_document(not a.no_doc)
    sys.exit(1 if probs else 0)


if __name__ == '__main__':
    main()
