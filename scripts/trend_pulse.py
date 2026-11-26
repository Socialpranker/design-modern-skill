"""Ежемесячный замер трендов: свежие сайты агрегаторов по всем категориям → первые экраны → доли метрик → срез в references/trends.md.

python3 scripts/trend_pulse.py [--per 6] [--days N] [--dry-run]

Окно: сайты, добавленные на агрегатор после прошлого среза (первый срез и пропуск дольше квартала: --days, по умолчанию 60).
Кадры пишутся в work/trends/<дата>/NN.png (папка вне git), в trends.md идут только числа и URL.
Порядок выдачи проверен 25.11.2026 по датам в разметке: Awwwards (createdAt карточки), One Page Love (datePublished
страницы поста), Recent (publishedAt) отдают от новых к старым. Httpster исключён: последняя публикация 26.05.2025.
Recent с 04.07.2026 не публикует новое и в свежее окно не попадает, пока не оживёт; в срезе он виден нулём.
Сеть и chrome-headless-shell нужны вне песочницы; сайты снимаются по одному процессу, машина общая.
"""
import argparse, datetime as dt, json, os, re, subprocess, sys
from collections import Counter

import find_refs as fr
from find_refs import AWW, OPL, REC, BASE, CATEGORY, HERE
from moodboard import metrics

SKILL = HERE.parent
TRENDS = SKILL / 'references' / 'trends.md'
AGGS = (AWW, OPL, REC)  # HTT исключён: мёртвый с мая 2025
FIELDS = ('светлота', 'цвет', 'плотность', 'фон', 'акцент')
HEAD = '''# Замер трендов

Срезы пишет `scripts/trend_pulse.py` раз в месяц: свежие сайты Awwwards, One Page Love и Recent по всем категориям
`find_refs.py`, первый экран 1440×900, метрики `moodboard.py`. Доли считаются по живым кадрам; «Δ» в процентных пунктах
к прошлому срезу. Это замер выдачи агрегаторов, то есть вкуса их редакторов, а не всего веба.
Поля: светлота, цвет (насыщенность), плотность (доля пикселей мимо фона), фон (самый частый цвет), акцент
(тон самого насыщенного цвета палитры, «нет», если насыщенного цвета нет).
'''


def day(ts_or_iso):
    if isinstance(ts_or_iso, (int, float)):
        return dt.datetime.fromtimestamp(ts_or_iso, dt.timezone.utc).date()
    return dt.date.fromisoformat(ts_or_iso[:10])


# Парсеры с датой: (url сайта, дата добавления на агрегатор). Регэкспы сверены со страницами 25.11.2026.
def dated_aww(h):
    out = []
    for seg in h.split('js-collectable"')[1:]:
        c = re.search(r'&quot;createdAt&quot;:(\d+)', seg)
        u = re.search(r'figure-rollover__bt"\s+href="(https?://[^"]+)"', seg)
        if c and u:
            out.append((u[1], day(int(c[1]))))
    return out


def dated_rec(h):
    starts = [m.start() for m in re.finditer(r'\{id:"[a-z0-9]+",slug:"[^"]*",title:"[^"]*",format:"site"', h)]
    out = []
    for a, b in zip(starts, starts[1:] + [len(h)]):
        seg = h[a:b]
        u = re.search(r'type:"website",url:"(https?://[^"]+)"', seg)
        p = re.search(r'publishedAt:(\d+)', seg)
        if u and p:
            out.append((u[1], day(int(p[1]) / 1000)))
    return out


def dated_opl(h, since):
    # Даты в выдаче нет, она на странице поста; выдача от новых к старым, поэтому читаем до первого поста старше окна.
    out, post = [], None
    for m in re.finditer(r'href="(https://onepagelove\.com/[a-z0-9-]+)" title|href="(https?://[^"]+)\?ref=onepagelove"', h):
        if m[1]:
            post = m[1]
        elif post:
            try:
                d = re.search(r'"datePublished":\s*"([^"]+)"', fr.fetch(post))
            except Exception as e:
                print(f'{post}: {e}', file=sys.stderr); d = None
            if not d:
                continue
            out.append((m[2], day(d[1]))); post = None
            if out[-1][1] < since:
                break
    return out


