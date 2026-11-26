#!/bin/bash
# PreToolUse (Write|Edit|MultiEdit): design-modern вызван, а гейта («Предмет:» + «Направление:»
# в тексте ассистента) в транскрипте ещё нет → блок записи UI-файла (exit 2).
# Скилл не вызывали вообще → молчим: хук принуждает порядок, а не вызов.
# Загрузка = Skill design-modern или Read его SKILL.md: skill-trigger-injector ведёт через Read
# (аудит 07.10: 23 загрузки через Read, гейт на них не включался).
set -euo pipefail
# Логирование срабатываний (см. _hooklog.sh); пропуск пишется авто-noop.
source ~/.claude/hooks/_hooklog.sh 2>/dev/null || hooklog() { :; }
input="$(cat)"
IFS=$'\t' read -r tool_name file_path tpath agent_id < <(printf '%s' "$input" | jq -r '[.tool_name // "", .tool_input.file_path // "", .transcript_path // "", .agent_id // ""] | @tsv' 2>/dev/null || true)
# В субагенте transcript_path указывает на транскрипт родителя: гейт субагента там не виден.
[ -z "${agent_id:-}" ] || exit 0
case "${tool_name:-}" in Edit|Write|MultiEdit) ;; *) exit 0 ;; esac
fp="$(printf '%s' "${file_path:-}" | tr 'A-Z' 'a-z')"
case "$fp" in *.test.*|*.spec.*|*/__tests__/*) exit 0 ;; esac
case "$fp" in *.html|*.htm|*.css|*.scss|*.tsx|*.jsx|*.vue|*.svelte|*.swift|*.kt|*.dart) ;; *) exit 0 ;; esac
[ -n "${tpath:-}" ] && [ -f "$tpath" ] || exit 0
res="$(python3 - "$tpath" <<'PY'
import json, sys
invoked = gated = False
for line in open(sys.argv[1], errors="ignore"):
    try:
        d = json.loads(line)
    except Exception:
        continue
    m = d.get("message") if isinstance(d, dict) else None
    c = m.get("content") if isinstance(m, dict) else None
    if isinstance(d, dict) and d.get("isCompactSummary"):
        # после сжатия прежний вызов скилла и гейт потеряны; гейт из самой сводки засчитываем
        invoked = gated = False
        t = c if isinstance(c, str) else " ".join(x.get("text", "") for x in (c or []) if isinstance(x, dict))
        if "Предмет:" in t and "Направление:" in t:
            gated = True
        continue
    if not isinstance(c, list):
        continue
    for x in c:
        if not isinstance(x, dict):
            continue
        if x.get("type") == "tool_use" and x.get("name") == "Skill" and (x.get("input") or {}).get("skill") == "design-modern":
            invoked = True
        elif x.get("type") == "tool_use" and x.get("name") == "Read" and (x.get("input") or {}).get("file_path", "").endswith("/skills/design-modern/SKILL.md"):
            invoked = True
        elif x.get("type") == "text" and m.get("role") == "assistant":
            t = x.get("text", "")
            if "Предмет:" in t and "Направление:" in t:
                gated = True
print("block" if invoked and not gated else "ok")
PY
)"
if [ "$res" = "block" ]; then
  # Блок, пока гейта нет, но не больше трёх раз за сессию. Один блок пропускал вторую запись
  # без гейта (аудит 03.11: гейт выведен в 2 из 12), а без потолка гейт в одном сообщении
  # с правкой, ещё не записанный в транскрипт, зациклил бы работу (аудит 20.10: шесть блоков подряд).
  state="${DESIGN_GATE_STATE:-$HOME/.claude/state/design-gate}"
  mkdir -p "$state" 2>/dev/null || true
  mark="$state/$(printf '%s' "$tpath" | md5 -q 2>/dev/null || printf '%s' "$tpath" | md5sum | cut -d' ' -f1)"
  n="$(cat "$mark" 2>/dev/null || true)"
  case "$n" in ''|*[!0-9]*) n=0 ;; esac
  if [ "$n" -lt 3 ]; then
    printf '%s' "$((n + 1))" > "$mark" 2>/dev/null || true
    hooklog fired "$(basename "$fp") $((n + 1))/3"
    # Номер блока в сообщение не пишем: при «повторно не блокирую» модель обходила хук пустым
    # echo и повторной записью (замер 07.11: 2 из 7 сессий с вёрсткой).
    echo "design-modern вызван, но гейта в чате нет. Напиши гейт текстом ответа: полный (Предмет, Направление, Носитель иерархии, Спека с hex, Signature, Диски, Механика, Отступ от дефолта категории, Профиль) или лёгкий для HTML-документа, правки в существующем стиле, README, OG-карточки, CLI и Mini App (Предмет, Направление, Спека, Signature). В том же сообщении вызови читающий инструмент, например Read карточки направления, а правку отправь следующим сообщением: гейт в одном сообщении с правкой хук ещё не видит. Хук ищет в тексте ответа строки «Предмет:» и «Направление:», поэтому echo или другая заглушка через Bash гейт не заменяет. См. SKILL.md §2." >&2
    exit 2
  fi
fi
exit 0
