# Физика нажатия

**id:** press-physics · **M:** 3–10 · **платформа:** web / ios / android · **цена:** low

## Суть

Элемент при нажатии чуть уменьшается (`scale .97`) и возвращается с лёгким пружинным откликом после отпускания. Решает задачу «кнопка ощущается физической»: подтверждение нажатия без текста и без шума.

## Когда брать

Кнопки, карточки-ссылки, тапаемые элементы в мобильных интерфейсах. Единственный отклик, который уместен на любом M, включая статику: он реагирует на `:active`, а не на скролл.

## Когда не брать

Элементы без действия (обычные блоки). Крупные поверхности (hero-картинка, весь экран карточки): масштаб 3% на большой площади заметно «плывёт». Overshoot выше нескольких процентов: превращается в «жвачку», см. «Что НЕ анимировать» в [../motion.md](../motion.md).

## Реализация

Веб: нажатие быстрое (80ms), возврат длиннее (~280ms) и с небольшим перелётом через `cubic-bezier`.

```css
.press {
  transition: transform .28s cubic-bezier(.3, 1.4, .5, 1);
  touch-action: manipulation;
  -webkit-tap-highlight-color: transparent;
}
.press:active {
  transform: scale(.97);
  transition-duration: .08s;
  transition-timing-function: ease-out;
}
@media (prefers-reduced-motion: reduce) {
  .press, .press:active { transition: none; transform: none; }
  .press:active { opacity: .85; }
}
```

iOS (SwiftUI): стиль кнопки со spring по `isPressed`, с учётом Reduce Motion (платформенные API — [../motion.md](../motion.md) § Нативные анимации).

```swift
struct PressStyle: ButtonStyle {
  @Environment(\.accessibilityReduceMotion) private var reduceMotion
  func makeBody(configuration: Configuration) -> some View {
    configuration.label
      .scaleEffect(configuration.isPressed && !reduceMotion ? 0.97 : 1)
      .animation(.spring(response: 0.3, dampingFraction: 0.8), value: configuration.isPressed)
  }
}
```

Android (Compose): `interactionSource.collectIsPressedAsState()` + `animateFloatAsState(if (pressed) 0.97f else 1f, spring(dampingRatio = Spring.DampingRatioLowBouncy))`; проверить по актуальной доке Compose.

Пресета в ui-ux-pro-max для нажатия нет (`search.py "press" --domain gsap` вернул только Hover Micro-interaction Subtle: `y: -1, opacity .9`); обходимся CSS и нативными API.

## Фолбэк

- `prefers-reduced-motion: reduce`: масштаб и пружина выключены, отклик — смена `opacity` на `.85` на время нажатия.
- Touch/мобильный: это основная среда механики; `:active` на iOS Safari срабатывает при наличии touch-слушателя или `-webkit-tap-highlight-color`, проверить на реальном устройстве.
- iOS/Android нативно: Reduce Motion платформы (`accessibilityReduceMotion` в SwiftUI, `ANIMATOR_DURATION_SCALE` на Android).
- Проверить на caniuse/MDN: `touch-action: manipulation` на целевых версиях; `:active` на iOS.

## Теллы

- Масштаб 0.9 и ниже: кнопка «проваливается».
- Overshoot с видимым дрожанием в несколько циклов.
- Одно и то же на всём: текстовых ссылках, иконках, больших блоках.
- Отклик только на `:hover`, на touch ничего.
- `transition: all`: вместе с масштабом анимируются цвета и тени.

## Чек перед сдачей

1. Заявлено = показано: нажатие реально ощущается на touch-устройстве, а не только в эмуляторе DevTools.
2. Масштаб 0.96–0.98, нажатие ≤100ms, возврат ≤300ms, overshoot ≤ нескольких процентов.
3. Нажатие прерываемо: быстрый повторный тап не ждёт возврата.
4. С `prefers-reduced-motion` / Reduce Motion масштаба нет; INP на тапе не вырос (анимируется только `transform`).
