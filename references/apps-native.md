# Apps Native — iOS / Android / Material нативные приложения

**Разделы:**

- Decision tree по платформе
- Platform-terminology mapping
- Review/audit режим — severity
- Ключевые цифры HIG
- MD3 token reference
- Cross-platform anti-patterns
- Audit-процедура

Профиль для нативного и кроссплатформенного мобильного/десктоп UI (SwiftUI, UIKit, Jetpack Compose, Flutter, React Native, Tauri, Electron). Дополняет [mobile.md](mobile.md) (RN/Expo-специфика, эргономика большого пальца) детальным HIG-принципами и MD3-токенами.

Источники метода: принципы review-процесса переработаны из dickwu/apple-design-skill (структура и severity-классификация, безлицензионный репо — переписано своими словами, не скопировано); MD3-токены и decision tree из hamen/material-3-skill (MIT).

## Decision tree по платформе

```
iOS / SwiftUI / UIKit             → HIG-принципы (§ Ключевые цифры HIG ниже)
Android / Jetpack Compose         → MD3 tokens (§ MD3 token reference), Compose-first путь
Flutter на Android                → MD3 через ColorScheme.fromSeed(), useMaterial3: true
Flutter на iOS                    → HIG-принципы (Cupertino widgets, не Material)
React Native (кроссплатформенный) → HIG-принципы + platform-terminology mapping ниже
Tauri/Electron (десктоп)          → HIG-принципы, desktop-специфика
```

## Platform-terminology mapping

При фидбеке — всегда называть компонент термином фреймворка пользователя, не HIG-термином.

| HIG-термин | Mobile (Flutter/RN) | Desktop (Tauri/Electron) |
|---|---|---|
| UITabBarController | Bottom navigation bar | Sidebar / tab panel |
| SF Symbols | Material Icons / Lucide / иконостема проекта | то же |
| Dynamic Type | Scalable text / font scaling | Adjustable text size |
| Safe Area | Device-safe content insets | Window content area |
| NSWindow | — | App window |

Пример: "используй `BottomNavigationBar` в Flutter", не "используй `UITabBarController`".

## Review/audit режим — severity-классификация

Когда просят проверить/улучшить существующий UI:

- **Critical**: accessibility violations, поломка platform conventions (пользователь теряется в интерфейсе)
- **High**: значимый UX-friction, несоответствие look-and-feel платформы, недостаточный контраст
- **Medium**: неоптимальные паттерны, упущенные системные компоненты, мелкая непоследовательность
- **Low**: полировка, nice-to-have, edge-case доводка

**Citation format**: конкретная формулировка принципа с числом, не общая жалоба.
- Плохо: "текст плохо читается"
- Хорошо: "серый текст `#999` на белом даёт контраст 2.3:1, минимум по HIG — 4.5:1"

## Ключевые цифры HIG (измеримые пороги, не абстрактные принципы)

Общая a11y-база (не платформо-специфичная) уже есть в [constraints.md](constraints.md) § Доступность — цифры ниже дополняют её HIG-специфичными порогами, не дублируют.

- **Контраст текста**: до 17pt/любой вес — минимум 4.5:1; 18pt+ или Bold — минимум 3:1
- **Touch target**: mobile default 44×44pt, минимум 28×28pt; desktop default 28×28pt, минимум 20×20pt
- **Отступы вокруг контролов**: ~12pt для элементов с рамкой, ~24pt для безрамочных
- **Размер шрифта**: mobile default 17pt/минимум 11pt; desktop default 13pt/минимум 10pt
- **Reduce Motion** (accessibility, при включённой настройке): гасить автоматические/повторяющиеся анимации (zoom/scale/периферийное движение), не анимировать z-axis глубину, заменять x/y/z-переходы на fade
- **Liquid Glass** (translucent UI, если используется): blur radius 20-40px (regular вариант) / 10-20px (clear вариант), background opacity 0.6-0.8 (regular) / 0.3-0.5 (clear), saturation boost 1.2-1.5x. Функциональный слой (nav/toolbar) ≠ контентный слой — glass-эффект НЕ используется в контентных карточках/списках, только в навигации/тулбарах

## MD3 token reference (Android / Jetpack Compose)

**Цвет** — namespace `md.sys.color.*`:
- 3 accent-группы (primary/secondary/tertiary) × 4 роли каждая: `X`, `on-X`, `X-container`, `on-X-container`
- Error-цвета статичны (не меняются dynamic color)
- 10 surface-ролей: от `surface-container-lowest` до `surface-container-highest` + `surface-dim`/`surface-bright` (стабильная яркость независимо от темы)
- **Tonal pairing правило**: комбинировать только предназначенные пары (`primary`+`on-primary`), не произвольно

**Типографика** — namespace `md.sys.typescale.*`: Display/Headline/Title/Body/Label × L/M/S, у каждого есть `-font`/`-weight`/`-size`/`-line-height`/`-tracking` + emphasized-варианты.

**Форма** — namespace `md.sys.shape.corner.*`:

| Токен | Значение | Пример компонентов |
|---|---|---|
| none | 0dp | — |
| extra-small | 4dp | Чипы, snackbar |
| small | 8dp | Текстовые поля, меню |
| medium | 12dp | Карточки |
| large | 16dp | FAB, navigation drawer |
| extra-large | 28dp | Диалоги, bottom sheet |
| full | 9999px | Кнопки, чипы, бейджи |

Не hardcoded border-radius — только через shape-токены.

**Elevation** — через tonal surface color, не через тени (тени только когда нужна доп. защита от busy-фона).

## Cross-platform anti-patterns

- Смешивание MD2 (`@material/mdc-*`) и MD3 (`@material/web`) библиотек в одном проекте
- Хардкод hex вместо semantic tokens — ломает dynamic color, dark mode, contrast adjustment
- Произвольные tonal pairing вместо предназначенных
- `outline` для дивайдеров (это для важных границ типа text-field border) — использовать `outline-variant`
- Barrel-импорт всего `@material/web` вместо точечных импортов компонентов
- Растягивание контента на всю ширину large/extra-large экрана без max-width constraint (840-1040dp) — бесконечные строки текста нечитаемы

Веб-based anti-slop признаки ([anti-slop-catalog.md](anti-slop-catalog.md) — цветовые клише, layout-паттерны типа `rounded-lg` everywhere) не переносятся буквально на нативный UI (там нет CSS hex, есть semantic tokens) — но принцип "конкретный проверяемый признак вместо общего ощущения" тот же самый.

## Audit-процедура (опциональный режим)

Когда просят полный аудит соответствия платформенным гайдлайнам: 10-категорийный скоринг 0-100 (Color tokens / Typography / Shape / Elevation / Components / Layout / Navigation / Motion / Accessibility / Theming), каждая категория 0-10, статус pass(7+)/warn(4-6)/fail(0-3).

Формат отчёта:
1. Таблица скоров по категориям
2. Critical Issues (0-3 балла) — с конкретным file:line и фиксом
3. Warnings (4-6 баллов)
4. Passing (7-10 баллов) — что сделано хорошо
5. Приоритизированный список фиксов
