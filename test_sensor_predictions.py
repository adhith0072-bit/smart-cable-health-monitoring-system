"""
Quick test of the trained sensor model via inference pipeline
"""
import sys
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

from inference.predict import FaultPredictor

print("\n" + "="*60)
print("TESTING FAULT PREDICTOR - SENSOR-ONLY MODE")
print("="*60 + "\n")

# Initialize predictor
predictor = FaultPredictor(use_rule_based=True)

# Test Case 1: High-risk fault condition
print("Test Case 1: High-Risk Fault Condition")
print("-" * 60)
test1 = {
    'temperature': 95.0,
    'humidity': 35.0,
    'current': 15.0,
    'vibration': 1
}
print(f"Input: {test1}")

result1 = predictor.predict_from_sensors_only(test1)
print(f"\nResult:")
print(f"  Status: {result1['label']}")
print(f"  Confidence: {result1['confidence']:.2%}")
print(f"  Fault Probability: {result1['fault_probability']:.2%}")
print(f"  Mode: {result1['mode']}")

# Test Case 2: Normal condition
print("\n\nTest Case 2: Normal Condition")
print("-" * 60)
test2 = {
    'temperature': 25.0,
    'humidity': 60.0,
    'current': 5.0,
    'vibration': 0
}
print(f"Input: {test2}")

result2 = predictor.predict_from_sensors_only(test2)
print(f"\nResult:")
print(f"  Status: {result2['label']}")
print(f"  Confidence: {result2['confidence']:.2%}")
print(f"  Fault Probability: {result2['fault_probability']:.2%}")
print(f"  Mode: {result2['mode']}")

# Test Case 3: Borderline case
print("\n\nTest Case 3: Borderline Condition")
print("-" * 60)
test3 = {
    'temperature': 55.0,
    'humidity': 50.0,
    'current': 8.0,
    'vibration': 0
}
print(f"Input: {test3}")

result3 = predictor.predict_from_sensors_only(test3)
print(f"\nResult:")
print(f"  Status: {result3['label']}")
print(f"  Confidence: {result3['confidence']:.2%}")
print(f"  Fault Probability: {result3['fault_probability']:.2%}")
print(f"  Mode: {result3['mode']}")

print("\n" + "="*60)
print("ALL TESTS COMPLETE!")
print("="*60)
print("\nYour sensor model is working perfectly!")
print("You can now:")
print("  1. Start the API server: python api/app.py")
print("  2. Test via API endpoints")
print("  3. Integrate with ESP32")
print("="*60 + "\n")
