"""
Windows-compatible Fusion Model Training
Trains the fusion model that combines image and sensor predictions
"""

import os
import sys
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.image_model import ThermalImageModel
from models.sensor_model import SensorModel
from models.fusion_model import FusionModel


def main():
    print("\n" + "#"*60)
    print("FUSION MODEL TRAINING")
    print("#"*60 + "\n")
    
    # Load fusion dataset
    fusion_file = 'data/fusion_dataset.csv'
    print(f"Loading fusion dataset from {fusion_file}...")
    
    if not os.path.exists(fusion_file):
        print(f"[ERROR] Fusion dataset not found: {fusion_file}")
        print("\nRun: python generate_fusion_dataset.py")
        return
    
    fusion_data = pd.read_csv(fusion_file)
    print(f"[OK] Loaded {len(fusion_data)} samples")
    print(f"  Normal: {(fusion_data['label'] == 0).sum()}")
    print(f"  Fault: {(fusion_data['label'] == 1).sum()}")
    
    # Load individual models
    print("\n" + "="*60)
    print("Loading Pre-trained Models")
    print("="*60)
    
    # Load image model
    image_model_path = 'models/image_model.h5'
    if not os.path.exists(image_model_path):
        print(f"[WARNING] Image model not found: {image_model_path}")
        print("Training will use sensor predictions only")
        image_model = None
    else:
        image_model = ThermalImageModel()
        image_model.load_model(image_model_path)
        print(f"[OK] Image model loaded")
    
    # Load sensor model
    sensor_model_path = 'models/sensor_model.pkl'
    if not os.path.exists(sensor_model_path):
        print(f"[ERROR] Sensor model not found: {sensor_model_path}")
        print("Please train sensor model first: python train/train_sensor.py")
        return
    
    sensor_model = SensorModel()
    sensor_model.load_model()
    print(f"[OK] Sensor model loaded")
    
    # Generate predictions from individual models
    print("\n" + "="*60)
    print("Generating Predictions from Individual Models")
    print("="*60)
    
    image_probs = []
    sensor_probs = []
    
    print(f"\nProcessing {len(fusion_data)} samples...")
    
    for idx, row in fusion_data.iterrows():
        # Image prediction
        if image_model is not None:
            try:
                img_prob = image_model.predict_proba(row['image_path'])
                image_probs.append(img_prob)
            except Exception as e:
                print(f"Warning: Image prediction failed for {row['image_path']}: {e}")
                image_probs.append(0.5)  # Default to uncertain
        else:
            image_probs.append(0.5)  # No image model
        
        # Sensor prediction
        sensor_data = {
            'temperature': row['temperature'],
            'humidity': row['humidity'],
            'current': row['current'],
            'vibration': row['vibration']
        }
        sensor_prob = sensor_model.predict_proba(sensor_data)
        sensor_probs.append(sensor_prob)
        
        if (idx + 1) % 20 == 0:
            print(f"  Processed {idx + 1}/{len(fusion_data)} samples...")
    
    print(f"[OK] Generated all predictions")
    
    # Prepare fusion training data
    X_fusion = pd.DataFrame({
        'image_prob': image_probs,
        'sensor_prob': sensor_probs
    })
    y_fusion = fusion_data['label'].values
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X_fusion, y_fusion, test_size=0.2, random_state=42, stratify=y_fusion
    )
    
    print(f"\nTraining set: {len(X_train)} samples")
    print(f"Test set: {len(X_test)} samples")
    
    # Train fusion model
    print("\n" + "="*60)
    print("Training Fusion Model")
    print("="*60)
    
    fusion_model = FusionModel(fusion_method='logistic')
    
    print("\nTraining logistic regression fusion...")
    fusion_model.train(X_train, y_train)
    
    # Evaluate on test set
    print("\n" + "="*60)
    print("Evaluating Fusion Model")
    print("="*60)
    
    # Predictions
    y_pred = fusion_model.predict(X_test)
    y_pred_proba = fusion_model.predict_proba(X_test)
    
    # Accuracy
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\nTest Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
    
    # Classification report
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, 
                                target_names=['NORMAL', 'FAULT'],
                                digits=4))
    
    # Confusion matrix
    cm = confusion_matrix(y_test, y_pred)
    print("Confusion Matrix:")
    print(f"                Predicted")
    print(f"              NORMAL  FAULT")
    print(f"Actual NORMAL    {cm[0,0]:3d}    {cm[0,1]:3d}")
    print(f"       FAULT     {cm[1,0]:3d}    {cm[1,1]:3d}")
    
    # Compare with individual models
    print("\n" + "="*60)
    print("Model Comparison")
    print("="*60)
    
    # Image model accuracy
    if image_model is not None:
        image_pred = (np.array(image_probs)[X_test.index] > 0.5).astype(int)
        image_acc = accuracy_score(y_test, image_pred)
        print(f"Image Model Accuracy:  {image_acc:.4f} ({image_acc*100:.2f}%)")
    
    # Sensor model accuracy
    sensor_pred = (np.array(sensor_probs)[X_test.index] > 0.5).astype(int)
    sensor_acc = accuracy_score(y_test, sensor_pred)
    print(f"Sensor Model Accuracy: {sensor_acc:.4f} ({sensor_acc*100:.2f}%)")
    
    # Fusion accuracy
    print(f"Fusion Model Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
    
    if image_model is not None:
        improvement = accuracy - max(image_acc, sensor_acc)
        print(f"\nFusion Improvement: +{improvement:.4f} ({improvement*100:.2f}%)")
    
    # Save fusion model
    print("\n" + "="*60)
    print("Saving Fusion Model")
    print("="*60)
    
    fusion_model.save_model()
    print("[OK] Fusion model saved to: models/fusion_model.pkl")
    
    print("\n" + "="*60)
    print("FUSION TRAINING COMPLETE!")
    print("="*60)
    print("\nYou now have a complete dual-pipeline system:")
    print("  1. Sensor Model: models/sensor_model.pkl")
    if image_model is not None:
        print("  2. Image Model: models/image_model.h5")
    print("  3. Fusion Model: models/fusion_model.pkl")
    print("\nNext steps:")
    print("  - Test complete system: python test_sensor_predictions.py")
    print("  - Start API server: python api/app.py")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