def candidates(since, per):
    cache, seen, plan = {}, set(), {}
    for cat, filters in CATEGORY.items():
        queues = []
        for agg in AGGS:
            if agg not in filters:
                continue
            url = BASE[agg].format(filters[agg])
            if url not in cache:
                try:
                    h = fr.fetch(url)
                    cache[url] = dated_opl(h, since) if agg == OPL else dated_aww(h) if agg == AWW else dated_rec(h)
                except Exception as e:  # агрегатор лёг: срез идёт без него, в шапке он будет с нулём
                    print(f'{agg} {url}: {e}', file=sys.stderr); cache[url] = []
            fresh = [(u, d) for u, d in cache[url] if d >= since and not fr.NOT_SITES.search(u)]
            print(f'{cat:10} {agg:12} {len(fresh):3} свежих из {len(cache[url]):3}', file=sys.stderr)
            queues.append([(u, d, agg) for u, d in fresh])
        # По кругу между агрегаторами, запас ×2 под мёртвые сайты и заглушки.
        picked = []
        for i in range(max((len(q) for q in queues), default=0)):
            for q in queues:
                if i < len(q) and fr.host(q[i][0]) not in seen and len(picked) < per * 2:
                    seen.add(fr.host(q[i][0])); picked.append(q[i])
        plan[cat] = picked
    return plan


def hue_name(h):
    deg = h * 360
    for top, name in ((15, 'красный'), (45, 'оранжевый'), (70, 'жёлтый'), (165, 'зелёный'), (200, 'бирюзовый'),
                      (255, 'синий'), (290, 'фиолетовый'), (340, 'розовый'), (361, 'красный')):
        if deg < top:
            return name


def hsv(hexc):
    import colorsys
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return colorsys.rgb_to_hsv(r, g, b)


def palette_fields(pal):
    h, s, v = hsv(pal[0][0])
    if s >= 0.35 and v >= 0.3:
        bg = 'цветной'
    elif v < 0.25:
        bg = 'тёмный'
    elif v > 0.9 and s < 0.05:
        bg = 'белый'
    elif v > 0.7:
        r, _, b = (int(pal[0][0][i:i + 2], 16) for i in (1, 3, 5))
        bg = 'светлый тёплый' if r > b + 4 else 'светлый холодный' if b > r + 4 else 'светлый нейтральный'
    else:
        bg = 'средний'
    sat = [(hsv(c)[1], c) for c, _ in pal if hsv(c)[1] >= 0.35 and hsv(c)[2] >= 0.25]
    return dict(фон=bg, акцент=hue_name(hsv(max(sat)[1])[0]) if sat else 'нет')


def shares(items):
    n = len(items)
    return {f: {k: round(100 * v / n) for k, v in Counter(i[f] for i in items).most_common()} for f in FIELDS}


def previous():
    if not TRENDS.is_file():
        return None, None
    found = re.findall(r'<!-- pulse (\{.*?\}) -->', TRENDS.read_text())
    if not found:
        return None, None
    last = json.loads(found[-1])
    return dt.date.fromisoformat(last['date']), last['shares']


