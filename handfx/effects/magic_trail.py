"""Jejak garis ajaib yang mengikuti ujung jari."""

import math
import random

import cv2

from .common import draw_sparkle


class MagicTrail:
    def __init__(self, tail_frames=18):
        self.trails = {}
        self.sparkles = []
        self.tail_frames = tail_frames

    def _spawn_sparkles(self, start, end, distance, scale):
        count = min(3, int(distance / max(16 * scale, 1)))
        if count == 0:
            return

        dx = end[0] - start[0]
        dy = end[1] - start[1]
        segment_length = math.hypot(dx, dy)
        if segment_length == 0:
            return
        normal_x = -dy / segment_length
        normal_y = dx / segment_length
        for i in range(count):
            fraction = (i + 1) / (count + 1)
            offset = random.uniform(-10, 10) * scale
            life = random.randint(10, 20)
            self.sparkles.append({
                "x": start[0] + dx * fraction + normal_x * offset,
                "y": start[1] + dy * fraction + normal_y * offset,
                "size": random.uniform(2.5, 5) * scale,
                "life": life,
                "max_life": life,
            })
        self.sparkles = self.sparkles[-80:]

    def update_draw(self, frame, points, scale):
        for key, trail in list(self.trails.items()):
            aged = [(x, y, age + 1) for x, y, age in trail
                    if age + 1 < self.tail_frames]
            if aged:
                self.trails[key] = aged
            else:
                del self.trails[key]

        self.sparkles = [
            {**sparkle, "life": sparkle["life"] - 1}
            for sparkle in self.sparkles
            if sparkle["life"] > 1
        ]

        for key, x, y in points:
            trail = self.trails.setdefault(key, [])
            if not trail:
                trail.append((x, y, 0))
                continue

            px, py, _ = trail[-1]
            distance = math.hypot(x - px, y - py)
            if distance >= 1.5:
                smooth_x = px * 0.35 + x * 0.65
                smooth_y = py * 0.35 + y * 0.65
                trail.append((smooth_x, smooth_y, 0))
                self._spawn_sparkles((px, py), (smooth_x, smooth_y),
                                     distance, scale)
                if len(trail) > self.tail_frames:
                    del trail[:-self.tail_frames]

        for trail in self.trails.values():
            for start, end in zip(trail, trail[1:]):
                x1, y1, age1 = start
                x2, y2, age2 = end
                fade = 1.0 - max(age1, age2) / self.tail_frames
                glow = tuple(int(c * fade) for c in (0, 115, 220))
                gold = tuple(int(c * fade) for c in (0, 195, 255))
                core = tuple(int(c * fade) for c in (145, 255, 255))
                p1 = (round(x1), round(y1))
                p2 = (round(x2), round(y2))
                cv2.line(frame, p1, p2, glow,
                         max(1, round(7 * scale * fade)), cv2.LINE_AA)
                cv2.line(frame, p1, p2, gold,
                         max(1, round(3 * scale * fade)), cv2.LINE_AA)
                cv2.line(frame, p1, p2, core,
                         max(1, round(scale * fade)), cv2.LINE_AA)

        for sparkle in self.sparkles:
            fade = sparkle["life"] / sparkle["max_life"]
            size = sparkle["size"] * fade
            draw_sparkle(frame, sparkle["x"], sparkle["y"], size,
                         (int(70 * fade), int(225 * fade), 255))

        return frame
