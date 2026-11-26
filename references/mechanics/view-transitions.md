# View Transitions

**id:** view-transitions · **M:** 5–10 · **платформа:** web · **цена:** med

## Суть

Переход между страницами или состояниями интерфейса со снапшотом старого и нового вида; отдельный элемент «перетекает» (shared element). Решает задачу «не терять контекст при смене экрана»: карточка из списка становится заголовком страницы.

## Когда брать

Список → деталь, смена вкладки или темы, фильтр. Multi-page сайты (`@view-transition`) и SPA (`document.startViewTransition`). Один-два shared-элемента на флоу, как в [../motion.md](../motion.md) § Хорошие паттерны.

## Когда не брать

Если переход занимает больше 300ms: на время снапшота страница не реагирует на ввод. Страницы с тяжёлым рендером после навигации. Одинаковые `view-transition-name` у нескольких элементов сразу.

## Реализация

Межстраничный (MPA) переход включается одной строкой CSS; shared-элемент — через уникальное `view-transition-name`.

```css
@view-transition { navigation: auto; }

.card-thumb { view-transition-name: var(--vt, none); }   /* уникальный на страницу: --vt: card-12 */

::view-transition-old(root),
::view-transition-new(root) {
  animation-duration: .2s;
  animation-timing-function: ease-out;
}
::view-transition-group(*) { animation-duration: .3s; }

@media (prefers-reduced-motion: reduce) {
  ::view-transition-group(*),
  ::view-transition-old(*),
  ::view-transition-new(*) { animation: none; }
}
```

Состояния внутри одной страницы (SPA, фильтры, табы) — JS, с фолбэком без анимации:

```js
function transition(update) {
  if (!document.startViewTransition) return update();
  return document.startViewTransition(update).finished;
}
// transition(() => renderDetail(id));  // update синхронно меняет DOM
```

Пресета View Transitions в ui-ux-pro-max нет; ближайший по смыслу `Flip.from` для shared-element в GSAP: `python3 ~/.claude/skills/ui-ux-pro-max/scripts/search.py "view transition" --domain gsap` (категория Page Transition, тир Complex).

## Фолбэк

- `prefers-reduced-motion: reduce`: анимации групп и снапшотов выключены (блок выше), переход мгновенный.
- Браузер без API: `document.startViewTransition` отсутствует, `update()` выполняется сразу; `@view-transition` игнорируется, обычная навигация.
- Touch/мобильный: ничего не отключается, но на слабых устройствах держать длительность ≤250ms.
- Проверить на caniuse/MDN: `@view-transition { navigation: auto }` (cross-document), `view-transition-name`, `::view-transition-group(*)`; для разных браузеров статус разный.

## Теллы

- Fade всей страницы на каждую навигацию без shared-элемента: эффект ради эффекта.
- Дублирующиеся `view-transition-name`: переход молча ломается.
- Длительность 500ms+ на каждый клик.
- Shared-элемент меняет пропорции (искажённая картинка) вместо «перетекания».
- Переход скрывает долгую загрузку вместо того, чтобы её устранить.

## Чек перед сдачей

1. Заявлено = показано: в Chrome и в браузере без поддержки (проверить вручную) навигация работает, анимация видна только где она заявлена.
2. Имена `view-transition-name` уникальны на странице.
3. С `prefers-reduced-motion: reduce` переход мгновенный.
4. Длительность ≤300ms; INP на клике не выросла (переход не блокирует ввод дольше этого).
