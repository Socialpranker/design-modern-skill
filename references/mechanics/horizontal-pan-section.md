# Горизонтальная лента при вертикальном скролле

**id:** horizontal-pan-section · **M:** 7–10 · **платформа:** web · **цена:** high

## Суть

Секция прикалывается к экрану, а вертикальный скролл двигает внутри неё горизонтальную ленту панелей. Решает задачу «показать последовательность как маршрут»: таймлайн, этапы, галерея кейсов с чувством пути.

## Когда брать

Одна секция на страницу с 4–7 панелями одинаковой ширины и естественным порядком слева направо: хронология, шаги, подборка работ. Уровень L3 из [../sites.md](../sites.md): пользователь согласился на GSAP/ScrollTrigger.

## Когда не брать

Если контент нужно сравнивать или искать. На странице уже есть pin (sticky-stack-cards). Мобильные (там нативный свайп удобнее). Секция с критичным для конверсии содержимым: лента прячет часть контента вне кадра.

## Реализация

CSS-first: нативная горизонтальная лента со scroll-snap. Это же полноценный мобильный фолбэк.

```css
.pan { overflow-x: auto; scroll-snap-type: x mandatory; overscroll-behavior-x: contain; }
.pan-track { display: flex; gap: 1.5rem; padding-inline: 1.5rem; }
.pan-item { flex: 0 0 min(80vw, 28rem); scroll-snap-align: start; }
```

Десктопный вариант на GSAP: враппер пинится, трек едет на `-distance` по `scrub`; длина скролла = ширина трека минус viewport.

```js
gsap.registerPlugin(ScrollTrigger);
gsap.matchMedia().add('(min-width: 768px) and (prefers-reduced-motion: no-preference)', () => {
  const wrap = document.querySelector('.pan');
  const track = wrap.querySelector('.pan-track');
  const distance = () => track.scrollWidth - innerWidth;
  wrap.style.overflow = 'hidden';
  wrap.style.scrollSnapType = 'none';
  gsap.to(track, {
    x: () => -distance(), ease: 'none',
    scrollTrigger: {
      trigger: wrap, start: 'top top',
      end: () => '+=' + distance(),
      pin: true, scrub: 1, invalidateOnRefresh: true,
    },
  });
  return () => { wrap.style.overflow = ''; wrap.style.scrollSnapType = ''; };
});
```

Пресет: `python3 ~/.claude/skills/ui-ux-pro-max/scripts/search.py "pin scrub" --domain gsap` — тир Complex (pin + scrub). Отдельного пресета «horizontal» в базе нет.

## Фолбэк

- `prefers-reduced-motion: reduce` и ширина <768px: ветка GSAP не выполняется, остаётся нативная лента со scroll-snap, пользователь листает сам.
- Touch: отключить пин целиком (`matchMedia` выше по ширине); можно добавить `(pointer: fine)` в условие.
- Проверить на caniuse/MDN: `overscroll-behavior-x`, `scroll-snap-type` на целевых версиях Safari.

## Теллы

- Пин на длинную дистанцию: секция «застряла», пользователь не понимает, когда она кончится.
- Нет индикатора прогресса или видимого края следующей панели.
- Панели с интерактивом (формы, ссылки) внутри анимируемого трека.
- Две горизонтальные ленты на странице.
- `end` захардкожен числом, а не считается от `scrollWidth`: ломается при ресайзе и подгрузке шрифтов.

## Чек перед сдачей

1. Заявлено = показано: на 1440px лента реально едет по скроллу, на 375px листается нативно.
2. `end` считается функцией от ширины трека, есть `invalidateOnRefresh: true`; после загрузки картинок/шрифтов вызван `ScrollTrigger.refresh()`.
3. Крайние панели видны целиком в начале и в конце хода; контент ленты доступен с клавиатуры (Tab ведёт по панелям).
4. Длина пина ≤ 4 экранов; LCP не ухудшился, нет long task на скролле (INP).
