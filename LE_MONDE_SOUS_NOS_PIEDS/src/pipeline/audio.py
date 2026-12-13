#!/usr/bin/env python3
"""LE MONDE SOUS NOS PIEDS - moteur de musique et de bruitages.

Tout est synthétisé localement (aucun échantillon externe, aucune API) :
  - instruments : cordes (somme d'harmoniques + vibrato), piano, flûte,
    basse, chœur, timbale, harpe ;
  - thèmes par personnage (motifs réutilisés et variés par séquence) ;
  - bruitages : vent, mer, pluie, tonnerre, gouttes, lave, pas, roche,
    créature, cristal, cœur qui bat, foule chuchotante, souffle, feu.

Sortie : music/<cue>.wav et audio/sfx/<sfx>.wav, puis mix par séquence.
"""
import json, math, os, random, struct, wave

SR = 22050
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MUSIC = os.path.join(ROOT, "music")
SFX = os.path.join(ROOT, "audio", "sfx")

# ---------- notes ----------
NAMES = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def freq(note):
    """'A4' -> 440.0"""
    name = note[:-1]
    octv = int(note[-1])
    midi = 12 * (octv + 1) + NAMES[name]
    return 440.0 * 2 ** ((midi - 69) / 12)


# ---------- écriture WAV ----------
def write_wav(path, samples, sr=SR):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    peak = max(1e-9, max(abs(s) for s in samples))
    norm = min(1.0, 0.89 / peak) if peak > 0.89 else 1.0
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        frames = bytearray()
        for s in samples:
            v = int(max(-1.0, min(1.0, s * norm)) * 32767)
            frames += struct.pack("<h", v)
        w.writeframes(bytes(frames))


def buf(seconds, sr=SR):
    return [0.0] * int(seconds * sr)


def add(dst, src, at, gain=1.0):
    i0 = int(at * SR)
    for i, v in enumerate(src):
        j = i0 + i
        if 0 <= j < len(dst):
            dst[j] += v * gain
    return dst


# ---------- enveloppes ----------
def env_ad(n, attack, decay, curve=2.0):
    a = max(1, int(attack * SR)); out = [0.0] * n
    for i in range(n):
        if i < a:
            out[i] = (i / a) ** 0.7
        else:
            out[i] = math.exp(-((i - a) / SR) / max(1e-4, decay) * curve)
    return out


# ---------- instruments ----------
def strings(note, dur, vel=0.6, detune=0.004):
    f = freq(note); n = int(dur * SR); out = [0.0] * n
    harm = [(1, 0.5), (2, 0.26), (3, 0.14), (4, 0.09), (5, 0.05), (6, 0.03)]
    vib = 5.2
    for i in range(n):
        t = i / SR
        v = 1 + math.sin(2 * math.pi * vib * t) * 0.0035
        s = 0.0
        for h, a in harm:
            s += a * math.sin(2 * math.pi * f * h * v * t + h * 0.7)
            s += a * 0.5 * math.sin(2 * math.pi * f * h * (v + detune) * t)
        out[i] = s
    e = env_ad(n, 0.25, 1.6, 0.7)
    # fondu de fin
    rel = int(0.35 * SR)
    for i in range(n):
        g = e[i]
        if i > n - rel:
            g *= (n - i) / rel
        out[i] *= g * vel
    return out


def piano(note, dur, vel=0.6):
    f = freq(note); n = int(dur * SR); out = [0.0] * n
    for i in range(n):
        t = i / SR
        s = 0.0
        for h, a, d in [(1, 0.6, 1.4), (2, 0.3, 1.8), (3, 0.15, 2.4), (4, 0.08, 3.0), (5, 0.04, 3.6)]:
            s += a * math.sin(2 * math.pi * f * h * t) * math.exp(-d * t)
        out[i] = s
    rel = int(0.2 * SR)
    for i in range(max(0, n - rel), n):
        out[i] *= (n - i) / rel
    return [v * vel for v in out]


def flute(note, dur, vel=0.5):
    f = freq(note); n = int(dur * SR); out = [0.0] * n
    for i in range(n):
        t = i / SR
        breath = (random.random() * 2 - 1) * 0.02 * math.exp(-t * 6)
        v = 1 + math.sin(2 * math.pi * 5 * t) * 0.006
        s = math.sin(2 * math.pi * f * v * t) + 0.18 * math.sin(4 * math.pi * f * v * t) + breath
        out[i] = s
    e = env_ad(n, 0.12, 1.2, 0.9)
    rel = int(0.25 * SR)
    for i in range(n):
        g = e[i]
        if i > n - rel:
            g *= (n - i) / rel
        out[i] *= g * vel
    return out


