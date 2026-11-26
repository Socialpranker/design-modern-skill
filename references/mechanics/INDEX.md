# Каталог UI-механик

Интерактивные и анимационные приёмы для скилла design-modern: что делает, когда брать, как сделать без слопа. Дисциплина движения (тайминги, easing, что не анимировать) — в [../motion.md](../motion.md), тиры сайтов L1/L2/L3 — в [../sites.md](../sites.md). Здесь — только готовые механики и допуск по диску M (MOTION, 1–10).

Жёсткий бан: `window.addEventListener('scroll', …)` для анимаций. Допустимо только CSS scroll-driven (`animation-timeline`), IntersectionObserver, ScrollTrigger. Проверка каталога: `python3 ~/.claude/skills/design-modern/scripts/validate_mechanics.py`.

## Карточки

Колонка M — технический диапазон, где механика работает. Допуск по гейту M определяет таблица ниже, она главная.

| id | M | цена | платформа | файл |
|---|---|---|---|---|
| scroll-reveal-stagger | 4–7 | low | web | [scroll-reveal-stagger.md](scroll-reveal-stagger.md) |
| sticky-stack-cards | 6–10 | med | web | [sticky-stack-cards.md](sticky-stack-cards.md) |
| horizontal-pan-section | 7–10 | high | web | [horizontal-pan-section.md](horizontal-pan-section.md) |
| scroll-scrubbed-type | 7–10 | med | web | [scroll-scrubbed-type.md](scroll-scrubbed-type.md) |
| view-transitions | 5–10 | med | web | [view-transitions.md](view-transitions.md) |
| magnetic-cursor-spotlight | 6–10 | low | web | [magnetic-cursor-spotlight.md](magnetic-cursor-spotlight.md) |
| marquee-ticker | 5–10 | low | web | [marquee-ticker.md](marquee-ticker.md) |
| text-split-reveal | 6–10 | med | web | [text-split-reveal.md](text-split-reveal.md) |
| number-counter | 4–10 | low | web | [number-counter.md](number-counter.md) |
| flip-layout-transition | 5–10 | med | web | [flip-layout-transition.md](flip-layout-transition.md) |
| parallax-depth | 7–10 | high | web | [parallax-depth.md](parallax-depth.md) |
| press-physics | 3–10 | low | web / ios / android | [press-physics.md](press-physics.md) |

## Гайды web-platform к механикам

Карточка говорит, что и когда делать. Актуальный API, данные Baseline и фолбэк для веба берутся из гайда скилла `web-platform` (путь: `python3 ~/.claude/skills/web-platform/scripts/search.py --path <id>`), а его `expectations.md` проверяется перед сдачей вместе с чеком карточки. Строка «Проверить на caniuse/MDN» в карточке закрывается этим гайдом.

| механика | гайды |
|---|---|
| scroll-reveal-stagger | `scroll-entry-exit-effects`, `dynamic-sibling-animations` |
| sticky-stack-cards | `state-aware-sticky-headers`, `scrollytelling` |
| horizontal-pan-section | `scrollytelling`, `carousel` |
| scroll-scrubbed-type | `scrollytelling`, `typography` |
| view-transitions | `same-document-transitions`, `cross-document-transitions`, `directional-navigation-transitions` |
| magnetic-cursor-spotlight | `interactive-content-reveal` |
| marquee-ticker | `motion` (пауза, WCAG 2.2.2) |
| text-split-reveal | нет гайда; `motion`, `custom-text-decorations` |
| number-counter | нет гайда; `motion` |
| flip-layout-transition | `group-element-transitions`, `dynamic-sort` |
| parallax-depth | `parallax-scroll-effects` |
| press-physics | `natural-interactions`, `physics-based-easing` |

## Допуск по диску M

Таблица накопительная: каждая строка добавляет механики к предыдущим.

| Диск M | Что включено | Допустимые механики |
|---|---|---|
| 1–3 | статика, только hover/active | `press-physics` |
| 4–5 | плавный CSS | + `scroll-reveal-stagger`, `number-counter`, `marquee-ticker`, `view-transitions`, `flip-layout-transition` |
| 6–7 | каскады, плавный CSS+ | + `sticky-stack-cards`, `magnetic-cursor-spotlight`, `text-split-reveal` |
| 8–10 | хореография: scroll-driven, GSAP/ScrollTrigger | + `horizontal-pan-section`, `scroll-scrubbed-type`, `parallax-depth` |

## Бюджеты страницы

- Не более 2 механик из M6+ на одной странице. «M6+» здесь = `sticky-stack-cards`, `magnetic-cursor-spotlight`, `text-split-reveal`, `horizontal-pan-section`, `scroll-scrubbed-type`, `parallax-depth`.
- `marquee-ticker` не больше одной на странице.
- Механики из M8+ (`horizontal-pan-section`, `scroll-scrubbed-type`, `parallax-depth`) не ставить на главной вместе с видео-hero.
- Pin (`sticky-stack-cards` в GSAP-варианте, `horizontal-pan-section`) — один на страницу.

## Заявлено = показано

Если M в гейте больше 4, в готовой странице должна быть хотя бы одна механика из таблицы допуска, реально видимая в браузере. Нет такой механики: M занижается до 3 (статика + hover/active) и в отчёте гейта пишется 3, а не заявленное значение. Каждая карточка дублирует это в «Чеке перед сдачей».

## Как завести новую механику

1. Файл `references/mechanics/<id>.md`, имя файла = `id` (латиница, цифры, дефис).
2. Строгая схема, порядок и заголовки проверяет валидатор:

```
# <Название>
**id:** <id> · **M:** <от>–<до> · **платформа:** web | ios | android (через /) · **цена:** low | med | high
## Суть               — 2–3 строки: что делает и какую задачу решает
## Когда брать
## Когда не брать
## Реализация         — CSS-first, рабочий минимальный код ≤30 строк в одном блоке;
                       JS/GSAP — отдельным коротким блоком; ссылка на пресет ui-ux-pro-max
## Фолбэк             — prefers-reduced-motion и touch/мобильный, конкретно что отключается
## Теллы              — как механика выдаёт «сделано ради эффекта»
## Чек перед сдачей   — 3–5 проверяемых пунктов (в т.ч. «заявлено = показано», INP/LCP)
```

3. Добавить строку в таблицу «Карточки» (id, M, цена, платформа должны совпасть с шапкой карточки) и id в таблицу допуска.
4. Запретить `addEventListener('scroll', …)` в коде карточки: валидатор ловит его в code-блоках.
5. Прогнать `python3 ~/.claude/skills/design-modern/scripts/validate_mechanics.py`: exit 0.

Пресеты GSAP: `python3 ~/.claude/skills/ui-ux-pro-max/scripts/search.py "<запрос>" --domain gsap` (домен называется `gsap`, источник `motion.csv`).
