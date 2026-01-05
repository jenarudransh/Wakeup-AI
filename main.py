import cv2
import mediapipe as mp
from mediapipe.tasks.python import vision
import math
import winsound  # Windows-only beep helper
import os

# Model path for MediaPipe Tasks face landmarker
MODEL_PATH = os.path.join("models", "face_landmarker.task")
use_tasks = os.path.exists(MODEL_PATH)
face_landmarker = None
use_haar = False
haar_eye_detector = None

if use_tasks:
    try:
        options = vision.FaceLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=MODEL_PATH),
            running_mode=vision.RunningMode.VIDEO,
            num_faces=1,
            min_face_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        face_landmarker = vision.FaceLandmarker.create_from_options(options)
    except Exception:
        # If Tasks API fails, fall back to Haar
        use_tasks = False

if not use_tasks:
    use_haar = True
    haar_path = cv2.data.haarcascades + 'haarcascade_eye.xml'
    if not os.path.exists(haar_path):
        raise FileNotFoundError(f"Haar cascade not found at '{haar_path}'")
    haar_eye_detector = cv2.CascadeClassifier(haar_path)


# Helper function to calculate distance
def get_distance(p1, p2):
    x1, y1 = p1
    x2, y2 = p2
    return math.hypot(x2 - x1, y2 - y1)


# Eye Landmark IDs (MediaPipe Face Mesh indexing)
LEFT_EYE_TOP = 159
LEFT_EYE_BOTTOM = 145
RIGHT_EYE_TOP = 386
RIGHT_EYE_BOTTOM = 374

sleep_counter = 0


def _handle_alarm_logic(img, w, left_eye_dist, right_eye_dist):
    global sleep_counter
    threshold = 12
    if left_eye_dist < threshold and right_eye_dist < threshold:
        sleep_counter += 1
        if sleep_counter > 5:
            cv2.putText(img, "SLEEP DETECTED!", (50, 100), cv2.FONT_HERSHEY_COMPLEX, 1.5, (0, 0, 255), 3)
            cv2.rectangle(img, (0, 0), (w, h), (0, 0, 255), 15)
            try:
                winsound.Beep(2500, 200)
            except Exception:
                pass
    else:
        sleep_counter = 0
        cv2.putText(img, "Status: Awake", (50, 50), cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 0), 2)


def _run_loop():
    cap = cv2.VideoCapture(0)
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 0:
        fps = 30.0
    frame_time_delta = int(1000.0 / fps)
    frame_timestamp_ms = 0

    while True:
        success, img = cap.read()
        if not success:
            break

        img = cv2.flip(img, 1)
        h, w, _ = img.shape

        if use_tasks and face_landmarker is not None:
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            mp_image = vision.Image.create_from_array(img_rgb)
            results = face_landmarker.detect_for_video(mp_image, frame_timestamp_ms)
            frame_timestamp_ms += frame_time_delta

            if getattr(results, 'face_landmarks', None):
                for face_landmarks in results.face_landmarks:
                    left_top = face_landmarks.landmark[LEFT_EYE_TOP]
                    left_bottom = face_landmarks.landmark[LEFT_EYE_BOTTOM]
                    right_top = face_landmarks.landmark[RIGHT_EYE_TOP]
                    right_bottom = face_landmarks.landmark[RIGHT_EYE_BOTTOM]

                    lt_point = (int(left_top.x * w), int(left_top.y * h))
                    lb_point = (int(left_bottom.x * w), int(left_bottom.y * h))
                    rt_point = (int(right_top.x * w), int(right_top.y * h))
                    rb_point = (int(right_bottom.x * w), int(right_bottom.y * h))

                    cv2.circle(img, lt_point, 3, (0, 255, 0), -1)
                    cv2.circle(img, lb_point, 3, (0, 255, 0), -1)

                    left_eye_dist = get_distance(lt_point, lb_point)
                    right_eye_dist = get_distance(rt_point, rb_point)

                    _handle_alarm_logic(img, w, left_eye_dist, right_eye_dist)

        elif use_haar and haar_eye_detector is not None:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            eyes = haar_eye_detector.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)

            for (ex, ey, ew, eh) in eyes:
                cv2.rectangle(img, (ex, ey), (ex + ew, ey + eh), (255, 0, 0), 2)

            if len(eyes) < 2:
                global sleep_counter
                sleep_counter += 1
                if sleep_counter > 5:
                    cv2.putText(img, "SLEEP DETECTED!", (50, 100), cv2.FONT_HERSHEY_COMPLEX, 1.5,
                                (0, 0, 255), 3)
                    cv2.rectangle(img, (0, 0), (w, h), (0, 0, 255), 15)
                    try:
                        winsound.Beep(2500, 200)
                    except Exception:
                        pass
            else:
                sleep_counter = 0
                cv2.putText(img, "Status: Awake", (50, 50), cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 0), 2)

        else:
            cv2.putText(img, "No detector available", (50, 50), cv2.FONT_HERSHEY_PLAIN, 2, (0, 0, 255), 2)

        cv2.imshow("WakeUp AI - With Sound", img)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    print(f"use_tasks={use_tasks}, use_haar={use_haar}")
    _run_loop()
import cv2
import mediapipe as mp
from mediapipe.tasks.python import vision
import cv2
import mediapipe as mp
from mediapipe.tasks.python import vision
import math
import winsound  # This library is built-in on Windows for sound
import os

