"""HTML-мудборд из папки find_refs.py: кадры по рядам, автоаналитика без модели, сводка «что в категории норма».

python3 scripts/moodboard.py <проект>/work/refs

Читает sites.md и shots/NN.png, необязательно labels.json от модели:
  {"04": {"шрифт": "гротеск", "композиция": "типографский hero", "приём": "иерархия пустотой", "направление": "swiss-minimal"}}
Пишет moodboard.json (метрики) и moodboard.html (самодостаточный, картинки внутри; фильтры, отметка «беру», копирование выбора).
Направление «вне каталога» в labels.json помечает кадры, которые не ложатся ни в одно из 24 направлений: там новое.
Ключ «мимо» с причиной ({"08": {"мимо": "домен захвачен спамом"}}) убирает кадр из долей и сетки, он остаётся строкой внизу.
"""
import base64, colorsys, html, io, json, re, sys
from collections import Counter
from pathlib import Path
from PIL import Image

ROWS = ('категория', 'предмет', 'дальний', 'направление')
ROW_NOTE = {'категория': 'как делают в категории', 'предмет': 'мир предмета', 'дальний': 'чужая область, приём на перенос',
            'направление': 'добор под выбранное направление'}
LABEL_KEYS = ('шрифт', 'композиция', 'приём', 'направление')


