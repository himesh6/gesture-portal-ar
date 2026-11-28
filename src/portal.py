from __future__ import annotations
import math
import cv2
import numpy as np
from .config import PORTAL_MIN_W, PORTAL_MAX_W, PORTAL_MIN_H, PORTAL_MAX_H, PORTAL_ASPECT
from .effects import make_portal_texture, warp_texture, draw_glow_border
from .utils import clamp, lerp, rotated_rect_points


class Portal:
    def __init__(self, frame_w: int, frame_h: int):
        self.frame_w = frame_w
        self.frame_h = frame_h
        self.center = (frame_w * 0.5, frame_h * 0.5)
        self.target_center = self.center
        self.width = 460.0
        self.target_width = 460.0
        self.height = self.width / PORTAL_ASPECT
        self.target_height = self.height
        self.angle = 0.0
        self.target_angle = 0.0
        self.active = False
        self.energy = 0.0
        self.style = 0
        self.manual = False

    def reset(self):
        self.center = (self.frame_w * 0.5, self.frame_h * 0.5)
        self.target_center = self.center
        self.width = 460.0
        self.target_width = 460.0
        self.height = self.width / PORTAL_ASPECT
        self.target_height = self.height
        self.angle = 0.0
        self.target_angle = 0.0
        self.active = False
        self.energy = 0.0
        self.manual = False

    def set_center(self, x, y):
        margin = 80
        self.target_center = (
            clamp(float(x), margin, self.frame_w - margin),
            clamp(float(y), margin, self.frame_h - margin),
        )

    def set_width(self, width):
        self.target_width = clamp(float(width), PORTAL_MIN_W, PORTAL_MAX_W)
        self.target_height = clamp(
            self.target_width / PORTAL_ASPECT,
            PORTAL_MIN_H,
            PORTAL_MAX_H,
        )

    def update(self, dt=1.0):
        a = 0.22
        self.center = (
            lerp(self.center[0], self.target_center[0], a),
            lerp(self.center[1], self.target_center[1], a),
        )
        self.width = lerp(self.width, self.target_width, a)
        self.height = lerp(self.height, self.target_height, a)
        self.angle = lerp(self.angle, self.target_angle, a)

        target_energy = 1.0 if self.active else 0.0
        self.energy = lerp(self.energy, target_energy, 0.12)

    def set_active(self, value: bool):
        self.active = bool(value)

    def cycle_style(self):
        self.style = (self.style + 1) % 3

    def corners(self):
        return rotated_rect_points(self.center, self.width * self.energy,
                                   self.height * self.energy, self.angle)

    def render(self, frame, effects_enabled=True, phase=0.0):
        if self.energy < 0.02:
            return

        corners = self.corners()
        texture = make_portal_texture(
            size=(640, 410),
            style=self.style,
            phase=phase,
        )
        warped, mask = warp_texture(frame, texture, corners)

        # Soft content blend.
        mask_f = (mask.astype(np.float32) / 255.0)[:, :, None]
        blended = (
            frame.astype(np.float32) * (1.0 - mask_f * 0.72)
            + warped.astype(np.float32) * (mask_f * 0.72)
        ).clip(0, 255).astype(np.uint8)
        frame[:] = blended

        if effects_enabled:
            # Moving scanline accents inside the portal.
            overlay = frame.copy()
            pts = np.int32(corners)
            cv2.polylines(overlay, [pts], True, (255, 245, 210), 2, cv2.LINE_AA)
            frame[:] = cv2.addWeighted(frame, 0.72, overlay, 0.28, 0)
            draw_glow_border(frame, corners, True, phase)

        # Small status label.
        x, y = map(int, corners[0])
        cv2.putText(frame, f"PORTAL {self.style + 1}",
                    (x + 12, y + 24),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                    (240, 240, 255), 1, cv2.LINE_AA)