# 1. Initialize MediaPipe Face Landmarker (Tasks API)
# Provide a path to a downloaded `face_landmarker.task` file. See notes below
MODEL_PATH = os.path.join("models", "face_landmarker.task")
use_tasks = os.path.exists(MODEL_PATH)
face_landmarker = None
use_haar = False
haar_eye_detector = None

if use_tasks:
    # Build options and create the landmarker in VIDEO running mode
    options = vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=MODEL_PATH),
        running_mode=vision.RunningMode.VIDEO,
        num_faces=1,
        min_face_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    )
    face_landmarker = vision.FaceLandmarker.create_from_options(options)
else:
    # Fallback: use OpenCV Haar Cascade eye detector (no external model required)
    use_haar = True
    haar_path = cv2.data.haarcascades + 'haarcascade_eye.xml'
    if not os.path.exists(haar_path):
        raise FileNotFoundError(f"Haar cascade not found at '{haar_path}'")
    haar_eye_detector = cv2.CascadeClassifier(haar_path)

# 2. Start Webcam will be done under runtime guard to allow safe imports/tests

frame_time_delta = None
frame_timestamp_ms = 0

# 3. Helper function to calculate distance
def get_distance(p1, p2):
    x1, y1 = p1
    x2, y2 = p2
    return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)

# Eye Landmark IDs
LEFT_EYE_TOP = 159
LEFT_EYE_BOTTOM = 145
RIGHT_EYE_TOP = 386
RIGHT_EYE_BOTTOM = 374

# Counter to stop the alarm from stuttering
sleep_counter = 0

while True:
    sleep_counter = 0

    def _run_loop():
        global frame_time_delta, frame_timestamp_ms
        cap = cv2.VideoCapture(0)
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not fps or fps <= 0:
            fps = 30.0
        frame_time_delta = int(1000.0 / fps)
        frame_timestamp_ms = 0

        while True:
            success, img = cap.read()
            if not success:
                break

            img = cv2.flip(img, 1)

            h, w, _ = img.shape

            if use_tasks and face_landmarker is not None:
                img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                mp_image = vision.Image.create_from_array(img_rgb)
                results = face_landmarker.detect_for_video(mp_image, frame_timestamp_ms)
                frame_timestamp_ms += frame_time_delta

                if getattr(results, 'face_landmarks', None):
                    for face_landmarks in results.face_landmarks:
                        left_top = face_landmarks.landmark[LEFT_EYE_TOP]
                        left_bottom = face_landmarks.landmark[LEFT_EYE_BOTTOM]
                        right_top = face_landmarks.landmark[RIGHT_EYE_TOP]
                        right_bottom = face_landmarks.landmark[RIGHT_EYE_BOTTOM]

                        lt_point = (int(left_top.x * w), int(left_top.y * h))
                        lb_point = (int(left_bottom.x * w), int(left_bottom.y * h))
                        rt_point = (int(right_top.x * w), int(right_top.y * h))
                        rb_point = (int(right_bottom.x * w), int(right_bottom.y * h))

                        cv2.circle(img, lt_point, 3, (0, 255, 0), -1)
                        cv2.circle(img, lb_point, 3, (0, 255, 0), -1)

                        left_eye_dist = get_distance(lt_point, lb_point)
                        right_eye_dist = get_distance(rt_point, rb_point)

                        _handle_alarm_logic(img, w, left_eye_dist, right_eye_dist)

            elif use_haar and haar_eye_detector is not None:
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                eyes = haar_eye_detector.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)

                # Draw detections
                for (ex, ey, ew, eh) in eyes:
                    cv2.rectangle(img, (ex, ey), (ex+ew, ey+eh), (255, 0, 0), 2)

                # If fewer than 2 eyes detected, consider possibly closed
                if len(eyes) < 2:
                    sleep_counter += 1
                    if sleep_counter > 5:
                        cv2.putText(img, "SLEEP DETECTED!", (50, 100),
                                    cv2.FONT_HERSHEY_COMPLEX, 1.5, (0, 0, 255), 3)
                        cv2.rectangle(img, (0,0), (w,h), (0,0,255), 15)
                        winsound.Beep(2500, 200)
                else:
                    sleep_counter = 0
                    cv2.putText(img, "Status: Awake", (50, 50),
                                cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 0), 2)

            else:
                cv2.putText(img, "No detector available", (50,50), cv2.FONT_HERSHEY_PLAIN, 2, (0,0,255), 2)

            cv2.imshow("WakeUp AI - With Sound", img)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()

    def _handle_alarm_logic(img, w, left_eye_dist, right_eye_dist):
        global sleep_counter
        threshold = 12
        if left_eye_dist < threshold and right_eye_dist < threshold:
            sleep_counter += 1
            if sleep_counter > 5:
                cv2.putText(img, "SLEEP DETECTED!", (50, 100),
                            cv2.FONT_HERSHEY_COMPLEX, 1.5, (0, 0, 255), 3)
                cv2.rectangle(img, (0,0), (w,h), (0,0,255), 15)
                winsound.Beep(2500, 200)
        else:
            sleep_counter = 0
            cv2.putText(img, "Status: Awake", (50, 50),
                        cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 0), 2)

    if __name__ == '__main__':
        _run_loop()
    
    
    