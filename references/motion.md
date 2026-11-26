# Motion-дисциплина (анимации без слопа)

Современный ≠ «всё двигается». Современный = **сдержанное, быстрое, осмысленное** движение. Переанимированный интерфейс читается как AI-слоп так же явно, как фиолетовый hero.

> **Граница:** этот файл — *дисциплина* (что анимировать, тайминги, доступность) + **нативные стеки** (Reanimated/SwiftUI/Compose). Реализацию web-анимаций (Motion library, CSS) пишем сами, отдельного скилла под это нет. Актуальный синтаксис сверяй с офиц. доками (motion.dev), не по памяти.

## Базовые правила

- **Тайминги:** 150–300ms для большинства переходов. UI-микровзаимодействия ближе к 150–200ms, входы крупных блоков — до 300–400ms.
- **Easing:** `ease-out` (или своя кривая вроде `cubic-bezier(0.23, 1, 0.32, 1)`) и на вход, и на выход. **`ease-in` в UI не используй:** медленный старт даёт задержку отклика, интерфейс кажется вялым (Emil Kowalski; раньше здесь стояло «`ease-in` на выход» — правило снято). Дефолтный `ease`/`linear` — плоско.
- **Выход короче входа.** Закрытие/исчезновение быстрее появления.
- **Частота решает, анимировать ли вообще.** Действие повторяется сотни раз в день (шорткаты, открытие командной палитры, переключение вкладок) — без анимации. Любое действие с клавиатуры не анимируй никогда. Редкое или первое (онбординг, празднование результата) — можно добавить удовольствие.
- **Вход с `scale(0.95)` + `opacity`, не с `scale(0)`.** Из нуля элемент «вылетает из ниоткуда»; из 0.95 он выглядит как реальный объект. Поповер и дропдаун растут от триггера (`transform-origin: var(--transform-origin)`), модалка остаётся по центру.
- **Нажатие:** `:active { transform: scale(0.97) }`, 100–160ms — кнопка отвечает на касание.
- **Длительности по элементу:** нажатие кнопки 100–160ms, тултип 125–200ms, дропдаун 150–250ms, модалка/дровер 200–500ms. UI-анимация дольше ~300ms читается как торможение.
- **Один оркестрированный вход на страницу.** Не «каждый блок выезжает по скроллу». Один заметный момент при загрузке, дальше тихо.
- **Прерываемость.** Анимация не должна блокировать пользователя — если он кликнул, реагируй сразу, не жди конца анимации. Планка сместилась к скорости: пользователя не впечатляют вычурные долгие переходы, он ждёт мгновенный отклик — длинная анимация на каждое действие читается как вчерашний день.

## Что НЕ анимировать

- ❌ `transition: all` — дёргается, анимирует лишнее. Перечисляй свойства: `transition: transform .2s ease-out, opacity .2s ease-out`.
- ❌ `width`/`height`/`top`/`left` — вызывают layout-reflow, тормозят. Анимируй `transform` (translate/scale) и `opacity` — они на GPU.
- ❌ Bounce/elastic easing — кнопки впрыгивают, иконки качаются. Телл «модно 10 лет назад». Допустимо одно: лёгкая пружина с перелётом до ~8% на `scale`/`translate` поповера или шторки через `linear()` (пример в web-platform: `natural-interactions`, `physics-based-easing`). Перед ней — декларация с ключевым словом (`ease-out`) как фолбэк, саму `linear()` пиши inline, не через custom property, иначе фолбэк пропадёт. На `opacity` пружину не ставь: перелёт за 0 и 1 даёт мерцание.
- ❌ Глобальный сброс `animation-duration: 0.01ms` под reduced-motion — часть анимаций от него становится резче. Reduced-motion решается по месту (ниже).
- ❌ `hover:scale-105` на каждой карточке. Точечно и осмысленно.
- ❌ CLS (layout shift) от анимаций — не двигай контент, под который ещё не выделено место.

## Доступность

- **`prefers-reduced-motion: reduce`** — уважать всегда. Оборачивай нетривиальное движение:
  ```css
  @media (prefers-reduced-motion: no-preference) {
    .card { transition: transform .2s ease-out; }
  }
  ```
- Параллакс, автоплей, кинетика — отключать при reduced-motion.
- Два режима. Анимация не нужна вовсе: статика по умолчанию, движение внутри `@media (prefers-reduced-motion: no-preference)`. Анимация нужна мягче (индикатор загрузки): базовое правило плюс `@media (prefers-reduced-motion: reduce)` с длиннее `animation-duration`. Смену цвета на hover не выключай, гасится только движение, масштаб, поворот и бесконечные циклы.
- Выключенная анимация оставляет элемент в конечном состоянии: не застревает на `opacity: 0`. Код, который ждёт `animationend`/`transitionend`, при reduced-motion их не получит — проверяй `el.getAnimations().length === 0` и продолжай сразу.
- Автодвижение дольше 5 секунд рядом с другим контентом (карусель, бегущая строка, фон-видео, лотти-цикл) получает видимую кнопку паузы, доступную с клавиатуры (WCAG 2.2.2). `prefers-reduced-motion` её не заменяет: включили его не все, кому движение мешает.
- Не больше трёх вспышек в секунду при любой настройке движения (WCAG 2.3.1), в `no-preference` тоже.
- Появление и исчезновение с `display: none`, `<dialog>`, `[popover]`: `@starting-style` + `transition-behavior: allow-discrete` отдельной декларацией (в шорткате `transition` старые браузеры выбросят всё правило) + `overlay` для top layer. Реализация — web-platform: `animate-element-entry-exit`, `animate-to-from-top-layer`.

