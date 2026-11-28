from __future__ import annotations
import math
import random
import cv2
import numpy as np
from .utils import clamp, rotated_rect_points


class Particle:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(-1.6, 1.6)
        self.vy = random.uniform(-1.2, 1.2)
        self.life = random.randint(18, 45)
        self.max_life = self.life
        self.size = random.uniform(1.0, 3.0)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy *= 0.99
        self.life -= 1

    def draw(self, frame):
        if self.life <= 0:
            return
        a = self.life / self.max_life
        cv2.circle(frame, (int(self.x), int(self.y)),
                   max(1, int(self.size * a)), (80, 210, 255), -1)


class EffectSystem:
    def __init__(self, seed=7):
        random.seed(seed)
        self.particles: list[Particle] = []
        self.phase = 0.0

    def reset(self):
        self.particles.clear()
        self.phase = 0.0

    def update(self, portal_center, active=True):
        self.phase += 0.08
        if active and portal_center:
            x, y = portal_center
            for _ in range(2):
                self.particles.append(
                    Particle(
                        x + random.uniform(-90, 90),
                        y + random.uniform(-50, 50),
                    )
                )

        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0][-180:]

    def draw_particles(self, frame):
        for p in self.particles:
            p.draw(frame)


def make_portal_texture(size=(640, 410), style=0, phase=0.0):
    w, h = size
    y, x = np.mgrid[0:h, 0:w]
    cx, cy = w / 2.0, h / 2.0
    dx = (x - cx) / w
    dy = (y - cy) / h
    r = np.sqrt(dx * dx + dy * dy)

    if style == 0:
        wave = (np.sin(x / 24.0 + phase * 2.0) +
                np.sin(y / 18.0 - phase * 1.4) +
                np.sin((x + y) / 45.0 + phase)) / 3.0
        b = 35 + 90 * (1 - r) + 35 * wave
        g = 35 + 90 * (1 - r) + 55 * (wave + 1)
        rr = 100 + 120 * (1 - r)
    elif style == 1:
        wave = np.sin(np.sqrt((x-cx)**2 + (y-cy)**2) / 18.0 - phase * 3.0)
        b = 30 + 100 * (wave + 1)
        g = 40 + 90 * (1 - r)
        rr = 130 + 100 * (1 - r)
    else:
        wave = np.sin(x / 12.0 + phase * 4.0)
        b = 70 + 90 * (wave + 1)
        g = 80 + 100 * (1 - r)
        rr = 35 + 120 * (1 - r)

    img = np.dstack([b, g, rr]).clip(0, 255).astype(np.uint8)

    # Futuristic grid.
    for gx in range(0, w, 40):
        cv2.line(img, (gx, 0), (gx, h), (150, 90, 210), 1)
    for gy in range(0, h, 40):
        cv2.line(img, (0, gy), (w, gy), (150, 90, 210), 1)

    cv2.putText(img, "AR PORTAL", (26, 48),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (240, 245, 255), 2, cv2.LINE_AA)
    cv2.putText(img, "GESTURE LINK // ONLINE", (26, h - 24),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (180, 220, 255), 1, cv2.LINE_AA)
    return img


def warp_texture(frame, texture, corners):
    h, w = frame.shape[:2]
    th, tw = texture.shape[:2]
    src = np.float32([[0, 0], [tw - 1, 0], [tw - 1, th - 1], [0, th - 1]])
    dst = np.float32(corners)
    matrix = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(texture, matrix, (w, h),
                                 flags=cv2.INTER_LINEAR,
                                 borderMode=cv2.BORDER_CONSTANT,
                                 borderValue=(0, 0, 0))
    mask_src = np.full((th, tw), 255, dtype=np.uint8)
    mask = cv2.warpPerspective(mask_src, matrix, (w, h))
    return warped, mask


def draw_glow_border(frame, corners, enabled=True, phase=0.0):
    if not enabled:
        return
    pts = np.int32(corners)
    glow = frame.copy()
    intensity = int(150 + 70 * math.sin(phase))
    cv2.polylines(glow, [pts], True, (70, 180, 255), 14, cv2.LINE_AA)
    cv2.polylines(glow, [pts], True, (255, 220, 120), 4, cv2.LINE_AA)
    frame[:] = cv2.addWeighted(frame, 0.78, glow, clamp(intensity / 255.0, 0.0, 0.65), 0)

    # Corner accents.
    for p in pts:
        cv2.circle(frame, tuple(p), 5, (245, 245, 255), -1, cv2.LINE_AA)
