from __future__ import annotations
import time
import cv2

from src.config import (
    CAMERA_INDEX, FRAME_WIDTH, FRAME_HEIGHT, MIN_DETECTION_CONFIDENCE,
    MIN_TRACKING_CONFIDENCE, MAX_HANDS, SMOOTHING_ALPHA,
    GESTURE_COOLDOWN_FRAMES, DEBUG_ENABLED, EFFECTS_ENABLED
)
from src.hand_tracker import HandTracker
from src.gesture_detector import GestureDetector, Gesture
from src.portal import Portal
from src.effects import EffectSystem
from src.utils import smooth_point, distance, angle_degrees


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW)
    if not cap.isOpened():
        # Fallback for systems where CAP_DSHOW is unavailable.
        cap.release()
        cap = cv2.VideoCapture(CAMERA_INDEX)

    if not cap.isOpened():
        print("ERROR: Could not open the default webcam.")
        print("Try changing CAMERA_INDEX in src/config.py from 0 to 1.")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, 30)

    ok, frame = cap.read()
    if not ok:
        print("ERROR: Webcam opened but no frame was received.")
        cap.release()
        return

    frame = cv2.flip(frame, 1)
    h, w = frame.shape[:2]

    tracker = HandTracker(MAX_HANDS, MIN_DETECTION_CONFIDENCE,
                          MIN_TRACKING_CONFIDENCE)
    gestures = GestureDetector()
    portal = Portal(w, h)
    effects = EffectSystem()

    debug = DEBUG_ENABLED
    effects_enabled = EFFECTS_ENABLED
    smoothed_index = None
    last_pointing_frame = -GESTURE_COOLDOWN_FRAMES
    frame_count = 0
    fps = 0.0
    last_time = time.perf_counter()

    print("Gesture Portal AR started.")
    print("Open palm = show | Pinch = move | Point = change style | Fist = hide")
    print("Q/ESC = quit | R = reset | D = debug | E = effects | SPACE = manual")

    while True:
        ok, frame = cap.read()
        if not ok:
            print("WARNING: Lost webcam frame.")
            break

        frame = cv2.flip(frame, 1)
        frame_count += 1

        hands = tracker.process(frame)
        present_ids = set(range(len(hands)))
        gestures.clear_missing(present_ids)

        primary_gesture = Gesture.NONE
        primary_point = None

        # Track the largest/first detected hand as the primary interaction hand.
        if hands:
            hand = hands[0]
            primary_gesture = gestures.update(0, hand.landmarks)
            primary_point = hand.point(8, w, h)  # index fingertip

            smoothed_index = smooth_point(
                smoothed_index,
                primary_point,
                SMOOTHING_ALPHA,
            )

            if primary_gesture == Gesture.OPEN_PALM:
                portal.set_active(True)
                portal.set_center(*smoothed_index)

            elif primary_gesture == Gesture.PINCH:
                portal.set_active(True)
                portal.set_center(*smoothed_index)

            elif primary_gesture == Gesture.POINTING:
                portal.set_active(True)
                portal.set_center(*smoothed_index)
                if frame_count - last_pointing_frame > GESTURE_COOLDOWN_FRAMES:
                    portal.cycle_style()
                    last_pointing_frame = frame_count

            elif primary_gesture == Gesture.FIST and not portal.manual:
                portal.set_active(False)

        # Two-hand scaling.
        if len(hands) >= 2:
            hand2 = hands[1]
            gestures.update(1, hand2.landmarks)
            p1 = hands[0].point(9, w, h)
            p2 = hand2.point(9, w, h)
            palm_distance = distance(p1, p2)
            # Convert distance to a pleasant portal width.
            target_width = 260 + palm_distance * 1.25
            portal.set_width(target_width)

        portal.update()

        # Render AR content.
        phase = time.perf_counter() * 2.4
        portal.render(frame, effects_enabled, phase)

        # Particle layer.
        if effects_enabled:
            effects.update(portal.center, portal.active)
            effects.draw_particles(frame)

        # Debug overlay.
        if debug:
            tracker.draw_debug(frame, hands)
            cv2.rectangle(frame, (12, 12), (390, 112), (20, 20, 20), -1)
            cv2.putText(frame, f"Gesture: {primary_gesture.value}",
                        (24, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.65,
                        (230, 245, 255), 1, cv2.LINE_AA)
            cv2.putText(frame, f"Hands: {len(hands)}",
                        (24, 68), cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                        (210, 230, 255), 1, cv2.LINE_AA)
            cv2.putText(frame, f"FPS: {fps:4.1f}",
                        (24, 94), cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                        (210, 230, 255), 1, cv2.LINE_AA)

        # Minimal always-on instruction.
        cv2.putText(
            frame,
            "OPEN PALM: portal  |  PINCH: move  |  POINT: change  |  FIST: hide",
            (18, h - 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            (225, 235, 245),
            1,
            cv2.LINE_AA,
        )

        now = time.perf_counter()
        dt = now - last_time
        last_time = now
        if dt > 0:
            instantaneous = 1.0 / dt
            fps = fps * 0.92 + instantaneous * 0.08

        cv2.imshow("Gesture Portal AR", frame)
        key = cv2.waitKey(1) & 0xFF

        if key in (27, ord("q"), ord("Q")):
            break
        if key in (ord("r"), ord("R")):
            portal.reset()
            effects.reset()
            smoothed_index = None
        elif key in (ord("d"), ord("D")):
            debug = not debug
        elif key in (ord("e"), ord("E")):
            effects_enabled = not effects_enabled
        elif key == ord(" "):
            portal.manual = not portal.manual
            portal.set_active(portal.manual)

    tracker.close()
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
