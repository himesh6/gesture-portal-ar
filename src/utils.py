from __future__ import annotations
import math
import cv2
import numpy as np


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def smooth_point(old: tuple[float, float] | None,
                 new: tuple[float, float],
                 alpha: float) -> tuple[float, float]:
    if old is None:
        return new
    return (
        lerp(old[0], new[0], alpha),
        lerp(old[1], new[1], alpha),
    )


def distance(a, b) -> float:
    return math.hypot(float(a[0]) - float(b[0]), float(a[1]) - float(b[1]))


def angle_degrees(a, b) -> float:
    return math.degrees(math.atan2(float(b[1]) - float(a[1]),
                                   float(b[0]) - float(a[0])))


def rotated_rect_points(center: tuple[float, float],
                        width: float,
                        height: float,
                        angle_deg: float) -> np.ndarray:
    cx, cy = center
    angle = math.radians(angle_deg)
    ca, sa = math.cos(angle), math.sin(angle)
    half_w, half_h = width / 2.0, height / 2.0
    local = np.array([
        [-half_w, -half_h],
        [ half_w, -half_h],
        [ half_w,  half_h],
        [-half_w,  half_h],
    ], dtype=np.float32)

    rot = np.array([[ca, -sa], [sa, ca]], dtype=np.float32)
    pts = local @ rot.T
    pts[:, 0] += cx
    pts[:, 1] += cy
    return pts.astype(np.float32)


def alpha_blend(base: np.ndarray, overlay: np.ndarray, alpha: float) -> np.ndarray:
    alpha = clamp(alpha, 0.0, 1.0)
    return cv2.addWeighted(base, 1.0 - alpha, overlay, alpha, 0.0)