## Хорошие паттерны

- **Staggered reveal** — элементы списка появляются с задержкой 30–60ms друг за другом (один раз, на входе).
- **Hover-сюрприз** — небольшое осмысленное изменение (сдвиг тени, подчёркивание, смена иконки), не зум всего.
- **Shared-element transition** — элемент «перетекает» между состояниями (View Transitions API).
- **Scroll-trigger** — точечно для сторителлинга, не для каждой секции.
- **Kinetic / variable typography** — заголовок реагирует на скролл/ховер/курсор, variable-шрифт меняет вес/ширину по ходу. Текст как часть интерфейса, не статичный блок. Сильно для hero/портфолио/splash — но **один акцентный момент**, не каждое слово прыгает. Реализация: variable-font axes + scroll-progress; синтаксис сверять с офиц. доками.

## Инструменты по стеку

| Стек | Чем анимировать |
|---|---|
| HTML/CSS | CSS-only (`transition`, `@keyframes`, View Transitions API, scroll-driven `animation-timeline`); API и фолбэк — скилл `web-platform` |
| React (веб) | **Motion** (бывш. Framer Motion) — `motion.div`, variants, `AnimatePresence` |
| React Native / Expo | **Reanimated 3** (`useSharedValue`, `useAnimatedStyle`, `withSpring`/`withTiming`) + Gesture Handler. Layout-анимации через `Layout`/`entering`/`exiting` |
| SwiftUI | `withAnimation(.spring/.easeOut)`, `.animation(_:value:)`, `matchedGeometryEffect` для shared-element, `.transition` |
| Jetpack Compose | `animate*AsState`, `AnimatedVisibility`, `updateTransition`, `Modifier.animateContentSize()` |
| Сложный scroll/timeline (веб) | **GSAP** + ScrollTrigger |
| Программное видео/моушн-графика | Remotion (React→video) или hyperframes (HTML+GSAP→video) |

**Актуальный API-синтаксис** (Motion variants, GSAP timeline, Reanimated worklets, SwiftUI/Compose) бери из официальной документации библиотеки (WebFetch по странице API нужной версии): Context7 удалён. Не полагайся на память по версиям библиотек — синтаксис меняется (особенно Reanimated worklets и Compose animation API).

## Нативные анимации (мобилка)

Правила те же (сдержанность, 150–300ms, ease-out/spring, без ease-in), но платформа добавляет нюансы:

- **Пружины (spring) — родной язык мобильного.** На iOS/Android spring-физика воспринимается естественнее, чем фиксированный тайминг. SwiftUI `.spring(response:dampingFraction:)`, Compose `spring(dampingRatio, stiffness)`, Reanimated `withSpring()`. Не переусердствуй с bounce — лёгкая, не «желейная».
- **Shared-element transition** — элемент перетекает между экранами (фото из списка → детально). SwiftUI `matchedGeometryEffect`, Compose Shared Element Transitions, RN — `react-native-shared-element`/Reanimated. Сильный приём, но один-два на флоу, не везде.
- **Жест-ведомые анимации** — drag/swipe, где анимация следует за пальцем (bottom-sheet, swipe-to-dismiss). Должна быть прерываемой и реверсивной (отпустил на полпути — вернулось). Reanimated + Gesture Handler, SwiftUI `DragGesture`, Compose `draggable`.
- **Уважай Reduce Motion платформы:** iOS `UIAccessibility.isReduceMotionEnabled` / SwiftUI `@Environment(\.accessibilityReduceMotion)`; Android — `ANIMATOR_DURATION_SCALE`; RN — `AccessibilityInfo.isReduceMotionEnabled()`. При включённом — убирай параллакс, заменяй движение на fade.
- **60/120fps:** анимируй `transform`/`opacity`, не layout. На RN держи анимации на UI-потоке (Reanimated worklets), не на JS-потоке — иначе дёргается при нагрузке.

**Нативные motion-теллы:**
- Переанимированный онбординг (всё прыгает, отвлекает) → одна осмысленная анимация на экран.
- Bounce/overshoot на всём подряд → редко и легко.
- Линейные `easeIn`/`linear` переходы экранов вместо платформенных push/sheet → используй нативную навигацию-анимацию.
- Анимация игнорирует Reduce Motion → провал доступности на обеих платформах.

> Связь с остальным: дисциплина «что и как анимировать» здесь; эстетика motion под конкретный жанр — в [design-styles.md](design-styles.md) (напр. Editorial → «тихая, одна анимация»; Cyberpunk → глитч уместен). Полная motion-теория с ~20 правилами — в `ui-ux-pro-max` (`search.py "animation motion" --domain ux`).
