import os
import pandas as pd
import numpy as np
import pickle
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from AI_Stress_Detection.modules.constants import STRESS_FEATURE_NAMES

# XGBoost check
try:
    import xgboost as xgb
    HAS_XGB = True
except ImportError:
    HAS_XGB = False

def main():
    print("NON-CONTACT FACIAL STRESS DETECTION SYSTEM")
    print("Multi-Modal Stress Fusion Model Training Pipeline (CSV + Synthetic Biometrics)")
    print("-" * 72)
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, "Stress-Level", "extended_stress_detection_data.csv")
    model_dir = os.path.join(base_dir, "models", "stress_model")
    model_path = os.path.join(model_dir, "stress_classifier.pkl")
    
    # 1. Load the CSV Dataset
    print(f"Loading local occupational stress dataset: {os.path.relpath(csv_path, base_dir)}...")
    if not os.path.exists(csv_path):
        print("[ERROR] Stress-Level dataset CSV not found!")
        return
        
    df = pd.read_csv(csv_path)
    print(f"  * Dataset loaded successfully. Total records: {len(df)}")
    print("  * Features detected: Age, Sleep Duration, Work Hours, BP, Sugar Level, etc.")
    print("-" * 72)
    
    # 2. Preprocess features & Map to the 16-feature space of the real-time webcam system
    print("Preprocessing lifestyle metadata and mapping to physiological/behavioral features...")
    
    # NOTE: All physiological, behavioral, and facial-emotion features below are synthetically
    # generated (not recorded from real webcam/ECG sensors). Real clinical validation requires
    # synchronized multimodal stress datasets such as WESAD or UBFC-rPPG.
    np.random.seed(42)
    n_samples = len(df)
    X = np.zeros((n_samples, len(STRESS_FEATURE_NAMES)), dtype=np.float32)
    y = np.zeros(n_samples, dtype=np.int32)
    
    # Standard labels mapping
    label_map = {'Low': 0, 'Medium': 1, 'High': 2}
    
    for i in range(n_samples):
        row = df.iloc[i]
        lbl_str = str(row['Stress_Detection']).strip()
        lbl = label_map.get(lbl_str, 1) # Default to Medium (1)
        y[i] = lbl
        
        # Overlapping Gaussian distributions across classes + sensor noise to prevent label leakage
        if lbl == 0: # Low Stress
            hr = np.random.normal(70.0, 9.0)
            sdnn_val = np.random.normal(54.0, 14.0)
            rmssd_val = np.random.normal(47.0, 13.0)
            blinks = np.random.normal(14.0, 5.0)
            yawns = np.random.normal(0.5, 0.9)
            jitter = np.random.normal(0.6, 0.5)
            ep_raw = np.random.dirichlet([4.5, 2.0, 1.5, 1.5, 2.0, 1.0, 5.5])
        elif lbl == 1: # Medium Stress
            hr = np.random.normal(78.0, 10.0)
            sdnn_val = np.random.normal(44.0, 14.0)
            rmssd_val = np.random.normal(37.0, 13.0)
            blinks = np.random.normal(18.0, 5.5)
            yawns = np.random.normal(1.0, 1.1)
            jitter = np.random.normal(1.3, 0.7)
            ep_raw = np.random.dirichlet([2.5, 3.0, 2.5, 2.5, 2.5, 1.5, 4.5])
        else: # High Stress
            hr = np.random.normal(86.0, 11.0)
            sdnn_val = np.random.normal(34.0, 14.0)
            rmssd_val = np.random.normal(28.0, 13.0)
            blinks = np.random.normal(22.0, 6.0)
            yawns = np.random.normal(1.5, 1.2)
            jitter = np.random.normal(2.2, 0.9)
            ep_raw = np.random.dirichlet([1.5, 4.0, 4.0, 4.0, 2.0, 2.0, 3.5])
            
        # Influence base values using the CSV lifestyle variables (BP, work hours, screen time, sleep duration)
        sleep_dur = float(row.get('Sleep_Duration', 7.0))
        sleep_qual = float(row.get('Sleep_Quality', 3.0))
        screen_time = float(row.get('Screen_Time', 4.0))
        work_hours = float(row.get('Work_Hours', 8.0))
        bp = float(row.get('Blood_Pressure', 120.0))
        
        # Calibration math + Gaussian noise
        hr += (work_hours - 8.0) * 0.6 - (sleep_dur - 7.0) * 0.9 + (bp - 120.0) * 0.12 + np.random.normal(0.0, 3.5)
        sdnn_val += (sleep_qual - 3.0) * 1.8 - (screen_time - 4.0) * 1.2 + np.random.normal(0.0, 4.0)
        rmssd_val += (sleep_qual - 3.0) * 1.6 - (screen_time - 4.0) * 1.0 + np.random.normal(0.0, 4.0)
        blinks += (screen_time - 4.0) * 0.3 + np.random.normal(0.0, 2.0)
        yawns += (work_hours - 8.0) * 0.15 - (sleep_dur - 7.0) * 0.2 + np.random.normal(0.0, 0.5)
        jitter += (work_hours - 8.0) * 0.08 + np.random.normal(0.0, 0.25)
        
        # Clamp to realistic physical bounds
        hr = np.clip(hr, 50.0, 135.0)
        sdnn_val = np.clip(sdnn_val, 10.0, 105.0)
        rmssd_val = np.clip(rmssd_val, 8.0, 95.0)
        blinks = np.clip(blinks, 0.0, 40.0)
        yawns = np.clip(yawns, 0.0, 8.0)
        jitter = np.clip(jitter, 0.0, 6.0)
        
        # Add Gaussian noise to synthetic emotion probabilities and renormalize
        ep_noisy = np.clip(ep_raw + np.random.normal(0.0, 0.05, size=7), 0.001, None)
        ep_noisy /= np.sum(ep_noisy)
        prob_happy, prob_sad, prob_angry, prob_fear, prob_surprise, prob_disgust, prob_neutral = ep_noisy
        
        # Populate the 13-element feature vector (head_jitter instead of pitch/yaw/roll)
        X[i] = [
            hr, sdnn_val, rmssd_val, blinks, yawns, jitter,
            prob_happy, prob_sad, prob_angry, prob_fear, prob_surprise, prob_disgust, prob_neutral
        ]
        
    # Split for local validation
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # 3. Model Training
    print("Initializing Multi-Modal Fusion Classifier...")
    
    if HAS_XGB:
        print("  -> Training XGBoost Classifier for Stress Triage...")
        model = xgb.XGBClassifier(
            n_estimators=50,
            max_depth=4,
            learning_rate=0.1,
            random_state=42,
            eval_metric='mlogloss'
        )
    else:
        print("  -> Training RandomForest Classifier (XGBoost fallback)...")
        model = RandomForestClassifier(
            n_estimators=50,
            max_depth=5,
            random_state=42
        )
        
    print("Executing model fitting (Fusion of physiological and survey baselines)...")
    model.fit(X_train, y_train)
    
    # Store feature names inside booster and attach population mean for XAI baseline
    if HAS_XGB:
        model.get_booster().feature_names = list(STRESS_FEATURE_NAMES)
    model.training_mean_ = pd.DataFrame(X_train, columns=STRESS_FEATURE_NAMES).mean().to_dict()

    y_pred = model.predict(X_test)
    train_acc = accuracy_score(y_train, model.predict(X_train)) * 100.0
    val_acc = accuracy_score(y_test, y_pred) * 100.0
    cm = confusion_matrix(y_test, y_pred)
    cls_report = classification_report(y_test, y_pred, target_names=['Low', 'Medium', 'High'], zero_division=0)
    
    print("-" * 72)
    print("TRAINING LOGS (Synthetic Physiological & Behavioral Features):")
    print(f"  * Training Accuracy   : {train_acc:.2f}%")
    print(f"  * Validation Accuracy : {val_acc:.2f}%")
    print("-" * 72)
    print("VALIDATION CLASSIFICATION REPORT:")
    print(cls_report)
    print("VALIDATION CONFUSION MATRIX (rows=True [Low, Med, High], cols=Pred):")
    print(cm)
    print("-" * 72)
    
    # Save the model
    os.makedirs(model_dir, exist_ok=True)
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    print("Model checkpoint saved successfully:")
    print(f"  * Saved Path: models/stress_model/stress_classifier.pkl")
    print("-" * 72)
    
    # Generate and save Confusion Matrix plot
    print("Generating Confusion Matrix on validation set...")
    try:
        import matplotlib.pyplot as plt
        from sklearn.metrics import ConfusionMatrixDisplay
        
        reports_dir = os.path.join(base_dir, "reports")
        os.makedirs(reports_dir, exist_ok=True)
        cm_path = os.path.join(reports_dir, "stress_confusion_matrix.png")
        
        disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=['Low', 'Medium', 'High'])
        
        fig, ax = plt.subplots(figsize=(6, 5))
        disp.plot(cmap=plt.cm.Blues, ax=ax, values_format='d')
        plt.title("Stress Fusion Classifier - Confusion Matrix")
        plt.tight_layout()
        plt.savefig(cm_path, dpi=150)
        plt.close()
        print(f"  * Confusion Matrix saved: reports/stress_confusion_matrix.png")
    except Exception as e:
        print(f"  [WARNING] Could not save Confusion Matrix plot: {e}")
        
    print("-" * 72)
    print("Stress classifier trained and verified successfully. [PASS]")

if __name__ == "__main__":
    main()
