"""Efek hati dan kilauan."""

import math
import random

from ..config import HEART_IMAGE
from .common import PALETTE, HeartSprite, draw_cute_heart, draw_sparkle


class Hearts:
    def __init__(self):
        self.particles = []
        self.sprite = HeartSprite(HEART_IMAGE)

    def _draw_heart(self, frame, x, y, size, fill, outline):
        if self.sprite.ready:
            self.sprite.draw(frame, x, y, size)
        else:
            draw_cute_heart(frame, x, y, size, fill, outline)

    def spawn(self, cx, cy, count, scale):
        for _ in range(count):
            fill, outline = random.choice(PALETTE)
            self.particles.append({
                "kind": "heart" if random.random() < 0.7 else "spark",
                "x": cx + random.uniform(-60, 60) * scale,
                "y": cy + random.uniform(-60, 60) * scale,
                "vx": random.uniform(-1.2, 1.2) * scale,
                "vy": random.uniform(-4, -2) * scale,
                "size": random.uniform(8, 20) * scale,   # sedang (awal 9-24)
                "life": random.randint(30, 60),          # sedang (awal 40-80)
                "phase": random.uniform(0, 6.28),
                "fill": fill,
                "outline": outline,
            })

    def update_draw(self, frame, big_points, scale, now):
        alive = []
        for p in self.particles:
            p["x"] += p["vx"] + math.sin(p["phase"]) * 1.2 * scale
            p["y"] += p["vy"]
            p["phase"] += 0.2
            p["life"] -= 1
            if p["life"] > 0:
                s = p["size"] * min(1.0, p["life"] / 20)
                if p["kind"] == "heart":
                    self._draw_heart(frame, p["x"], p["y"], s, p["fill"], p["outline"])
                else:
                    twinkle = 0.6 + 0.4 * math.sin(p["phase"] * 2)
                    color = (255, 255, 255) if int(p["phase"]) % 2 == 0 else (150, 240, 255)
                    draw_sparkle(frame, p["x"], p["y"], s * 0.9 * twinkle, color)
                alive.append(p)
        self.particles = alive

        # hati besar berdenyut di atas tangan
        for (bx, by) in big_points:
            pulse = 1 + 0.12 * math.sin(now * 9)
            size = 28 * scale * pulse               # sedang (awal 34)
            cy = by - 65 * scale                    # sedang (awal 75)
            self._draw_heart(frame, bx, cy, size, (203, 182, 255), (140, 100, 230))
            for k in range(2):                      # sebelumnya 3
                a = now * 3 + k * 3.14
                draw_sparkle(frame, bx + math.cos(a) * 55 * scale,
                             cy + math.sin(a) * 45 * scale, 7 * scale, (255, 255, 255))
