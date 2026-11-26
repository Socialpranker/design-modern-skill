# python3 scripts/check_refs.py ~/Design_References/refs.md .
# Индекс примеров пользователя по схеме из references/refs/README.md § Примеры пользователя: id направлений, механик и сегментов берутся из INDEX.md и sources.md;
# каждый файл в good/ и bad/ имеет ровно одну строку, каждая строка указывает на существующий файл. Выход 1 при любой ошибке.
import re, sys
from pathlib import Path

refs, skill = Path(sys.argv[1]), Path(sys.argv[2])
dirs = set(re.findall(r'^\| `([a-z0-9-]+)` \|', (skill / 'references/directions/INDEX.md').read_text(), re.M))
mechs = set(re.findall(r'^\| ([a-z0-9-]+) \| [0-9]', (skill / 'references/mechanics/INDEX.md').read_text(), re.M))
segs = set(re.findall(r'\]\(#([a-z0-9-]+)\)', (skill / 'references/refs/sources.md').read_text()))
base = refs.parent
FOLDERS = ('good', 'bad')  # имя папки и есть оценка
EXT = r'(png|jpe?g|webp|gif|mp4|webm|mov|pdf|md)'

bad, todo, seen = [], [], {}
for i, line in enumerate(refs.read_text().splitlines(), 1):
    if not line.startswith('| ') or line.startswith('| URL |'):
        continue
    c = [x.strip() for x in line.strip().strip('|').split('|')]
    if len(c) != 11:
        bad.append(f'{i}: {len(c)} колонок вместо 11'); continue
    url, date, agg, seg, d, carrier, trick, mech, disks, rating, f = c
    m = re.fullmatch(rf'(good|bad)/[^/]+\.{EXT}', f)
    if not m:
        bad.append(f'{i}: файл {f} не в good/ или bad/ или с чужим расширением'); continue
    folder = m.group(1)
    if f in seen:
        bad.append(f'{i}: файл {f} уже в строке {seen[f]}')
    seen[f] = i
    unknown = [name for name, v in zip(('URL', 'агрегатор', 'сегмент', 'направление', 'носитель', 'приём', 'механика', 'диски'),
                                       (url, agg, seg, d, carrier, trick, mech, disks)) if v == '?']
    if unknown:
        todo.append(f'{i}: {f}: {", ".join(unknown)}')
    checks = [
        (re.fullmatch(r'\d{4}-\d{2}-\d{2}', date), f'дата {date}'),
        (rating == folder, f'оценка {rating} для папки {folder}/'),
        (url == '?' or url.startswith('http'), f'URL {url}'),
        (seg == '?' or seg in segs, f'сегмент {seg}'),
        (d in ('?', 'нет') or d in dirs, f'направление {d}'),
        (carrier and trick and not trick.startswith('нет данных'), 'пустой носитель или приём'),
        (mech in ('?', '—') or mech in mechs or re.fullmatch(r'новая: [a-z0-9-]+', mech), f'механика {mech}'),
        (disks == '?' or re.fullmatch(r'V([1-9]|10) M([1-9]|10|\?) D([1-9]|10)', disks), f'диски {disks}'),
        ((base / f).is_file(), f'файла {f} нет на диске'),
    ]
    bad += [f'{i}: {msg}' for ok, msg in checks if not ok]

# Обратная сторона: файл без строки. Подпись .txt допустима рядом с проиндексированным файлом того же имени.
for folder in FOLDERS:
    for p in sorted((base / folder).glob('*')) if (base / folder).is_dir() else []:
        if p.name.startswith('.') or not p.is_file():
            continue
        rel = f'{folder}/{p.name}'
        if rel in seen:
            continue
        if p.suffix == '.txt' and any(s.startswith(f'{folder}/{p.stem}.') for s in seen):
            continue
        bad.append(f'без строки в индексе: {rel}')

print(f'строк {len(seen)}: good {sum(s.startswith("good/") for s in seen)}, bad {sum(s.startswith("bad/") for s in seen)}')
if todo:
    print('Не разобрано (поле «?»):\n' + '\n'.join(todo))
print('\n'.join(bad) or 'OK: все поля по схеме, у каждого файла есть строка')
sys.exit(1 if bad else 0)
