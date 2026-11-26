# Каталог дизайн-стилей (для мгновенных рекомендаций)

**Разделы:**

- Два уровня источника
- Как выбирать направление под бриф
- Топ-стили (краткая спека; 13 стилей — ссылки на карточки)
- Свежие направления
- Что делать после выбора стиля

Этот файл — **быстрый справочник**: чтобы по запросу «сделай в стиле необрутализм» сразу выдать спеку и не импровизировать, а по расплывчатому брифу — предложить 2–3 уместных направления.

> Точка входа при выборе — [directions/INDEX.md](directions/INDEX.md): 24 направления там разобраны карточками (ядро, носитель иерархии, теллы, чек перед сдачей). Сюда приходят за направлением, карточки которого ещё нет.

## Два уровня источника

1. **Эта таблица** — курированные стили без карточки (Brutalism, Glassmorphism, Aurora) с краткой спекой; у остальных 13 стилей здесь только ссылка на карточку в `directions/`. Для быстрого выбора и рекомендации.
2. **Полный каталог (79 стилей)** живёт в скилле `ui-ux-pro-max` со **всеми** деталями (точные hex, CSS-переменные, чеклист внедрения, «не используй для», совместимость со стеком). Когда направление выбрано — **достань полную спеку оттуда**:

```bash
python3 ~/.claude/skills/ui-ux-pro-max/scripts/search.py "neubrutalism" --domain style
# или сгенерить целую дизайн-систему под проект:
python3 ~/.claude/skills/ui-ux-pro-max/scripts/search.py "editorial magazine fintech" --design-system -p "ProjectName"
```

Правило: **направление выбирается в [directions/INDEX.md](directions/INDEX.md); этот файл нужен, когда подходящей карточки там нет.** Тогда стиль берётся из таблицы ниже, детали из ui-ux-pro-max search, дальше обычный порядок SKILL.md §3.

---

## Как выбирать направление под бриф

| Бриф / сигнал | Уместные стили |
|---|---|
| «Серьёзный / enterprise / дашборд» | Swiss/Minimalism, Bento Grid, Data-Dense, Dark Mode (OLED) |
| «Премиум / дорого / high-end» | Editorial, Swiss Modernism 2.0, Liquid Glass, Exaggerated Minimalism |
| «Молодёжно / Gen Z / стартап / смело» | Neubrutalism, Y2K, Gen Z Maximalism, Memphis |
| «Тёплый / wellness / эко / спокойный» | Organic/Biophilic, Nature Distilled, Claymorphism |
| «Техно / крипто / гейминг / футуризм» | Cyberpunk, HUD/Sci-Fi FUI, Retro-Futurism, Vaporwave |
| «Контент / блог / медиа / манифест» | Editorial Grid, Swiss, E-Ink/Paper |
| «Лендинг продукта / конверсия» | Hero-Centric, Bento Grid, Conversion-Optimized |
| «Нативное iOS/Apple-приложение» | **Liquid Glass** (системный канон iOS 26), Modern-Minimal + SF |
| Бриф расплывчатый («просто лендинг для X») | Решает мудборд (как в directions/INDEX.md): направление из мира предмета, из дальнего ряда или новое. Не generic SaaS и не Editorial: off-white + сериф + метки и есть дефолт модели |

⚠️ **Разнообразие в проекте:** две страницы одного проекта не должны быть цветосвапом одного каркаса. Если для лендинга взял Editorial — для дашборда логично Swiss/Bento, а не «тот же Editorial другим цветом».

---

## Топ-стили (краткая спека)

Без карточки: суть · цвет · шрифты · ключевой приём · когда брать · чего избегать. С карточкой: ссылка.

### Neubrutalism (необрутализм)

Есть карточка: [directions/neubrutalism.md](directions/neubrutalism.md) — ядро, носитель иерархии, теллы, чек. Точные hex: `search.py`.

