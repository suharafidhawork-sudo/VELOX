import numpy as np
import cv2

# The backend still works without MediaPipe, but we prefer FaceMesh when the
# installed package exposes it.

# Counters to avoid flickering per student
eye_closed_frames = {}
yawn_frames = {}
away_frames = {}
down_frames = {}

def _init_face_mesh():
    try:
        import mediapipe as mp

        solutions = getattr(mp, "solutions", None)
        if solutions is not None and hasattr(solutions, "face_mesh"):
            return solutions.face_mesh.FaceMesh(
                static_image_mode=False,
                max_num_faces=1,
                refine_landmarks=True,
                min_detection_confidence=0.4,
            )
    except Exception:
        pass

    print("VELOX VISION: MediaPipe FaceMesh unavailable, using Haar fallback")
    return None


_mp_face_mesh = _init_face_mesh()

# Log MediaPipe availability at startup
if _mp_face_mesh is not None:
    print("VELOX VISION: MediaPipe FaceMesh initialized")

# Preload Haar cascade for fallback quick detection
_face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")


def eye_aspect_ratio(eye):
    """Calculate eye aspect ratio (stub)"""
    A = np.linalg.norm(eye[1] - eye[5]) if len(eye) > 5 else 1.0
    B = np.linalg.norm(eye[2] - eye[4]) if len(eye) > 4 else 1.0
    C = np.linalg.norm(eye[0] - eye[3]) if len(eye) > 3 else 1.0

    return (A + B) / (2.0 * C) if C > 0 else 0


def mouth_ratio(mouth):
    """Calculate mouth aspect ratio (stub)"""
    if len(mouth) < 4:
        return 0
    
    left = mouth[0]
    right = mouth[1]
    top = mouth[2]
    bottom = mouth[3]

    horizontal = np.linalg.norm(left - right)
    vertical = np.linalg.norm(top - bottom)

    return vertical / horizontal if horizontal > 0 else 0


