# Магнитная кнопка и подсветка под курсором

**id:** magnetic-cursor-spotlight · **M:** 6–10 · **платформа:** web · **цена:** low

## Суть

Кнопка слегка тянется к курсору, а на карточке или фоне следом за указателем движется мягкое пятно света. Решает задачу «отклик на присутствие»: главное действие на странице заметнее, поверхность не плоская.

## Когда брать

Одна главная CTA и/или одна сетка карточек на десктопе, где у пользователя мышь или трекпад. Сайты L3 из [../sites.md](../sites.md) (cursor-follow).

## Когда не брать

Мобильные и планшеты: там нет hover. Формы и интерфейсы, где кнопка должна оставаться на месте под пальцем и курсором (магнит сдвигает цель клика). Все кнопки подряд: магнит на каждой читается как слоп.

## Реализация

Подсветка — CSS-переменные, которые обновляет `pointermove`; магнит — `transform` внутреннего элемента, не самого хит-таргета.

```css
@media (hover: hover) and (pointer: fine) {
  .spot {
    background:
      radial-gradient(240px circle at var(--mx, 50%) var(--my, 50%),
                      rgb(255 255 255 / .10), transparent 60%),
      var(--surface);
  }
  [data-magnet] { display: inline-block; padding: 12px; }  /* зона притяжения шире кнопки */
  .magnet-inner {
    display: inline-block;
    transform: translate(var(--tx, 0), var(--ty, 0));
    transition: transform .2s ease-out;
  }
}
@media (prefers-reduced-motion: reduce) {
  .magnet-inner { transform: none; }
}
```

```js
const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
if (fine && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  document.querySelectorAll('.spot').forEach((el) => {
    el.addEventListener('pointermove', (e) => {
      const r = el.getBoundingClientRect();
      el.style.setProperty('--mx', `${e.clientX - r.left}px`);
      el.style.setProperty('--my', `${e.clientY - r.top}px`);
    });
  });
  document.querySelectorAll('[data-magnet]').forEach((el) => {
    el.addEventListener('pointermove', (e) => {
      const r = el.getBoundingClientRect();   // обёртка не двигается, rect стабилен
      el.style.setProperty('--tx', `${(e.clientX - r.left - r.width / 2) * 0.25}px`);
      el.style.setProperty('--ty', `${(e.clientY - r.top - r.height / 2) * 0.25}px`);
    });
    el.addEventListener('pointerleave', () => {
      el.style.removeProperty('--tx'); el.style.removeProperty('--ty');
    });
  });
}
```

Пресет GSAP для магнита (`quickTo`, коэффициент 0.3): `python3 ~/.claude/skills/ui-ux-pro-max/scripts/search.py "magnetic" --domain gsap` (Hover Micro-interaction, тир Complex).

## Фолбэк

- `prefers-reduced-motion: reduce`: магнит выключен (`transform: none`, слушатели не вешаются); подсветка тоже не отслеживает курсор и стоит на дефолтной позиции или отсутствует.
- Touch/мобильный (`hover: none` или `pointer: coarse`): ни подсветки, ни магнита; кнопка и карточка статичны, стили спрятаны внутри `@media (hover: hover) and (pointer: fine)`.
- Проверить на caniuse/MDN: `@media (pointer: fine)` на гибридных устройствах (ноутбук с тачскрином).

## Теллы

- Магнит на всех кнопках, включая вторичные.
- Смещение больше ~8px: кнопка «убегает» из-под курсора, клик промахивается.
- Подсветка с высокой яркостью и цветным градиентом: свечение ради свечения.
- Курсор заменён кастомным кругом без причины (скрыт системный указатель).
- Мерцающий hover: `getBoundingClientRect` берётся у движущегося элемента.

## Чек перед сдачей

1. Заявлено = показано: на десктопе с мышью магнит и подсветка видны, на touch их нет и ничего не сломано.
2. Хит-таргет не двигается (двигается только `.magnet-inner`), кнопка достижима клавиатурой, у `:focus-visible` свой стиль без магнита.
3. С `prefers-reduced-motion: reduce` нет движения вообще.
4. `pointermove` только пишет CSS-переменные; нет тяжёлой работы в обработчике (INP не страдает).
