import os
import pickle
import numpy as np
import pandas as pd

# Fallback mechanism in case XGBoost is not fully installed or runs into issues
try:
    import xgboost as xgb
    HAS_XGB = True
except ImportError:
    HAS_XGB = False
    from sklearn.ensemble import RandomForestClassifier

try:
    from AI_Stress_Detection.modules.constants import (
        STRESS_FEATURE_NAMES,
        STRESS_LABELS,
        compute_stress_score,
        classify_stress_score,
        score_to_class_index,
    )
except ImportError:
    from modules.constants import (
        STRESS_FEATURE_NAMES,
        STRESS_LABELS,
        compute_stress_score,
        classify_stress_score,
        score_to_class_index,
    )

class StressPredictor:
    """
    Multimodal Stress Fusion Classifier.
    Fuses:
    - Physiological metrics (Heart Rate, HRV/SDNN, RMSSD)
    - Behavioral metrics (Blink Rate, Yawning Frequency, Head Pose pitch/yaw/roll)
    - Emotion probabilities (Happy, Sad, Angry, Fear, Surprise, Disgust, Neutral)
    
    If no pre-trained model is found, it automatically trains a real ML model 
    (XGBoost or RandomForest fallback) on synthetically generated occupational 
    stress data and saves it. This guarantees a fully functioning ML pipeline today.
    """
    def __init__(self, model_dir="models/stress_model"):
        self.model_dir = model_dir
        self.model_path = os.path.join(model_dir, "stress_classifier.pkl")
        self.feature_names = list(STRESS_FEATURE_NAMES)
        self.classes = list(STRESS_LABELS)
        self.model = None
        
        # Load or train the model
        self._init_model()

    def _init_model(self):
        """Loads the classifier model if it exists and matches the current schema/baseline, otherwise trains a new one."""
        if not os.path.exists(self.model_dir):
            os.makedirs(self.model_dir)
            
        if os.path.exists(self.model_path):
            try:
                with open(self.model_path, 'rb') as f:
                    loaded = pickle.load(f)
                loaded_features = (
                    list(loaded.get_booster().feature_names)
                    if hasattr(loaded, 'get_booster') and loaded.get_booster().feature_names
                    else list(getattr(loaded, 'feature_names_in_', []))
                )
                if loaded_features == self.feature_names and hasattr(loaded, 'training_mean_'):
                    self.model = loaded
                    return
                print("Loaded stress model schema or training_mean_ is outdated. Retraining...")
            except Exception as e:
                print(f"Error loading model: {e}. Retraining...")
                
        # Train a new model on synthetic data
        self._train_and_save_model()

    def _generate_synthetic_data(self, n_samples=600):
        """
        Generates synthetic occupational stress data based on biological and behavioral rules.
        - Low Stress: Normal heart rate (60-75), high HRV, low blink rate, high neutral/happy emotions.
        - Medium Stress: Slightly elevated heart rate (75-90), moderate HRV, low-to-mid blink rate, mixed emotions.
        - High Stress: Elevated heart rate (>90), low HRV, high blink rate, high negative emotions (fear, angry, sad).
        """
        np.random.seed(42)
        data = []
        
        for _ in range(n_samples):
            # Choose a target class first to generate correlated features
            stress_class = np.random.choice([0, 1, 2], p=[0.4, 0.35, 0.25])
            
            if stress_class == 0:  # Low Stress
                hr = np.random.normal(68, 8)
                sdnn = np.random.normal(55, 13)
                rmssd = np.random.normal(48, 12)
                blink = np.random.normal(14, 5)
                yawn = np.random.normal(0.5, 0.8)
                jitter = np.random.normal(0.6, 0.5)
                ep = np.random.dirichlet([6, 1.5, 1.5, 1.5, 2, 1, 8]) 
                
            elif stress_class == 1:  # Medium Stress
                hr = np.random.normal(78, 9)
                sdnn = np.random.normal(44, 13)
                rmssd = np.random.normal(37, 12)
                blink = np.random.normal(18, 5)
                yawn = np.random.normal(1.0, 1.0)
                jitter = np.random.normal(1.3, 0.7)
                ep = np.random.dirichlet([2.5, 3, 2.5, 2.5, 2.5, 1.5, 6])
                
            else:  # High Stress
                hr = np.random.normal(88, 10)
                sdnn = np.random.normal(32, 13)
                rmssd = np.random.normal(26, 12)
                blink = np.random.normal(23, 6)
                yawn = np.random.normal(1.5, 1.2)
                jitter = np.random.normal(2.2, 0.9)
                ep = np.random.dirichlet([1.5, 5, 5, 5, 2, 3, 3.5])
                
            # Keep features realistic
            hr = np.clip(hr, 50.0, 140.0)
            sdnn = np.clip(sdnn, 15.0, 110.0)
            rmssd = np.clip(rmssd, 10.0, 95.0)
            blink = np.clip(blink, 0.0, 50.0)
            yawn = np.clip(yawn, 0.0, 8.0)
            jitter = np.clip(jitter, 0.0, 6.0)
            
            row = [hr, sdnn, rmssd, blink, yawn, jitter] + list(ep) + [stress_class]
            data.append(row)
            
        columns = self.feature_names + ['label']
        df = pd.DataFrame(data, columns=columns)
        return df

    def _train_and_save_model(self):
        """Trains the ML model on synthetic data and saves it to disk."""
        df = self._generate_synthetic_data()
        X = df[self.feature_names].values
        y = df['label'].values
        
        # Fit classifier
        if HAS_XGB:
            print("Training XGBoost Classifier for Stress Fusion...")
            self.model = xgb.XGBClassifier(
                n_estimators=50,
                max_depth=3,
                learning_rate=0.1,
                random_state=42,
                eval_metric='mlogloss'
            )
        else:
            print("Training RandomForest Classifier for Stress Fusion (XGBoost fallback)...")
            self.model = RandomForestClassifier(
                n_estimators=50,
                max_depth=5,
                random_state=42
            )
            
        self.model.fit(X, y)
        if HAS_XGB and hasattr(self.model, 'get_booster'):
            self.model.get_booster().feature_names = list(self.feature_names)
        
        # Save training data mean for explainability reference
        self.training_mean_ = df[self.feature_names].mean().to_dict()
        self.model.training_mean_ = self.training_mean_
        
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.model, f)
        print(f"Stress classifier model saved to {self.model_path}")

    def predict(self, phys_metrics, behavior_metrics, emotion_probs):
        """
        Fuses features and predicts stress level.
        
        Args:
            phys_metrics (dict): Contains bpm, sdnn, rmssd.
            behavior_metrics (dict): Contains blink_rate, yawn_frequency, pitch, yaw, roll.
            emotion_probs (dict): Contains probabilities for Happy, Sad, Angry, Fear, Surprise, Disgust, Neutral.
            
        Returns:
            dict: Current prediction containing stress class, probability confidence, and input feature vector.
        """
        # Get baseline mean reference (loaded from model) for explanation
        training_mean = getattr(self.model, 'training_mean_', None)
        if not training_mean:
            raise ValueError("Loaded stress model is missing 'training_mean_' baseline.")

        # Build 13-feature vector in exact schema order (use training baseline when live HRV has < 3 IBIs)
        sdnn_val = phys_metrics.get('sdnn')
        rmssd_val = phys_metrics.get('rmssd')
        features = {
            'heart_rate': phys_metrics['bpm'],
            'sdnn': float(sdnn_val) if sdnn_val is not None else float(training_mean.get('sdnn', 45.0)),
            'rmssd': float(rmssd_val) if rmssd_val is not None else float(training_mean.get('rmssd', 38.0)),
            'blink_rate': behavior_metrics['blink_rate'],
            'yawn_frequency': behavior_metrics['yawn_frequency'],
            'head_jitter': behavior_metrics.get('head_jitter', 0.0),
            'prob_happy': emotion_probs.get('Happy', 0.0),
            'prob_sad': emotion_probs.get('Sad', 0.0),
            'prob_angry': emotion_probs.get('Angry', 0.0),
            'prob_fear': emotion_probs.get('Fear', 0.0),
            'prob_surprise': emotion_probs.get('Surprise', 0.0),
            'prob_disgust': emotion_probs.get('Disgust', 0.0),
            'prob_neutral': emotion_probs.get('Neutral', 0.0)
        }
        
        # Format as 2D array
        x_input = np.array([[features[name] for name in self.feature_names]])
        
        # Inference: derive continuous 0-100 score from predict_proba, then map score -> level
        pred_probs = self.model.predict_proba(x_input)[0]
        stress_score = compute_stress_score(pred_probs)
        stress_level = classify_stress_score(stress_score)
        pred_class_idx = score_to_class_index(stress_score)
        confidence = float(pred_probs[pred_class_idx])

        live_context = {
            'baevsky_index': phys_metrics.get('baevsky_index'),
            'sdnn_live': sdnn_val,
            'rmssd_live': rmssd_val,
            'hrv_available': (sdnn_val is not None and rmssd_val is not None),
            'respiratory_rate': phys_metrics.get('respiratory_rate', 16.0),
            'head_jitter': behavior_metrics.get('head_jitter', 0.0),
            'gaze_ratio': behavior_metrics.get('gaze_ratio', 0.5),
            'valence': emotion_probs.get('valence', 0.0),
            'arousal': emotion_probs.get('arousal', 0.0),
            'rppg_simulated': bool(phys_metrics.get('is_simulated', False)),
            'rppg_status': phys_metrics.get('rppg_status', 'LIVE rPPG'),
        }
        
        return {
            "stress_score": stress_score,
            "stress_level": stress_level,
            "confidence": confidence,
            "class_index": pred_class_idx,
            "class_probs": pred_probs.tolist(),
            "feature_vector": features,
            "baseline_mean": training_mean,
            "live_context": live_context,
        }
