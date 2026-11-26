# Библиотеки с характером

**Разделы:**

- Ретро и «интерфейс из эпохи»
- Рукотворное и бумажное
- Текст и типографика
- Генеративное
- Токены и слои
- React-компоненты с характером
- Палитры
- Движение и эффекты
- Headless-основы
- Шрифтовые стеки без загрузки
- Каталоги приёмов
- Направление → библиотека

Библиотека здесь берётся не «чтобы не писать CSS», а ради **готового характера**, который модель сама не выдаст: дефолтная генерация тянет к усреднённому центру, а у этих библиотек центр смещён и зафиксирован автором.

Правило: библиотека даёт фактуру, дисциплина остаётся за скиллом. Дефолт daisyUI, Magic UI или Pico — это тоже узнаваемый вид, просто узнаваемый как «эта библиотека» вместо «нейронка». Анти-слоп чек ([anti-slop.md](anti-slop.md)) применяется к результату в любом случае.

Цифры сняты через GitHub API 12.08.2026 и 29.08.2026.

## Ретро и «интерфейс из эпохи»

Точный характер, который нельзя подделать приблизительно — либо соблюдены пиксель-метрики эпохи, либо это пародия.

| Библиотека | Характер | Куда | ★ / последний коммит |
|---|---|---|---|
| [98.css](https://github.com/jdan/98.css) | Windows 98: серые панели, объёмные бордеры | Ретро-лендинг, демо, ирония | 11.4k · 09.2025 |
| [XP.css](https://github.com/botoxparty/XP.css) | Windows XP поверх 98.css | То же, эпоха нулевых | 3.1k · 03.2025 |
| [7.css](https://github.com/khang-nd/7.css) | Windows 7, Aero-стекло | Ретро с глянцем | 2.4k · 03.2026 |
| [system.css](https://github.com/sakofchit/system.css) | System OS Apple (Chicago-шрифт) | Ретро-Apple, портфолио | 3.8k · ⚠️ 11.2023 |
| [NES.css](https://github.com/nostalgic-css/NES.css) | 8-бит консоль | Гейминг, ивенты, пиксель-арт | 21.8k · ⚠️ 01.2024 |
| [TuiCss](https://github.com/vinibiavatti1/TuiCss) | MS-DOS текстовый интерфейс | Терминальные дашборды, sci-fi | 2.0k · 06.2026 |
| [terminal.css](https://github.com/Gioni06/terminal.css) | Современный терминал, моно | Dev-инструменты, доки | 1.4k · 02.2026 |

## Рукотворное и бумажное

Прямой ответ на гиперполированный AI-вывод — то, что читается как сделанное руками.

| Библиотека | Характер | Куда | ★ / последний коммит |
|---|---|---|---|
| [wired-elements](https://github.com/rough-stuff/wired-elements) | Компоненты «от руки», как скетч на салфетке | Прототипы, вайрфреймы, презентации идей | 10.8k · ⚠️ 10.2023 |
| [rough-notation](https://github.com/rough-stuff/rough-notation) | Рукописные подчёркивания, обводки, зачёркивания поверх текста | Акценты в лендинге, аннотации на схемах | 9.7k · ⚠️ 03.2024 |
| [PaperCSS](https://github.com/papercss/papercss) | Бумага и мягкая неровность линий | Дружелюбные продукты, обучение | 4.2k · 07.2025 |

## Текст и типографика

| Библиотека | Характер | Куда | ★ / последний коммит |
|---|---|---|---|
| [Tufte CSS](https://github.com/edwardtufte/tufte-css) | Вёрстка Эдварда Тафти: боковые сноски на полях, ширина колонки под чтение | Эссе, документация, long-form, отчёты с графиками | 6.5k · 06.2026 |
| [LaTeX.css](https://github.com/vincentdoerig/latex-css) | Академическая статья в вебе | Технические тексты, whitepaper, research-страницы | 3.5k · 05.2026 |

Tufte CSS — единственная в списке, которая несёт ещё и **дисциплину data-viz**: боковые заметки вместо модалок, sparkline в строке текста, график без chart-junk. Совмещается с направлением `editorial`.

## Генеративное

| Библиотека | Характер | Куда | ★ / последний коммит |
|---|---|---|---|
| [css-doodle](https://github.com/css-doodle/css-doodle) | Веб-компонент, рисующий паттерны декларативными правилами | Свои фоны и текстуры вместо стоковых градиентов и aurora-блобов | 6.0k · 04.2026 |

Прямая замена самому частому теллу: вместо `bg-gradient-to-r` от фиолетового к розовому — собственный генеративный паттерн, который больше нигде не встречается.

## Токены и слои (не характер, а инженерия)

| Библиотека | Что даёт | ★ / последний коммит |
|---|---|---|
| [Open Props](https://github.com/argyleink/open-props) | Готовый набор CSS-переменных: шкалы размеров, теней, easing, градиентов. Свои имена классов, работает с любым фреймворком | 5.5k · 08.2026 |
| [Pico.css](https://github.com/picocss/pico) | Classless: семантический HTML сразу выглядит прилично, тёмная тема из коробки | 16.8k · 05.2026 |
| [matcha.css](https://github.com/lowlighter/matcha) | Classless без сборки, много тем | 1.9k · 09.2025 |
| [Shoelace](https://github.com/shoelace-style/shoelace) | Веб-компоненты, framework-agnostic | 13.9k · 05.2026 |

[Every Layout](https://every-layout.dev/) — не библиотека, а метод: 12 layout-примитивов, которые решают отзывчивость без брейкпоинтов. Платный сайт-книга Хейдона Пикеринга и Энди Белла; ценность в принципе «алгоритм вместо медиа-запросов».

## React-компоненты с характером

| Библиотека | Характер | ★ / последний коммит |
|---|---|---|
| [neobrutalism-components](https://github.com/ekmas/neobrutalism-components) | Готовый необрутализм поверх shadcn/ui: жёсткие тени, чёрные обводки | 5.3k · 08.2026 |
| [Magic UI](https://github.com/magicuidesign/magicui) | 150+ анимированных компонентов | 21.9k · 08.2026 |
| [daisyUI](https://github.com/saadeghi/daisyui) | Семантические классы + 35 тем поверх Tailwind | 42.0k · 08.2026 |
| [Tremor](https://github.com/tremorlabs/tremor) | Компоненты дашбордов и чартов | 3.6k · 10.2025 |

⚠️ Magic UI и daisyUI дают **свой** узнаваемый дефолт. Их анимации и темы разошлись по вебу так же широко, как Inter: брать как фундамент и перекрашивать под направление, а не отдавать в дефолте.

## Палитры

[Catppuccin](https://github.com/catppuccin/catppuccin) (19.6k · 07.2026) — четыре согласованные темы с проработанными нейтралями и портами на 300+ приложений. Полезен как **источник нейтралей с hue-сдвигом**, когда нужно уйти от нулевой насыщенности серых.

## Движение и эффекты

Дисциплина тайминга и «что не анимировать» — [motion.md](motion.md); здесь только чем делать.

| Библиотека | Что даёт | Куда | ★ / коммит |
|---|---|---|---|
| [Motion](https://github.com/motiondivision/motion) | Анимация и жесты для JS и React, layout-переходы, spring из коробки | Дефолтный выбор для веб-интерфейса | 33k · 08.2026 |
| [GSAP](https://github.com/greensock/GSAP) | Таймлайны, ScrollTrigger, морфинг путей | Сложная скролл-хореография, где Motion уже тесно | 28k · 04.2026 |
| [anime.js](https://github.com/juliangarnier/anime) | Лёгкий движок, v4 переписан | Небольшая независимая анимация без React | 72k · 08.2026 |
| [Lenis](https://github.com/darkroomengineering/lenis) | Плавный скролл, который не ломает нативное поведение | Скролл-нарратив, параллакс | 15k · 08.2026 |
| [Lottie](https://github.com/airbnb/lottie-web) | Проигрывание After Effects-анимаций | Иллюстративная анимация от дизайнера | 32k · 09.2025 |
| [Rive](https://github.com/rive-app/rive-react) | Интерактивная анимация с состояниями (стейт-машина) | Реагирующий персонаж/иконка, микровзаимодействия | 1k · 08.2026 |
| [three.js](https://github.com/mrdoob/three.js) · [R3F](https://github.com/pmndrs/react-three-fiber) | 3D и шейдеры | Hero с объёмом, генеративный фон | 114k / 31k · 08.2026 |
| [OGL](https://github.com/oframe/ogl) | Минималистичный WebGL | Один шейдерный эффект без веса three.js | 4k · 04.2025 |
| [tsParticles](https://github.com/tsparticles/tsparticles) | Частицы и связи | Фон с движением вместо статичного градиента | 8k · 08.2026 |
| [Atropos](https://github.com/nolimits4web/atropos) | 3D-параллакс карточки от курсора | Карточка товара, портфолио | 3k · 05.2026 |
| [Embla](https://github.com/davidjerleke/embla-carousel) · [Swiper](https://github.com/nolimits4web/swiper) | Карусели: Embla — лёгкая и headless, Swiper — с батарейками | Галерея, слайдер отзывов | 8k / 41k · 08.2026 |
| [cursor-effects](https://github.com/tholman/cursor-effects) | Курсорные эффекты в одну строку | Ирония, ретро, ивент-страница | 4k · 02.2026 |

## Headless-основы: поведение готово, вид твой

Правильный слой под собственное направление: доступность, клавиатура, фокус-ловушки и ARIA решены, а внешний вид не навязан — то есть библиотека не тащит свой узнаваемый дефолт.

| Библиотека | Стек | ★ / коммит |
|---|---|---|
| [Radix Primitives](https://github.com/radix-ui/primitives) | React; фактический стандарт, база shadcn/ui | 19k · 08.2026 |
| [Base UI](https://github.com/mui/base-ui) | React; от команды MUI, без темы MUI | 10k · 08.2026 |
| [Ariakit](https://github.com/ariakit/ariakit) | React; сильная работа с фокусом и композицией | 8k · 08.2026 |
| [Headless UI](https://github.com/tailwindlabs/headlessui) | React/Vue; от авторов Tailwind | 28k · 04.2026 |
| [Ark UI](https://github.com/chakra-ui/ark) | React/Vue/Solid/Svelte — один API на четыре стека | 5k · 08.2026 |
| [Reka UI](https://github.com/unovue/reka-ui) | Vue; порт идей Radix | 6k · 08.2026 |
| [Melt UI](https://github.com/melt-ui/melt-ui) | Svelte | 4k · 09.2025 |
| [Vaul](https://github.com/emilkowalski/vaul) · [Sonner](https://github.com/emilkowalski/sonner) | Drawer и тосты — два места, где самопис почти всегда хуже | 8k / 12k |

Готовые системы поверх этого слоя — [shadcn/ui](https://github.com/shadcn-ui/ui) (122k · 08.2026, копируется в проект и правится как свой код), [Mantine](https://github.com/mantinedev/mantine) (31k), [HeroUI](https://github.com/heroui-inc/heroui) (30k), [Park UI](https://github.com/chakra-ui/park-ui) (2k), [Radix Themes](https://github.com/radix-ui/themes) (8k). Все несут собственный дефолт — см. предупреждение выше.

## Шрифтовые стеки без загрузки

| Что | Зачем | ★ / коммит |
|---|---|---|
| [Modern Font Stacks](https://github.com/system-fonts/modern-font-stacks) | 15 системных стеков с характером (Old Style, Transitional, Industrial, Rounded, Slab, Monospace Code…). Ноль сетевых запросов, ноль CLS | 3k · 03.2026 |
| [Geist](https://github.com/vercel/geist-font) | Гротеск + моно от Vercel, открытая лицензия | 3k · 07.2026 |

Modern Font Stacks закрывает частый случай: направление требует характера в шрифте, а бюджет не позволяет веб-шрифт. Системный Slab или Old Style уводит от Inter-по-умолчанию без единого килобайта.

## Каталоги приёмов

| Источник | Что там | ★ / коммит |
|---|---|---|
| [iCSS](https://github.com/chokcoco/iCSS) | Глубокие CSS-приёмы: маски, фильтры, градиентные трюки, эффекты без JS | 20k · 03.2026 |
| [GUI Challenges](https://github.com/argyleink/gui-challenges) | Компоненты Адама Аргайла: доступные, адаптивные, с разбором решений | 2k · 02.2025 |
| [design-resources-for-developers](https://github.com/bradtraversy/design-resources-for-developers) | Сводный список ресурсов: шрифты, иконки, палитры, ассеты | 66k · 05.2026 |

Галереи живых сайтов и эталонные дизайн-системы — модуль референсов [refs/README.md](refs/README.md), сегмент [дизайн-системы](refs/sources.md#design-systems).

## Направление → библиотека

| Направление | Чем усилить |
|---|---|
| [editorial](directions/editorial.md) | Tufte CSS (сноски на полях, ширина колонки), LaTeX.css для технических текстов |
| [swiss-minimal](directions/swiss-minimal.md) | Open Props + Every Layout: сетка и шкалы без декора |
| [neubrutalism](directions/neubrutalism.md) | neobrutalism-components (React), PaperCSS для мягкого варианта |
| [bento-dense](directions/bento-dense.md) | Tremor (дашборд-компоненты), Open Props для токенов |
| [dark-oled](directions/dark-oled.md) | Catppuccin Mocha как база нейтралей, Pico.css для тёмной темы из коробки |
| [hud-scifi](directions/hud-scifi.md) | TuiCss, terminal.css |
| Ретро-регистр вне каталога | 98.css / XP.css / 7.css / system.css / NES.css |
| [liquid-glass](directions/liquid-glass.md) | Motion для layout-переходов; Apple HIG как источник метрик ([refs/sources.md](refs/sources.md#design-systems)) |
| [kinetic-type](directions/kinetic-type.md) | GSAP + ScrollTrigger, Lenis; three.js/OGL для объёмного hero |
| [e-ink-paper](directions/e-ink-paper.md) | Modern Font Stacks (Old Style / Slab), Tufte CSS |
| Любое — вместо стоковых фонов | css-doodle, tsParticles, OGL-шейдер |
| Любое — база под свой вид | Radix / Base UI / Ark UI: поведение готово, дефолта нет |
| Прототип, который не должен выглядеть готовым | wired-elements, rough-notation |

⚠️ помечены репозитории без коммитов больше года: CSS от этого не ломается, но баги и новые браузерные фичи чинить некому — проверяй на своём стеке перед тем, как закладывать в проект.
