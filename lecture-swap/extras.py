"""Shared end-of-chapter slides: English vocabulary tables, plus markdown export.

TERMS entries: (english, korean, page, spoken_sentence, meaning)
  spoken_sentence is read aloud as-is, so write it in Korean only (no Latin letters or symbols).
"""
import os


def vocab_slides(slide, terms, pages, per_slide=10, intro=None, outro=None):
    chunks = [terms[i:i + per_slide] for i in range(0, len(terms), per_slide)]
    for n, items in enumerate(chunks):
        rows = "".join(
            f'<tr class="hr" data-hl="{1 + i // 3}"><td style="text-align:left">{e}</td><td>{k}</td>'
            f'<td style="text-align:left;font-size:24px">{m}</td><td style="font-size:22px">{p}</td></tr>'
            for i, (e, k, p, sp, m) in enumerate(items))
        steps = [[(f"{e} — {k}", sp) for e, k, p, sp, m in items[i:i + 3]] for i in range(0, len(items), 3)]
        if n == 0 and intro:
            steps[0].insert(0, intro)
        if n == len(chunks) - 1 and outro:
            steps[-1].append(outro)
        slide(f"영단어 정리 ({n + 1}/{len(chunks)})", pages, "용어 정리", f"""
<table class="t sm" style="font-size:27px">
  <tr><th>English</th><th>우리말</th><th>뜻</th><th>쪽</th></tr>{rows}
</table>""", steps)


def write_vocab_md(path, title, terms):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines = [f"# {title} — 영단어", "", "| English | 우리말 | 뜻 | 쪽 |", "|---|---|---|---|"]
    lines += [f"| {e} | {k} | {m} | {p} |" for e, k, p, sp, m in terms]
    open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
