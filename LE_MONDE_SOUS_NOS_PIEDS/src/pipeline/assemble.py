#!/usr/bin/env python3
"""LE MONDE SOUS NOS PIEDS - montage : séquences -> scènes -> plans -> timeline.

Lit  : src/story/script.json et lipsync.json, voices/*.wav
Écrit: src/story/film.json  (timeline complète, plans, caméra, sons, sous-titres)

Chaque unité du scénario (réplique ou beat visuel) devient une portion de plan.
Les plans changent de cadrage selon le contenu (dialogue seul, duo, foule, action).
"""
import json, os, random, wave

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FPS = 24
GAP = 0.35          # silence entre deux répliques
INTRO = 6.0         # carton d'ouverture du film
SEQ_GAP = 1.2       # respiration entre séquences
OUTRO = 10.0        # carton de fin


def wav_dur(p):
    with wave.open(p) as w:
        return w.getnframes() / w.getframerate()


# --- musique et ambiance par séquence (fichiers réellement générés) ---
MUSIC_MAP = {
    "S1": ["elias_main", "wonder_slow"], "S2": ["viktor_main", "danger_slow"],
    "S3": ["anna_main", "viktor_slow"], "S4": ["soren_main", "wonder_main"],
    "S5": ["danger_fast", "soren_slow"], "S6": ["wonder_main", "soren_slow"],
    "S7": ["danger_main", "viktor_slow"], "S8": ["wonder_main", "wonder_slow"],
    "S9": ["danger_fast", "elias_main"], "S10": ["anna_slow", "wonder_slow"],
    "S11": ["wonder_main", "soren_main"], "S12": ["viktor_main", "anna_main"],
    "S13": ["danger_fast", "danger_main"], "S14": ["danger_fast", "soren_slow"],
    "S15": ["elias_main", "anna_main", "wonder_slow"],
}
AMBIENCE_MAP = {
    "port_hamburg": ["sea", "wind"], "labo": ["fire", "wind"], "bibliotheque": ["wind"],
    "glacier": ["wind"], "grotte": ["drop", "wind"], "cathedrale_cristaux": ["crystal", "heart"],
    "jungle": ["creature", "wind"], "foret_lumineuse": ["wind"], "ocean": ["sea", "wind"],
    "cite": ["crowd", "heart"], "volcan": ["lava", "fire"], "tunnel": ["rockfall", "lava"],
}
SEQ_SFX = {
    "S1": ["sea", "steps"], "S5": ["thunder", "rain", "sea"], "S9": ["creature"],
    "S13": ["lava", "rockfall"], "S14": ["rockfall", "whoosh"], "S8": ["heart", "crystal"],
}


