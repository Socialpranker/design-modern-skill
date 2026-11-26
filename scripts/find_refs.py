"""Референсы под бриф: категория, мир предмета и дальний ряд → выдача агрегаторов → 24–28 живых сайтов → первые экраны → лист и HTML-мудборд.

python3 scripts/find_refs.py --category food --subject "coffee,roastery" --far "music,event" --out <проект>/work/refs [--direction <id>] [--video]

Выход в --out: shots/NN.png (окно 1440×900), sheet.png (лист, его и смотрит модель), sites.md (номер на листе → URL, агрегатор, ряд),
moodboard.html и moodboard.json (moodboard.py: палитра, светлота, насыщенность, плотность, сводка по рядам),
video/NN.mp4 только с --video (готовые записи Recent и One Page Love). Файлы остаются в папке проекта, в библиотеку не идут.
Страницы выдачи разобраны по разметке 19.11.2026: если агрегатор отдал 0 сайтов, сверь регэксп в PARSERS со страницей в браузере.
Land-book, Siteinspire и Lapa Ninja отбивают curl (403/429), они ручной путь через браузер по references/refs/navigate.md.
"""
import argparse, glob, ipaddress, os, re, socket, subprocess, sys, urllib.request
from pathlib import Path
from urllib.parse import quote, urlsplit

HERE = Path(__file__).resolve().parent
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36'
AWW, REC, OPL, HTT = 'awwwards', 'recent', 'onepagelove', 'httpster'
BASE = {AWW: 'https://www.awwwards.com/websites/{}/', REC: 'https://recent.design/websites?category={}',
        OPL: 'https://onepagelove.com/{}', HTT: 'https://httpster.net/{}/'}

# Категория продукта → фильтр каждого агрегатора. Сочетать категорию со стилем в одном URL не умеет ни один из четырёх,
# поэтому категория и направление дают отдельные выдачи и отдельные ряды листа, а пересечение делает модель.
# AWW technology 19.11 подмешивал рестораны и портфолио, startups ближе к продуктовым компаниям.
CATEGORY = {
    'ai':        {REC: 'ai', OPL: 'genre/saas', HTT: 'type/application-or-software', AWW: 'startups'},
    'saas':      {REC: 'saas', OPL: 'genre/saas', HTT: 'type/application-or-software', AWW: 'startups'},
    'startup':   {REC: 'startup', OPL: 'genre/startup', AWW: 'startups'},
    'app':       {REC: 'product', OPL: 'genre/app', HTT: 'type/application-or-software', AWW: 'mobile-apps'},
    'fintech':   {REC: 'finance', OPL: 'genre/finance', HTT: 'type/finance'},
    'ecommerce': {REC: 'ecommerce', OPL: 'genre/e-commerce', HTT: 'type/online-store', AWW: 'e-commerce'},
    'product':   {REC: 'product', OPL: 'genre/product-physical', HTT: 'type/product'},
    'portfolio': {REC: 'portfolio', OPL: 'genre/portfolio', HTT: 'type/design-and-illustration', AWW: 'design-agencies'},
    'agency':    {REC: 'agency', HTT: 'type/service', AWW: 'design-agencies'},
    'event':     {OPL: 'genre/event', HTT: 'type/event'},
    'food':      {REC: 'food-drink', OPL: 'genre/restaurant', HTT: 'type/food-drink'},
    'education': {REC: 'education', HTT: 'type/education', AWW: 'culture-education'},
    'music':     {REC: 'music', OPL: 'genre/music-related', HTT: 'type/music'},
    'editorial': {REC: 'editorial', HTT: 'type/magazine'},
}
# Направление из directions/INDEX.md → стиль агрегатора; ближайший, а не точный: выдача только сужает поиск.
DIRECTION = {
    'swiss-minimal':          {OPL: 'style/minimal', HTT: 'style/minimal', AWW: 'minimal'},
    'japandi-calm':           {OPL: 'style/minimal', HTT: 'style/light'},
    'exaggerated-minimal':    {OPL: 'style/typographic', HTT: 'style/typographic', AWW: 'typography'},
    'kinetic-type':           {HTT: 'style/typographic', AWW: 'animation'},
    'editorial':              {OPL: 'style/editorial', HTT: 'style/print'},
    'e-ink-paper':            {HTT: 'style/print'},
    'mechanical-brutalist':   {OPL: 'style/brutalism', HTT: 'style/brutalist'},
    'neubrutalism':           {OPL: 'style/brutalism', HTT: 'style/brutalist'},
    'bauhaus-constructivist': {OPL: 'style/bold', HTT: 'style/grid'},
    'bento-dense':            {OPL: 'style/modular', HTT: 'style/grid'},
    'data-ledger':            {AWW: 'data-visualization', HTT: 'style/grid'},
    'dark-oled':              {HTT: 'style/dark'},
    'hud-scifi':              {OPL: 'style/futuristic'},
    'liquid-glass':           {OPL: 'style/glassmorphism'},
    'claymorphism':           {OPL: 'style/3d', AWW: '3d'},
    'y2k-chrome':             {OPL: 'style/3d', AWW: '3d'},
    'retro-os':               {OPL: 'style/retro-vintage', HTT: 'style/retro'},
    'memphis-maximal':        {OPL: 'style/fun', HTT: 'style/colourful'},
    'human-scribble':         {OPL: 'style/illustrative', HTT: 'style/illustrative'},
    'zine-collage':           {OPL: 'style/illustrative', HTT: 'style/non-standard-layout'},
    'organic-biophilic':      {HTT: 'style/photographic'},
    'art-deco-luxe':          {OPL: 'style/luxury'},
    'soft-premium':           {OPL: 'style/luxury', HTT: 'style/light'},
    'skeuo-hardware':         {OPL: 'style/skeuomorphism'},
}


