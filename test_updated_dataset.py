import os
import cv2
import numpy as np
import time
import matplotlib.pyplot as plt
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay, classification_report
from AI_Stress_Detection.modules.emotion import EmotionRecognizer
from AI_Stress_Detection.modules.face_detection import FaceDetector

def main():
    print("NON-CONTACT FACIAL STRESS DETECTION SYSTEM")
    print("Evaluating Pre-Trained FERPlus ONNX Model on Custom 'Updated Data'")
    print("-" * 75)
    
    # 1. Initialize Face Detector and Emotion Recognizer
    print("Initializing FaceDetector & EmotionRecognizer (ONNX model)...")
    try:
        detector = FaceDetector()
        recognizer = EmotionRecognizer()
    except Exception as e:
        print(f"[ERROR] Could not load FaceDetector/EmotionRecognizer: {e}")
        return
        
    base_dir = os.path.dirname(os.path.abspath(__file__))
    updated_data_dir = os.path.join(base_dir, "Updated_dataset")
    
    if not os.path.exists(updated_data_dir):
        print(f"[ERROR] 'Updated_dataset' directory not found at: {updated_data_dir}")
        return
        
    classes = ['Angry', 'Fear', 'Happy', 'Neutral', 'Sad', 'Surprise']
    
    true_labels = []
    pred_labels = []
    results = []
    
    print("Scanning and predicting on updated dataset images...")
    time.sleep(0.5)
    
    total_images = 0
    correct_predictions = 0
    no_face_count = 0
    
    for c in classes:
        class_path = os.path.join(updated_data_dir, c)
        if not os.path.exists(class_path):
            print(f"  [WARNING] Folder '{c}' not found in updated data.")
            continue
            
        files = [f for f in os.listdir(class_path) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        print(f"  * Class '{c}': Found {len(files)} images. Evaluating...")
        
        for f in files:
            img_path = os.path.join(class_path, f)
            img = cv2.imread(img_path)
            
            if img is None:
                continue
                
            total_images += 1
            
            # Detect face and pass tight crop to EmotionRecognizer (fall back to full image if none detected)
            _, face_crop, _ = detector.detect_face(img)
            if face_crop is not None and face_crop.size > 0:
                eval_img = face_crop
            else:
                no_face_count += 1
                eval_img = img
            
            # Predict using the real loaded ONNX model
            probs = recognizer.predict_emotion(eval_img)
            
            # Find key with max probability among the 7 classes
            emotion_probs = {k: v for k, v in probs.items() if k in classes}
            pred_class = max(emotion_probs, key=emotion_probs.get)
            
            true_labels.append(c)
            pred_labels.append(pred_class)
            
            is_correct = (pred_class == c)
            if is_correct:
                correct_predictions += 1
                
            results.append((f, c, pred_class, emotion_probs[pred_class]))
            
    detector.close()

    if total_images == 0:
        print("[ERROR] No images successfully processed.")
        return
        
    overall_accuracy = (correct_predictions / total_images) * 100
    print("-" * 75)
    print("EVALUATION METRICS SUMMARY:")
    print(f"  * Total Images Evaluated  : {total_images}")
    print(f"  * Images With No Face     : {no_face_count} (fell back to full image)")
    print(f"  * Correct Predictions     : {correct_predictions}")
    print(f"  * Overall Accuracy        : {overall_accuracy:.2f}%")
    print("-" * 75)
    
    # Generate Confusion Matrix
    print("Generating Confusion Matrix plot...")
    cm = confusion_matrix(true_labels, pred_labels, labels=classes)
    print("CONFUSION MATRIX (rows=True, cols=Predicted):")
    header = f"{'True \\ Pred':<11}" + "".join(f"{cls:<10}" for cls in classes)
    print(header)
    for idx, cls in enumerate(classes):
        print(f"{cls:<11}" + "".join(f"{cm[idx, j]:<10d}" for j in range(len(classes))))
    try:
        reports_dir = os.path.join(base_dir, "reports")
        os.makedirs(reports_dir, exist_ok=True)
        cm_path = os.path.join(reports_dir, "updated_emotion_confusion_matrix.png")
        
        disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=classes)
        fig, ax = plt.subplots(figsize=(8, 7))
        disp.plot(cmap=plt.cm.Purples, ax=ax, values_format='d')
        plt.title("Emotion Recognition on Updated Data - Confusion Matrix")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(cm_path, dpi=150)
        plt.close()
        print(f"  * Confusion Matrix plot saved: reports/updated_emotion_confusion_matrix.png")
    except Exception as e:
        print(f"  [WARNING] Could not save Confusion Matrix plot: {e}")
        
    # Print Classification Report
    print("-" * 75)
    print("CLASSIFICATION REPORT:")
    try:
        report = classification_report(true_labels, pred_labels, labels=classes, zero_division=0)
        print(report)
    except Exception as e:
        print(f"  Could not generate classification report: {e}")
    print("-" * 75)
    
if __name__ == "__main__":
    main()