### Brutalism (брутализм, «сырой»)
Анти-дизайн: дефолтные шрифты, видимая сетка, мгновенные переходы, монохром + чистые primary.
- **Цвет:** чистые primary (#FF0000, #0000FF, #FFFF00) + ч/б.
- **Шрифт:** system-ui / monospace, вес 700+.
- **Приём:** `border-radius: 0; transition: none;` асимметрия, видимые бордеры, намеренная «поломанность».
- **Когда:** портфолио, арт-проекты, контр-культура, тех-блоги.
- **Избегать:** корпоратив, customer-facing professional.

### Swiss / Minimalism (швейцарский)

Есть карточка: [directions/swiss-minimal.md](directions/swiss-minimal.md) — ядро, носитель иерархии, теллы, чек. Точные hex: `search.py`.

### Editorial / Magazine (журнальный)

Есть карточка: [directions/editorial.md](directions/editorial.md) — ядро, носитель иерархии, теллы, чек. Точные hex: `search.py`.

### Glassmorphism (стекло)
Матовое полупрозрачное стекло, блюр фона, тонкие бордеры, глубина слоёв.
- **Цвет:** полупрозрачные слои поверх цветного/градиентного фона.
- **Приём:** `backdrop-filter: blur(12px); background: rgba(255,255,255,.1); border: 1px solid rgba(255,255,255,.2);`
- **Когда:** современный SaaS, fintech-дашборды, high-end. **Только при реальной глубине слоёв.**
- **Избегать:** как декор без наложения (тогда это слоп), low-end устройства (дорого по перф).
- ⚠️ **Как основа лейаута выдохся** — ранние версии «хорошо в макете, разваливаются в проде» (контраст плывёт на неконтролируемом фоне). Выжил **только как акцент** (карточки, бейджи, навигация над контролируемым градиентом). На Apple-платформах его место занял Liquid Glass (см. ниже).

### Liquid Glass — системный канон Apple

Есть карточка: [directions/liquid-glass.md](directions/liquid-glass.md) — ядро, носитель иерархии, теллы, чек. Точные hex: `search.py`.

### Claymorphism (пластилин)

Есть карточка: [directions/claymorphism.md](directions/claymorphism.md) — ядро, носитель иерархии, теллы, чек. Точные hex: `search.py`.

### Bento Grid (бенто)

Есть карточка: [directions/bento-dense.md](directions/bento-dense.md) — ядро, носитель иерархии, теллы, чек. Точные hex: `search.py`.

### Dark Mode / OLED

Есть карточка: [directions/dark-oled.md](directions/dark-oled.md) — ядро, носитель иерархии, теллы, чек. Точные hex: `search.py`.

### Aurora UI / Gradient Mesh
Мягкие многоцветные градиентные «сияния» как фон. ⚠️ Грань со слопом.
- **Когда:** hero-фоны, креатив-бренды — **осознанно**, не purple→pink→cyan блоб.
- **Избегать:** дефолтную aurora-палитру (это телл). Делай свою температуру, < 20–30% площади, без анимации на весь экран.

### Cyberpunk / HUD Sci-Fi (FUI)

Есть карточка: [directions/hud-scifi.md](directions/hud-scifi.md) — ядро, носитель иерархии, теллы, чек. Точные hex: `search.py`.

### Organic / Biophilic (природный)

Есть карточка: [directions/organic-biophilic.md](directions/organic-biophilic.md) — ядро, носитель иерархии, теллы, чек. Точные hex: `search.py`.

### Y2K / Vaporwave (ретро 2000-х/80-90-х)

Есть карточка: [directions/y2k-chrome.md](directions/y2k-chrome.md) — ядро, носитель иерархии, теллы, чек. Точные hex: `search.py`.

### Memphis / Gen Z Maximalism

Есть карточка: [directions/memphis-maximal.md](directions/memphis-maximal.md) — ядро, носитель иерархии, теллы, чек. Точные hex: `search.py`.

### Exaggerated Minimalism (гипер-минимализм)

Есть карточка: [directions/exaggerated-minimal.md](directions/exaggerated-minimal.md) — ядро, носитель иерархии, теллы, чек. Точные hex: `search.py`.

### E-Ink / Paper (бумага)

Есть карточка: [directions/e-ink-paper.md](directions/e-ink-paper.md) — ядро, носитель иерархии, теллы, чек. Точные hex: `search.py`.

## Свежие направления

Не отдельные стили, а **приёмы-модификаторы** поверх выбранного жанра — то, что сейчас читается как «живое», а не «вчерашний дефолт». Срок годности тренда ~1–2 года — проверяй актуальность.

Список ниже написан от руки; что сейчас реально в выдаче, показывают месячные срезы [trends.md](trends.md), и при расхождении верь срезу.

- **Kinetic / variable typography** — текст реагирует на скролл/ховер/звук; variable-шрифт меняет вес/ширину. Заголовок как часть интерфейса. Сильно для hero/портфолио. «Uniformity is out, character is in».
- **Dopamine / saturated color** — возврат ярких насыщенных палитр после мутных пастелей. Высококонтрастные пары, выразительные оттенки. ⚠️ не путать с дефолтным purple-градиентом — это про осознанный смелый цвет.
- **Broken / organic grid** — слом жёсткой 12-колонки: асимметрия, перекрытия, диагонали. Прямой ответ на template-sameness. Для креатива/моды/портфолио.
- **Human / anti-AI authenticity** («Human Scribble») — скетчи поверх фото, рукописное, коллаж — как осознанный противовес гиперполированному AI-output.

**Выдохлось параллельно:** пастель/«light & airy» (датирует), минимализм без души («absence of design, not restraint»), dark mode как дефолт (~70% жалоб на читаемость — это выбор, не презумпция), motion ради motion («dishonest animation»).

---

## Что делать после выбора стиля

1. `python3 ~/.claude/skills/ui-ux-pro-max/scripts/search.py "<стиль>" --domain style` → точные hex, CSS-переменные, чеклист.
2. Применить [constraints.md](constraints.md) (3–5 цветов + нейтрали отдельно, 2 шрифта, токены).
3. Гейт, макеты и код по SKILL.md §2–3.
4. Прогнать через [anti-slop-catalog.md](anti-slop-catalog.md) и чек [anti-slop.md](anti-slop.md) — особенно теллы, к которым стиль склонен (Aurora → блоб; Glass/Liquid Glass → блюр без реальной глубины; Bento → равная 3-колонка или дефолтный ответ на «секцию фич»; dopamine-color → скатиться в purple-градиент).
