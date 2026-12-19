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
        self.feature_names = [
            'heart_rate', 'hrv_sdnn', 'rmssd', 'sdnn', 'blink_rate', 'yawn_frequency', 
            'pitch', 'yaw', 'roll', 'prob_happy', 'prob_sad', 'prob_angry', 
            'prob_fear', 'prob_surprise', 'prob_disgust', 'prob_neutral'
        ]
        self.classes = ["Low Stress", "Medium Stress", "High Stress"]
        self.model = None
        
        # Load or train the model
        self._init_model()

    def _init_model(self):
        """Loads the classifier model if it exists, otherwise trains a new one."""
        if not os.path.exists(self.model_dir):
            os.makedirs(self.model_dir)
            
        if os.path.exists(self.model_path):
            try:
                with open(self.model_path, 'rb') as f:
                    self.model = pickle.load(f)
                return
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
                hr = np.random.normal(68, 5)
                sdnn = np.random.normal(55, 10)
                rmssd = np.random.normal(48, 8)
                blink = np.random.normal(12, 3)
                yawn = np.random.choice([0.0, 12.0], p=[0.95, 0.05])
                p = np.random.normal(0, 5)
                y = np.random.normal(0, 5)
                r = np.random.normal(0, 5)
                
                # Emotion probabilities (Happy/Neutral dominant)
                ep = np.random.dirichlet([10, 1, 1, 1, 1, 1, 15]) 
                
            elif stress_class == 1:  # Medium Stress
                hr = np.random.normal(82, 7)
                sdnn = np.random.normal(42, 8)
                rmssd = np.random.normal(35, 6)
                blink = np.random.normal(18, 5)
                yawn = np.random.choice([0.0, 12.0], p=[0.8, 0.2])
                p = np.random.normal(0, 8)
                y = np.random.normal(0, 8)
                r = np.random.normal(0, 6)
                
                # Emotion probabilities (Mixed Neutral/Sad/Surprise)
                ep = np.random.dirichlet([2, 3, 2, 2, 3, 1, 8])
                
            else:  # High Stress
                hr = np.random.normal(98, 10)
                sdnn = np.random.normal(28, 6)
                rmssd = np.random.normal(22, 5)
                blink = np.random.normal(26, 8)
                yawn = np.random.choice([0.0, 12.0], p=[0.7, 0.3])
                p = np.random.normal(0, 12)
                y = np.random.normal(0, 12)
                r = np.random.normal(0, 10)
                
                # Emotion probabilities (Fear/Angry/Sad dominant)
                ep = np.random.dirichlet([1, 6, 8, 8, 2, 4, 3])
                
            # Keep features realistic
            hr = np.clip(hr, 50.0, 140.0)
            sdnn = np.clip(sdnn, 15.0, 110.0)
            rmssd = np.clip(rmssd, 10.0, 95.0)
            blink = np.clip(blink, 0.0, 50.0)
            
            row = [hr, sdnn, rmssd, sdnn, blink, yawn, p, y, r] + list(ep) + [stress_class]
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
        # Build feature vector in exact order
        features = {
            'heart_rate': phys_metrics['bpm'],
            'hrv_sdnn': phys_metrics['sdnn'],
            'rmssd': phys_metrics['rmssd'],
            'sdnn': phys_metrics['sdnn'],
            'blink_rate': behavior_metrics['blink_rate'],
            'yawn_frequency': behavior_metrics['yawn_frequency'],
            'pitch': behavior_metrics['pitch'],
            'yaw': behavior_metrics['yaw'],
            'roll': behavior_metrics['roll'],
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
        
        # Inference
        pred_class_idx = int(self.model.predict(x_input)[0])
        pred_probs = self.model.predict_proba(x_input)[0]
        confidence = float(pred_probs[pred_class_idx])
        
        stress_level = self.classes[pred_class_idx]
        
        # Get baseline mean reference (loaded from model) for explanation
        training_mean = getattr(self.model, 'training_mean_', {name: 0.0 for name in self.feature_names})
        
        return {
            "stress_level": stress_level,
            "confidence": confidence,
            "class_index": pred_class_idx,
            "feature_vector": features,
            "baseline_mean": training_mean
        }