def bass(note, dur, vel=0.6):
    f = freq(note); n = int(dur * SR); out = [0.0] * n
    for i in range(n):
        t = i / SR
        s = math.sin(2 * math.pi * f * t) + 0.4 * math.sin(4 * math.pi * f * t) + 0.15 * math.sin(6 * math.pi * f * t)
        out[i] = s * math.exp(-t * 0.6)
    rel = int(0.15 * SR)
    for i in range(max(0, n - rel), n):
        out[i] *= (n - i) / rel
    return [v * vel for v in out]


def choir(note, dur, vel=0.4):
    f = freq(note); n = int(dur * SR); out = [0.0] * n
    for i in range(n):
        t = i / SR
        s = 0.0
        for dt, ph in [(-0.006, 0.0), (0.0, 1.1), (0.007, 2.2)]:
            vv = 1 + math.sin(2 * math.pi * 4.7 * t + ph) * 0.004
            s += 0.33 * (math.sin(2 * math.pi * f * (vv + dt) * t) + 0.35 * math.sin(4 * math.pi * f * vv * t) + 0.15 * math.sin(6 * math.pi * f * vv * t))
        out[i] = s
    e = env_ad(n, 0.5, 2.2, 0.6)
    rel = int(0.6 * SR)
    for i in range(n):
        g = e[i]
        if i > n - rel:
            g *= (n - i) / rel
        out[i] *= g * vel
    return out


def timpani(note, dur, vel=0.8):
    f = freq(note) * 0.5; n = int(dur * SR); out = [0.0] * n
    for i in range(n):
        t = i / SR
        s = math.sin(2 * math.pi * f * t) * math.exp(-t * 2.2) + 0.4 * math.sin(2 * math.pi * f * 1.5 * t) * math.exp(-t * 3.5)
        s += (random.random() * 2 - 1) * 0.25 * math.exp(-t * 22)
        out[i] = s
    return [v * vel for v in out]


def harp(note, dur, vel=0.5):
    f = freq(note); n = int(dur * SR); out = [0.0] * n
    for i in range(n):
        t = i / SR
        s = 0.0
        for h, a, d in [(1, 0.5, 1.8), (2, 0.22, 2.4), (3, 0.1, 3.2), (4, 0.05, 4.0), (6, 0.03, 5.0)]:
            s += a * math.sin(2 * math.pi * f * h * t) * math.exp(-d * t)
        out[i] = s
    rel = int(0.25 * SR)
    for i in range(max(0, n - rel), n):
        out[i] *= (n - i) / rel
    return [v * vel for v in out]


def pad(note, dur, vel=0.35):
    # nappe synthétique : cordes filtrées + souffle lent
    s = strings(note, dur, vel, detune=0.008)
    n = len(s); out = [0.0] * n
    lp = 0.0
    for i in range(n):
        lp += (s[i] - lp) * 0.05
        out[i] = lp
    return out


INSTR = dict(strings=strings, piano=piano, flute=flute, bass=bass, choir=choir, timpani=timpani, harp=harp, pad=pad)


# ---------- motifs ----------
# Chaque thème : liste de (note, durée en temps, instrument)
THEMES = {
    # Elias : clair, montant, curieux (ré majeur)
    "elias": [("D5", 1, "piano"), ("F#5", 1, "piano"), ("A5", 1.5, "piano"), ("G5", 0.5, "piano"), ("F#5", 1, "piano"), ("E5", 2, "piano")],
    # Viktor : mineur, insistant (ré mineur, basse)
    "viktor": [("D4", 1, "bass"), ("F4", 1, "bass"), ("A4", 1, "bass"), ("D4", 1, "bass"), ("C4", 2, "bass")],
    # Anna : berceuse précise (la majeur)
    "anna": [("A4", 1, "harp"), ("E5", 1, "harp"), ("C#5", 1, "harp"), ("B4", 1, "harp"), ("A4", 2, "harp")],
    # Soren : grave et lent (mi mineur)
    "soren": [("E3", 2, "strings"), ("G3", 2, "strings"), ("B3", 2, "strings"), ("A3", 3, "strings")],
    # Merveille : cordes larges (sol majeur)
    "wonder": [("G4", 2, "strings"), ("B4", 2, "strings"), ("D5", 2, "strings"), ("E5", 3, "strings"), ("D5", 2, "strings")],
    # Danger : chromatique, timbale
    "danger": [("C4", 0.5, "strings"), ("C#4", 0.5, "strings"), ("D4", 0.5, "strings"), ("D#4", 0.5, "strings")],
}


