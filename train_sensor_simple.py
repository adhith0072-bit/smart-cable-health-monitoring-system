"""
Simple wrapper for sensor model training with Windows compatibility
"""
import sys
import os

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.sensor_model import SensorModel
import pandas as pd
from sklearn.model_selection import train_test_split

print("\n" + "="*60)
print("SENSOR DATA MODEL TRAINING")
print("="*60 + "\n")

# Load data
print("Loading data from data/sensors.csv...")
data = pd.read_csv('data/sensors.csv')

print(f"[OK] Data loaded: {len(data)} samples")
print(f"\nDataset info:")
print(f"  - Features: temperature, humidity, current, vibration")
print(f"  - Target: label (0=NORMAL, 1=FAULT)")
print(f"\nClass distribution:")
print(data['label'].value_counts())

# Prepare data
features = ['temperature', 'humidity', 'current', 'vibration']
X = data[features]
y = data['label']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"\n" + "="*60)
print("Data Split Complete")
print("="*60)
print(f"Training samples: {len(X_train)}")
print(f"Test samples: {len(X_test)}")
print("="*60 + "\n")

# Build and train model
print("Building Random Forest model...")
model = SensorModel()
model.build_model(model_type='random_forest')

print("\nTraining model...")
history = model.train(X_train, y_train, validation_split=0.2)

print(f"\n[OK] Training completed!")
print(f"  - Training accuracy: {history['train_accuracy']:.4f}")
print(f"  - Validation accuracy: {history['val_accuracy']:.4f}")

# Save model
print("\nSaving model...")
model.save_model()

# Test prediction
print("\n" + "="*60)
print("Testing Prediction")
print("="*60)

test_data = {
    'temperature': 85.3,
    'humidity': 45.2,
    'current': 12.5,
    'vibration': 1
}

print(f"\nTest input: {test_data}")
prob = model.predict_proba(test_data)
label = model.predict(test_data)

print(f"\nPrediction results:")
print(f"  - Fault probability: {prob:.4f}")
print(f"  - Predicted label: {label} ({'FAULT' if label == 1 else 'NORMAL'})")

print("\n" + "="*60)
print("TRAINING COMPLETE!")
print("="*60)
print("\nSaved files:")
print("  - models/sensor_model.pkl")
print("  - models/sensor_scaler.pkl")
print("\nYou can now use this model for predictions!")
print("="*60 + "\n")