def main():
    script = json.load(open(os.path.join(ROOT, "src", "story", "script.json"), encoding="utf-8"))
    lines = {l["id"]: l for l in script["lines"]}
    dur_of = {}
    for l in script["lines"]:
        wav = os.path.join(ROOT, "voices", l["char"], l["id"] + ".wav")
        dur_of[l["id"]] = wav_dur(wav) if os.path.exists(wav) else 2.0
    random.seed(1889)

    # --- timeline des unités ---
    t = INTRO
    seq_times = []
    for seq in script["sequences"]:
        t0_seq = t
        units = []
        for u in seq["units"]:
            if u["kind"] == "line":
                l = lines[u["id"]]
                d = dur_of[l["id"]]
                units.append(dict(type="line", id=l["id"], t=round(t, 3), dur=round(d, 3),
                                  char=l["char"], speaker=l["speaker"], text=l["text"], emotion=l["emotion"]))
                t += d + GAP
            else:
                units.append(dict(type="beat", beat=u["beat"], t=round(t, 3), dur=u["seconds"], note=u.get("note", "")))
                t += u["seconds"]
        units.append(dict(type="beat", beat="end", t=round(t, 3), dur=SEQ_GAP, note=""))
        t += SEQ_GAP
        seq_times.append(dict(id=seq["id"], title=seq["title"], act=seq["act"], bg=seq["bg"],
                              cast=seq["cast"], t0=round(t0_seq, 3), t1=round(t, 3), units=units))
    total = t + OUTRO

    ZOOM = {"wide": 1.0, "medium": 1.25, "close": 1.7, "over": 1.3, "pov": 1.2, "track": 1.15,
            "pan": 1.1, "aerial": 0.95, "vista": 1.0, "action": 1.12, "detail": 1.65, "walk": 1.18,
            "storm": 1.05, "climb": 1.12, "descent": 1.05, "creature": 1.2, "crowd": 1.1,
            "volcano": 1.05, "run": 1.1, "boat": 1.05, "cave": 1.1, "end": 1.0}
    scenes = []
    for st in seq_times:
        shots, group = [], []
        def flush(group):
            if not group:
                return []
            speakers = []
            for g in group:
                if g["char"] not in speakers:
                    speakers.append(g["char"])
            kind = random.choice(["wide", "medium", "close", "medium", "close", "over"])
            shots.append(dict(t0=group[0]["t"], t1=round(group[-1]["t"] + group[-1]["dur"] + 0.25, 3),
                              kind=kind, chars=speakers, lines=[g["id"] for g in group], unit="dialogue"))
            return []
        for u in st["units"]:
            if u["type"] == "line":
                group.append(u)
                if len(group) >= 3:
                    group = flush(group)
            else:
                group = flush(group)
                if u["dur"] <= 0.6:
                    continue
                cast = st["cast"]
                if u["beat"] in ("vista", "crowd", "end", "storm", "volcano", "boat", "descent"):
                    chars = cast[:1]
                elif u["beat"] in ("action", "run", "climb", "creature"):
                    chars = cast[:2]
                else:
                    chars = cast[:2]
                shots.append(dict(t0=u["t"], t1=round(u["t"] + u["dur"], 3), kind=u["beat"],
                                  chars=chars, lines=[], unit="beat", note=u["note"]))
        flush(group)
        # fusion des plans trop courts (<1.2 s)
        merged = []
        for sh in shots:
            if merged and sh["t1"] - sh["t0"] < 1.2:
                merged[-1]["t1"] = sh["t1"]
                merged[-1]["lines"] += sh["lines"]
                for c in sh["chars"]:
                    if c not in merged[-1]["chars"]:
                        merged[-1]["chars"].append(c)
            else:
                merged.append(dict(sh))
        for k, sh in enumerate(merged):
            zoom = ZOOM.get(sh["kind"], 1.1)
            mode = k % 4
            if mode == 0:
                f, to = dict(x=960, y=540, z=zoom), dict(x=960, y=540, z=zoom * 1.06)
            elif mode == 1:
                f, to = dict(x=900, y=540, z=zoom), dict(x=1020, y=540, z=zoom)
            elif mode == 2:
                f, to = dict(x=960, y=520, z=zoom * 1.05), dict(x=960, y=560, z=zoom * 0.98)
            else:
                f, to = dict(x=1000, y=540, z=zoom), dict(x=920, y=540, z=zoom * 1.04)
            sh["cam"] = dict(**{"from": f, "to": to, "ease": "easeInOut"})
            sh["t0"] = round(sh["t0"], 3); sh["t1"] = round(sh["t1"], 3)
        scenes.append(dict(id=st["id"], title=st["title"], act=st["act"], bg=st["bg"],
                           cast=st["cast"], t0=st["t0"], t1=st["t1"], shots=merged,
                           music=MUSIC_MAP.get(st["id"], ["wonder_slow"]),
                           ambience=AMBIENCE_MAP.get(st["bg"], ["wind"]),
                           sfx=SEQ_SFX.get(st["id"], [])))

    # instants exacts des répliques (pour le mixage et les sous-titres)
    line_t = {}
    for st in seq_times:
        for u in st["units"]:
            if u["type"] == "line":
                line_t[u["id"]] = u["t"]
    out_lines = []
    for l in script["lines"]:
        d = dict(l)
        d["t"] = line_t.get(l["id"], 0.0)
        d["dur"] = round(dur_of[l["id"]], 3)
        out_lines.append(d)
    film = dict(title=script["title"], fps=FPS, width=1920, height=1080,
                duration=round(total, 3), intro=INTRO, outro=OUTRO, scenes=scenes, lines=out_lines)
    out = os.path.join(ROOT, "src", "story", "film.json")
    json.dump(film, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    print("film: %.1f s = %.1f min, %d scènes, %d plans" % (total, total / 60, len(scenes), sum(len(s["shots"]) for s in scenes)))


if __name__ == "__main__":
    main()
