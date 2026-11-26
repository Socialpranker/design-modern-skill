"""Порядок событий в JSONL-транскрипте субагента: где гейт (текст с «Предмет:»
и «Направление:») относительно первого Write/Edit/Artifact и первого Skill/Read."""

import json
import re
import sys

for path in sys.argv[1:]:
    events = []  # (idx, kind, detail)
    i = 0
    with open(path, errors="ignore") as f:
        for line in f:
            try:
                d = json.loads(line)
            except Exception:
                continue
            msg = d.get("message") if isinstance(d, dict) else None
            if not isinstance(msg, dict):
                continue
            content = msg.get("content")
            if not isinstance(content, list):
                continue
            for c in content:
                if not isinstance(c, dict):
                    continue
                i += 1
                if c.get("type") == "text" and msg.get("role") == "assistant":
                    t = c.get("text", "")
                    if "Предмет:" in t and "Направление:" in t:
                        lines = [
                            l
                            for l in t.splitlines()
                            if l.split(":")[0].strip()
                            in (
                                "Предмет",
                                "Направление",
                                "Носитель иерархии",
                                "Спека",
                                "Signature",
                                "Диски",
                                "Механика",
                                "Отступ от дефолта категории",
                                "Профиль",
                            )
                        ]
                        spec = next((l for l in lines if l.startswith("Спека")), "")
                        hexok = "hex OK" if "#" in spec else "СПЕКА БЕЗ HEX"
                        events.append((i, "GATE", f"{len(lines)}/9 строк, {hexok}"))
                        events.append((i, "GATE_TEXT", "\n".join(lines)))
                    elif t.strip():
                        events.append((i, "text", t.strip()[:60].replace("\n", " ")))
                elif c.get("type") == "tool_use":
                    name = c.get("name", "")
                    inp = c.get("input", {}) or {}
                    if name in ("Write", "Edit", "Artifact"):
                        events.append(
                            (i, "WRITE", f"{name} {inp.get('file_path', '')}")
                        )
                    elif name == "Skill":
                        events.append((i, "SKILL", inp.get("skill", "")))
                    elif name == "Read":
                        fp = str(inp.get("file_path", ""))
                        if "design-modern" in fp or "ui-ux" in fp:
                            events.append((i, "read", fp.split("/.claude/")[-1]))
                    elif name == "Bash" and re.search(r"(cat|tee)\s*>|<<\s*['\"]?EOF|> */Users/", str(inp.get("command", ""))):
                        events.append((i, "WRITE", "Bash-запись"))
                    elif name == "Bash" and "search.py" in str(inp.get("command", "")):
                        events.append((i, "SEARCH", str(inp.get("command", ""))[:80]))
    print(f"=== {path.split('/')[-1]}")
    gate = next((e[0] for e in events if e[1] == "GATE"), None)
    write = next((e[0] for e in events if e[1] == "WRITE"), None)
    verdict = (
        "GATE BEFORE WRITE"
        if gate and write and gate < write
        else ("NO GATE" if not gate else "GATE AFTER WRITE")
    )
    print("VERDICT:", verdict)
    for e in events:
        if e[1] == "GATE_TEXT":
            print("   " + e[2].replace("\n", "\n   "))
        else:
            print(f"  {e[0]:4d} {e[1]:9s} {e[2]}")
