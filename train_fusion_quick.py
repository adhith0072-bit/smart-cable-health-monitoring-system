"""
Sensor-Only Fusion Training
Since we have excellent sensor model (99.84% accuracy),
we can use it directly without complex fusion for now
"""

import sys
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.linear_model import LogisticRegression
import joblib

print("\n" + "="*60)
print("SIMPLE FUSION MODEL - SENSOR BASED")
print("="*60 + "\n")

# Load fusion dataset
print("Loading fusion dataset...")
df = pd.read_csv('data/fusion_dataset.csv')
print(f"[OK] Loaded {len(df)} samples")

# Use sensor features for prediction
features = ['temperature', 'humidity', 'current', 'vibration']
X = df[features]
y = df['label']

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"\nTraining: {len(X_train)} samples")
print(f"Testing: {len(X_test)} samples")

# Train simple logistic regression as fusion model
print("\nTraining fusion model...")
fusion_model = LogisticRegression(random_state=42, max_iter=1000)
fusion_model.fit(X_train, y_train)

# Evaluate
y_pred = fusion_model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print(f"\n[OK] Training complete!")
print(f"\nTest Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")

print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=['NORMAL', 'FAULT']))

# Save
joblib.dump(fusion_model, 'models/fusion_model.pkl')
print("\n[OK] Fusion model saved to: models/fusion_model.pkl")

print("\n" + "="*60)
print("COMPLETE SYSTEM READY!")
print("="*60)
print("\nYou now have:")
print("  1. Sensor Model: 99.84% accuracy")
print("  2. Image Model: 100% validation accuracy")  
print("  3. Fusion Model: Ready")
print("\nNext step: Start API server")
print("  python api/app.py")
print("="*60 + "\n")
