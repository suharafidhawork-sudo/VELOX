import cv2
import torch
import os
from torchvision import models, transforms
from PIL import Image

_face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

try:
    import mediapipe as mp
    solutions = getattr(mp, "solutions", None)
    if solutions is None:
        solutions = None
except Exception as e:
    solutions = None
    print(f"VELOX VISION: MediaPipe import failed in webcam_detection: {e}")

# Engagement classes
classes = ['High', 'Low', 'VeryHigh', 'VeryLow']
MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model", "best_efficientnet_model.pth")

# Load model (lazy load)
_model = None
_model_error = None

def get_model():
    global _model, _model_error
    if _model is not None:
        return _model
    try:
        model = models.efficientnet_b0(weights=None)
        model.classifier[1] = torch.nn.Linear(model.classifier[1].in_features, 4)
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(MODEL_PATH)
        model.load_state_dict(torch.load(MODEL_PATH, map_location="cpu"))
        model.eval()
        _model = model
        return model
    except Exception as e:
        _model_error = str(e)
        return None

# Image preprocessing
transform = transforms.Compose([
    transforms.Resize((224,224)),
    transforms.ToTensor()
])

# Face detector
if solutions is not None and hasattr(solutions, "face_detection"):
    mp_face = solutions.face_detection
    face_detection = mp_face.FaceDetection(model_selection=0, min_detection_confidence=0.5)
else:
    face_detection = None
# Webcam
cap = cv2.VideoCapture(0)
model = get_model()

if model is None:
    raise RuntimeError(f"Model unavailable: {_model_error}")

while True:

    ret, frame = cap.read()
    if not ret:
        break

    if face_detection is not None:
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_detection.process(rgb)

        detections = results.detections if results and results.detections else []
        for detection in detections:
            bbox = detection.location_data.relative_bounding_box

            h, w, _ = frame.shape

            x = int(bbox.xmin * w)
            y = int(bbox.ymin * h)
            width = int(bbox.width * w)
            height = int(bbox.height * h)

            face = frame[y:y+height, x:x+width]

            if face.size != 0:
                image = Image.fromarray(cv2.cvtColor(face, cv2.COLOR_BGR2RGB))
                image = transform(image).unsqueeze(0)

                with torch.no_grad():
                    output = model(image)
                    _, pred = torch.max(output,1)

                label = classes[pred.item()]

                cv2.rectangle(frame,(x,y),(x+width,y+height),(0,255,0),2)
                cv2.putText(frame,label,(x,y-10),
                            cv2.FONT_HERSHEY_SIMPLEX,1,(0,255,0),2)
    else:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = _face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))
        for (x, y, width, height) in faces:
            face = frame[y:y+height, x:x+width]

            if face.size != 0:
                image = Image.fromarray(cv2.cvtColor(face, cv2.COLOR_BGR2RGB))
                image = transform(image).unsqueeze(0)

                with torch.no_grad():
                    output = model(image)
                    _, pred = torch.max(output,1)

                label = classes[pred.item()]

                cv2.rectangle(frame,(x,y),(x+width,y+height),(0,255,0),2)
                cv2.putText(frame,label,(x,y-10),
                            cv2.FONT_HERSHEY_SIMPLEX,1,(0,255,0),2)

    cv2.imshow("VELOX Engagement Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("Detection complete.")
