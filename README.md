# Gesture Portal AR

A real-time Python/OpenCV + MediaPipe computer-vision project.

## What it does

- Opens the default webcam and mirrors the image like a selfie camera.
- Tracks up to two hands.
- Recognizes Open Palm, Fist, Pointing, and Pinch using hand landmarks and geometry.
- Uses an Open Palm to activate the portal.
- Uses a Pinch + hand movement to drag the portal.
- Uses two hands to resize the portal.
- Uses Pointing to cycle the portal visual.
- Uses Fist to close the portal.
- Renders a procedural futuristic visual inside a perspective-transformed quadrilateral.
- Adds animated borders, particles, glow, scan lines, and activation/closing animation.
- Includes debug mode and FPS display.

## Recommended Python

This build is configured for **Python 3.13**, which is the Python version detected on the target Windows machine. MediaPipe 0.10.35 is used because older 0.10.x builds are not available for Python 3.13.

Current MediaPipe also exposes newer Tasks APIs, but this project deliberately uses the bundled `mp.solutions.hands` interface because it keeps the demo self-contained without requiring a separate `.task` model file.

## Windows setup

Open a terminal in this folder:

```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

The original dependency configuration targets Python 3.13, but compatibility has not been verified. In particular, the code requires `mp.solutions.hands`; if that API is absent in the installed MediaPipe version, a compatible environment or code update is needed.

## macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

## Controls

| Key | Action |
|---|---|
| Q / ESC | Quit |
| R | Reset portal |
| D | Toggle hand landmarks/debug info |
| E | Toggle visual effects |
| SPACE | Toggle portal manually |
| 1 / 2 / 3 | Select portal visual |

## Gestures

- **Open Palm**: activate/show portal.
- **Pinch**: grab and move the portal.
- **Pointing**: switch portal visual.
- **Fist**: close the portal.
- **Two hands**: distance between hands controls portal scale.

Gesture recognition is intentionally geometric rather than a custom ML training pipeline.

## Troubleshooting

### `No module named mediapipe`

Make sure the virtual environment is active and run:

```powershell
python -m pip install -r requirements.txt
```

### MediaPipe installation fails

Check:

```powershell
python --version
```

Use the Python version supported by the pinned MediaPipe package; this build targets Python 3.13.

### Camera does not open

- Close Zoom/Teams/OBS or any other application using the webcam.
- Try changing `CAMERA_INDEX` in `src/config.py` from `0` to `1`.
- On Windows, check camera privacy permissions.

### Window is black

Wait a few seconds for camera initialization. If it remains black, test the webcam with the Windows Camera app.

### Portal jumps

The project uses exponential landmark smoothing. If needed, adjust `SMOOTHING_ALPHA` in `src/config.py`.

## How the portal works

The portal is represented by a center point, width, height and rotation angle.

Four local rectangle corners are generated around the center, rotated with a 2D rotation matrix, then mapped to the screen using:

```python
cv2.getPerspectiveTransform()
cv2.warpPerspective()
```

This makes the procedural visual behave like a floating AR screen rather than a flat overlay.

## Future improvements

- Replace the procedural portal visual with a custom video texture.
- Add depth-aware occlusion so hands can pass in front of the portal.
- Add optical-flow motion trails.
- Use a GPU renderer such as ModernGL/OpenGL for heavier particle effects.
- Add face/pose tracking for effects attached to the body.
- Add sound-reactive portal animation.
- Record the output directly to MP4.
