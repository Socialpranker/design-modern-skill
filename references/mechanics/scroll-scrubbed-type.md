# Типографика, привязанная к скроллу

**id:** scroll-scrubbed-type · **M:** 7–10 · **платформа:** web · **цена:** med

## Суть

Вес, размер или заливка текста меняются строго по прогрессу скролла: заголовок «набирает» вес, строка закрашивается слово за словом. Решает задачу «текст как часть интерфейса»: один акцентный момент в hero или манифесте вместо картинки.

## Когда брать

Один заголовок или короткий манифест (до ~15 слов) в hero, портфолио, редакционной вставке. Есть variable-шрифт с нужной осью (`wght` и/или `wdth`). Тренд «kinetic typography» из [../motion.md](../motion.md) § Хорошие паттерны.

## Когда не брать

Основной текст и длинные абзацы: читать движущийся текст тяжело. Статические шрифты без variable-осей. Несколько таких блоков на странице: «один акцентный момент, не каждое слово прыгает».

## Реализация

CSS scroll-driven: прогресс берётся из положения элемента в viewport. Заливка построена на `background-clip: text`, вес — на оси `wght` variable-шрифта.

```css
.kinetic {
  font-family: var(--font-display-var);      /* variable-шрифт с осью wght */
  font-size: clamp(2.5rem, 7vw, 6rem);
  font-weight: 700;                          /* дефолт = конечное состояние */
  color: var(--ink);
  min-height: 2lh;                           /* резерв высоты: вес меняет перенос строк */
}
@media (prefers-reduced-motion: no-preference) {
  @supports (animation-timeline: view()) and (background-clip: text) {
    .kinetic {
      background: linear-gradient(90deg, var(--ink) 50%, var(--ink-muted) 50%) 0 0 / 200% 100%;
      -webkit-background-clip: text;
      background-clip: text;
      color: transparent;
      animation: fill linear both, weight linear both;
      animation-timeline: view(), view();
      animation-range: entry 10% cover 45%;
    }
    @keyframes fill   { from { background-position: 100% 0; } }
    @keyframes weight { from { font-weight: 300; } }
  }
}
```

Пресета в ui-ux-pro-max для variable-осей нет: `search.py "text split" --domain gsap` вернёт только посимвольный SplitText (его карточка — text-split-reveal). Для scroll-привязки веса в GSAP: `gsap.to(el, { fontWeight: 700, scrollTrigger: { trigger: el, scrub: true } })`, сверить по доке GSAP.

## Фолбэк

- `prefers-reduced-motion: reduce`: блок остаётся в конечном состоянии (`font-weight: 700`, цвет `--ink`), без анимации: дефолтные стили уже конечные, вся анимация и `color: transparent` живут только внутри `@media no-preference`.
- Touch/мобильный: механика работает, но проверить перенос строк на 375px при максимальном весе; при проблемах отключить ось веса и оставить только заливку.
- Нет `animation-timeline` или `background-clip: text`: статичный заголовок конечного веса. Проверить на caniuse/MDN: `animation-timeline: view()`, `animation-range: entry … cover …`, `lh` unit.

## Теллы

- Анимация `font-weight` на абзаце текста: layout-shift при каждом кадре.
- Весь экран заголовков меняется одновременно.
- Диапазон веса 100→900: резкий скачок ширины, перенос слов прыгает.
- `color: transparent` вне `@supports (background-clip: text)`: при отказе браузера текст невидим.
- Гротеск по умолчанию без variable-осей: эффект имитируется `transform: scale`, буквы искажаются.

## Чек перед сдачей

1. Заявлено = показано: на 1440px и 375px вес/заливка реально меняются по скроллу.
2. Текст читаем в любом промежуточном положении и без поддержки `background-clip: text` (есть конечное состояние).
3. Нет CLS: блок имеет резерв высоты, перенос строк на 375px при wght 700 проверен глазами.
4. Анимация `font-weight` — layout, не compositor: в Performance нет long task, механика стоит на одном заголовке.
