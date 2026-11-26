# Роутинг инструментов (какой звать под задачу)

Этот скилл — дирижёр. Он не делает всё сам, а направляет к нужному инструменту из арсенала пользователя. Ниже — карта: тип дизайн-задачи → инструмент → как вызвать.

## Карта решений

| Задача | Инструмент | Как |
|---|---|---|
| Нужен готовый характер, а не свой с нуля | **[libraries.md](libraries.md)** | Библиотеки со смещённым центром: ретро-ОС, рукотворные, типографские (Tufte/LaTeX.css), генеративные фоны (css-doodle), токены (Open Props). Карта «направление → чем усилить» |
| Узнать спеку стиля / сгенерить дизайн-систему | **ui-ux-pro-max** (skill) | `python3 ~/.claude/skills/ui-ux-pro-max/scripts/search.py "<стиль/бриф>" --domain style` или `--design-system -p "Name"` |
| Реально сверстать distinctive UI (React/HTML) | сами, по [constraints.md](constraints.md) | Скиллы-конкуренты вроде frontend-design и impeccable лучше выключить, чтобы не спорили за вызов. Дисциплина вёрстки — в constraints.md + anti-slop.md |
| Каким веб-API сверстать компонент или поведение, нужен ли фолбэк | **web-platform** (skill) | `python3 ~/.claude/skills/web-platform/scripts/search.py "<действие + UI-объект>"`, затем Read гайда и его `expectations.md`. Устаревшее в готовом коде: `scripts/legacy_scan.py <папка>` |
| Генерация экранов приложения из текста | **Stitch MCP** (Google, бесплатно) | Подключить: `npx @_davideast/stitch-mcp init` → бесплатно, дневной лимит (~400 дизайн-кредитов/день) |
| Премиум-компоненты React/Tailwind по запросу | **Magic MCP** (21st.dev, freemium) | `npx @21st-dev/cli@latest install claude --api-key <KEY>` → команда `/ui` |
| Готовые компоненты shadcn (React) | **shadcn MCP** | `npx -y shadcn@latest mcp` (community, без подписки) или офиц. `pnpm dlx shadcn@latest mcp init --client claude` (нужен Pro ~$19/мес). ⚠️ ломай дефолтный shadcn-вид |
| Актуальный API motion-либ (Motion/GSAP) | официальная документация библиотеки (WebFetch) | Страницу API нужной версии читать, а не писать по памяти: синтаксис между версиями меняется. Context7 удалён, его инструментов нет. NB: Framer Motion переименован в **Motion** (motion.dev), импорт `motion/react` |
| Постеры / арт / обложки (статика, PNG/PDF) | **canvas-design** (skill, установлен) | Вызвать skill — дизайн-движок для арта кодом |
| Генеративный арт / паттерны (p5.js) | **algorithmic-art** (не установлен) | В списке доступных скиллов его нет — проверить перед обещанием. Фолбэк: canvas-design |
| Презентации / деки (.pptx редактируемый) | **pptx** (skill, установлен) | Вызвать skill — гнать через его Design-секцию + QA-петлю (иначе слоп) |
| «Вау»-дек для экрана/демо (HTML-слайды) | reveal.js/Slidev вручную, либо **claro** (skill) | HTML-подход, экспорт в PDF. claro — thesis-led деки без слопа (.pptx + PDF) |
| Видео-презентация / моушн-графика кодом | **hyperframes** (не установлен) | `npx skills add heygen-com/hyperframes` (skill, не plugin). HeyGen-ключ нужен только для облачного рендера/voiceover — локальный HTML-рендер без ключа |
| Растровые иллюстрации / фото (генерация) | нет нативного — все платные | Точечно: nanobanana MCP (Gemini key, `gemini-nanobanana-mcp`), Adobe Firefly (unofficial MCP), Runway (офиц. MCP, runwayml.com/mcp). Не ставить заранее |
| Интерактивный HTML-эксплорер с контролами | **playground** (не установлен) | Живая замена — Artifact (HTML-страница) или скилл `artifact-design` |
| Техническая схема (архитектура, sequence, ER, state, swimlane, quadrant…) | **diagram-design** (плагин, включён) | Вызвать скилл. Больше 40 типов, вывод — самодостаточный HTML + inline SVG; импорт draw.io/Mermaid, экспорт PNG/SVG. Дисциплина и бюджет сложности — [diagrams.md](diagrams.md) |
| График по данным (bar/line/scatter/gantt/radar) | **dataviz** (встроенный) | Читать **до** первой строки кода чарта. Эти типы есть и у diagram-design, но dataviz строже по цвету/осям/доступности |
| Диаграмма внутри Artifact | **artifact-diagramming** (встроенный) | Mermaid рендерится нативно (```mermaid или `<pre class="mermaid">`) |
| Экран Telegram Mini App | сами, по **[telegram-mini-app.md](telegram-mini-app.md)** | Тема клиента через `--tg-theme-*`, системные MainButton/BackButton, safe-area. Паттерны экрана — [mobile.md](mobile.md) |
| OG-картинка / карточка для соцсетей | HTML + headless-браузер, по **[social-cards.md](social-cards.md)** | Playwright/Puppeteer по шаблону; разовая арт-обложка — `canvas-design` |
| Вывод CLI-инструмента | сами, по **[cli-output.md](cli-output.md)** | 16 ANSI-цветов, `NO_COLOR`, ASCII-фолбэк |
| README / документация репозитория | сами, по **[readme-docs.md](readme-docs.md)** | Первый экран, картинки в обеих темах GitHub, mermaid для схем |

## Типовые сценарии (что за чем)

**«Сделай современный лендинг для X»** и **«Сделай в стиле необрутализм»**
Порядок один: SKILL.md §3 (бриф → направление из [directions/INDEX.md](directions/INDEX.md) и референсы → гейт → макеты → код → теллы → проверка). Названный стиль сразу даёт направление; есть карточка — работать по ней, нет — краткая спека в [design-styles.md](design-styles.md). DESIGN.md по [sites.md](sites.md) пишется после гейта, до макетов.

**«Нужен дек/презентация»**
1. Дизайн-направление и структура → [presentations.md](presentations.md) (clarification-чеклист + жёстко зафиксированное направление).
2. `claro` skill (thesis-led, .pptx + PDF) или `pptx` для редактируемого .pptx, ИЛИ reveal.js/Slidev вручную для «вау»-веб-дека.
3. Обязательно гнать через дизайн-секцию инструмента + [anti-slop-catalog.md](anti-slop-catalog.md) чек (презентации тоже слопятся: accent-линия под заголовком, дефолтный синий, text-only слайды).

**«Нужна графика/постер/обложка»**
1. `canvas-design` (статика) или `algorithmic-art` (генеративка).
2. Растровая фото-генерация — только через платный MCP, точечно.

**«Нарисуй схему архитектуры / потока / состояний»**
1. Гейт → [diagrams.md](diagrams.md) § 1: читатель узнает из схемы больше, чем из абзаца? Нет → таблица или текст, схему не рисуем.
2. Бюджет сложности → [diagrams.md](diagrams.md) § 2 (≤9 узлов, ≤12 стрелок, ≤2 акцента). Не влезло → обзор + деталь, а не мелкий шрифт.
3. Рисовать → скилл `diagram-design`; в брендированном проекте сперва подставить свои токены в его `style-guide.md`.
4. Перед сдачей → [anti-slop-catalog.md](anti-slop-catalog.md) § Схемы и диаграммы (диагонали, лейбл на линии, легенда внутри поля, mono как «dev-шрифт»).

**«Прототип идеи быстро»**
Это макеты шага 4 из SKILL.md: самодостаточный HTML в `<проект>/work/mockups/`. `Stitch MCP` или `Magic MCP` годятся только как черновик идеи до гейта: их вывод в макеты не идёт, потому что несёт дефолтный стиль генератора.

## Что НЕ дублировать

- Полный каталог стилей, палитры, шрифт-пары, иконки → **ui-ux-pro-max** (не переписывать сюда).
- Сама вёрстка distinctive UI → по [constraints.md](constraints.md) (этот скилл задаёт дисциплину).
- API-доки либ → официальная документация через WebFetch — не хардкодить синтаксис по памяти.
- SVG-примитивы схем (элбоу, маркеры стрелок, маски подписей, иконки стека) → **diagram-design** `references/` (не переписывать сюда; здесь только гейт, бюджет и теллы).