def metrics(png):
    im = Image.open(png).convert('RGB').crop((0, 0, 1440, 900))
    small = im.resize((144, 90))
    raw = small.tobytes()
    px = [tuple(raw[i:i + 3]) for i in range(0, len(raw), 3)]
    lum = sum(0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b in px) / len(px) / 255
    sat = sum(colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)[1] for r, g, b in px) / len(px)
    q = small.quantize(colors=6, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[:18]
    counts = sorted(q.getcolors(), reverse=True)
    palette = [('#%02x%02x%02x' % tuple(pal[i * 3:i * 3 + 3]), round(n / len(px), 2)) for n, i in counts if n / len(px) >= 0.03]
    bg = tuple(pal[counts[0][1] * 3:counts[0][1] * 3 + 3])
    busy = sum(max(abs(a - b) for a, b in zip(p, bg)) > 40 for p in px) / len(px)
    thumb = io.BytesIO(); im.resize((480, 300)).save(thumb, 'JPEG', quality=72)
    return dict(
        светлота='тёмный' if lum < 0.35 else 'светлый' if lum > 0.65 else 'средний',
        цвет='монохром' if sat < 0.08 else 'приглушённый' if sat < 0.3 else 'цветной',
        плотность='воздух' if busy < 0.25 else 'плотно' if busy > 0.55 else 'средне',
        палитра=palette, lum=round(lum, 2), sat=round(sat, 2), busy=round(busy, 2),
        thumb='data:image/jpeg;base64,' + base64.b64encode(thumb.getvalue()).decode())


def read_sites(refs):
    out = []
    for line in (refs / 'sites.md').read_text().splitlines():
        m = re.match(r'\|\s*(\d+)\s*\|\s*(\S+)\s*\|\s*(\S+)\s*\|\s*(\S+)\s*\|', line)
        if m:
            out.append(dict(n=m[1], url=m[2], agg=m[3], kind=m[4]))
    return out


def summary(items, fields):
    lines = []
    for row in ROWS:
        group = [i for i in items if i['kind'] == row]
        if not group:
            continue
        parts = []
        for f in fields:
            c = Counter(i.get(f) for i in group if i.get(f))
            if c:
                parts.append(', '.join(f'{k} {round(100 * v / len(group))}%' for k, v in c.most_common(3)))
        lines.append((row, len(group), parts))
    return lines


def main():
    refs = Path(sys.argv[1])
    labels_path = refs / 'labels.json'
    labels = json.loads(labels_path.read_text()) if labels_path.is_file() else {}
    items, skipped = [], []
    for s in read_sites(refs):
        n = f"{int(s['n']):02d}"
        png = refs / 'shots' / f'{n}.png'
        if labels.get(n, {}).get('мимо'):  # взломанный домен, заглушка: в доли и фильтры не идёт
            skipped.append(f"{n} {s['url']}: {labels[n]['мимо']}")
        elif png.is_file():
            items.append({**s, **metrics(png), **labels.get(n, {})})
    if not items:
        sys.exit(f'в {refs} нет кадров из sites.md')
    # Приём у каждого кадра свой, доли и фильтр по нему пусты: он только в подписи карточки.
    fields = ['светлота', 'цвет', 'плотность'] + [k for k in LABEL_KEYS if k != 'приём' and any(k in i for i in items)]
    (refs / 'moodboard.json').write_text(json.dumps(
        [{k: v for k, v in i.items() if k != 'thumb'} for i in items], ensure_ascii=False, indent=1))

    e = html.escape
    filters = ''.join(
        f'<label>{e(f)}<select data-f="{e(f)}"><option value="">все</option>'
        + ''.join(f'<option>{e(v)}</option>' for v in sorted({str(i.get(f)) for i in items if i.get(f)})) + '</select></label>'
        for f in fields)
    summ = ''.join(f'<tr><th>{e(r)} · {n}</th><td>' + '</td><td>'.join(e(p) for p in parts) + '</td></tr>'
                   for r, n, parts in summary(items, fields))
    head = '<tr><th>ряд</th>' + ''.join(f'<th>{e(f)}</th>' for f in fields) + '</tr>'
    sections = []
    for row in ROWS:
        group = [i for i in items if i['kind'] == row]
        if not group:
            continue
        cards = []
        for i in group:
            dom = re.sub(r'^https?://(www\.)?', '', i['url']).split('/')[0]
            data = ' '.join(f'data-{k}="{e(str(i.get(k, "")))}"' for k in fields)
            sw = ''.join(f'<i style="background:{c};flex:{p}" title="{c} {round(p * 100)}%"></i>' for c, p in i['палитра'])
            tags = ''.join(f'<span>{e(str(i[k]))}</span>' for k in fields if i.get(k))
            out = ' out' if i.get('направление') == 'вне каталога' else ''
            cards.append(
                f'<figure class="card{out}" {data} data-n="{i["n"]}" data-dom="{e(dom)}">'
                f'<img src="{i["thumb"]}" alt="{e(dom)}" loading="lazy">'
                f'<div class="sw">{sw}</div><figcaption><b>{int(i["n"]):02d}</b> '
                f'<a href="{e(i["url"])}" target="_blank" rel="noopener">{e(dom)}</a>'
                f'<label class="take"><input type="checkbox"> беру</label><div class="tags">{tags}</div>'
                + (f'<p>{e(i["приём"])}</p>' if i.get('приём') else '') + '</figcaption></figure>')
        sections.append(f'<section><h2>{e(row)} <small>{e(ROW_NOTE[row])} · {len(group)}</small></h2>'
                        f'<div class="grid">{"".join(cards)}</div></section>')
    title = e((refs / 'sites.md').read_text().splitlines()[0].lstrip('# '))
    if skipped:
        sections.append('<p class="skip">Убраны из мудборда: ' + '; '.join(e(x) for x in skipped) + '.</p>')
    page = f'''<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Мудборд. {title}</title><style>
:root{{--bg:#f6f5f2;--fg:#17171a;--mute:#6b6a66;--line:#dcdad4;--acc:#1f5eff}}
*{{box-sizing:border-box}}body{{margin:0;font:14px/1.5 ui-sans-serif,system-ui,-apple-system,sans-serif;background:var(--bg);color:var(--fg)}}
header{{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--line);padding:16px 24px}}
h1{{font-size:18px;margin:0 0 10px;font-weight:600}}h2{{font-size:15px;margin:32px 0 12px;font-weight:600}}h2 small{{color:var(--mute);font-weight:400}}
.bar{{display:flex;flex-wrap:wrap;gap:12px;align-items:center}}.bar label{{display:flex;gap:6px;align-items:center;color:var(--mute)}}
select,button{{font:inherit;padding:4px 8px;border:1px solid var(--line);border-radius:6px;background:#fff;color:var(--fg)}}
button{{cursor:pointer}}button:focus-visible,select:focus-visible,input:focus-visible{{outline:2px solid var(--acc);outline-offset:2px}}
main{{padding:0 24px 48px}}table{{border-collapse:collapse;margin-top:16px;font-size:13px}}
th,td{{text-align:left;padding:6px 14px 6px 0;border-bottom:1px solid var(--line);vertical-align:top}}td{{font-variant-numeric:tabular-nums}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}}
.card{{margin:0;background:#fff;border:1px solid var(--line);border-radius:8px;overflow:hidden}}.card.out{{border-color:var(--acc)}}
.card.picked{{outline:2px solid var(--acc)}}.card img{{display:block;width:100%;aspect-ratio:16/10;object-fit:cover}}
.sw{{display:flex;height:10px}}.sw i{{display:block}}figcaption{{padding:10px 12px}}figcaption a{{color:var(--fg)}}
.take{{float:right;color:var(--mute)}}.tags{{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px}}
.tags span{{font-size:12px;padding:1px 6px;border:1px solid var(--line);border-radius:4px;color:var(--mute)}}
figcaption p{{margin:8px 0 0;font-size:13px}}.skip{{margin-top:32px;color:var(--mute)}}[hidden]{{display:none}}
</style></head><body><header><h1>{title}</h1><div class="bar">{filters}
<button id="copy" type="button">скопировать выбор</button><span id="msg" role="status"></span></div></header>
<main><table>{head}{summ}</table>{"".join(sections)}</main>
<script>
const cards=[...document.querySelectorAll('.card')],sels=[...document.querySelectorAll('select')];
function apply(){{cards.forEach(c=>c.hidden=!sels.every(s=>!s.value||c.dataset[s.dataset.f]===s.value))}}
sels.forEach(s=>s.addEventListener('change',apply));
cards.forEach(c=>c.querySelector('input').addEventListener('change',e=>c.classList.toggle('picked',e.target.checked)));
document.getElementById('copy').addEventListener('click',async()=>{{
 const t=cards.filter(c=>c.classList.contains('picked')).map(c=>c.dataset.n.padStart(2,'0')+' '+c.dataset.dom);
 const msg=document.getElementById('msg');
 if(!t.length){{msg.textContent='сначала отметь «беру»';return}}
 try{{await navigator.clipboard.writeText('беру: '+t.join(', '));msg.textContent='скопировано: '+t.length}}
 catch{{msg.textContent='беру: '+t.join(', ')}}}});
</script></body></html>'''
    (refs / 'moodboard.html').write_text(page)
    print(refs / 'moodboard.html', len(items), 'кадров')


if __name__ == '__main__':
    main()
