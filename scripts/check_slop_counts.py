#!/usr/bin/env python3
"""Счётная часть анти-слоп чека: то, что проверяется механически.

Порог не абсолютный, а от размера страницы (eyebrow'ы — от числа секций),
поэтому считаем секции первыми.

Usage: python3 check_slop_counts.py <file.html|.jsx|.tsx> [...]
"""
import math
import re
import sys

SECTION = re.compile(r"<section\b", re.I)
# eyebrow: мелкий капслок с трекингом; в Tailwind это uppercase + tracking-*
EYEBROW = re.compile(r'class(?:Name)?\s*=\s*(["\'{])(.*?)\1', re.I | re.S)
# двухколоночная image+text секция — источник зигзага
GRID2 = re.compile(r"(?:grid-cols-2|md:grid-cols-2|lg:grid-cols-2)", re.I)
H1 = re.compile(r"<h1\b.*?</h1>(.*?)(?:<p\b[^>]*>(.*?)</p>)", re.I | re.S)
TAG = re.compile(r"<[^>]+>")
# полоса-акцент по одному краю (anti-slop-catalog.md «Карточка с цветной полосой-акцентом»):
# CSS border-<side> 2–8px, горизонтальная inset-тень, Tailwind border-l-4 и т.п.
# Заголовки h1–h6 (линейка над h2 в печатных доках) не считаем.
STYLE = re.compile(r"<style\b[^>]*>(.*?)</style>", re.I | re.S)
CSS_RULE = re.compile(r"([^{}]{1,400})\{([^{}]*)\}")
SIDE_BORDER = re.compile(r"border-(?:left|right|top|bottom)(?:-width)?\s*:\s*[2-8](?:\.\d+)?px", re.I)
SIDE_INSET = re.compile(r"inset\s+-?[2-8]px\s+0(?:px)?\s+0", re.I)
TW_SIDE = re.compile(r"\bborder-[ltrbse]-(?:2|4|8|\[\d)", re.I)


def analyze(text):
    sections = len(SECTION.findall(text)) or len(re.findall(r"<main\b|<article\b", text, re.I))
    eyebrows = 0
    for _, cls in EYEBROW.findall(text):
        low = cls.lower()
        if "uppercase" in low and "tracking" in low:
            eyebrows += 1

    # подряд идущие grid-2 секции
    blocks = re.split(r"<section\b", text, flags=re.I)[1:]
    run = best_run = 0
    for b in blocks:
        if GRID2.search(b) and re.search(r"<img|background-image|picsum", b, re.I):
            run += 1
            best_run = max(best_run, run)
        else:
            run = 0

    stripes = 0
    css = "\n".join(STYLE.findall(text)) or (text if not re.search(r"<[a-z]", text, re.I) else "")
    for sel, body in CSS_RULE.findall(css):
        if re.fullmatch(r"\s*(?:h[1-6][^,]*,?\s*)+", sel):
            continue
        if SIDE_BORDER.search(body) or SIDE_INSET.search(body):
            stripes += 1
    # inline; height:0 — это линия-образец в легенде, а не блок
    stripes += sum(1 for st in re.findall(r'style="([^"]*)"', text, re.I)
                   if SIDE_BORDER.search(st) and not re.search(r"height\s*:\s*0", st))
    stripes += sum(1 for _, cls in EYEBROW.findall(text) if TW_SIDE.search(cls))

    m = H1.search(text)
    sub_words = len(TAG.sub(" ", m.group(2)).split()) if m and m.group(2) else 0
    return sections, eyebrows, best_run, sub_words, stripes


def main(paths):
    failed = False
    for path in paths:
        text = open(path, encoding="utf-8", errors="replace").read()
        sections, eyebrows, zig, sub_words, stripes = analyze(text)
        cap = max(1, math.ceil(sections / 3)) if sections else 1
        checks = [
            (f"секций: {sections}", None),
            (f"eyebrow (uppercase+tracking): {eyebrows} при пороге {cap}", eyebrows <= cap),
            (f"зигзаг image+text подряд: {zig} при пороге 2", zig <= 2),
            (f"слов в подзаголовке hero: {sub_words} при пороге 20", sub_words <= 20),
            (f"полоса-акцент по краю блока (border-side 2–8px / inset-тень): {stripes} при пороге 0", stripes == 0),
        ]
        verdicts = [ok for _, ok in checks if ok is not None]
        ok_all = all(verdicts)
        failed |= not ok_all
        print(f"{'PASS' if ok_all else 'FAIL'}  {path}")
        for label, ok in checks:
            mark = "  · " if ok is None else ("  ok   " if ok else "  FAIL ")
            print(f"{mark}{label}")
    return 1 if failed else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
