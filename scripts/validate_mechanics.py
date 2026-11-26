#!/usr/bin/env python3
"""Проверка каталога UI-механик design-modern.

Карточка механики бесполезна, если в ней нет реализации, фолбэка или чека —
а разъезжаются они молча. Скрипт держит схему:

  1. в каждой карточке есть все обязательные секции, в фиксированном порядке;
  2. шапка содержит id, M, платформа, цена с допустимыми значениями;
  3. id уникален и совпадает с именем файла;
  4. каждая карточка есть в таблице INDEX.md (и наоборот), а id, M, цена,
     платформа в таблице совпадают с шапкой карточки;
  5. в «Реализации» блоки кода ≤30 строк, в «Чеке» 3–5 пунктов с
     «заявлено = показано»; в коде нет scroll-слушателей (жёсткий бан);
  6. в INDEX.md есть обязательные разделы, и каждый id упомянут в таблице допуска.

Exit codes: 0 — всё сходится, 1 — есть расхождения.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

MECHANICS = Path(__file__).resolve().parent.parent / "references" / "mechanics"

REQUIRED_SECTIONS = [
    "## Суть",
    "## Когда брать",
    "## Когда не брать",
    "## Реализация",
    "## Фолбэк",
    "## Теллы",
    "## Чек перед сдачей",
]

INDEX_SECTIONS = [
    "## Карточки",
    "## Допуск по диску M",
    "## Бюджеты страницы",
    "## Заявлено = показано",
    "## Как завести новую механику",
]

PLATFORMS = {"web", "ios", "android"}
PRICES = {"low", "med", "high"}
MAX_CODE_LINES = 30
SCROLL_LISTENER = re.compile(
    r"""addEventListener\(\s*['"`]scroll['"`]|\bonscroll\b""", re.IGNORECASE
)
M_RE = re.compile(r"^(\d+)\s*[–-]\s*(\d+)$")


def section_body(text: str, heading: str) -> str:
    """Текст секции: от заголовка до следующего «## »."""
    match = re.search(rf"^{re.escape(heading)}\s*$", text, re.MULTILINE)
    if match is None:
        return ""
    rest = text[match.end() :]
    nxt = re.search(r"^## ", rest, re.MULTILINE)
    return rest[: nxt.start()] if nxt else rest


def parse_meta(text: str) -> dict[str, str] | None:
    match = re.search(r"^\*\*id:\*\*.*$", text, re.MULTILINE)
    if match is None:
        return None
    meta: dict[str, str] = {}
    for part in match.group(0).split("·"):
        m = re.match(r"\s*\*\*([^*:]+):\*\*\s*(.*?)\s*$", part)
        if m:
            meta[m.group(1).strip()] = m.group(2).strip("` ")
    return meta


def norm_platforms(value: str) -> list[str]:
    return [p.strip() for p in value.split("/") if p.strip()]


def check_card(path: Path) -> tuple[list[str], dict[str, str] | None]:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []

    positions: dict[str, int] = {}
    for section in REQUIRED_SECTIONS:
        match = re.search(rf"^{re.escape(section)}\s*$", text, re.MULTILINE)
        if match is None:
            errors.append(f"нет секции «{section}»")
        else:
            positions[section] = match.start()

    present = [s for s in REQUIRED_SECTIONS if s in positions]
    if present != sorted(present, key=lambda s: positions[s]):
        errors.append("секции идут не в порядке схемы (см. INDEX.md § Как завести)")

    meta = parse_meta(text)
    if meta is None:
        errors.append("нет строки метаданных (**id:** … · **M:** …)")
    else:
        for field in ("id", "M", "платформа", "цена"):
            if not meta.get(field):
                errors.append(f"в метаданных нет поля «{field}»")
        if meta.get("id") and meta["id"] != path.stem:
            errors.append(
                f"id «{meta['id']}» не совпадает с именем файла «{path.stem}»"
            )
        if meta.get("M"):
            m = M_RE.match(meta["M"])
            if m is None:
                errors.append(f"M «{meta['M']}» не в формате «от–до»")
            else:
                lo, hi = int(m.group(1)), int(m.group(2))
                if not (1 <= lo <= hi <= 10):
                    errors.append(f"M «{meta['M']}» вне диапазона 1–10 или от > до")
        if meta.get("платформа"):
            plats = norm_platforms(meta["платформа"])
            bad = [p for p in plats if p not in PLATFORMS]
            if bad or not plats:
                errors.append(
                    f"платформа «{meta['платформа']}»: допустимы web/ios/android"
                )
        if meta.get("цена") and meta["цена"] not in PRICES:
            errors.append(f"цена «{meta['цена']}»: допустимы low/med/high")

    impl = section_body(text, "## Реализация")
    blocks = re.findall(r"```[^\n]*\n(.*?)```", impl, re.DOTALL)
    if not blocks:
        errors.append("в «Реализации» нет блока кода")
    for i, block in enumerate(blocks, 1):
        lines = block.rstrip("\n").count("\n") + 1
        if lines > MAX_CODE_LINES:
            errors.append(
                f"блок кода №{i} в «Реализации»: {lines} строк (макс. {MAX_CODE_LINES})"
            )
    if "ui-ux-pro-max" not in impl:
        errors.append("в «Реализации» нет ссылки на пресет ui-ux-pro-max")

    for block in re.findall(r"```[^\n]*\n(.*?)```", text, re.DOTALL):
        if SCROLL_LISTENER.search(block):
            errors.append(
                "в коде scroll-слушатель (бан: только CSS scroll-driven, IntersectionObserver, ScrollTrigger)"
            )
            break

    fallback = section_body(text, "## Фолбэк")
    if "reduced-motion" not in fallback and "Reduce Motion" not in fallback:
        errors.append("в «Фолбэке» нет prefers-reduced-motion")
    if not re.search(r"touch|мобильн|Touch", fallback):
        errors.append("в «Фолбэке» нет touch/мобильного")

    check = section_body(text, "## Чек перед сдачей")
    items = re.findall(r"^\d+\.\s", check, re.MULTILINE)
    if not 3 <= len(items) <= 5:
        errors.append(f"в «Чеке» {len(items)} пунктов (нужно 3–5, нумерованных)")
    if "аявлено = показано" not in check:
        errors.append("в «Чеке» нет пункта «заявлено = показано»")

    return errors, meta


def parse_index_rows(index_text: str) -> dict[str, dict[str, str]]:
    rows: dict[str, dict[str, str]] = {}
    for line in index_text.splitlines():
        m = re.match(
            r"^\|\s*([a-z0-9-]+)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|"
            r"\s*\[[^\]]+\]\(([a-z0-9-]+\.md)\)\s*\|\s*$",
            line,
        )
        if m:
            rows[m.group(1)] = {
                "M": m.group(2),
                "цена": m.group(3),
                "платформа": m.group(4),
                "файл": m.group(5),
            }
    return rows


def main() -> int:
    if not MECHANICS.is_dir():
        print(f"FAIL: нет каталога {MECHANICS}")
        return 1

    index_path = MECHANICS / "INDEX.md"
    if not index_path.is_file():
        print("FAIL: нет INDEX.md")
        return 1

    index_text = index_path.read_text(encoding="utf-8")
    cards = sorted(p for p in MECHANICS.glob("*.md") if p.name != "INDEX.md")
    if not cards:
        print("FAIL: в каталоге нет ни одной карточки")
        return 1

    failed = False

    for heading in INDEX_SECTIONS:
        if not re.search(rf"^{re.escape(heading)}\s*$", index_text, re.MULTILINE):
            failed = True
            print(f"FAIL INDEX.md: нет раздела «{heading}»")

    rows = parse_index_rows(index_text)
    admission = section_body(index_text, "## Допуск по диску M")
    ids_seen: dict[str, str] = {}

    for card in cards:
        errors, meta = check_card(card)

        if meta and meta.get("id"):
            if meta["id"] in ids_seen:
                errors.append(f"id «{meta['id']}» уже есть в {ids_seen[meta['id']]}")
            ids_seen[meta["id"]] = card.name

        row = rows.get(card.stem)
        if row is None:
            errors.append("карточки нет в таблице INDEX.md")
        elif meta:
            if row["файл"] != card.name:
                errors.append(f"INDEX.md: файл «{row['файл']}» вместо «{card.name}»")
            if M_RE.match(row["M"]) and meta.get("M"):
                a, b = M_RE.match(row["M"]), M_RE.match(meta["M"])
                if b and a.groups() != b.groups():
                    errors.append(f"INDEX.md: M «{row['M']}» ≠ шапка «{meta['M']}»")
            elif meta.get("M"):
                errors.append(f"INDEX.md: M «{row['M']}» не в формате «от–до»")
            if meta.get("цена") and row["цена"] != meta["цена"]:
                errors.append(
                    f"INDEX.md: цена «{row['цена']}» ≠ шапка «{meta['цена']}»"
                )
            if meta.get("платформа") and norm_platforms(
                row["платформа"]
            ) != norm_platforms(meta["платформа"]):
                errors.append(
                    f"INDEX.md: платформа «{row['платформа']}» ≠ шапка «{meta['платформа']}»"
                )

        if card.stem not in admission:
            errors.append("id не упомянут в таблице «Допуск по диску M» INDEX.md")

        if errors:
            failed = True
            print(f"FAIL {card.name}")
            for error in errors:
                print(f"  - {error}")

    known = {c.name for c in cards}
    for name in rows.values():
        if name["файл"] not in known:
            failed = True
            print(f"FAIL INDEX.md: ссылка на несуществующую карточку {name['файл']}")
    for linked in re.findall(r"\(([a-z0-9-]+\.md)\)", index_text):
        if linked not in known:
            failed = True
            print(f"FAIL INDEX.md: ссылка на несуществующую карточку {linked}")

    if failed:
        return 1

    print(f"OK: {len(cards)} карточек, схема и INDEX сходятся")
    return 0


if __name__ == "__main__":
    sys.exit(main())
