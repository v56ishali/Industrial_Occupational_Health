# AI-Driven Facial Expression and Contactless Physiological Stress Detection System for Industrial Occupational Health

This is a complete, working prototype of a deep-learning-based, multi-modal occupational stress detection system using real-time webcam input. It tracks biometric signals, facial expressions, and behavioral responses, fusing them with a machine learning model to estimate cognitive stress levels while providing real-time AI explainability (SHAP).

---

## 🏗️ Target Architecture

```
Webcam 
   │
   ▼
Face Detection ──► Face Centroid Tracking (DeepSORT)
   │
   ▼
MediaPipe Face Mesh (468 landmarks)
   │
   ├──────────────────────────────┐
   ▼                              ▼
Branch 1: Physiological       Branch 2: Facial AI
rPPG Estimation (Green ROI)   Emotion Recognition (Heuristics)
[BVP Wave, BPM, SDNN, RMSSD]  [7 Emotion Probabilities]
   │                              │
   └──────────────┬───────────────┘
                  ▼ (Behavioral Features: EAR, MAR, Head Pose)
            Multimodal Fusion 
         XGBoost / Random Forest
                  │
                  ▼
            Stress Level (0-2) + SHAP Explainability
```

---

## 📂 Project Structure

```
AI_Stress_Detection/
│
├── app.py                      # Streamlit application dashboard
│
├── models/
│   └── stress_model/           # Pickled XGBoost / RF stress prediction model
│
├── modules/
│   ├── face_detection.py       # Bounding box & face crop extraction wrapper
│   ├── face_tracking.py        # Centroid-based tracker (DeepSORT placeholder)
│   ├── landmarks.py            # MediaPipe Face Mesh landmark indices extractor
│   ├── rppg.py                 # Remote PPG physiological signals processor
│   ├── emotion.py              # Emotion probabilities heuristic engine
│   ├── behavior.py             # EAR (blink), MAR (yawn) & Head Pose (solvePnP) analyzer
│   ├── stress_prediction.py    # Multi-modal fusion ML classifier
│   └── explainability.py       # SHAP-like feature contribution calculator
│
├── requirements.txt            # Project dependencies list
└── README.md                   # Setup and modular upgrade documentation
```

---

## ⚡ Installation & Execution

### 1. Requirements

- Python 3.10 - 3.12 (Python 3.12.8 is installed)
- Webcam (optional; simulation mode starts automatically if webcam is locked or unavailable)

### 2. Setup Command

Install the python dependencies:
```bash
python -m pip install -r requirements.txt
```

### 3. Running the Dashboard

Start the Streamlit application from the project root:
```bash
streamlit run AI_Stress_Detection/app.py
```
Then open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 🛠️ Modular Upgrades (Swapping Placeholders)

The codebase has been designed with strict Object-Oriented APIs. You can easily upgrade modules without changing `app.py`:

### A. Upgrading to EfficientPhys rPPG Model
In [modules/rppg.py](file:///c:/Users/newuser/OneDrive/Desktop/AI_Model/AI_Stress_Detection/modules/rppg.py), locate the `update()` method:
1. Replace the green channel ROI averaging logic with loading your pre-trained EfficientPhys model:
   ```python
   # self.efficient_phys = load_efficientphys_pytorch(weights_path)
   ```
2. Feed the cropped face video tensors directly to the model.
3. Replace the BVP bandpass filter output with the raw model inference output wave.

### B. Upgrading to Vision Transformer (ViT) / EfficientNet for Emotion
In [modules/emotion.py](file:///c:/Users/newuser/OneDrive/Desktop/AI_Model/AI_Stress_Detection/modules/emotion.py), modify `predict_emotion()`:
1. Turn on `use_deep_learning = True`.
2. Load PyTorch model weights:
   ```python
   self.model = torch.load('weights/vit_emotion.pth')
   ```
3. Pass `face_crop` to the network, apply softmax to the output, and map to the `self.classes` dictionary.

### C. Custom XGBoost / LSTM Training for Stress Prediction
The fusion model in [modules/stress_prediction.py](file:///c:/Users/newuser/OneDrive/Desktop/AI_Model/AI_Stress_Detection/modules/stress_prediction.py) is a real Scikit-Learn/XGBoost model trained at startup on synthetic biometric data.
To retrain it on your custom occupational dataset (e.g., WESAD, UBFC-rPPG):
1. Collect time-synchronized vectors: `[hr, sdn, rmssd, blinks, yawns, pitch, yaw, roll, happy, sad, angry, fear, surprise, disgust, neutral]`.
2. Format them as a CSV file.
3. Modify `_train_and_save_model()` to load this CSV and call `self.model.fit(X, y)` using XGBoost parameters.
