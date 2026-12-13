#!/usr/bin/env python3
"""Mixage de la bande-son du film (numpy, local).

Assemble sur la timeline de film.json :
  - les dialogues (voices/*.wav) aux instants exacts des répliques ;
  - la musique de chaque séquence (boucle, fondu) ;
  - les ambiances (boucle, niveau bas) ;
  - les bruitages ponctuels ;
Sortie : audio/mix/piste_son.wav (stéréo 44.1 kHz) + audio/mix/par_sequence/*.wav
"""
import json, os, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SR = 44100


def read_wav(path):
    with wave.open(path) as w:
        sr = w.getframerate(); ch = w.getnchannels(); n = w.getnframes()
        data = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        data = data.reshape(-1, ch).mean(axis=1)
    if sr != SR:
        # ré-échantillonnage linéaire simple
        idx = np.arange(int(len(data) * SR / sr)) * (sr / SR)
        data = np.interp(idx, np.arange(len(data)), data).astype(np.float32)
    return data


def write_wav(path, stereo):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    x = np.clip(stereo, -1, 1)
    pcm = (x * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def loop_to(sig, n):
    if len(sig) == 0:
        return np.zeros(n, dtype=np.float32)
    reps = int(np.ceil(n / len(sig)))
    return np.tile(sig, reps)[:n]


def place(track, sig, at, gain=1.0, pan=0.0):
    i0 = int(at * SR)
    if i0 >= track.shape[0]:
        return
    i1 = min(track.shape[0], i0 + len(sig))
    seg = sig[:i1 - i0] * gain
    left = seg * (0.5 - pan * 0.35 + 0.15)
    right = seg * (0.5 + pan * 0.35 + 0.15)
    track[i0:i1, 0] += left
    track[i0:i1, 1] += right


def fade(sig, fin=1.0, fout=1.0):
    n = len(sig)
    a = np.ones(n, dtype=np.float32)
    fi = min(n, int(fin * SR)); fo = min(n, int(fout * SR))
    if fi: a[:fi] *= np.linspace(0, 1, fi)
    if fo: a[-fo:] *= np.linspace(1, 0, fo)
    return sig * a


def main():
    film = json.load(open(os.path.join(ROOT, "src", "story", "film.json"), encoding="utf-8"))
    lines = {l["id"]: l for l in film["lines"]}
    dur = film["duration"]
    n = int(dur * SR) + SR
    track = np.zeros((n, 2), dtype=np.float32)

    music_dir = os.path.join(ROOT, "music")
    sfx_dir = os.path.join(ROOT, "audio", "sfx")
    cache = {}

    def load(p):
        if p not in cache:
            cache[p] = read_wav(p) if os.path.exists(p) else None
        return cache[p]

    for sc in film["scenes"]:
        sc_len = sc["t1"] - sc["t0"]
        # musique : cues enchaînés, bouclés sur la séquence
        cues = [os.path.join(music_dir, c + ".wav") for c in sc.get("music", [])]
        cues = [c for c in cues if os.path.exists(c)]
        if cues:
            seg = np.concatenate([load(c) for c in cues])
            mus = loop_to(seg, int(sc_len * SR))
            mus = fade(mus, 1.5, 2.0) * 0.30
            place(track, mus, sc["t0"], 1.0)
        # ambiance
        for i, a in enumerate(sc.get("ambience", [])):
            p = os.path.join(sfx_dir, a + ".wav")
            if not os.path.exists(p):
                continue
            amb = loop_to(load(p), int(sc_len * SR))
            amb = fade(amb, 2.0, 2.0) * (0.20 if i == 0 else 0.10)
            place(track, amb, sc["t0"], 1.0, pan=(0.3 if i % 2 else -0.3))
        # bruitages de séquence (ponctuels, répartis)
        for k, s in enumerate(sc.get("sfx", [])):
            p = os.path.join(sfx_dir, s + ".wav")
            if not os.path.exists(p):
                continue
            sig = load(p)
            at = sc["t0"] + sc_len * (0.2 + 0.6 * (k + 1) / (len(sc["sfx"]) + 1))
            place(track, fade(sig, 0.05, 0.8), at, 0.30, pan=(-0.4 if k % 2 else 0.4))
        # dialogues
        for shot in sc["shots"]:
            for lid in shot["lines"]:
                l = lines[lid]
                p = os.path.join(ROOT, "voices", l["char"], lid + ".wav")
                if not os.path.exists(p):
                    continue
                voice = load(p)
                # petit gain selon le personnage
                g = {"narrateur": 0.75, "viktor": 0.85, "soren": 0.85, "elias": 0.9, "anna": 0.9}.get(l["char"], 0.85)
                pan = {"elias": -0.15, "anna": 0.2, "viktor": 0.1, "soren": -0.05, "narrateur": 0}.get(l["char"], 0)
                # position exacte = début de la réplique sur la timeline
                at = line_time(film, lid)
                place(track, voice, at, g, pan=pan)

    # master : normalisation douce + limiteur simple
    peak = np.max(np.abs(track)) or 1.0
    track = track / peak * 0.9
    track = np.tanh(track * 1.15) * 0.92
    out = os.path.join(ROOT, "audio", "mix", "piste_son.wav")
    write_wav(out, track)
    print("mixé:", out, "%.1f s" % (len(track) / SR))


_TIMES = {}


def load_times():
    film = json.load(open(os.path.join(ROOT, "src", "story", "film.json"), encoding="utf-8"))
    for l in film["lines"]:
        if "t" in l:
            _TIMES[l["id"]] = l["t"]


def line_time(film, lid):
    return _TIMES[lid]


load_times()


if __name__ == "__main__":
    main()
