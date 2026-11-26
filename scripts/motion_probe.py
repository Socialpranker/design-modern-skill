"""Разбор видео интерфейса без чтения десятков кадров: лист + кривая движения текстом + серия у пика.
python3 motion_probe.py <video> [out_prefix]
  <prefix>-sheet.png  12 равномерных кадров (один Read, ~1.5k токенов)
  <prefix>-burst.png  8 подряд идущих кадров вокруг самого резкого движения — как устроена сама анимация
  stdout              кривая движения, отрезки движения с длительностью и формой разгона, замершие кадры
Кадры берутся без передискретизации (fps_mode passthrough): иначе дубли кадров выглядят как «замирания».
Движение от скрипт-прокрутки record.mjs тоже попадает в кривую — отрезки сверять с таймлайном записи.
Замершие кадры в записи Playwright бывают артефактом записи (скринкаст пропускает кадр), а не рывком сайта:
рывок подтверждается только замером в самой странице (requestAnimationFrame), не этим числом."""

import json
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw

src = sys.argv[1]
prefix = sys.argv[2] if len(sys.argv) > 2 else src.rsplit(".", 1)[0]
w, h = 160, 100

pts = [
    float(f["pts_time"])
    for f in json.loads(
        subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "frame=pts_time",
                "-of",
                "json",
                src,
            ],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    )["frames"]
    if "pts_time" in f
]
raw = subprocess.run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        src,
        "-fps_mode",
        "passthrough",
        "-vf",
        f"scale={w}:{h},format=gray",
        "-f",
        "rawvideo",
        "-",
    ],
    capture_output=True,
    check=True,
).stdout
frames = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.int16)
n = min(len(frames), len(pts))
frames, t = frames[:n], np.array(pts[:n]) - pts[0]
diff = np.r_[0, np.abs(np.diff(frames, axis=0)).mean(axis=(1, 2))]
dur = t[-1] - t[0]
print(f"{src}: {n} кадров, {dur:.1f} с, в среднем {n / max(dur, 1e-9):.0f} к/с")

# кривая: 100 столбцов, высота = доля от пика
bars = " ▁▂▃▄▅▆▇█"
cols = np.array_split(diff, min(100, n))
# пик по 98-му перцентилю: одна вспышка загрузки (белый → контент) иначе задавит порог
peak = max(float(np.percentile(diff, 98)), 1e-9)
cuts = [i for i in range(n) if diff[i] > 3 * peak and diff[i] > 20]
print("движение:", "".join(bars[min(8, int(round(c.max() / peak * 8)))] for c in cols))
print(f"           0 с{' ' * 88}{dur:.0f} с")

# отрезки движения: diff выше порога дольше 3 кадров
thr = max(0.5, 0.15 * peak)
moving = diff > thr
segs, i = [], 0
while i < n:
    if moving[i]:
        j = i
        while j + 1 < n and moving[j + 1]:
            j += 1
        if j - i >= 2:
            segs.append((i, j))
        i = j + 1
    else:
        i += 1
print(f"отрезков движения: {len(segs)} (порог {thr:.1f} из пика {peak:.1f})")
if cuts:
    print(f"смены экрана (вспышки, не анимация): {', '.join(f'{t[i] - t[0]:.2f} с' for i in cuts[:8])}")
for a, b in segs[:15]:
    prof = diff[a : b + 1]
    k = int(np.argmax(prof)) / max(len(prof) - 1, 1)
    shape = (
        "резкий старт, долгое торможение (ease-out)"
        if k < 0.3
        else "медленный разгон, резкий стоп (ease-in)"
        if k > 0.7
        else "разгон и торможение (ease-in-out)"
    )
    if prof.std() < 0.15 * prof.mean():
        shape = "ровная скорость (linear / прокрутка)"
    print(
        f"  {t[a]:6.2f}–{t[b]:6.2f} с  {1000 * (t[b] - t[a]):5.0f} мс  пик {prof.max():5.1f}  {shape}"
    )

# замершие кадры посреди движения: повтор картинки при ненулевом движении вокруг
frozen = [
    i
    for i in range(1, n - 1)
    if diff[i] < 0.05 and diff[i - 1] > thr and diff[i + 1] > thr
]
print(
    f"замерших кадров посреди движения: {len(frozen)}"
    + (f" (первые: {', '.join(f'{t[i]:.2f} с' for i in frozen[:5])})" if frozen else "")
)


def grab(ts, size):
    r = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-ss",
            f"{ts:.3f}",
            "-i",
            src,
            "-frames:v",
            "1",
            "-f",
            "image2pipe",
            "-vcodec",
            "png",
            "-",
        ],
        capture_output=True,
        check=True,
    ).stdout
    from io import BytesIO

    return Image.open(BytesIO(r)).convert("RGB").resize(size)


def sheet(times, path, cols, size):
    rows = -(-len(times) // cols)
    s = Image.new("RGB", (cols * size[0], rows * size[1]), "white")
    for k, ts in enumerate(times):
        im = grab(ts, size)
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 58, 16), fill="white")
        d.text((4, 2), f"{ts - t[0]:.2f}s", fill="black")
        s.paste(im, ((k % cols) * size[0], (k // cols) * size[1]))
    s.save(path)
    print(path, s.size)


sheet(list(np.linspace(t[0], t[-1] - 0.05, 12)), f"{prefix}-sheet.png", 4, (360, 225))
if segs:
    a, b = max(segs, key=lambda s: diff[s[0] : s[1] + 1].max())
    idx = np.linspace(max(a - 1, 0), min(b + 1, n - 1), 8).round().astype(int)
    sheet([t[i] for i in idx], f"{prefix}-burst.png", 4, (360, 225))