def render(today, since, items, plan, prev_date, prev, per_agg, missed):
    sh = shares(items)
    lines = [f'\n## Срез {today}\n',
             f'Окно: добавлены на агрегатор с {since} по {today}. Кадров {len(items)}, мимо {missed} '
             f'(не открылся, таймаут, заглушка). По агрегаторам: '
             + ', '.join(f'{a} {per_agg.get(a, 0)}' for a in AGGS) + '. '
             + f'Средние: lum {sum(i["lum"] for i in items) / len(items):.2f}, '
               f'sat {sum(i["sat"] for i in items) / len(items):.2f}, busy {sum(i["busy"] for i in items) / len(items):.2f}. '
             + (f'Сравнение со срезом {prev_date}.' if prev else 'Прошлого среза нет, Δ появится со следующего.') + '\n',
             '| поле | значение | доля | Δ п.п. |', '|---|---|---|---|']
    for f in FIELDS:
        keys = list(sh[f]) + [k for k in (prev or {}).get(f, {}) if k not in sh[f]]
        for k in keys:
            now = sh[f].get(k, 0)
            d = now - prev[f].get(k, 0) if prev else None
            lines.append(f'| {f} | {k} | {now}% | {"—" if d is None else f"{d:+d}"} |')
    lines += ['', '| категория | кадров | тёмный | цветной | воздух | частый акцент |', '|---|---|---|---|---|---|']
    for cat in CATEGORY:
        g = [i for i in items if i['cat'] == cat]
        if g:
            pct = lambda f, v: f"{round(100 * sum(i[f] == v for i in g) / len(g))}%"
            acc = Counter(i['акцент'] for i in g if i['акцент'] != 'нет').most_common(1)
            lines.append(f"| {cat} | {len(g)} | {pct('светлота', 'тёмный')} | {pct('цвет', 'цветной')} | "
                         f"{pct('плотность', 'воздух')} | {acc[0][0] if acc else 'нет'} |")
    lines += ['', f'Кадры: `work/trends/{today}/NN.png` (вне git, `work/` чистится вручную).', '',
              '| № | категория | агрегатор | добавлен | URL | светлота | цвет | плотность | фон | акцент |',
              '|---|---|---|---|---|---|---|---|---|---|']
    lines += [f"| {i['n']:02d} | {i['cat']} | {i['agg']} | {i['date']} | {i['url']} | "
              + ' | '.join(i[f] for f in FIELDS) + ' |' for i in items]
    lines.append(f"\n<!-- pulse {json.dumps(dict(date=str(today), n=len(items), shares=sh), ensure_ascii=False)} -->\n")
    return '\n'.join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--per', type=int, default=6, help='живых кадров на категорию')
    ap.add_argument('--days', type=int, help='окно в днях; по умолчанию с прошлого среза, первый раз 60')
    ap.add_argument('--dry-run', action='store_true', help='только выдача и кандидаты, без кадров и записи')
    a = ap.parse_args()
    today = dt.date.today()
    prev_date, prev = previous()
    if prev_date == today and not a.dry_run:
        sys.exit(f'срез {today} уже есть в {TRENDS}')
    days = a.days or (min((today - prev_date).days, 92) if prev_date else 60)
    since = today - dt.timedelta(days=days)
    plan = candidates(since, a.per)
    print('кандидатов: ' + ', '.join(f'{c} {len(v)}' for c, v in plan.items()), file=sys.stderr)
    if a.dry_run:
        return

    out = SKILL / 'work' / 'trends' / str(today)
    out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PW_PATH=fr.pw_path() or '')
    items, missed = [], 0
    for cat, cands in plan.items():
        got = 0
        for url, date, agg in cands:
            if got >= a.per:
                break
            if not fr.public_url(url):
                continue
            png = out / f'{len(items) + 1:02d}.png'
            try:  # по одному процессу chrome-headless-shell
                r = subprocess.run(['node', str(HERE / 'shot.mjs'), url, str(png), '1440', '900', 'window'],
                                   env=env, capture_output=True, text=True, timeout=75)
                ok = r.returncode == 0 and png.is_file() and not fr.blank(png)
            except subprocess.TimeoutExpired:
                ok = False
            print(f"{'ok  ' if ok else 'мимо'} {cat:10} {url}", file=sys.stderr)
            if not ok:
                missed += 1; png.unlink(missing_ok=True); continue
            m = metrics(png)
            items.append(dict(n=len(items) + 1, cat=cat, agg=agg, date=date, url=url,
                              **{k: m[k] for k in ('светлота', 'цвет', 'плотность', 'lum', 'sat', 'busy')},
                              **palette_fields(m['палитра'])))
            got += 1
    if not items:
        sys.exit('ни одного живого кадра: проверь сеть, PW_PATH и запуск вне песочницы')
    per_agg = Counter(i['agg'] for i in items)
    text = render(today, since, items, plan, prev_date, prev, per_agg, missed)
    TRENDS.write_text((TRENDS.read_text() if TRENDS.is_file() else HEAD) + text)
    print(f'{TRENDS}: срез {today}, кадров {len(items)}')


if __name__ == '__main__':
    main()