def parse_aww(h):
    return [(u, None) for u in re.findall(r'figure-rollover__bt"\s+href="(https?://[^"]+)"', h)]

def parse_rec(h):
    # SSR-данные в виде JS-объектов: id карточки, затем source.url сайта. Без JS приходят первые 4–20 карточек.
    return [(u, f'https://cdn.recent.design/items/{i}/website/recording/720.mp4') for i, u in
            re.findall(r'\{id:"([a-z0-9]+)",slug:"[^"]*",title:"[^"]*",format:"site"[\s\S]*?type:"website",url:"(https?://[^"]+)"', h)]

def parse_opl(h):
    # В карточке запись loop-hd.mp4 стоит перед ссылкой «Launch website» той же карточки.
    out, last = [], None
    for m in re.finditer(r'data-opl-video-hd="([^"]+\.mp4)"|href="(https?://[^"]+)\?ref=onepagelove"', h):
        if m.group(1):
            last = m.group(1)
        else:
            out.append((m.group(2), last)); last = None
    return out

def parse_htt(h):
    return [(u, None) for u in re.findall(r'Preview__ext" href="(https?://[^"?]+)[^"]*"', h)]

PARSERS = {AWW: parse_aww, REC: parse_rec, OPL: parse_opl, HTT: parse_htt}
NOT_SITES = re.compile(r'readymag\.com/\?utm|mobbin\.com/\?via|streamlinehq|facebook|instagram|twitter|youtube|linkedin|pinterest')


def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode('utf-8', 'replace')


def host(u):
    return urlsplit(u).netloc.lower().removeprefix('www.')


# Адреса приходят со сторонних страниц: в браузер и на скачивание идут только публичные http(s)-хосты,
# видео только с CDN двух агрегаторов, чтобы чужая разметка не увела запрос в локальную сеть или в file://.
VIDEO_HOSTS = ('cdn.recent.design', 'onepagelove.com')
VIDEO_MAX = 80 * 2**20


def public_url(u):
    p = urlsplit(u)
    if p.scheme not in ('http', 'https') or not p.hostname or p.port not in (None, 80, 443):
        return False
    try:
        ipaddress.ip_address(p.hostname); return False  # IP-литерал вместо домена
    except ValueError:
        pass
    try:
        addrs = {a[4][0] for a in socket.getaddrinfo(p.hostname, None)}
    except OSError:
        return False
    return all(ipaddress.ip_address(a.split('%')[0]).is_global for a in addrs)


