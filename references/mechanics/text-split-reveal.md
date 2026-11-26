# Построчное раскрытие заголовка

**id:** text-split-reveal · **M:** 6–10 · **платформа:** web · **цена:** med

## Суть

Заголовок раскрывается по словам, строкам или буквам: каждая часть выезжает снизу из-под маски. Решает задачу «один сильный момент на входе»: hero получает характер без картинки.

## Когда брать

Один короткий заголовок (до ~8 слов) в hero или в начале ключевой секции. Раскрытие при загрузке или при входе в viewport, один раз.

## Когда не брать

Абзацы и длинные заголовки: на каждый символ создаётся элемент. Заголовок страницы, который должен быть виден сразу для LCP. Страница, где уже есть другое «громкое» появление: «один оркестрированный вход» из [../motion.md](../motion.md).

## Реализация

Минимальный вариант на уровне слов, без зависимостей. Маска — `overflow: hidden` на обёртке слова, без layout shift (размер слова не меняется). Текст сохраняется для скринридера через `aria-label` на заголовке, визуальные части — `aria-hidden`.

```css
.w { display: inline-block; overflow: hidden; vertical-align: top;
     padding-block: .1em; margin-block: -.1em; }  /* не обрезать выносные элементы */
.w-in { display: inline-block; }
@media (prefers-reduced-motion: no-preference) {
  .split-ready .w-in {
    transform: translateY(110%);
    animation: up .7s cubic-bezier(.16, 1, .3, 1) forwards;
    animation-delay: calc(var(--i) * 60ms);
  }
  @keyframes up { to { transform: none; } }
}
```

```js
const h = document.querySelector('[data-split]');
const words = h.textContent.trim().split(/\s+/);
const wrap = document.createElement('span');
wrap.setAttribute('aria-hidden', 'true');
words.forEach((word, i) => {
  const outer = document.createElement('span');
  const inner = document.createElement('span');
  outer.className = 'w'; inner.className = 'w-in';
  inner.style.setProperty('--i', i);
  inner.textContent = word;
  outer.append(inner);
  wrap.append(outer, ' ');
});
h.setAttribute('aria-label', words.join(' '));
h.replaceChildren(wrap);
h.classList.add('split-ready');
```

Построчное раскрытие требует измерения строк после загрузки шрифтов (`document.fonts.ready`) и пересчёта на ресайз: брать только если нужно. Пресет GSAP: `python3 ~/.claude/skills/ui-ux-pro-max/scripts/search.py "text split" --domain gsap` (Stagger List, тир Complex; SplitText идёт с GSAP 3.13+, лицензию проверить, в cleanup вызывать `split.revert()`).

## Фолбэк

- `prefers-reduced-motion: reduce`: стили анимации не применяются, слова стоят на местах сразу (блок `@media no-preference` не срабатывает).
- Без JS: заголовок остаётся обычным текстом, ничего не скрыто.
- Touch/мобильный: ничего не отключается; построчный вариант пересчитывать на ресайз и поворот экрана.
- Проверить на caniuse/MDN: `Element.replaceChildren()`; `aria-label` на заголовке читается не всеми скринридерами одинаково, проверить на VoiceOver и NVDA.

## Теллы

- Побуквенная анимация на длинной фразе: читается как печатная машинка.
- Разъезд маски: обрезаны выносные элементы («у», «р», «д»).
- Сдвиг layout при разбиении: заголовок на секунду другой высоты.
- Текст разбит на отдельные элементы, а `aria-label` не добавлен: скринридер читает по буквам.
- Заголовок невидим, пока не загрузится JS.

## Чек перед сдачей

1. Заявлено = показано: заголовок реально раскрывается на 1440px и 375px, один раз.
2. Скринридер читает заголовок целиком (проверить `aria-label` и `aria-hidden` у визуальных частей).
3. Нет layout shift при разбиении (CLS = 0 на этом блоке); выносные элементы не обрезаны.
4. Заголовок не LCP-элемент или LCP не вырос; в cleanup восстанавливается исходный текст (`split.revert()` в GSAP-варианте).
