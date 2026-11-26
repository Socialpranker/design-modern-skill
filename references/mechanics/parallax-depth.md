# Параллакс-глубина

**id:** parallax-depth · **M:** 7–10 · **платформа:** web · **цена:** high

## Суть

Два-три слоя двигаются с разной скоростью при скролле, создавая ощущение глубины. Решает задачу «сцена, а не плоская картинка» в hero или иллюстративной секции.

## Когда брать

Hero или одна иллюстративная секция с 2–3 декоративными слоями (фон, средний план, передний план). Сайты L2/L3 из [../sites.md](../sites.md).

## Когда не брать

Параллакс текста и интерактивных контролов. Больше 3 слоёв. Мобильные и слабые устройства. Страницы, где уже есть видео-hero или другая механика M8+ (см. бюджеты в [INDEX.md](INDEX.md)).

## Реализация

CSS scroll-driven, только `transform: translate3d`. Таймлайн задаётся на секции, слои ссылаются на него. Глубина слоя — переменная `--depth`.

```css
.scene { position: relative; overflow: clip; view-timeline: --scene block; }
.layer { position: absolute; inset: 0; }
.layer[data-depth="1"] { --depth: .2; }   /* дальний: двигается медленно */
.layer[data-depth="2"] { --depth: .5; }
.layer[data-depth="3"] { --depth: 1; }    /* ближний: двигается быстрее всех */

@media (prefers-reduced-motion: no-preference) and (min-width: 768px) {
  @supports (animation-timeline: view()) {
    .layer {
      animation: drift linear both;
      animation-timeline: --scene;
      will-change: transform;
    }
    @keyframes drift {
      from { transform: translate3d(0, calc(var(--depth) * -8vh), 0); }
      to   { transform: translate3d(0, calc(var(--depth) *  8vh), 0); }
    }
  }
}
```

Потолок: 3 слоя. Каждый слой — отдельный композитный слой в памяти GPU, и цена растёт с площадью слоя. На странице максимум одна сцена. Дельта 5–15% высоты, не больше.

Пресет GSAP (если ScrollTrigger уже подключён): `python3 ~/.claude/skills/ui-ux-pro-max/scripts/search.py "parallax" --domain gsap` — тиры Subtle (`yPercent: 10`) и Standard (до 3–4 слоёв, один ScrollTrigger на группу).

## Фолбэк

- `prefers-reduced-motion: reduce`: слои статичны, `animation` и `will-change` не применяются.
- Мобильный (<768px) и touch: слои статичны; параллакс на мобильном браузере конфликтует с адресной строкой и резиновым скроллом.
- Нет `animation-timeline`: статичная композиция слоёв. Проверить на caniuse/MDN: `view-timeline` и ссылку на именованный таймлайн из потомков, а также `overflow: clip`.

## Теллы

- Параллакс на тексте и кнопках: заголовок «уплывает» из-под пальца.
- 5+ слоёв с полупрозрачными PNG: тяжёлая сцена ради эффекта.
- Слои разных скоростей не привязаны к смыслу: фон едет быстрее переднего плана.
- Горизонтальный скролл или белые поля у краёв сцены из-за выхода слоя за границу.
- `will-change: transform` на всей странице.

## Чек перед сдачей

1. Заявлено = показано: на 1440px слои реально разъезжаются при скролле, на 375px сцена статична.
2. Не больше 3 слоёв, один `transform: translate3d`, без анимации размеров и `top`.
3. Сцена не уходит за границы: `overflow: clip` на контейнере, нет горизонтального скролла.
4. LCP не ухудшился (фон-слой оптимизирован, не больше нужного размера); в Performance нет long task на скролле, INP в норме.
