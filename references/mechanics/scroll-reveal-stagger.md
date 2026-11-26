# Scroll reveal каскадом

**id:** scroll-reveal-stagger · **M:** 4–7 · **платформа:** web · **цена:** low

## Суть

Блоки списка или сетки мягко появляются при входе в viewport, соседи — с шагом 30–60ms. Решает задачу «страница не вываливается разом»: ведёт взгляд по порядку чтения. Один раз, на входе, без повтора при скролле назад.

## Когда брать

Списки фич, сетки карточек, логотип-стены, отзывы — всё, что входит в кадр группой. Лендинги и редакционные страницы с длинным вертикальным скроллом.

## Когда не брать

Дашборды и плотные интерфейсы (контент нужен сразу). Блоки, которые в первом экране: reveal на LCP-элементе портит метрику. Каждая секция страницы целиком — это уже слоп, см. «один оркестрированный вход» в [../motion.md](../motion.md).

## Реализация

CSS-first: `animation-timeline: view()` привязывает анимацию к положению элемента в viewport, JS не нужен. Тайминги и easing — [../motion.md](../motion.md) § Базовые правила.

```css
@keyframes rise { from { opacity: 0; transform: translateY(16px); } }

@media (prefers-reduced-motion: no-preference) {
  @supports (animation-timeline: view()) {
    .reveal {
      animation: rise linear both;
      animation-timeline: view();
      /* --i (0..5) сдвигает окно: соседи появляются каскадом */
      animation-range: entry calc(var(--i, 0) * 6%) entry calc(50% + var(--i, 0) * 6%);
    }
  }
  /* фолбэк: .pre ставит JS ниже, только если нет animation-timeline */
  .reveal.pre { opacity: 0; transform: translateY(16px); }
  .reveal.pre.in {
    opacity: 1; transform: none;
    transition: opacity .4s ease-out calc(var(--i, 0) * 50ms),
                transform .4s ease-out calc(var(--i, 0) * 50ms);
  }
}
```

Фолбэк на IntersectionObserver (без `scroll`-слушателей):

```js
if (!CSS.supports('animation-timeline: view()') &&
    !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (!e.isIntersecting) continue;
      e.target.classList.add('in');
      io.unobserve(e.target);
    }
  }, { threshold: 0.2 });
  document.querySelectorAll('.reveal').forEach((el, i) => {
    el.style.setProperty('--i', i % 6);
    el.classList.add('pre');
    io.observe(el);
  });
}
```

Пресет GSAP (если проект уже на ScrollTrigger): `python3 ~/.claude/skills/ui-ux-pro-max/scripts/search.py "scroll reveal" --domain gsap` — тиры Subtle / Standard (stagger 0.08, не больше ~8 детей).

## Фолбэк

- `prefers-reduced-motion: reduce`: анимация и класс `.pre` не применяются вообще, контент виден сразу в конечном состоянии.
- Браузер без `animation-timeline`: IntersectionObserver-ветка выше. Без JS контент остаётся видимым (скрывает его только `.pre`, который ставит скрипт).
- Touch/мобильный: ничего не отключается, но offset 16px и шаг ≤60ms — на слабых устройствах не усложнять.
- Проверить на caniuse/MDN: поддержку `animation-timeline: view()` и расчёт `calc()` с процентами внутри `animation-range`.

## Теллы

- Reveal на каждой секции и каждом заголовке подряд.
- Смещение больше 24px или длительность выше 600ms — «выезжает», а не появляется.
- Каскад из 12+ элементов: последние ждут секунды.
- Повтор анимации при скролле вверх.
- Элемент скрыт по умолчанию без no-JS-фолбэка: краулер и скринридер видят пустоту.

## Чек перед сдачей

1. Заявлено = показано: при M>4 reveal реально виден на 375 и 1440px, а не только в коде.
2. С выключенным JS и с `prefers-reduced-motion: reduce` весь контент виден сразу.
3. Нет reveal на LCP-элементе и на первом экране; LCP не вырос относительно версии без анимации.
4. Каскад ≤8 элементов подряд, шаг 30–60ms, `transform`/`opacity` без анимации размеров.
5. В DevTools Performance нет long task на скролле (INP не страдает).
