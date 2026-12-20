"""Build the lecture video.

usage:  python3 -I build.py MODEL_DIR [--voice F1] [--only-html]
  MODEL_DIR : local copy of huggingface.co/Supertone/supertonic-2
Outputs go to ./out (deck.html, frames/, audio/, lecture.mp4).
"""
import argparse, hashlib, html, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import importlib  # noqa: E402
SLIDES, CHAPTER = [], ""
from svgkit import defs  # noqa: E402

OUT = os.path.join(HERE, "out")
FPS = 30
PAUSE_SENT, PAUSE_STEP, PAUSE_SLIDE, LEAD_SLIDE = 0.40, 0.35, 0.70, 0.35

# ------------------------------------------------------------------ speech text normalisation
D = "영일이삼사오육칠팔구"


def _group4(n):
    s = ""
    for unit, val in (("천", 1000), ("백", 100), ("십", 10), ("", 1)):
        d = n // val % 10
        if d:
            s += ("" if (d == 1 and unit) else D[d]) + unit
    return s


def sino(n):
    if n == 0:
        return "영"
    out = ""
    for unit, val in (("조", 10 ** 12), ("억", 10 ** 8), ("만", 10 ** 4), ("", 1)):
        g = n // val % 10000
        if g:
            out += ("" if (g == 1 and unit == "만") else _group4(g)) + unit
    return out


def read_number(m):
    whole = int(m.group(1).replace(",", ""))
    s = sino(whole)
    frac = (m.group(2) or "")[1:].rstrip("0")
    if frac:
        s += " 점 " + "".join(D[int(c)] for c in frac)
    return " " + s + " "


WORDS = [("SOFR", "소파"), ("LIBOR", "리보"), ("FRA", "에프알에이"), ("OTC", "오티씨"), ("CF", "씨에프"),
         ("bp", " 비피"), ("bid", "비드"), ("ask", "애스크"), ("offer", "오퍼"), ("%", " 퍼센트"),
         ("'", ""), ("·", ", ")]


LETTERS = dict(A="에이", B="비", C="씨", F="에프", K="케이", M="엠", P="피", R="알", S="에스", T="티",
               V="브이", X="엑스", Y="와이", E="이", D="디", N="엔", Z="제트", t="티", w="더블유", v="브이", x="엑스", a="에이", b="비", f="에프", k="케이", n="엔", h="에이치", u="유", d="디", c="씨", p="피", r="알", m="엠", e="이")
GREEK = {"β": " 베타 ", "α": " 알파 ", "η": " 에타 ", "τ": " 타우 ", "ε": " 엡실론 ", "σ": " 시그마 ", "λ": " 람다 "}
EXTRA_WORDS = []


def to_speech(t):
    t = re.sub(r"<[^>]+>", " ", t)
    for a, b in EXTRA_WORDS:
        t = t.replace(a, b)
    t = re.sub(r"(\d+)월", lambda m: {"6": "유월", "10": "시월"}.get(m.group(1), sino(int(m.group(1))) + "월"), t)
    for a, b in WORDS:
        t = t.replace(a, b)
    for a, b in GREEK.items():
        t = t.replace(a, b)
    t = re.sub(r"(?<![A-Za-z])[A-Za-z](?![A-Za-z])", lambda m: LETTERS.get(m.group(0), m.group(0)), t)
    t = re.sub(r"(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?", read_number, t)
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r" ([,.?!])", r"\1", t).strip()
    left = re.findall(r"[A-Za-z]+", t)
    if left:
        print("  ! latin left in speech:", left, "|", t)
    return t


# ------------------------------------------------------------------ frames
def frames():
    out = []
    for si, s in enumerate(SLIDES):
        for st, sents in enumerate(s["steps"], start=1):
            for k, sent in enumerate(sents):
                cap, sp = (sent if isinstance(sent, tuple) else (sent, sent))
                out.append(dict(slide=si, step=st, cap=cap, speech=to_speech(sp),
                                first_of_slide=(st == 1 and k == 0),
                                last_of_step=(k == len(sents) - 1),
                                last_of_slide=(st == len(s["steps"]) and k == len(sents) - 1)))
    return out


def write_html():
    css = open(os.path.join(HERE, "deck.css")).read()
    secs = []
    for i, s in enumerate(SLIDES):
        head = "" if not s["title"] else (
            f'<header><div class="chap">{CHAPTER} · {s["sect"]}</div><h2>{s["title"]}</h2>'
            + (f'<div class="pg">교재 p.{s["page"]}</div>' if s["page"] else '') + '</header>')
        body = s["body"] if not s["title"] else f'<div class="body">{s["body"]}</div>'
        secs.append(f'<section class="slide {s["cls"]}" id="s{i}">{head}{body}</section>')
    js = r"""
function inList(v, n){ return v.split(/\s+/).map(Number).includes(n); }
window.setState = function(slide, step, cap, prog){
  document.querySelectorAll('.slide').forEach(e => e.classList.toggle('on', e.id === 's' + slide));
  const root = document.getElementById('s' + slide);
  root.querySelectorAll('[data-from]').forEach(e => e.classList.toggle('hidden', step < +e.dataset.from));
  root.querySelectorAll('[data-only]').forEach(e => e.classList.toggle('hidden', !inList(e.dataset.only, step)));
  root.querySelectorAll('[data-hl]').forEach(e => e.classList.toggle('hl', inList(e.dataset.hl, step)));
  document.getElementById('cap').innerHTML = cap;
  document.getElementById('prog').style.width = (prog * 100) + '%';
};"""
    page = (f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{css}</style></head><body>'
            + '<svg width="0" height="0" style="position:absolute">' + defs() + '</svg>' + "".join(secs) + '<div id="prog"></div><div id="cap"></div>'
            f"<script>{js}</script></body></html>")
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "deck.html"), "w").write(page)