def render_theme(name, repeats=1, tempo=84, gain=0.8):
    motif = THEMES[name]
    beat = 60.0 / tempo
    total = sum(d for _, d, _ in motif) * beat * repeats + 2.0
    out = buf(total)
    t = 0.0
    for r in range(repeats):
        for note, d, ins in motif:
            dur = d * beat
            sig = INSTR[ins](note, dur * 1.4, 0.55)
            add(out, sig, t, gain)
            # accompagnement : nappe sous le thème
            if r == 0 and ins in ("piano", "harp"):
                add(out, pad(note[:-1] + str(max(2, int(note[-1]) - 2)), dur * 1.6, 0.25), t, gain * 0.5)
            t += dur
    return out


# ---------- bruitages ----------
def sfx_wind(seconds=8.0, intensity=0.5):
    n = int(seconds * SR); out = [0.0] * n
    lp1 = lp2 = 0.0
    for i in range(n):
        t = i / SR
        w = (random.random() * 2 - 1)
        lp1 += (w - lp1) * 0.02
        lp2 += (lp1 - lp2) * 0.02
        mod = 0.55 + 0.45 * math.sin(2 * math.pi * 0.09 * t) * math.sin(2 * math.pi * 0.13 * t + 1)
        out[i] = lp2 * 3.2 * mod * intensity
    return out


def sfx_sea(seconds=10.0, intensity=0.6):
    n = int(seconds * SR); out = [0.0] * n
    lp = 0.0
    for i in range(n):
        t = i / SR
        w = (random.random() * 2 - 1)
        lp += (w - lp) * 0.06
        wave_ = 0.5 + 0.5 * math.sin(2 * math.pi * 0.12 * t)
        out[i] = lp * (0.35 + 0.65 * wave_ ** 2) * intensity
    return out


def sfx_rain(seconds=6.0):
    n = int(seconds * SR); out = [0.0] * n
    hp = 0.0
    for i in range(n):
        w = (random.random() * 2 - 1)
        hp = w - hp * 0.5
        out[i] = hp * 0.16
    return out


def sfx_thunder(seconds=3.5):
    n = int(seconds * SR); out = [0.0] * n
    lp = 0.0
    for i in range(n):
        t = i / SR
        w = (random.random() * 2 - 1)
        lp += (w - lp) * 0.012
        rumble = math.sin(2 * math.pi * 38 * t) * 0.25 * math.exp(-t * 0.8)
        out[i] = (lp * 4.0 + rumble) * math.exp(-t * 0.7) * min(1, t * 20)
    return out


def sfx_drop(repeats=6, spacing=1.2):
    total = repeats * spacing + 2
    out = buf(total)
    for k in range(repeats):
        f = 900 + random.random() * 400
        d = buf(0.9)
        for i in range(len(d)):
            t = i / SR
            d[i] = math.sin(2 * math.pi * f * t) * math.exp(-t * 9)
        add(out, d, k * spacing + random.random() * 0.3, 0.35)
        # écho lointain
        add(out, d, k * spacing + 1.1, 0.14)
        add(out, d, k * spacing + 2.3, 0.06)
    return out


def sfx_lava(seconds=8.0):
    n = int(seconds * SR); out = [0.0] * n
    lp = 0.0
    for i in range(n):
        t = i / SR
        w = (random.random() * 2 - 1)
        lp += (w - lp) * 0.01
        bub = math.sin(2 * math.pi * (30 + 8 * math.sin(t * 0.7)) * t) * 0.2
        out[i] = (lp * 5 + bub) * (0.6 + 0.4 * math.sin(t * 1.3))
    return out


def sfx_steps(count=10, surface="stone"):
    out = buf(count * 0.55 + 1)
    for k in range(count):
        d = buf(0.25)
        for i in range(len(d)):
            t = i / SR
            w = (random.random() * 2 - 1)
            d[i] = (w * math.exp(-t * 40) + math.sin(2 * math.pi * (surface == "stone" and 120 or 90) * t) * math.exp(-t * 25)) * 0.5
        add(out, d, k * 0.55 + random.random() * 0.05, 0.45)
    return out