def analyze_face(frame, student_id="default"):
    """Analyze face in frame (stub version without MediaPipe)"""
    
    # Initialize state for this student if missing
    if student_id not in eye_closed_frames:
        eye_closed_frames[student_id] = 0
        yawn_frames[student_id] = 0
        away_frames[student_id] = 0
        down_frames[student_id] = 0
    # Prefer MediaPipe FaceMesh for landmarks when available
    if _mp_face_mesh is not None:
        try:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = _mp_face_mesh.process(rgb)
            if not results or not getattr(results, 'multi_face_landmarks', None):
                print(f"VELOX VISION: no_face detected (MediaPipe) for {student_id}")
                return {
                    "status": "no_face",
                    "ear": 0,
                    "mar": 0,
                    "sleepy": False,
                    "yawning": False,
                    "looking_away": False,
                    "looking_down": False
                }

            face = results.multi_face_landmarks[0]

            h, w, _ = frame.shape
            pts = []
            for lm in face.landmark:
                pts.append((int(lm.x * w), int(lm.y * h)))

            pts = np.array(pts)

            # Eye EAR
            try:
                left_eye = pts[[33,160,158,133,153,144]]
                right_eye = pts[[362,385,387,263,373,380]]
                ear = (eye_aspect_ratio(left_eye) + eye_aspect_ratio(right_eye)) / 2
            except Exception:
                ear = 0.25

            # Mouth MAR
            try:
                mouth = pts[[78,308,13,14]]
                mar = mouth_ratio(mouth)
            except Exception:
                mar = 0.5

            # Sleepiness / yawning counters
            sleepy = False
            if ear < 0.25:
                eye_closed_frames[student_id] += 1
            else:
                eye_closed_frames[student_id] = 0

            if eye_closed_frames[student_id] >= 2:
                sleepy = True

            yawning = False
            if mar > 0.30:
                yawn_frames[student_id] += 1
            else:
                yawn_frames[student_id] = 0

            if yawn_frames[student_id] >= 2:
                yawning = True

            # Head orientation
            try:
                nose = pts[1]
                left_face = pts[234]
                right_face = pts[454]
                chin = pts[152]
                top_head = pts[10]

                face_width = np.linalg.norm(right_face - left_face)
                face_height = np.linalg.norm(chin - top_head)
                if face_width == 0 or face_height == 0:
                    face_width, face_height = 1, 1

                center_x = (left_face[0] + right_face[0]) / 2
                offset_x = abs(nose[0] - center_x)
                is_looking_away = (offset_x / face_width) > 0.25

                if is_looking_away:
                    away_frames[student_id] += 1
                else:
                    away_frames[student_id] = 0

                looking_away = (away_frames[student_id] >= 1)

                nose_to_chin = np.linalg.norm(chin - nose)
                is_looking_down = (nose_to_chin / face_height) < 0.38

                if is_looking_down:
                    down_frames[student_id] += 1
                else:
                    down_frames[student_id] = 0

                looking_down = (down_frames[student_id] >= 1)
            except Exception:
                looking_away = False
                looking_down = False

            print(f"VELOX VISION: id={student_id} ear={ear:.2f} mar={mar:.2f} sleepy={sleepy} yawning={yawning} away={looking_away} down={looking_down}")
            return {
                "status": "active",
                "ear": ear,
                "mar": mar,
                "sleepy": sleepy,
                "yawning": yawning,
                "looking_away": looking_away,
                "looking_down": looking_down
            }

        except Exception:
            # If MediaPipe processing fails for any reason, fall through to Haar fallback
            pass

    # Haar cascade fallback: quick face/no-face detection and simple heuristics
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = _face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))

    if len(faces) == 0:
        print(f"VELOX VISION: no_face detected (Haar) for {student_id}")
        return {
            "status": "no_face",
            "ear": 0,
            "mar": 0,
            "sleepy": False,
            "yawning": False,
            "looking_away": False,
            "looking_down": False
        }

    # Haar-based heuristics for behavior detection
    face = faces[0]  # Use first detected face
    (x, y, w, h) = face
    
    # Extract face ROI
    face_roi = gray[y:y+h, x:x+w]
    
    # Estimate yawning: mouth region brightness (open mouth = bright)
    mouth_y_start = int(y + h * 0.60)
    mouth_y_end = y + h
    mouth_roi = gray[mouth_y_start:mouth_y_end, x:x+w]
    mouth_brightness = 0
    yawning = False
    if mouth_roi.size > 0:
        mouth_brightness = cv2.mean(mouth_roi)[0]
        yawning = mouth_brightness > 100  # Very sensitive
    
    # Estimate sleeping: eye region darkness (closed = very dark)
    eye_y_start = int(y + h * 0.15)
    eye_y_end = int(y + h * 0.45)
    eye_roi = gray[eye_y_start:eye_y_end, x:x+w]
    eye_darkness = 128
    sleepy = False
    if eye_roi.size > 0:
        eye_darkness = cv2.mean(eye_roi)[0]
        sleepy = eye_darkness < 45  # Very sensitive—only when truly closed
    
    # Estimate looking_away: face offset from frame center
    frame_center_x = gray.shape[1] / 2.0
    face_center_x = x + w / 2.0
    offset_x = abs(face_center_x - frame_center_x)
    offset_ratio = offset_x / max(1, frame_center_x)
    looking_away = offset_ratio > 0.15  # Very sensitive—even small turn triggers
    
    # Estimate looking_down: face below frame center
    frame_center_y = gray.shape[0] / 2.0
    face_center_y = y + h / 2.0
    down_offset = face_center_y - frame_center_y
    looking_down = down_offset > (gray.shape[0] * 0.08)  # Very sensitive
    
    ear = 0.25 if not sleepy else 0.1
    mar = 0.7 if yawning else 0.5
    
    # Convert numpy booleans to Python native booleans for JSON serialization
    sleepy = bool(sleepy)
    yawning = bool(yawning)
    looking_away = bool(looking_away)
    looking_down = bool(looking_down)
    
    print(f"VELOX VISION: face detected (Haar+heuristics) id={student_id} mouth_bright={mouth_brightness:.1f}(yawn:{yawning}) eye_dark={eye_darkness:.1f}(sleep:{sleepy}) offset_ratio={offset_ratio:.2f}(away:{looking_away}) down_offset={down_offset:.1f}(down:{looking_down})")
    return {
        "status": "active",
        "ear": float(ear),
        "mar": float(mar),
        "sleepy": sleepy,
        "yawning": yawning,
        "looking_away": looking_away,
        "looking_down": looking_down
    }


    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    if not results.multi_face_landmarks:
        return {
        "score": 0,
        "status": "no_face",
        "sleepy": False,
        "yawning": False,
        "looking_away": False,
        "looking_down": False
        }

    face = results.multi_face_landmarks[0]

    h, w, _ = frame.shape
    pts = []

    for lm in face.landmark:
        pts.append((int(lm.x * w), int(lm.y * h)))

    pts = np.array(pts)

    # ---------------------------
    # Eye detection (Sleepy)
    # ---------------------------
    left_eye = pts[[33,160,158,133,153,144]]
    right_eye = pts[[362,385,387,263,373,380]]
    ear = (eye_aspect_ratio(left_eye) + eye_aspect_ratio(right_eye)) / 2

    sleepy = False
    if ear < 0.25:
        eye_closed_frames[student_id] += 1
    else:
        eye_closed_frames[student_id] = 0

    if eye_closed_frames[student_id] >= 2:  # 2 seconds at 1 FPS
        sleepy = True

    # ---------------------------
    # Yawning detection
    # ---------------------------
    mouth = pts[[78,308,13,14]]
    mar = mouth_ratio(mouth)

    yawning = False
    if mar > 0.30:  # Adjust threshold slightly if still too sensitive
        yawn_frames[student_id] += 1
    else:
        yawn_frames[student_id] = 0

    if yawn_frames[student_id] >= 2:  # 2 seconds at 1 FPS requirement
        yawning = True

    # ---------------------------
    # Head orientation
    # ---------------------------
    nose = pts[1]
    left_face = pts[234]
    right_face = pts[454]
    chin = pts[152]
    top_head = pts[10]

    # Calculate basic face dimensions to make thresholds proportion-based
    face_width = np.linalg.norm(right_face - left_face)
    face_height = np.linalg.norm(chin - top_head)
    
    if face_width == 0 or face_height == 0:
        face_width, face_height = 1, 1

    center_x = (left_face[0] + right_face[0]) / 2

    # looking sideways logic (offset relative to face width)
    offset_x = abs(nose[0] - center_x)
    is_looking_away = (offset_x / face_width) > 0.25

    if is_looking_away:
        away_frames[student_id] += 1
    else:
        away_frames[student_id] = 0
    
    looking_away = (away_frames[student_id] >= 1) # 1 second/frame instant trigger

    # looking down logic (nose to chin distance relative to face height)
    nose_to_chin = np.linalg.norm(chin - nose)
    is_looking_down = (nose_to_chin / face_height) < 0.38

    if is_looking_down:
        down_frames[student_id] += 1
    else:
        down_frames[student_id] = 0

    looking_down = (down_frames[student_id] >= 1) # 1 second/frame instant trigger

    return {
        "ear": ear,
        "mar": mar,
        "sleepy": sleepy,
        "yawning": yawning,
        "looking_away": looking_away,
        "looking_down": looking_down
    }