# WakeUp AI

Lightweight wakefulness detector using MediaPipe (Tasks API) with an OpenCV Haar fallback.

## Overview
- Detects eye closure and triggers an audible alarm when eyes appear closed for several frames.
- Uses MediaPipe `FaceLandmarker` (Tasks API) when a `face_landmarker.task` model is present in `models/`.
- Falls back to OpenCV Haar Cascade eye detection if the `.task` model is not available.

## Files
- `main.py` — main application (webcam loop, MediaPipe Tasks integration, Haar fallback).

## Requirements
Recommended Python 3.8+ (3.11 or 3.13 also work). Create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # PowerShell
pip install -r requirements.txt
```

## Model (optional)
To use MediaPipe Tasks `FaceLandmarker` (better accuracy):
- Download `face_landmarker.task` and place it at `models/face_landmarker.task` in the project root.
- If the file is missing, the app will automatically use OpenCV Haar eye detection instead.

See MediaPipe Tasks documentation for where to obtain `face_landmarker.task`.

## Run
Start the app (will open your webcam):

```powershell
python main.py
```

Press `q` to quit the webcam window.

## Notes
- `winsound.Beep` is Windows-only; on macOS/Linux you may replace the beep call with `print('\a')` or another sound library.
- If you want the older `mp.solutions` API, install an older MediaPipe wheel (not recommended). The code here uses `mediapipe.tasks`.

## GitHub Upload (quick commands)
Create a new repository on GitHub (via the website), then run:

```powershell
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

Replace the remote URL with your repository URL.

## License
Add a license file if you want (e.g., MIT).