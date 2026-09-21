# VELOX – Real-Time AI Engagement Detection System

VELOX is an AI-powered real-time engagement analysis system that uses **computer vision and deep learning** to detect and analyze a user's level of attention through webcam video. The system observes facial and behavioral features such as eye movement, head position, yawning, sleepiness, and looking direction to estimate the user's engagement level.

## 🚀 Features

* 🎥 Real-time webcam-based monitoring
* 👁️ Eye movement and gaze detection
* 😴 Drowsiness and sleepiness detection
* 🥱 Yawning detection using mouth landmarks
* 🧠 AI-based engagement classification
* 📊 Real-time engagement score
* 🔄 Live frontend-backend communication
* ⚡ Fast video frame processing
* 📈 Engagement-level visualization
* 🔐 Designed for non-invasive engagement monitoring

## 🧠 How It Works

VELOX processes the webcam feed through the following pipeline:

```text
Webcam
   ↓
Video Frame Capture
   ↓
Face & Landmark Detection
   ↓
Feature Extraction
   ↓
Deep Learning Model
   ↓
Engagement Classification
   ↓
Engagement Score
   ↓
Real-Time Dashboard
```

The system extracts behavioral indicators including:

* Eye Aspect Ratio (EAR)
* Mouth Aspect Ratio (MAR)
* Head orientation
* Looking-away behavior
* Eye closure
* Yawning
* Facial features

These features are analyzed to estimate the user's current engagement level.

## 📊 Engagement Levels

VELOX categorizes engagement into different levels:

| Level     | Description                                 |
| --------- | ------------------------------------------- |
| Very Low  | User appears highly distracted or inactive  |
| Low       | User shows limited attention                |
| High      | User appears attentive                      |
| Very High | User shows strong and consistent engagement |

## 🛠️ Technologies Used

### Artificial Intelligence

* Python
* TensorFlow / Keras
* EfficientNet
* Convolutional Neural Networks

### Computer Vision

* OpenCV
* MediaPipe / Dlib
* Facial Landmark Detection

### Backend

* Flask / FastAPI
* WebSocket
* Python

### Frontend

* HTML
* CSS
* JavaScript

## 📁 Project Structure

```text
VELOX/
│
├── backend/
│   ├── app.py
│   ├── models/
│   ├── utils/
│   └── requirements.txt
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── dataset/
│   └── README.md
│
├── notebooks/
│   └── model_training.ipynb
│
├── model/
│   └── engagement_model.h5
│
├── requirements.txt
├── README.md
└── LICENSE
```

> The exact structure may vary depending on the implementation.

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/VELOX.git
cd VELOX
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

On Linux/macOS:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Add the Trained Model

Place the trained EfficientNet model in the appropriate model directory:

```text
model/
└── engagement_model.h5
```

### 5. Start the Backend

```bash
python app.py
```

### 6. Open the Frontend

Open the frontend in your browser and allow webcam access when prompted.

## 🔬 Model

VELOX uses an **EfficientNet-based Convolutional Neural Network** to extract meaningful facial features and classify user engagement.

The model can be trained using labeled facial images representing different engagement states. During inference, the model receives processed facial frames and produces engagement predictions.

## 📐 Behavioral Metrics

### Eye Aspect Ratio (EAR)

EAR can be used to identify eye closure and possible drowsiness.

### Mouth Aspect Ratio (MAR)

MAR helps identify mouth opening and yawning behavior.

### Head Position

Head orientation is analyzed to determine whether the user is facing the camera or looking away.

These behavioral indicators are combined with the model's prediction to produce the final engagement assessment.

## 🌐 Real-Time Communication

VELOX uses **WebSocket communication** to transfer engagement information between the backend and frontend in real time.

This allows the dashboard to update without repeatedly refreshing the webpage.

## 🎯 Applications

VELOX can be used in:

* 🎓 Online education
* 🏫 Smart classrooms
* 💻 Remote learning
* 🧑‍💻 Workplace engagement analysis
* 📚 E-learning platforms
* 🧪 Human-computer interaction research
* 📊 Behavioral analytics

## 🔮 Future Improvements

* Improve model accuracy with larger and more diverse datasets
* Add personalized engagement baselines
* Implement session-wise engagement reports
* Add historical analytics and visualization
* Support multiple users
* Improve robustness under different lighting conditions
* Add privacy-preserving processing
* Deploy the system as a cloud-based application
* Explore transformer-based and multimodal engagement models

## 🔒 Privacy

VELOX is designed as an engagement-analysis system using webcam input. Webcam access should only be enabled with the user's knowledge and consent. Where possible, processing should be performed locally and unnecessary storage of facial data should be avoided.

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository
2. Create a new branch

```bash
git checkout -b feature/new-feature
```

3. Make your changes
4. Commit your changes

```bash
git commit -m "Add new feature"
```

5. Push the branch

```bash
git push origin feature/new-feature
```

6. Open a Pull Request

## 📄 License

This project is intended for educational and research purposes. Add the appropriate license file to the repository if you plan to distribute or deploy VELOX publicly.

## 👨‍💻 Project

**VELOX – AI-Based Real-Time Engagement Detection System**

Built using **Artificial Intelligence, Deep Learning, Computer Vision, and Real-Time Web Technologies.**

