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


def draw_sparkle(img, cx, cy, s, color):
    k = 0.28
    pts = np.array([[cx, cy - s], [cx + s * k, cy - s * k], [cx + s, cy],
                    [cx + s * k, cy + s * k], [cx, cy + s], [cx - s * k, cy + s * k],
                    [cx - s, cy], [cx - s * k, cy - s * k]]).astype(np.int32)
    cv2.fillPoly(img, [pts], color, cv2.LINE_AA)
