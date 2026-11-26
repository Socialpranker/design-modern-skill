#!/usr/bin/env python3
"""Проверка каталога направлений design-modern.

Карточка направления бесполезна, если в ней нет носителя иерархии, теллов или
чека — а разъезжаются они молча. Скрипт держит схему:

  1. в каждой карточке есть все обязательные секции, в фиксированном порядке;
  2. шапка карточки содержит все поля метаданных;
  3. id уникален и совпадает с именем файла;
  4. каждая карточка перечислена в INDEX.md, и наоборот.

Exit codes: 0 — всё сходится, 1 — есть расхождения.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

DIRECTIONS = Path(__file__).resolve().parent.parent / "references" / "directions"

REQUIRED_SECTIONS = [
    "## Суть",
    "## Ядро",
    "## Носитель иерархии",
    "## Когда брать",
    "## Когда не брать",
    "## Теллы направления",
    "## Чек перед сдачей",
    "## Полная спека",
]

REQUIRED_META = ["id:", "регистр:", "статус 2026:", "дефолт при расплывчатом брифе:"]


def check_card(path: Path) -> list[str]:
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

    meta_match = re.search(r"^\*\*id:\*\*.*$", text, re.MULTILINE)
    if meta_match is None:
        errors.append("нет строки метаданных (**id:** … · **регистр:** …)")
    else:
        meta_line = meta_match.group(0)
        for field in REQUIRED_META:
            if field not in meta_line:
                errors.append(f"в метаданных нет поля «{field}»")
        id_match = re.search(r"\*\*id:\*\*\s*`?([a-z0-9-]+)`?", meta_line)
        if id_match is None:
            errors.append("id не разобран")
        elif id_match.group(1) != path.stem:
            errors.append(
                f"id «{id_match.group(1)}» не совпадает с именем файла «{path.stem}»"
            )

    return errors


def main() -> int:
    if not DIRECTIONS.is_dir():
        print(f"FAIL: нет каталога {DIRECTIONS}")
        return 1

    index_path = DIRECTIONS / "INDEX.md"
    if not index_path.is_file():
        print("FAIL: нет INDEX.md")
        return 1

    index_text = index_path.read_text(encoding="utf-8")
    cards = sorted(p for p in DIRECTIONS.glob("*.md") if p.name != "INDEX.md")
    if not cards:
        print("FAIL: в каталоге нет ни одной карточки")
        return 1

    failed = False
    for card in cards:
        errors = check_card(card)
        if f"({card.name})" not in index_text:
            errors.append("карточки нет в таблице INDEX.md")
        if errors:
            failed = True
            print(f"FAIL {card.name}")
            for error in errors:
                print(f"  - {error}")

    known = {c.name for c in cards}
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
