from __future__ import annotations
from dataclasses import dataclass
import cv2
import mediapipe as mp


@dataclass
class TrackedHand:
    landmarks: list
    handedness: str
    score: float

    def point(self, index: int, width: int, height: int) -> tuple[int, int]:
        lm = self.landmarks[index]
        return int(lm.x * width), int(lm.y * height)


class HandTracker:
    def __init__(self, max_hands: int, detection_confidence: float,
                 tracking_confidence: float):
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
            model_complexity=1,
        )

    def process(self, frame_bgr) -> list[TrackedHand]:
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        result = self.hands.process(rgb)
        rgb.flags.writeable = True

        hands: list[TrackedHand] = []
        if not result.multi_hand_landmarks:
            return hands

        handedness_list = result.multi_handedness or []
        for i, hand_landmarks in enumerate(result.multi_hand_landmarks):
            label = "Unknown"
            score = 0.0
            if i < len(handedness_list):
                category = handedness_list[i].classification[0]
                label = category.label
                score = float(category.score)
            hands.append(TrackedHand(hand_landmarks.landmark, label, score))
        return hands

    def draw_debug(self, frame, hands: list[TrackedHand]) -> None:
        for hand in hands:
            proto = type("LandmarkList", (), {"landmark": hand.landmarks})()
            self.mp_draw.draw_landmarks(
                frame,
                proto,
                self.mp_hands.HAND_CONNECTIONS,
                self.mp_draw.DrawingSpec(color=(80, 230, 255), thickness=1, circle_radius=2),
                self.mp_draw.DrawingSpec(color=(255, 180, 80), thickness=2),
            )

    def close(self) -> None:
        self.hands.close()
