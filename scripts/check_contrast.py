#!/usr/bin/env python3
"""Контраст палитры числом: APCA (Lc) и WCAG 2 рядом, гейт по обоим.

Схема или интерфейс «сливается в пятно» ровно тогда, когда соседние тона не
добирают порог — на глаз это ловится плохо, особенно на тёмном фоне.

Usage:
    python3 check_contrast.py --bg "#FBFAF7" "#16130F" "#4C4640"
    python3 check_contrast.py --bg "#141210" --role large "#8A8378"
    python3 check_contrast.py --bg "#141210" --role ui --need 3.0 "#4C4640"

Пара проходит, только если выполнены оба условия:
  1. |Lc| (APCA 0.0.98G-4g) не ниже порога роли;
  2. WCAG 2 отношение не ниже порога роли (его требуют ADA, EAA, аудиты).
Exit code 1, если хоть одна пара не прошла.

APCA — рекомендация, не стандарт: в WCAG 3 метод контраста пока не выбран
(W3C Working Draft, «contrast algorithm is yet to be determined»). Пороги Lc
взяты из APCA Easy Intro (git.apcacontrast.com), эталонные шрифты Helvetica/Arial.
Формулы — публикация Andrew Somers, APCA-W3 (W3 License),
https://github.com/Myndex/apca-w3. Только web-контент: не для медицины,
безопасности и военных систем.
"""

from __future__ import annotations

import argparse
import sys

# роль -> (минимум |Lc|, минимум WCAG 2, что это)
ROLES: dict[str, tuple[float, float, str]] = {
    "body": (75, 4.5, "текст колонки, >=18px/400 (90 желательно при 14-16px)"),
    "content": (60, 4.5, "не-колоночный текст: >=24px/400 или >=16px/700"),
    "large": (45, 3.0, "заголовки: >=36px/400 или >=24px/700; мелкие пиктограммы"),
    "ui": (30, 3.0, "крупные значимые не-текстовые элементы, границы полей"),
    "placeholder": (30, 4.5, "плейсхолдер, копирайт-строка, вторичная мелочь"),
}

# APCA 0.0.98G-4g, константы из apca-w3 0.1.9
_TRC = 2.4
_CO = (0.2126729, 0.7151522, 0.0721750)
_NORM_BG, _NORM_TXT, _REV_TXT, _REV_BG = 0.56, 0.57, 0.62, 0.65
_BLK_THRS, _BLK_CLMP = 0.022, 1.414
_SCALE = 1.14
_OFFSET = 0.027
_DELTA_Y_MIN = 0.0005
_LO_CLIP = 0.1


def _rgb(hx: str) -> tuple[int, int, int]:
    hx = hx.lstrip("#")
    if len(hx) == 3:
        hx = "".join(ch * 2 for ch in hx)
    return tuple(int(hx[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def _lin_wcag(channel: float) -> float:
    c = channel / 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hx: str) -> float:
    r, g, b = _rgb(hx)
    return 0.2126 * _lin_wcag(r) + 0.7152 * _lin_wcag(g) + 0.0722 * _lin_wcag(b)


def ratio(fg: str, bg: str) -> float:
    lf, lb = luminance(fg), luminance(bg)
    hi, lo = max(lf, lb), min(lf, lb)
    return (hi + 0.05) / (lo + 0.05)


def _y_apca(hx: str) -> float:
    r, g, b = _rgb(hx)
    return sum(co * (c / 255) ** _TRC for co, c in zip(_CO, (r, g, b)))


def apca(text: str, bg: str) -> float:
    """Lc: плюс — тёмный текст на светлом, минус — светлый на тёмном."""
    yt, yb = _y_apca(text), _y_apca(bg)
    if yt <= _BLK_THRS:
        yt += (_BLK_THRS - yt) ** _BLK_CLMP
    if yb <= _BLK_THRS:
        yb += (_BLK_THRS - yb) ** _BLK_CLMP
    if abs(yb - yt) < _DELTA_Y_MIN:
        return 0.0
    if yb > yt:
        sapc = (yb**_NORM_BG - yt**_NORM_TXT) * _SCALE
        return 0.0 if sapc < _LO_CLIP else (sapc - _OFFSET) * 100
    sapc = (yb**_REV_BG - yt**_REV_TXT) * _SCALE
    return 0.0 if sapc > -_LO_CLIP else (sapc + _OFFSET) * 100


def main() -> int:
    parser = argparse.ArgumentParser(description="APCA (Lc) + WCAG 2 к фону")
    parser.add_argument("--bg", required=True, help="цвет фона, например '#FBFAF7'")
    parser.add_argument(
        "--role",
        choices=list(ROLES),
        default="body",
        help="роль цвета: " + "; ".join(f"{k} — {v[2]}" for k, v in ROLES.items()),
    )
    parser.add_argument(
        "--need", type=float, help="переопределить порог WCAG 2 (отношение)"
    )
    parser.add_argument(
        "--need-lc", type=float, help="переопределить порог |Lc| (например 90)"
    )
    parser.add_argument("colors", nargs="+", help="проверяемые цвета")
    args = parser.parse_args()

    need_lc, need_wcag, _ = ROLES[args.role]
    need_lc = args.need_lc if args.need_lc is not None else need_lc
    need_wcag = args.need if args.need is not None else need_wcag

    failed = False
    print(
        f"фон {args.bg}, роль {args.role}: |Lc| >= {need_lc:g}, WCAG >= {need_wcag:g}"
    )
    for color in args.colors:
        wcag = ratio(color, args.bg)
        lc = apca(color, args.bg)
        wcag_ok = wcag >= need_wcag
        lc_ok = abs(lc) >= need_lc
        failed = failed or not (wcag_ok and lc_ok)
        verdict = (
            "OK"
            if wcag_ok and lc_ok
            else (
                "FAIL "
                + " ".join(
                    n for n, ok in (("WCAG", wcag_ok), ("APCA", lc_ok)) if not ok
                )
            )
        )
        print(f"  {color:9} Lc {lc:7.1f}  WCAG {wcag:6.2f}:1  {verdict}")

    print("ИТОГ:", "FAIL" if failed else "все пары прошли")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
