import torch
from torchvision import models, transforms
from PIL import Image
import cv2
import os

classes = ['High','Low','VeryHigh','VeryLow']
MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model", "best_efficientnet_model.pth")

# Lazy-load model to avoid blocking backend startup if model file is missing
_model = None
_model_loaded = False
_model_error = None

def _load_model():
    global _model, _model_loaded, _model_error
    if _model_loaded:
        return _model
    
    _model_loaded = True
    try:
        print(f"VELOX MODEL: attempting to load model from {MODEL_PATH}")
        model = models.efficientnet_b0(weights=None)
        model.classifier[1] = torch.nn.Linear(model.classifier[1].in_features,4)
        
        if not os.path.exists(MODEL_PATH):
            _model_error = f"Model file not found: {MODEL_PATH}"
            print(f"VELOX MODEL: { _model_error }")
            return None
        
        model.load_state_dict(
            torch.load(MODEL_PATH, map_location="cpu")
        )
        model.eval()
        _model = model
        print("VELOX MODEL: model loaded successfully")
        return model
    except Exception as e:
        _model_error = str(e)
        return None

transform = transforms.Compose([
    transforms.Resize((224,224)),
    transforms.ToTensor(),
])


def predict_engagement(frame):
    model = _load_model()
    if model is None:
        raise RuntimeError(f"Inference model unavailable: {_model_error}")

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(rgb)

    img = transform(img).unsqueeze(0)

    with torch.no_grad():

        output = model(img)

        probs = torch.softmax(output, dim=1)

        confidence, pred = torch.max(probs,1)

    label = classes[pred.item()]
    confidence = confidence.item()
    print(f"VELOX PREDICT: label={label} confidence={confidence:.3f}")

    return label, confidence