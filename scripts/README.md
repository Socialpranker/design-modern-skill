# Скрипты design-modern

Запускать из папки скилла: `cd ~/.claude/skills/design-modern`. Python только `python3`.

| Скрипт | Зачем | Команда |
|---|---|---|
| `check_slop_counts.py` | Счётная часть анти-слоп чека: eyebrow, зигзаг, полосы-акценты, подзаголовок hero | `python3 scripts/check_slop_counts.py <файл.html\|.jsx\|.tsx>` |
| `check_contrast.py` | Контраст палитры числом: APCA (Lc) и WCAG 2, гейт по обоим, порог по роли | `python3 scripts/check_contrast.py --bg "#FBFAF7" --role body "#16130F" "#4C4640"` |
| `shot.mjs` | Полностраничный скриншот локального HTML или http(s)-страницы в chrome-headless-shell из `~/.cache/puppeteer` (нужен playwright, `PW_PATH`); удалённые адреса идут через прокси из `browser.mjs`, который не пускает браузер на localhost и частные сети | `node scripts/shot.mjs <html\|url> <png> 1440 900 [window]` |
| `browser.mjs` | Общий запуск chrome-headless-shell с прокси против SSRF для `shot.mjs` и `concepts.mjs`; сам не запускается | — |
| `contact_sheet.py` | Контактный лист первых экранов из N PNG, ширина 1440; `--frame 390x844` для мобильных кадров | `python3 scripts/contact_sheet.py [--cols 4] [--frame 390x844] a.png b.png sheet.png` (читать только лист) |
| `find_concepts.py` | Первый заход поиска: витрины дизайнеров по словам предмета, на каждый запрос по 8 карточек Dribbble и Cosmos (браузерная часть `concepts.mjs`), каждая снята отдельно без рекламы → `sheet.png`, `concepts.md` в `<проект>/work/concepts`; около 25 секунд на запрос, сеть нужна вне песочницы | `python3 scripts/find_concepts.py --subject "coffee shop,roastery" --out <проект>/work/concepts [--n 8]` |
| `find_refs.py` | Второй заход, мудборд живых сайтов под бриф: ряды категория, предмет (поиск Awwwards и One Page Love по словам), дальний (чужие категории), направление (добор) → 24–28 первых экранов → `sheet.png`, `sites.md`, `moodboard.html` в `<проект>/work/refs`; сеть нужна вне песочницы | `python3 scripts/find_refs.py --category food --subject "coffee,roastery" --far "music,portfolio" --out <проект>/work/refs [--direction <id>] [--video]` |
| `moodboard.py` | HTML-мудборд из папки find_refs: палитра, светлота, цвет, плотность по каждому кадру, сводка долей по рядам, фильтры, отметка «беру»; разметка модели из `labels.json` | `python3 scripts/moodboard.py <проект>/work/refs` |
| `trend_pulse.py` | Месячный замер трендов: свежие сайты Awwwards, One Page Love и Recent по всем категориям find_refs (окно с прошлого среза), первые экраны, доли светлоты, цвета, плотности, фона и акцента с Δ к прошлому срезу → дописывает срез в `references/trends.md`, кадры в `work/trends/<дата>/` (вне git). Запускается первого числа задачей `design-trend-pulse` (scheduled tasks); вручную одной командой вне песочницы, 15–30 минут | `python3 scripts/trend_pulse.py [--per 6] [--days N] [--dry-run]` |
| `record.mjs` | Запись сайта в видео: прокрутка + мышь (окно видимое на экране пользователя, WebGL); в поиск референсов не входит | `node scripts/record.mjs <url> <out.webm> [секунд=20]` |
| `motion_probe.py` | Разбор видео: лист кадров, кривая движения текстом | `python3 scripts/motion_probe.py <video> [out_prefix]` |
| `gate_order.py` | Порядок гейта относительно первого Write/Edit в JSONL-транскрипте | `python3 scripts/gate_order.py <transcript.jsonl>` |
| `validate_directions.py` | Схема карточек направлений и INDEX.md | `python3 scripts/validate_directions.py` |
| `validate_mechanics.py` | Схема карточек механик и INDEX.md | `python3 scripts/validate_mechanics.py` |
| `check_refs.py` | Индекс примеров пользователя `refs.md` по схеме: id направлений, механик и сегментов из INDEX.md и каталога, у каждого файла `good/`/`bad/` ровно одна строка | `python3 scripts/check_refs.py ~/Design_References/refs.md .` |
| `reskin_diagram_design.py` | Повторное применение палитры к плагину diagram-design после его обновления | `python3 scripts/reskin_diagram_design.py [--dry-run]` |
- `check_urls.py` — живость адресов (curl, редиректы, защита от ботов) по списку, JSONL или markdown: `python3 scripts/check_urls.py references/refs/sources.md`.