def video_ok(u):
    p = urlsplit(u)
    return p.scheme == 'https' and p.hostname in VIDEO_HOSTS and p.port is None


KINDS = ('категория', 'предмет', 'дальний', 'направление')
# Поиск по словам проверен 25.11.2026: Awwwards ?text= и One Page Love /search/ отдают выдачу по теме,
# Recent параметр search игнорирует, у Httpster поиска нет.
SEARCH = {AWW: 'https://www.awwwards.com/websites/?text={}', OPL: 'https://onepagelove.com/search/{}'}


def listings(category, direction, subject=(), far=()):
    for agg, f in CATEGORY[category].items():
        yield 'категория', agg, BASE[agg].format(f)
    for word in subject:
        for agg, tpl in SEARCH.items():
            yield 'предмет', agg, tpl.format(quote(word.strip()))
    for cat in far:  # дальний ряд: чужие категории, приём переносится, а не копируется
        for agg, f in CATEGORY[cat].items():
            yield 'дальний', agg, BASE[agg].format(f)
    for agg, f in (DIRECTION.get(direction) or {}).items():
        yield 'направление', agg, BASE[agg].format(f)


def collect(category, direction, subject=(), far=()):
    """Сайты из выдачи по кругу между агрегаторами, отдельно для каждого ряда листа."""
    queues = []
    for kind, agg, url in listings(category, direction, subject, far):
        try:
            found = [(u, v if v and video_ok(v) else None) for u, v in PARSERS[agg](fetch(url))
                     if not NOT_SITES.search(u) and public_url(u)]
        except Exception as e:  # агрегатор лёг или отбил: остальные продолжают
            found = []; print(f'{agg} {url}: {e}', file=sys.stderr)
        print(f'{agg:12} {kind:11} {len(found):3} сайтов  {url}', file=sys.stderr)
        queues.append((kind, agg, url, found))
    seen, out = set(), {k: [] for k in KINDS}
    for kind in out:
        qs = [q for q in queues if q[0] == kind]
        for i in range(max((len(q[3]) for q in qs), default=0)):
            for _, agg, url, found in qs:
                if i < len(found) and host(found[i][0]) not in seen:
                    seen.add(host(found[i][0]))
                    out[kind].append(dict(url=found[i][0], video=found[i][1], agg=agg, kind=kind, listing=url))
    return out


def pw_path():
    if os.environ.get('PW_PATH'):
        return os.environ['PW_PATH']
    hits = sorted(glob.glob('node_modules/playwright/index.mjs')
                  + glob.glob('*/node_modules/playwright/index.mjs'))
    return os.path.abspath(hits[0]) if hits else None


