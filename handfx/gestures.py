"""Deteksi gestur dari landmark tangan MediaPipe."""

import math

from .config import PIPS, TIPS


def dist(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def hand_size(lm):
    return dist(lm[0], lm[9]) + 1e-6


def fingers_up(lm):
    """List 5 boolean: [jempol, telunjuk, tengah, manis, kelingking]."""
    up = [dist(lm[4], lm[17]) > dist(lm[3], lm[17])]
    for tip, pip in zip(TIPS[1:], PIPS[1:]):
        up.append(dist(lm[tip], lm[0]) > dist(lm[pip], lm[0]))
    return up


def is_thumb_down(lm, up):
    """Jempol ke bawah, 4 jari lain menekuk, jempol tidak menempel telunjuk."""
    size = hand_size(lm)
    others_folded = not any(up[1:])
    pointing_down = lm[4].y > lm[3].y > lm[2].y
    below_knuckle = lm[4].y > lm[5].y + 0.35 * size
    vertical = abs(lm[4].y - lm[2].y) > 1.0 * abs(lm[4].x - lm[2].x)
    not_touching_index = dist(lm[4], lm[8]) > 0.5 * size
    return (others_folded and pointing_down and below_knuckle
            and vertical and not_touching_index)


def is_finger_heart(lm, up):
    """Jempol & telunjuk saling menyentuh, 3 jari lain menekuk."""
    close = dist(lm[4], lm[8]) < 0.45 * hand_size(lm)
    return close and not (up[2] or up[3] or up[4])


def is_rock(lm, up):
    return up[1] and up[4] and not up[2] and not up[3]


def two_hand_heart(hands):
    """Dua tangan membentuk hati: ujung jempol & telunjuk saling bertemu."""
    if len(hands) < 2:
        return None
    a, b = hands[0], hands[1]
    ref = (hand_size(a) + hand_size(b)) / 2
    if dist(a[4], b[4]) < 0.8 * ref and dist(a[8], b[8]) < 0.8 * ref:
        cx = (a[4].x + b[4].x + a[8].x + b[8].x) / 4
        cy = (a[4].y + b[4].y + a[8].y + b[8].y) / 4
        return cx, cy
    return None
