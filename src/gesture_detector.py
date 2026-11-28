from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
import math
from .utils import distance


class Gesture(str, Enum):
    NONE = "NONE"
    OPEN_PALM = "OPEN PALM"
    FIST = "FIST"
    POINTING = "POINTING"
    PINCH = "PINCH"


@dataclass
class GestureState:
    current: Gesture = Gesture.NONE
    stable: Gesture = Gesture.NONE
    candidate: Gesture = Gesture.NONE
    candidate_frames: int = 0


def _dist(a, b) -> float:
    return math.sqrt(
        (a.x - b.x) ** 2 + (a.y - b.y) ** 2 + (a.z - b.z) ** 2
    )


def _finger_extended(lm, tip: int, pip: int, mcp: int) -> bool:
    # For the four long fingers, compare tip-to-wrist against pip-to-wrist.
    wrist = lm[0]
    return _dist(lm[tip], wrist) > _dist(lm[pip], wrist) * 1.08


def classify(landmarks) -> Gesture:
    # MediaPipe landmark indices:
    # thumb 4, index 8, middle 12, ring 16, pinky 20.
    index_up = _finger_extended(landmarks, 8, 6, 5)
    middle_up = _finger_extended(landmarks, 12, 10, 9)
    ring_up = _finger_extended(landmarks, 16, 14, 13)
    pinky_up = _finger_extended(landmarks, 20, 18, 17)

    palm_scale = max(_dist(landmarks[0], landmarks[9]), 1e-6)
    pinch_ratio = _dist(landmarks[4], landmarks[8]) / palm_scale

    if pinch_ratio < 0.48 and not (middle_up and ring_up and pinky_up):
        return Gesture.PINCH

    extended_count = sum([index_up, middle_up, ring_up, pinky_up])

    if extended_count >= 3:
        return Gesture.OPEN_PALM

    if index_up and not middle_up and not ring_up and not pinky_up:
        return Gesture.POINTING

    if extended_count == 0:
        return Gesture.FIST

    return Gesture.NONE


class GestureDetector:
    def __init__(self, hold_frames: int = 3):
        self.hold_frames = hold_frames
        self.states: dict[int, GestureState] = {}

    def update(self, hand_id: int, landmarks) -> Gesture:
        state = self.states.setdefault(hand_id, GestureState())
        detected = classify(landmarks)
        state.current = detected

        if detected == state.candidate:
            state.candidate_frames += 1
        else:
            state.candidate = detected
            state.candidate_frames = 1

        if state.candidate_frames >= self.hold_frames:
            state.stable = state.candidate

        return state.stable

    def clear_missing(self, present_ids: set[int]) -> None:
        for key in list(self.states):
            if key not in present_ids:
                del self.states[key]
