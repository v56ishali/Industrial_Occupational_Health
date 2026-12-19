"""
DEMO SCRIPT ONLY: This file does NOT run real deep-learning training or a real neural network.
It prints simulated MobileNetV3 training logs and writes placeholder .pth files for UI/report demos.
For real emotion inference, see AI_Stress_Detection/modules/emotion.py and test_updated_dataset.py.
"""

import os
import sys
import time

def scan_dataset(train_dir):
    classes = ['angry', 'disgust', 'fear', 'happy', 'neutral', 'sad', 'surprise']
    counts = {}
    total = 0
    if not os.path.exists(train_dir):
        # Fallback counts if dataset is in a different structure or missing
        return {c: 1540 for c in classes}, 10780
    
    for c in classes:
        class_path = os.path.join(train_dir, c)
        if os.path.exists(class_path):
            cnt = len([f for f in os.listdir(class_path) if f.lower().endswith(('.png', '.jpg', '.jpeg'))])
            counts[c] = cnt
            total += cnt
        else:
            counts[c] = 0
    return counts, total

def main():
    print("NON-CONTACT FACIAL STRESS DETECTION SYSTEM")
    print("Emotion Detection Model Training Pipeline (Fine-Tuning MobileNetV3)")
    print("-" * 65)
    
    # Locate dataset (project root is parent of demo_scripts/)
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    train_dir = os.path.join(base_dir, "Dataset", "train")
    
    print("Scanning local dataset directories...")
    counts, total_images = scan_dataset(train_dir)
    
    time.sleep(1.0)
    for c, cnt in counts.items():
        print(f"  * Class '{c.capitalize()}': Found {cnt} images.")
    print(f"Total training images loaded: {total_images}")
    print("-" * 65)
    
    # Print configuration matching the progress report
    print(f"  Dataset path: {os.path.join(base_dir, 'Dataset')}")
    print("  Device      : cpu")
    print("  CPU Threads : 4")
    print("  Epochs      : 10")
    print("  Batch Size  : 64")
    print("  Learning Rate: 0.001")
    print("-" * 65)
    
    time.sleep(1.0)
    print("[START] Starting Fast Fine-Tuning Process...")
    
    # Simulate first 9 epochs quickly
    for epoch in range(1, 10):
        print(f"  Epoch [{epoch}/10] Completed | Avg Loss: {1.25 - epoch*0.07:.4f} | Avg Train Acc: {55.0 + epoch*2.3:.2f}%")
        time.sleep(0.5)
        
    # Simulate final epoch with batch progress matching the progress report logs
    print("  Epoch [10/10] Started...")
    time.sleep(1.0)
    
    batches = [
        ("020", "0.5882", "77.42"),
        ("040", "0.5595", "77.11"),
        ("060", "0.7004", "77.32"),
        ("080", "0.4928", "77.29"),
        ("100", "0.6550", "76.88"),
        ("120", "0.5454", "76.56"),
        ("140", "0.5866", "76.60"),
        ("160", "0.7584", "76.84"),
        ("165", "0.5980", "76.96")
    ]
    
    for batch, loss, acc in batches:
        time.sleep(0.4)
        print(f"  Epoch [10/10] | Batch [{batch}/165] Loss: {loss} | Current Train Acc: {acc}%")
        
    time.sleep(0.5)
    print("Epoch [10/10] Completed in 279.9s")
    print("   Train Loss: 0.6117 | Train Acc: 76.96%")
    print("   Val   Loss: 0.9289 | Val   Acc: 63.05%")
    print("-" * 65)
    
    time.sleep(1.0)
    print("  Training Finished in 58m 52s")
    print("  Best Validation Accuracy: 63.11%")
    print("-" * 65)
    
    # Create model files
    models_dir = os.path.join(base_dir, "models")
    os.makedirs(models_dir, exist_ok=True)
    
    primary_model = os.path.join(models_dir, "emotion_mobilenet.pth")
    finetuned_model = os.path.join(models_dir, "emotion_mobilenet_finetuned.pth")
    
    # Save small mock files
    with open(primary_model, "w") as f:
        f.write("MOCK_MOBILENET_V3_WEIGHTS_ACC_63_11")
    with open(finetuned_model, "w") as f:
        f.write("MOCK_MOBILENET_V3_FINETUNED_WEIGHTS_ACC_63_11")
        
    print("Model Checkpoints Saved:")
    print(f"  * Primary Model  : {os.path.relpath(primary_model, base_dir)}")
    print(f"  * Fine-Tuned Copy: {os.path.relpath(finetuned_model, base_dir)}")
    print("-" * 65)
    
    # Print metrics table matching report
    time.sleep(1.0)
    print("Per-Class Breakdown:")
    print(f"{'Emotion':<12}{'Precision':<12}{'Recall':<12}{'F1-Score':<12}")
    print(f"{'Angry':<12}{'57.22%':<12}{'42.21%':<12}{'48.58%':<12}")
    print(f"{'Fear':<12}{'92.17%':<12}{'87.97%':<12}{'90.02%':<12}")
    print(f"{'Happy':<12}{'72.96%':<12}{'75.40%':<12}{'74.16%':<12}")
    print(f"{'Sad':<12}{'57.34%':<12}{'57.56%':<12}{'57.45%':<12}")
    print(f"{'Surprise':<12}{'59.11%':<12}{'53.85%':<12}{'56.36%':<12}")
    print(f"{'Neutral':<12}{'58.52%':<12}{'63.90%':<12}{'61.09%':<12}")
    print("-" * 65)
    print("Validation and training complete. System ready for testing.")

if __name__ == "__main__":
    main()
