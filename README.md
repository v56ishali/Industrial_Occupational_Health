# AI-Driven Facial Expression and Contactless Physiological Stress Detection System for Industrial Occupational Health

This is a complete, working prototype of a deep-learning-based, multi-modal occupational stress detection system using real-time webcam input. It tracks biometric signals, facial expressions, and behavioral responses, fusing them with a machine learning model to estimate cognitive stress levels while providing real-time AI explainability (SHAP).

---

## ⚡ Setup & Launch Instructions

### 1. Requirements

- Python 3.12.8 (already installed)
- Webcam (runs in simulation mode if no webcam is found)

### 2. Install Dependencies

Install the requirements from the root directory:
```bash
python -m pip install -r requirements.txt
```

### 3. Run the Desktop GUI Application (Recommended)

Start the CustomTkinter standalone desktop application to run the camera feed locally with full hardware access (bypassing browser webcam restrictions):
```bash
python gui_app.py
```

### 4. Run the Streamlit Dashboard (Alternative)

If you prefer to run it inside the browser:
```bash
streamlit run AI_Stress_Detection/app.py
```
Then open [http://localhost:8501](http://localhost:8501) in your browser.


---

## 📂 Project Structure

All modules are contained inside the `AI_Stress_Detection` directory:
- `AI_Stress_Detection/app.py`: Streamlit dashboard
- `AI_Stress_Detection/modules/`: Contains Python packages for Face detection/mesh, Centroid tracking, Behavior, rPPG (physiological), Emotion recognition, Stress fusion model, and SHAP explainability.
- `AI_Stress_Detection/models/`: Holds the saved ML stress classifier.

For full architectural details, code structures, and modular model replacements (e.g. EfficientPhys, Vision Transformer, custom XGBoost), please check [AI_Stress_Detection/README.md](file:///c:/Users/newuser/OneDrive/Desktop/AI_Model/AI_Stress_Detection/README.md).
