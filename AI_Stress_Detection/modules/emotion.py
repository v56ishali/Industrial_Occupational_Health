import cv2
import numpy as np
import os
import urllib.request

class EmotionRecognizer:
    """
    Real-time Facial Emotion Recognition Module.
    Loads a pre-trained EfficientNet/CNN model in ONNX format (FERPlus)
    and performs deep learning inference on cropped face frames to output
    probabilities for the 7 core emotion categories.
    Translates emotion probabilities into 2D Valence-Arousal coordinates.
    """
    def __init__(self, use_deep_learning=True, model_path=None):
        self.classes = ['Happy', 'Sad', 'Angry', 'Fear', 'Surprise', 'Disgust', 'Neutral']
        
        # FERPlus class names: 0: neutral, 1: happiness, 2: surprise, 3: sadness, 4: anger, 5: disgust, 6: fear, 7: contempt
        self.ferplus_classes = ['neutral', 'happiness', 'surprise', 'sadness', 'anger', 'disgust', 'fear', 'contempt']
        
        # Circumplex model centers (Valence, Arousal) for the 7 emotions
        self.affect_centers = {
            'Neutral': (0.0, 0.0),
            'Happy': (0.7, 0.35),
            'Surprise': (0.3, 0.75),
            'Fear': (-0.6, 0.80),
            'Sad': (-0.7, -0.45),
            'Angry': (-0.8, 0.65),
            'Disgust': (-0.6, 0.15)
        }
        
        # Resolve model path
        current_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(current_dir)
        self.model_path = model_path if model_path else os.path.join(parent_dir, "models", "emotion_ferplus.onnx")
        
        self.net = None
        self._init_network()

    def _init_network(self):
        """Downloads the pre-trained FERPlus ONNX model if missing and loads it using OpenCV dnn."""
        try:
            # Create models folder if missing
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            
            if not os.path.exists(self.model_path):
                print("EmotionRecognizer: Model missing. Downloading emotion_ferplus.onnx (45MB)...")
                url = "https://github.com/onnx/models/raw/main/validated/vision/body_analysis/emotion_ferplus/model/emotion-ferplus-8.onnx"
                urllib.request.urlretrieve(url, self.model_path)
                print("EmotionRecognizer: Download complete!")
                
            self.net = cv2.dnn.readNet(self.model_path)
            print("EmotionRecognizer: Successfully loaded FERPlus ONNX CNN model.")
        except Exception as e:
            print(f"EmotionRecognizer: Error loading deep learning model ({e}). Using rule-based fallback.")
            self.net = None

    def predict_emotion(self, face_crop, coords=None, extra_metrics=None):
        """
        Extracts face crop, preprocesses it to 1x1x64x64, runs deep CNN inference,
        and returns dynamic emotion probabilities and continuous Valence-Arousal coordinates.
        """
        probs = {}
        
        # Standard default fallbacks
        default_probs = {c: 0.0 for c in self.classes}
        default_probs['Neutral'] = 1.0
        default_probs['valence'] = 0.0
        default_probs['arousal'] = 0.0
        
        if face_crop is None or face_crop.size == 0:
            return default_probs
            
        if self.net is None:
            # Fallback to simple rule-based classifier if DNN fails
            return self._fallback_expression_rules(coords, extra_metrics)
            
        try:
            # 1. PREPROCESS: Grayscale + Resize to 64x64
            gray = cv2.cvtColor(face_crop, cv2.COLOR_BGR2GRAY)
            resized = cv2.resize(gray, (64, 64))
            
            # 2. INFERENCE: Convert to 1x1x64x64 blob
            blob = cv2.dnn.blobFromImage(resized, scalefactor=1.0, size=(64, 64), mean=0.0)
            self.net.setInput(blob)
            output = self.net.forward()
            
            # 3. SOFTMAX: Normalization
            exp_out = np.exp(output[0] - np.max(output[0]))
            fer_probs = exp_out / np.sum(exp_out)
            
            # 4. MAPPING: Map 8 FERPlus outputs to our 7 classes
            raw_mapped = {
                'Neutral': float(fer_probs[0] + fer_probs[7]), # neutral + contempt
                'Happy': float(fer_probs[1]),                  # happiness
                'Surprise': float(fer_probs[2]),               # surprise
                'Sad': float(fer_probs[3]),                    # sadness
                'Angry': float(fer_probs[4]),                  # anger
                'Disgust': float(fer_probs[5]),                # disgust
                'Fear': float(fer_probs[6])                    # fear
            }
            
            # Re-normalize to sum to 1.0
            total = sum(raw_mapped.values())
            for name in self.classes:
                probs[name] = raw_mapped[name] / (total + 1e-6)
                
            # 5. DYNAMIC COUPLING: Calculate Valence and Arousal as probability-weighted sum of circumplex coordinates
            valence = 0.0
            arousal = 0.0
            for emotion, p in probs.items():
                center = self.affect_centers[emotion]
                valence += p * center[0]
                arousal += p * center[1]
                
            probs['valence'] = float(np.clip(valence, -1.0, 1.0))
            probs['arousal'] = float(np.clip(arousal, -1.0, 1.0))
            
            return probs
            
        except Exception as e:
            print(f"EmotionRecognizer: Inference crash: {e}. Falling back.")
            return self._fallback_expression_rules(coords, extra_metrics)

    def _fallback_expression_rules(self, coords, extra_metrics=None):
        """Rule-based backup landmarks emotion classifier in case of model load failure."""
        probs = {c: 0.0 for c in self.classes}
        probs['Neutral'] = 1.0
        
        if coords is None:
            probs['valence'] = 0.0
            probs['arousal'] = 0.0
            return probs
            
        def get_dist(p1, p2):
            return np.linalg.norm(coords[p1] - coords[p2])
            
        face_width = get_dist(234, 454)
        if face_width == 0:
            face_width = 1.0
            
        mouth_width = get_dist(61, 291) / face_width
        corners_y = (coords[61][1] + coords[291][1]) / 2.0
        center_y = coords[13][1]
        lift_ratio = (corners_y - center_y) / face_width
        
        val_score = 0.0
        if mouth_width > 0.38:
            val_score += (mouth_width - 0.38) * 6.0
        if lift_ratio < 0.012:
            val_score += (0.012 - lift_ratio) * 12.0
        if lift_ratio > 0.018:
            val_score -= (lift_ratio - 0.018) * 8.0
            
        valence = float(np.clip(val_score, -1.0, 1.0))
        arousal = 0.1 * np.random.normal(0, 0.5)
        
        probs['valence'] = valence
        probs['arousal'] = arousal
        
        # Softmax inverse distances
        distances = {}
        for emotion, center in self.affect_centers.items():
            dist = np.sqrt((valence - center[0])**2 + (arousal - center[1])**2)
            distances[emotion] = dist
            
        proximities = {emo: 1.0 / (d + 0.15) for emo, d in distances.items()}
        total = sum(proximities.values())
        for emotion in self.classes:
            probs[emotion] = proximities[emotion] / total
            
        return probs
