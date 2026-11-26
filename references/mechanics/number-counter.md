# Счётчик чисел

**id:** number-counter · **M:** 4–10 · **платформа:** web · **цена:** low

## Суть

Число «набегает» от нуля до значения, когда блок со статистикой входит в кадр. Решает задачу «подчеркнуть масштаб»: ключевая цифра запоминается лучше статичной. Финальное значение лежит в DOM с самого начала.

## Когда брать

2–4 ключевые цифры в блоке результатов: клиенты, годы на рынке, объём. Лендинги и отчётные страницы. Одинаковая подача для всех цифр блока.

## Когда не брать

Цифры, которые пользователь должен сверить (цены, тарифы, юридические значения). Дашборды с live-данными: там число обновляется само. Больше 4 счётчиков на экране.

## Реализация

Шрифтовая часть — CSS: `tabular-nums` и резерв ширины, чтобы цифры не дёргали layout. Видимое число помечено `aria-hidden`, а финал дублируется в `.sr-only`.

```html
<span class="num">
  <span aria-hidden="true" data-to="1280">1 280</span>
  <span class="sr-only">1 280</span>
</span>
```

```css
.num { font-variant-numeric: tabular-nums; display: inline-block; min-width: 5ch; }
.sr-only {
  position: absolute; width: 1px; height: 1px; overflow: hidden;
  clip-path: inset(50%); white-space: nowrap;
}
```

```js
const fmt = new Intl.NumberFormat('ru-RU');
const io = new IntersectionObserver((entries) => {
  for (const { isIntersecting, target: el } of entries) {
    if (!isIntersecting) continue;
    io.unobserve(el);
    const to = Number(el.dataset.to), t0 = performance.now(), dur = 1200;
    const tick = (t) => {
      const p = Math.min((t - t0) / dur, 1);
      el.textContent = fmt.format(Math.round(to * (1 - (1 - p) ** 3)));   // ease-out cubic
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }
}, { threshold: 0.6 });
if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
  document.querySelectorAll('[data-to]').forEach((el) => { el.textContent = '0'; io.observe(el); });
}
```

Пресета в ui-ux-pro-max нет (`search.py "counter" --domain gsap` вернул 0 результатов). Одометр (катящиеся колонки цифр) — отдельный дорогой вариант (по колонке на разряд), для M4–6 брать обычный счётчик.

## Фолбэк

- `prefers-reduced-motion: reduce`: скрипт ничего не трогает, число остаётся финальным в разметке.
- Без JS: финальное число уже в HTML, потому что обнуление делает скрипт, а не разметка.
- Touch/мобильный: ничего не отключается; длительность ≤1.2s.
- Проверить на caniuse/MDN: `Intl.NumberFormat('ru-RU')` разделитель разрядов (неразрывный пробел) и `clip-path: inset()` в `.sr-only` на целевых браузерах.

## Теллы

- Счётчик до миллионов с длительностью 3–4s.
- Пропорциональные цифры без `tabular-nums`: ширина «дышит» в процессе счёта.
- Счёт запускается при загрузке страницы, а не при входе блока в кадр: пользователь не видит анимацию.
- Скринридер объявляет промежуточные значения (нет `aria-hidden`, есть `aria-live`).
- Каждое число страницы в счётчике.

## Чек перед сдачей

1. Заявлено = показано: при входе блока в кадр число реально набегает до значения, на 375 и 1440px.
2. Финальное значение лежит в DOM сразу (проверить view-source) и озвучивается скринридером ровно один раз.
3. `font-variant-numeric: tabular-nums` и `min-width` заданы; ширина блока в процессе счёта не меняется (CLS = 0).
4. Длительность ≤1.5s; один observer на все счётчики; INP и LCP не затронуты.