# ------------------------------------------------------------------ audio
def synth_all(fr, model_dir, voice, speed):
    import numpy as np
    import soundfile as sf
    from tts import Supertonic
    adir = os.path.join(OUT, "audio")
    os.makedirs(adir, exist_ok=True)
    tts = None
    for i, f in enumerate(fr):
        key = hashlib.sha1(f"{voice}|{speed}|{f['speech']}".encode()).hexdigest()[:16]
        path = os.path.join(adir, f"{key}.wav")
        if not os.path.exists(path):
            if tts is None:
                tts = Supertonic(model_dir)
                style = tts.style(voice)
            wav = tts.synth(f["speech"], style, speed=speed, steps=10, seed=i)
            wav = wav / max(1e-6, np.abs(wav).max()) * 0.9
            sf.write(path, wav, tts.sr)
            print(f"  tts {i + 1}/{len(fr)}  {len(wav) / tts.sr:.1f}s  {f['speech'][:40]}")
        f["wav"] = path


def assemble(fr):
    import numpy as np
    import soundfile as sf
    chunks, sr = [], None
    total = 0
    for f in fr:
        w, sr = sf.read(f["wav"], dtype="float32")
        lead = LEAD_SLIDE if f["first_of_slide"] else 0.0
        tail = PAUSE_SENT + (PAUSE_STEP if f["last_of_step"] else 0) + (PAUSE_SLIDE if f["last_of_slide"] else 0)
        dur = lead + len(w) / sr + tail
        nfr = max(1, round(dur * FPS))
        f["nframes"] = nfr
        n = int(round(nfr / FPS * sr))
        seg = np.zeros(n, np.float32)
        a = int(lead * sr)
        seg[a:a + len(w)] = w[: max(0, n - a)]
        chunks.append(seg)
        total += nfr
    audio = np.concatenate(chunks)
    sf.write(os.path.join(OUT, "narration.wav"), audio, sr)
    return total / FPS


def render_png(fr):
    fdir = os.path.join(OUT, "frames")
    shutil.rmtree(fdir, ignore_errors=True)
    os.makedirs(fdir)
    tot = sum(f.get("nframes", 1) for f in fr)
    acc = 0
    states = []
    for i, f in enumerate(fr):
        states.append(dict(slide=f["slide"], step=f["step"], cap=f["cap"], prog=acc / tot, file=f"{i:04d}.png"))
        acc += f.get("nframes", 1)
    json.dump(states, open(os.path.join(OUT, "states.json"), "w"), ensure_ascii=False)
    subprocess.run(["node", os.path.join(HERE, "render.js"), os.path.join(OUT, "deck.html"),
                    os.path.join(OUT, "states.json"), fdir], check=True)


def encode(fr):
    sdir = os.path.join(OUT, "segs")
    shutil.rmtree(sdir, ignore_errors=True)
    os.makedirs(sdir)
    fdir = os.path.join(OUT, "frames")
    lst = []
    common = ["-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-tune", "stillimage", "-crf", "20",
              "-pix_fmt", "yuv420p", "-an"]
    for i, f in enumerate(fr):
        cur = os.path.join(fdir, f"{i:04d}.png")
        out = os.path.join(sdir, f"{i:04d}.mp4")
        n = f["nframes"]
        prev = fr[i - 1] if i else None
        fade = 0.0
        if prev is None or prev["slide"] != f["slide"]:
            fade = 0.5
        elif prev["step"] != f["step"]:
            fade = 0.3
        if fade and i:
            p = os.path.join(fdir, f"{i - 1:04d}.png")
            cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-i", p,
                   "-loop", "1", "-framerate", str(FPS), "-i", cur, "-filter_complex",
                   f"[0][1]xfade=transition=fade:duration={fade}:offset=0,format=yuv420p",
                   "-frames:v", str(n)] + common + [out]
        else:
            cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-i", cur,
                   "-frames:v", str(n)] + common + [out]
        subprocess.run(cmd, check=True)
        lst.append(f"file '{out}'")
    open(os.path.join(OUT, "segs.txt"), "w").write("\n".join(lst) + "\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i",
                    os.path.join(OUT, "segs.txt"), "-c", "copy", os.path.join(OUT, "video.mp4")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(OUT, "video.mp4"), "-i",
                    os.path.join(OUT, "narration.wav"), "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
                    os.path.join(OUT, "lecture.mp4")], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model_dir", nargs="?")
    ap.add_argument("--lecture", default="lecture", help="content module (lecture, lecture_ch7, ...)")
    ap.add_argument("--voice", default="F1")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--only-html", action="store_true", help="render slide PNGs only (preview)")
    a = ap.parse_args()
    global SLIDES, CHAPTER, OUT
    mod = importlib.import_module(a.lecture)
    SLIDES, CHAPTER = mod.SLIDES, getattr(mod, "CHAPTER", "제6장 스왑")
    EXTRA_WORDS[:] = getattr(mod, "WORDS", [])
    if a.lecture != "lecture":
        OUT = os.path.join(HERE, "out_" + a.lecture.replace("lecture_", ""))
    write_html()
    fr = frames()
    print(f"{len(SLIDES)} slides, {len(fr)} narration frames")
    if a.only_html:
        render_png(fr)
        return
    synth_all(fr, a.model_dir, a.voice, a.speed)
    dur = assemble(fr)
    print(f"total {dur / 60:.1f} min")
    render_png(fr)
    encode(fr)
    print("done ->", os.path.join(OUT, "lecture.mp4"))


if __name__ == "__main__":
    main()
