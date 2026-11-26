# Плавная перестройка сетки (FLIP)

**id:** flip-layout-transition · **M:** 5–10 · **платформа:** web · **цена:** med

## Суть

Когда список или сетка перестраиваются (фильтр, сортировка, смена вида), элементы плавно переезжают на новые места, а не телепортируются. Решает задачу «пользователь не теряет, куда делся элемент».

## Когда брать

Фильтры и сортировка карточек, переключение сетка/список, перетасовка рейтингов. Сетки до ~30 видимых элементов.

## Когда не брать

Большие списки (сотни строк): считать rect каждого элемента дорого. Перестройка, которая происходит чаще раза в несколько секунд. Анимацию, которая меняет размеры элементов: FLIP через `transform: scale` искажает контент.

## Реализация

Два способа. Первый — View Transitions, когда поддержка устраивает: `document.startViewTransition` сам снимает позиции до и после. Имена должны быть уникальны на элемент.

```css
.item { view-transition-name: var(--vt, none); }   /* --vt: item-<id>, уникальный */
::view-transition-group(*) { animation-duration: .25s; animation-timing-function: ease-out; }
@media (prefers-reduced-motion: reduce) {
  ::view-transition-group(*) { animation: none; }
}
```

Второй — ручной FLIP на WAAPI, работает везде, где есть `Element.animate`: запомнить позиции (First), изменить DOM (Last), показать прыжок как `transform` и вернуть к нулю (Invert, Play). Двигаются только позиции, без `scale`.

```js
function flip(container, mutate) {
  const items = [...container.children];
  const first = new Map(items.map((el) => [el, el.getBoundingClientRect()]));
  mutate();                                             // фильтр / сортировка / смена класса
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  for (const el of items) {
    if (el.offsetParent === null) continue;             // скрытые элементы не анимируем
    const a = first.get(el), b = el.getBoundingClientRect();
    const dx = a.left - b.left, dy = a.top - b.top;
    if (!dx && !dy) continue;
    el.animate(
      [{ transform: `translate(${dx}px, ${dy}px)` }, { transform: 'none' }],
      { duration: 250, easing: 'ease-out' },
    );
  }
}
```

Пресет GSAP: `python3 ~/.claude/skills/ui-ux-pro-max/scripts/search.py "view transition" --domain gsap` — там же `Flip.getState` / `Flip.from` (Page Transition, тир Complex).

## Фолбэк

- `prefers-reduced-motion: reduce`: ручной FLIP выходит до анимации, View Transitions-группы отключены; перестройка мгновенная.
- Нет `document.startViewTransition`: использовать ручной FLIP или обычное мгновенное изменение DOM.
- Touch/мобильный: ничего не отключается; на слабых устройствах ограничить число анимируемых элементов (`.slice(0, 24)`).
- Проверить на caniuse/MDN: `view-transition-class` и поведение `view-transition-name` на множестве элементов; `Element.animate` на целевых версиях.

## Теллы

- Анимируются `width`/`height`/`top`/`left` вместо `transform`.
- FLIP через `scale`: текст и картинки на миг искажаются.
- Элементы, которых нет после фильтра, «летят» из точки 0,0.
- Анимация длиннее 300ms при каждом клике по фильтру.
- Нет прерываемости: быстрый второй клик ждёт конца первой анимации.

## Чек перед сдачей

1. Заявлено = показано: смена фильтра/сортировки реально анимирует переезд на 375 и 1440px.
2. Скрытые и новые элементы не «улетают» из нулевых координат.
3. Второй клик во время анимации отрабатывает сразу (прерываемость).
4. Один проход `getBoundingClientRect` на кадр до и после изменения, не в цикле на каждый элемент по отдельности; INP клика не вырос.
