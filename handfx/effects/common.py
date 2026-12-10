"""Bentuk dan warna yang dipakai beberapa efek."""

import math

import cv2
import numpy as np

# ------------------------------------------------------- efek: love imut ---
_t = np.linspace(0, 2 * math.pi, 48)
HEART_UNIT = np.stack([
    16 * np.sin(_t) ** 3,
    -(13 * np.cos(_t) - 5 * np.cos(2 * _t) - 2 * np.cos(3 * _t) - np.cos(4 * _t)),
], axis=1) / 16.0

# (warna isi, warna garis tepi) dalam BGR - warna pastel
PALETTE = [
    ((203, 182, 255), (140, 100, 230)),
    ((180, 140, 255), (120, 70, 220)),
    ((230, 190, 255), (170, 110, 230)),
    ((190, 205, 255), (120, 135, 235)),
    ((210, 170, 255), (150, 90, 225)),
]
DARK = (60, 30, 50)


def draw_cute_heart(img, cx, cy, size, fill, outline, face=True):
    if size < 2:
        return
    pts = (HEART_UNIT * size + np.array([cx, cy])).astype(np.int32)
    cv2.fillPoly(img, [pts], fill, cv2.LINE_AA)
    cv2.polylines(img, [pts], True, outline, max(1, int(size / 9)), cv2.LINE_AA)
    # kilau di kiri atas
    cv2.ellipse(img, (int(cx - size * 0.5), int(cy - size * 0.35)),
                (max(1, int(size * 0.2)), max(1, int(size * 0.11))),
                -35, 0, 360, (255, 255, 255), -1, cv2.LINE_AA)
    if face and size >= 15:
        eye_r = max(1, int(size * 0.09))
        ey = int(cy + size * 0.08)
        for sx in (-1, 1):
            # pipi merona
            cv2.circle(img, (int(cx + sx * size * 0.55), int(cy + size * 0.30)),
                       max(1, int(size * 0.11)), (150, 150, 255), -1, cv2.LINE_AA)
            # mata
            ex = int(cx + sx * size * 0.32)
            cv2.circle(img, (ex, ey), eye_r, DARK, -1, cv2.LINE_AA)
            if size >= 24:
                cv2.circle(img, (ex - eye_r // 3, ey - eye_r // 3),
                           max(1, eye_r // 3), (255, 255, 255), -1, cv2.LINE_AA)
        # senyum
        cv2.ellipse(img, (int(cx), int(cy + size * 0.28)),
                    (max(1, int(size * 0.10)), max(1, int(size * 0.07))),
                    0, 0, 180, DARK, max(1, int(size / 18)), cv2.LINE_AA)


# -------------------------------------------------- gambar hati custom ---
def _cut_black_background(bgr, threshold=40, tolerance=28):
    """Potong latar hitam di tepi gambar jadi transparan.

    Latar dicari lewat flood fill dari pinggir gambar, jadi bagian gelap yang
    berada di dalam bentuk hati (mis. rambut) tetap tidak ikut terpotong.
    """
    h, w = bgr.shape[:2]
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    dark = gray < threshold
    flood = bgr.copy()
    mask = np.zeros((h + 2, w + 2), np.uint8)
    flags = 8 | cv2.FLOODFILL_FIXED_RANGE | (255 << 8)

    def fill(x, y):
        if dark[y, x] and mask[y + 1, x + 1] == 0:
            cv2.floodFill(flood, mask, (x, y), (0, 0, 255),
                          (tolerance,) * 3, (tolerance,) * 3, flags)

    for x in range(0, w, 3):
        for y in (0, h - 1):
            fill(x, y)
    for y in range(0, h, 3):
        for x in (0, w - 1):
            fill(x, y)

    alpha = np.where(mask[1:-1, 1:-1] > 0, 0, 255).astype(np.uint8)
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0)  # tepi sedikit dilembutkan
    return np.dstack([bgr, alpha])


class HeartSprite:
    """Gambar hati dari file, ditempel ke frame dengan alpha blending.

    Ukuran hasil diperkecil sekali per ukuran lalu disimpan di cache supaya
    tetap ringan walau ada banyak partikel hati di layar.
    """

    STEP = 4  # ukuran cache dibulatkan ke kelipatan ini (px)
    BASE_SIZE = 256  # gambar dasar diperkecil dulu supaya resize berikutnya murah

    def __init__(self, path):
        self.rgba = None
        self.cache = {}
        try:
            data = np.fromfile(path, dtype=np.uint8)
            bgr = cv2.imdecode(data, cv2.IMREAD_COLOR)
            if bgr is None:
                raise ValueError("file tidak bisa dibaca")
        except Exception as exc:
            print(f"Gambar hati tidak bisa dimuat ({path}): {exc}")
            return
        rgba = _cut_black_background(bgr)
        h, w = rgba.shape[:2]
        if max(h, w) > self.BASE_SIZE:
            f = self.BASE_SIZE / max(h, w)
            rgba = cv2.resize(rgba, (max(4, int(w * f)), max(4, int(h * f))),
                              interpolation=cv2.INTER_AREA)
        self.rgba = rgba

    @property
    def ready(self):
        return self.rgba is not None

    def draw(self, img, cx, cy, size):
        if self.rgba is None or size < 2:
            return
        h, w = img.shape[:2]
        bh, bw = self.rgba.shape[:2]

        out_h = max(4, int(round(size * 2)))
        out_w = max(4, int(round(out_h * bw / bh)))
        key = (max(4, int(round(out_w / self.STEP)) * self.STEP),
               max(4, int(round(out_h / self.STEP)) * self.STEP))
        sprite = self.cache.get(key)
        if sprite is None:
            small = cv2.resize(self.rgba, key, interpolation=cv2.INTER_AREA)
            # simpan versi premultiplied (uint16) supaya blending-nya cepat
            a = small[:, :, 3].astype(np.uint16)
            sprite = np.empty(small.shape, dtype=np.uint16)
            sprite[:, :, :3] = small[:, :, :3].astype(np.uint16) * a[:, :, None]
            sprite[:, :, 3] = 255 - a
            self.cache[key] = sprite

        kw, kh = key
        x0 = int(cx) - kw // 2
        y0 = int(cy) - kh // 2
        dx0, dy0 = max(0, x0), max(0, y0)
        dx1, dy1 = min(w, x0 + kw), min(h, y0 + kh)
        if dx1 <= dx0 or dy1 <= dy0:
            return
        part = sprite[dy0 - y0:dy1 - y0, dx0 - x0:dx1 - x0]
        roi = img[dy0:dy1, dx0:dx1]
        out = part[:, :, :3] + roi.astype(np.uint16) * part[:, :, 3:4]
        roi[:] = (out >> 8).astype(np.uint8)


def draw_sparkle(img, cx, cy, s, color):
    k = 0.28
    pts = np.array([[cx, cy - s], [cx + s * k, cy - s * k], [cx + s, cy],
                    [cx + s * k, cy + s * k], [cx, cy + s], [cx - s * k, cy + s * k],
                    [cx - s, cy], [cx - s * k, cy - s * k]]).astype(np.int32)
    cv2.fillPoly(img, [pts], color, cv2.LINE_AA)
