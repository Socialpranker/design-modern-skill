#!/usr/bin/env python3
"""Пере-скинивание плагина diagram-design под насыщенную палитру на светлом.

Зачем скриптом, а не руками: плагин живёт в кеше
(~/.claude/plugins/cache/diagram-design/<version>/), и обновление версии
затирает правку. Скрипт повторяет её одной командой после каждого апдейта.

Штатный путь автора — только references/style-guide.md, но hex захардкожены
ещё и в SKILL.md, type-*.md и pre-baked примерах assets/*.html (их сам автор
пометил как собранные под более старый скин). Модель копирует цвета из
примера, который читает, поэтому меняются все три слоя сразу.

Usage:
    python3 reskin_diagram_design.py [--dry-run]

Exit codes: 0 — успех, 1 — плагин не найден.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

PLUGIN_ROOT = Path.home() / ".claude/plugins/cache/diagram-design"

# Насыщенный акцент на тёплом светлом. Роли — как в их style-guide.md.
REPLACEMENTS = {
    # --- текущий скин (cool editorial) → новый ---
    "#f5f5f5": "#FBFAF7",  # paper: нейтрально-серый → тёплый off-white
    "#ececec": "#F1EEE8",  # paper-2
    "#2d3142": "#16130F",  # ink: сине-чёрный → тёплый почти-чёрный
    "#4f5d75": "#4C4640",  # muted: выцветший blue-slate → тёплый графит
    "#7a8399": "#7A716A",  # soft
    "#bfc0c0": "#C9C2B8",  # rule-solid: silver → тёплый
    "#eb6c36": "#F42C04",  # accent: приглушённый tangerine → насыщенный
    "#f08a59": "#FF6B3D",  # accent (dark)
    "#2e5aa8": "#1152D8",  # link: мутный синий → насыщенный
    "#6a95d8": "#5B95FF",  # link (dark)
    "#393e53": "#201D1A",  # paper-2 (dark)
    "#8e98ac": "#8A8078",  # soft (dark)
    # --- предыдущий скин, оставшийся в pre-baked примерах ---
    "#faf7f2": "#FBFAF7",
    "#1c1917": "#16130F",
    "#b5523a": "#F42C04",
    # --- серии для чартов: desaturated → читаемые ---
    "#7c8f6f": "#0E9F6E",
    "#9caf8f": "#34D399",
    "#5e7a9b": "#0891B2",
    "#82a0c0": "#22D3EE",
    "#b8915a": "#D97706",
    "#d3ad7a": "#F59E0B",
    "#9c6b50": "#DB2777",
    "#b88670": "#F472B6",
    "#6e6479": "#65A30D",
    "#8d8298": "#A3E635",
    # --- rgba-тройки: те же роли, что и hex выше ---
    "rgba(45,49,66,": "rgba(22,19,15,",
    "rgba(45, 49, 66,": "rgba(22, 19, 15,",
    "rgba(28,25,23,": "rgba(22,19,15,",
    "rgba(28, 25, 23,": "rgba(22, 19, 15,",
    "rgba(235,108,54,": "rgba(244,44,4,",
    "rgba(235, 108, 54,": "rgba(244, 44, 4,",
    "rgba(240,138,89,": "rgba(255,107,61,",
    "rgba(245,245,245,": "rgba(251,250,247,",
    "rgba(250,247,242,": "rgba(251,250,247,",
    "rgba(191,192,192,": "rgba(201,194,184,",
}

# Регистр в исходниках плавает (#F5F5F5 / #f5f5f5), матчим оба.
PATTERN = re.compile(
    "|".join(re.escape(k) for k in sorted(REPLACEMENTS, key=len, reverse=True)),
    re.IGNORECASE,
)
LOOKUP = {k.lower(): v for k, v in REPLACEMENTS.items()}


def reskin(path: Path, dry_run: bool) -> int:
    text = path.read_text(encoding="utf-8")
    new_text, count = PATTERN.subn(lambda m: LOOKUP[m.group(0).lower()], text)
    if count and not dry_run:
        backup = path.with_suffix(path.suffix + ".orig")
        if not backup.exists():
            shutil.copy2(path, backup)
        path.write_text(new_text, encoding="utf-8")
    return count


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    # Кеш плагинов вкладывает <marketplace>/<plugin>/<version>/skills/<skill>.
    skill_dirs = sorted(PLUGIN_ROOT.glob("**/skills/diagram-design"))
    if not skill_dirs:
        print(f"FAIL: не найден diagram-design в {PLUGIN_ROOT}")
        return 1

    total_files = 0
    total_hits = 0
    for skill_dir in skill_dirs:
        targets = [p for p in skill_dir.rglob("*") if p.suffix in {".md", ".html"}]
        for target in targets:
            hits = reskin(target, args.dry_run)
            if hits:
                total_files += 1
                total_hits += hits

    verb = "нашлось" if args.dry_run else "заменено"
    print(
        f"OK: {verb} {total_hits} вхождений в {total_files} файлах ({skill_dirs[0].parents[1].name})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