def sfx_rockfall(seconds=4.0):
    n = int(seconds * SR); out = [0.0] * n
    for k in range(9):
        at = random.random() * seconds * 0.8
        f = 60 + random.random() * 120
        d = buf(1.2)
        for i in range(len(d)):
            t = i / SR
            w = (random.random() * 2 - 1)
            d[i] = (math.sin(2 * math.pi * f * t) * 0.5 + w * 0.3) * math.exp(-t * 4)
        add(out, d, at, 0.4)
    return out


def sfx_creature(seconds=2.5):
    n = int(seconds * SR); out = [0.0] * n
    for i in range(n):
        t = i / SR
        f = 70 + 40 * math.sin(t * 3) + 20 * math.sin(t * 11)
        growl = math.sin(2 * math.pi * f * t) * 0.4
        noise = (random.random() * 2 - 1) * 0.12
        out[i] = (growl + noise) * math.exp(-t * 0.9) * min(1, t * 8)
    return out


def sfx_crystal(seconds=5.0):
    n = int(seconds * SR); out = [0.0] * n
    notes = ["A5", "C#6", "E6", "A6"]
    for k, nt in enumerate(notes):
        f = freq(nt)
        d = buf(3.0)
        for i in range(len(d)):
            t = i / SR
            d[i] = (math.sin(2 * math.pi * f * t) + 0.3 * math.sin(4 * math.pi * f * t)) * math.exp(-t * 1.6)
        add(out, d, k * 0.6, 0.22)
    return out


def sfx_heart(beats=5):
    out = buf(beats * 1.1 + 1)
    for k in range(beats):
        d = buf(0.5)
        for i in range(len(d)):
            t = i / SR
            d[i] = math.sin(2 * math.pi * 52 * t) * math.exp(-t * 8)
        add(out, d, k * 1.1, 0.8)
        add(out, d, k * 1.1 + 0.28, 0.4)
    return out


def sfx_crowd(seconds=6.0):
    n = int(seconds * SR); out = [0.0] * n
    lp = 0.0
    for i in range(n):
        t = i / SR
        w = (random.random() * 2 - 1)
        lp += (w - lp) * 0.08
        mod = 0.5 + 0.5 * math.sin(2 * math.pi * 0.5 * t) * math.sin(2 * math.pi * 0.31 * t + 2)
        out[i] = lp * mod * 0.35
    return out


def sfx_fire(seconds=6.0):
    n = int(seconds * SR); out = [0.0] * n
    lp = 0.0
    for i in range(n):
        w = (random.random() * 2 - 1)
        lp += (w - lp) * 0.15
        crack = 1.0 if random.random() < 0.0015 else 0.0
        out[i] = lp * 0.3 + crack * (random.random() * 2 - 1) * 0.7
    return out


def sfx_whoosh(seconds=1.2):
    n = int(seconds * SR); out = [0.0] * n
    lp = 0.0
    for i in range(n):
        t = i / SR
        w = (random.random() * 2 - 1)
        lp += (w - lp) * (0.02 + 0.2 * (t / seconds))
        env = math.sin(math.pi * t / seconds) ** 2
        out[i] = lp * env * 1.4
    return out


SFX_DEFS = {
    "wind": sfx_wind, "sea": sfx_sea, "rain": sfx_rain, "thunder": sfx_thunder,
    "drop": sfx_drop, "lava": sfx_lava, "steps": sfx_steps, "rockfall": sfx_rockfall,
    "creature": sfx_creature, "crystal": sfx_crystal, "heart": sfx_heart, "crowd": sfx_crowd,
    "fire": sfx_fire, "whoosh": sfx_whoosh,
}


def main():
    random.seed(1889)
    # musique : un cue par thème (plusieurs variations)
    os.makedirs(MUSIC, exist_ok=True)
    for name in THEMES:
        for tempo, reps, tag in [(84, 2, "main"), (104, 2, "fast"), (64, 1, "slow")]:
            path = os.path.join(MUSIC, f"{name}_{tag}.wav")
            if os.path.exists(path):
                continue
            write_wav(path, render_theme(name, reps, tempo, gain=0.7))
            print("musique", path, flush=True)
    # bruitages
    os.makedirs(SFX, exist_ok=True)
    for name, fn in SFX_DEFS.items():
        path = os.path.join(SFX, f"{name}.wav")
        if os.path.exists(path):
            continue
        write_wav(path, fn())
        print("sfx", path, flush=True)


if __name__ == "__main__":
    main()
