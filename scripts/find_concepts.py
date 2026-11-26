"""Концепты под бриф: витрины дизайнеров (Dribbble, Cosmos) по словам предмета → лист карточек. Идёт до find_refs.py.

python3 scripts/find_concepts.py --subject "coffee shop,roastery" --out <проект>/work/concepts [--n 8]

Выход в --out: shots/NN.png (карточка), sheet.png (лист, его и смотрит модель), concepts.md (номер на листе → ссылка,
площадка, запрос). Концепт не проверен продуктом, поэтому лист даёт гипотезы направления, а проверяет их find_refs.py
на живых сайтах. Behance, Muzli и Huaban 26.11.2026 отдали headless-браузеру антибот или пустую страницу,
к ним ручной путь через браузер по references/refs/navigate.md.
"""
import argparse, json, os, subprocess, sys
from pathlib import Path
from PIL import Image, ImageStat
from find_refs import HERE, pw_path


def blank(png):
    # Недогруженная карточка — ровная заливка плейсхолдера без деталей.
    return max(ImageStat.Stat(Image.open(png).convert('RGB')).stddev) < 6


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--subject', required=True, help='2–4 запроса мира предмета через запятую, по-английски: "coffee shop,roastery"')
    ap.add_argument('--out', required=True, help='папка в work/ проекта, например <проект>/work/concepts')
    ap.add_argument('--n', type=int, default=8, help='карточек с каждой площадки на запрос')
    a = ap.parse_args()
    queries = [w.strip() for w in a.subject.split(',') if w.strip()]
    if not queries:
        sys.exit('--subject пуст')
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PW_PATH=pw_path() or '')
    subprocess.run(['node', str(HERE / 'concepts.mjs'), str(out), str(a.n), *queries],
                   env=env, check=True, timeout=120 + 90 * 2 * len(queries))
    found = json.loads((out / 'concepts.json').read_text())
    live = []
    for c in found:
        png = out / 'shots' / f"{c['n']:02d}.png"
        if png.is_file() and not blank(png):
            live.append(c)
        else:
            print(f"пусто {c['url']}", file=sys.stderr); png.unlink(missing_ok=True)
    if not live:
        sys.exit('ни одной карточки: проверь сеть и PW_PATH, разметку площадок сверь во встроенном браузере')
    # Сквозная нумерация без дыр от отброшенных кадров: номер на листе = номер в concepts.md.
    for i, c in enumerate(live, 1):
        (out / 'shots' / f"{c['n']:02d}.png").rename(out / 'shots' / f'_{i:02d}.png'); c['n'] = i
    for c in live:
        (out / 'shots' / f"_{c['n']:02d}.png").rename(out / 'shots' / f"{c['n']:02d}.png")
    (out / 'concepts.json').write_text(json.dumps(live, ensure_ascii=False, indent=1))

    shots = [str(out / 'shots' / f"{c['n']:02d}.png") for c in live]
    subprocess.run([sys.executable, str(HERE / 'contact_sheet.py'), '--cols', '4', '--frame', '626x470',
                    *shots, str(out / 'sheet.png')], check=True)
    rows = [f"| {c['n']:02d} | {c['url']} | {c['platform']} | {c['query']} | {c['title'].replace('|', '/')[:80]} |" for c in live]
    (out / 'concepts.md').write_text(
        f"# Концепты: {a.subject}\n\n| № | ссылка | площадка | запрос | подпись |\n|---|---|---|---|---|\n" + '\n'.join(rows) + '\n')
    print(out / 'sheet.png')
    print(out / 'concepts.md')


if __name__ == '__main__':
    main()
