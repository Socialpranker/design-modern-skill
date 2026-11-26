# Sticky stack карточек

**id:** sticky-stack-cards · **M:** 6–10 · **платформа:** web · **цена:** med

## Суть

Карточки липнут к верху экрана и наслаиваются друг на друга по мере скролла; предыдущая слегка уходит вглубь. Решает задачу «последовательность шагов или кейсов в одной сцене»: контекст не теряется, скролл читается как перелистывание.

## Когда брать

3–6 коротких шагов/кейсов/принципов с одинаковой структурой: процесс работы, этапы, подборка проектов. Лендинги и портфолио, M6+.

## Когда не брать

Длинный текст внутри карточек, формы, таблицы. Больше 6 карточек. Страница уже содержит другой pin (horizontal-pan-section): два пина подряд ломают нативный скролл. Мобильные с высотой карточки больше экрана.

## Реализация

CSS-first (M6): `position: sticky` с шагом `top` по индексу, без JS и без сжатия. Сжатие предыдущей карточки через CSS `view()` не делаем: у залипшего элемента view-прогресс не идёт, поэтому оно требует GSAP-варианта ниже. Предок не должен иметь `overflow: hidden/auto`, иначе sticky молча не работает.

```css
.stack { display: grid; gap: 40vh; padding-block: 4rem 40vh; }
.stack-card {
  position: sticky;
  top: calc(1.5rem + var(--i) * 1rem);   /* --i = 0..n-1 в разметке */
  min-height: 60dvh;
  border-radius: 1.25rem;
  background: var(--surface);
  transform-origin: 50% 0;
}
```

Вариант GSAP (M7+): пинятся все карточки кроме последней, трансформ завязан на триггер СЛЕДУЮЩЕЙ карточки — предыдущая сжимается, пока следующая подъезжает. Не смешивать с sticky-CSS выше: на карточках GSAP убрать `position: sticky`.

```js
gsap.registerPlugin(ScrollTrigger);
gsap.matchMedia().add('(prefers-reduced-motion: no-preference) and (min-width: 768px)', () => {
  const cards = gsap.utils.toArray('.stack-card');
  const last = cards[cards.length - 1];
  cards.slice(0, -1).forEach((card, i) => {
    ScrollTrigger.create({
      trigger: card, start: 'top top',
      endTrigger: last, end: 'top top',
      pin: true, pinSpacing: false,
    });
    gsap.to(card, {
      scale: 0.92, opacity: 0.55, ease: 'none',
      scrollTrigger: { trigger: cards[i + 1], start: 'top bottom', end: 'top top', scrub: true },
    });
  });
});
```

Пресет (pin + scrub): `python3 ~/.claude/skills/ui-ux-pro-max/scripts/search.py "pin" --domain gsap` — тир Complex; в нём же: не пинить больше 1–2 секций на странице.

## Фолбэк

- `prefers-reduced-motion: reduce`: карточки идут обычным потоком, без sticky-сжатия (в GSAP-варианте `matchMedia` не выполняется, пины не создаются).
- Мобильный (<768px): обычный вертикальный список карточек. Пин на мобильном браузере конфликтует с адресной строкой и `dvh`.
- Без GSAP остаётся голый sticky без сжатия: это приемлемая деградация. Проверить на caniuse/MDN: `position: sticky` внутри grid-контейнера на целевых версиях Safari.

## Теллы

- Карточки разной высоты прыгают при подъезде следующей.
- `scale` ниже .9 и `opacity` ниже .5: предыдущая карточка пропадает вместо «уходит вглубь».
- Стек из 8+ карточек: скролл ощущается бесконечным.
- Пин без `pinSpacing: false` и без расчёта: пустой экран между карточками.
- Sticky не работает из-за `overflow` на предке, а автор этого не заметил.

## Чек перед сдачей

1. Заявлено = показано: на 1440px карточки реально наслаиваются, на 375px идут списком.
2. Все карточки, кроме последней, пинятся; трансформ идёт от триггера следующей (в GSAP-варианте).
3. Предки `.stack` без `overflow: hidden/auto`; высота каждой карточки ≤ 100dvh.
4. После загрузки шрифтов и картинок вызван `ScrollTrigger.refresh()` (GSAP-вариант).
5. Скролл не дёргается на mid-tier телефоне; в Performance нет long task (INP).