def blank(png):
    # Заглушка антибота, пустой лоадер, чёрный экран: один цвет и почти ни одного пикселя мимо фона.
    # Порог снят 25.11.2026 на прогоне coffee: заглушки и лоадеры busy 0.0 при одном цвете палитры,
    # тонкий сериф на ровном фоне (busy 0.0) держится за счёт второго цвета, крупный вордмарк на чёрном даёт busy 0.06.
    from moodboard import metrics
    m = metrics(png)
    return m['busy'] < 0.01 and len(m['палитра']) <= 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--category', required=True, choices=sorted(CATEGORY))
    ap.add_argument('--direction', help='id из directions/INDEX.md, только для добора после выбора; первый мудборд без него')
    ap.add_argument('--subject', default='', help='слова мира предмета через запятую, по-английски: "coffee,roastery"')
    ap.add_argument('--far', default='', help='дальние категории через запятую, из --category: "music,event"')
    ap.add_argument('--out', required=True, help='папка в work/ проекта, например <проект>/work/refs')
    ap.add_argument('--n', type=int, default=10, help='живых сайтов категории')
    ap.add_argument('--n-subject', type=int, default=8, help='живых сайтов по словам предмета')
    ap.add_argument('--n-far', type=int, default=6, help='живых сайтов дальнего ряда')
    ap.add_argument('--n-dir', type=int, default=4, help='живых сайтов стиля направления')
    ap.add_argument('--video', action='store_true', help='скачать готовые записи (только при диске M ≥ 6)')
    a = ap.parse_args()
    subject = [w for w in a.subject.split(',') if w.strip()]
    far = [c.strip() for c in a.far.split(',') if c.strip()]
    bad = [c for c in far if c not in CATEGORY or c == a.category]
    if bad:
        sys.exit(f'--far: {bad} нет в категориях или совпадает с --category; варианты: {sorted(CATEGORY)}')
    if a.direction and a.direction not in DIRECTION:
        print(f'направление {a.direction} без стиля у агрегаторов: ряд направления пуст', file=sys.stderr)

    out = Path(a.out); (out / 'shots').mkdir(parents=True, exist_ok=True)
    cands = collect(a.category, a.direction, subject, far)
    print('кандидатов: ' + ', '.join(f'{k} {len(v)}' for k, v in cands.items()), file=sys.stderr)
    env = dict(os.environ, PW_PATH=pw_path() or '')
    live = []
    quota = {'категория': a.n, 'предмет': a.n_subject if subject else 0, 'дальний': a.n_far if far else 0,
             'направление': a.n_dir if a.direction in DIRECTION else 0}
    for c in [c for k in KINDS for c in cands[k]]:  # по одному процессу chrome-headless-shell: машина общая
        if sum(x['kind'] == c['kind'] for x in live) >= quota[c['kind']]:
            continue
        png = out / 'shots' / f'{len(live) + 1:02d}.png'
        try:
            r = subprocess.run(['node', str(HERE / 'shot.mjs'), c['url'], str(png), '1440', '900', 'window'],
                               env=env, capture_output=True, text=True, timeout=75)
            ok = r.returncode == 0 and png.is_file()
        except subprocess.TimeoutExpired:
            ok = False
        if ok and blank(png):
            ok = False; print(f"пусто {c['url']}", file=sys.stderr)
        print(f"{'ok  ' if ok else 'мимо'} {c['url']}", file=sys.stderr)
        if ok:
            c['n'] = len(live) + 1; live.append(c)
        else:
            png.unlink(missing_ok=True)
    if not live:
        sys.exit('ни одного живого сайта: проверь сеть и PW_PATH')

    if a.video:
        (out / 'video').mkdir(exist_ok=True)
        for c in live:
            if c['video']:
                try:
                    req = urllib.request.Request(c['video'], headers={'User-Agent': UA})
                    data = urllib.request.urlopen(req, timeout=60).read(VIDEO_MAX + 1)
                    if len(data) > VIDEO_MAX:
                        raise ValueError(f'больше {VIDEO_MAX >> 20} МБ')
                    (out / 'video' / f"{c['n']:02d}.mp4").write_bytes(data)
                except Exception as e:
                    print(f"видео {c['n']:02d}: {e}", file=sys.stderr); c['video'] = None

    shots = [str(out / 'shots' / f"{c['n']:02d}.png") for c in live]
    subprocess.run([sys.executable, str(HERE / 'contact_sheet.py'), '--cols', '4', *shots, str(out / 'sheet.png')], check=True)
    rows = [f"| {c['n']:02d} | {c['url']} | {c['agg']} | {c['kind']} | {c['listing']} | "
            f"{'video/%02d.mp4' % c['n'] if a.video and c['video'] else ('есть' if c['video'] else '—')} |" for c in live]
    (out / 'sites.md').write_text(
        f"# Референсы: категория {a.category}, предмет {a.subject or '—'}, дальний {a.far or '—'}, "
        f"направление {a.direction or '—'}\n\n"
        '| № | URL | агрегатор | фильтр | выдача | видео |\n|---|---|---|---|---|---|\n' + '\n'.join(rows) + '\n')
    subprocess.run([sys.executable, str(HERE / 'moodboard.py'), str(out)], check=True)
    print(out / 'sheet.png')
    print(out / 'sites.md')


if __name__ == '__main__':
    main()
