"""
Complete System Test Script
Tests all components of the ML system
"""

import os
import sys
import numpy as np
import pandas as pd
from pathlib import Path


def test_imports():
    """Test if all dependencies are installed"""
    print("\n" + "="*60)
    print("TEST 1: Checking Dependencies")
    print("="*60)
    
    required_packages = [
        'tensorflow',
        'sklearn',
        'numpy',
        'pandas',
        'fastapi',
        'uvicorn',
        'PIL',
        'joblib',
        'matplotlib',
        'seaborn'
    ]
    
    all_ok = True
    for package in required_packages:
        try:
            __import__(package)
            print(f"[OK] {package}")
        except ImportError:
            print(f"[FAIL] {package} - NOT INSTALLED")
            all_ok = False
    
    if all_ok:
        print("\n✓ All dependencies installed!")
    else:
        print("\n✗ Some dependencies missing. Run: pip install -r requirements.txt")
    
    return all_ok


def test_model_imports():
    """Test if all model modules can be imported"""
    print("\n" + "="*60)
    print("TEST 2: Checking Model Modules")
    print("="*60)
    
    all_ok = True
    
    try:
        from models.image_model import ThermalImageModel
        print("✓ ThermalImageModel")
    except Exception as e:
        print(f"✗ ThermalImageModel - {e}")
        all_ok = False
    
    try:
        from models.sensor_model import SensorModel
        print("✓ SensorModel")
    except Exception as e:
        print(f"✗ SensorModel - {e}")
        all_ok = False
    
    try:
        from models.fusion_model import FusionModel
        print("✓ FusionModel")
    except Exception as e:
        print(f"✗ FusionModel - {e}")
        all_ok = False
    
    if all_ok:
        print("\n✓ All model modules OK!")
    
    return all_ok


def test_sensor_model():
    """Test sensor model training and prediction"""
    print("\n" + "="*60)
    print("TEST 3: Sensor Model Functionality")
    print("="*60)
    
    try:
        from models.sensor_model import SensorModel
        
        # Create model
        model = SensorModel()
        model.build_model()
        print("✓ Model built")
        
        # Create sample data
        np.random.seed(42)
        X = pd.DataFrame({
            'temperature': np.random.uniform(20, 90, 100),
            'humidity': np.random.uniform(30, 80, 100),
            'current': np.random.uniform(3, 15, 100),
            'vibration': np.random.randint(0, 2, 100)
        })
        y = np.random.randint(0, 2, 100)
        
        # Train
        history = model.train(X, y, validation_split=0.2)
        print(f"✓ Training complete - Accuracy: {history['train_accuracy']:.4f}")
        
        # Predict
        test_data = {
            'temperature': 85.0,
            'humidity': 45.0,
            'current': 12.0,
            'vibration': 1
        }
        prob = model.predict_proba(test_data)
        print(f"✓ Prediction works - Fault probability: {prob:.4f}")
        
        return True
        
    except Exception as e:
        print(f"✗ Sensor model test failed: {e}")
        return False


def test_image_model():
    """Test image model structure"""
    print("\n" + "="*60)
    print("TEST 4: Image Model Structure")
    print("="*60)
    
    try:
        from models.image_model import ThermalImageModel
        
        # Create model
        model = ThermalImageModel()
        model.build_model(use_pretrained=False)  # Use custom CNN to avoid download
        print("✓ Model built")
        
        # Check model structure
        if model.model is not None:
            print(f"✓ Model has {len(model.model.layers)} layers")
            print(f"✓ Input shape: {model.model.input_shape}")
            print(f"✓ Output shape: {model.model.output_shape}")
        
        return True
        
    except Exception as e:
        print(f"✗ Image model test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_fusion_model():
    """Test fusion model"""
    print("\n" + "="*60)
    print("TEST 5: Fusion Model Functionality")
    print("="*60)
    
    try:
        from models.fusion_model import FusionModel
        
        # Test weighted fusion
        fusion = FusionModel(fusion_type='weighted')
        fusion.weights = np.array([0.6, 0.4])
        
        # Test prediction
        label, conf, prob = fusion.predict(0.75, 0.82)
        print(f"✓ Weighted fusion works")
        print(f"  Input: image=0.75, sensor=0.82")
        print(f"  Output: label={label}, confidence={conf:.4f}")
        
        # Test logistic fusion with training
        fusion_lr = FusionModel(fusion_type='logistic')
        fusion_lr.build_model()
        
        # Sample training data
        image_probs = np.random.rand(100)
        sensor_probs = np.random.rand(100)
        labels = np.random.randint(0, 2, 100)
        
        fusion_lr.train(image_probs, sensor_probs, labels)
        print("✓ Logistic fusion training works")
        
        return True
        
    except Exception as e:
        print(f"✗ Fusion model test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_api_imports():
    """Test if API can be imported"""
    print("\n" + "="*60)
    print("TEST 6: API Module")
    print("="*60)
    
    try:
        from api.app import app
        print("✓ FastAPI app imported")
        
        # Check endpoints
        routes = [route.path for route in app.routes]
        print(f"✓ API has {len(routes)} endpoints")
        for route in routes[:5]:  # Show first 5
            print(f"  - {route}")
        
        return True
        
    except Exception as e:
        print(f"✗ API import failed: {e}")
        return False


def test_directory_structure():
    """Check if all required directories exist"""
    print("\n" + "="*60)
    print("TEST 7: Directory Structure")
    print("="*60)
    
    required_dirs = [
        'data',
        'data/images',
        'data/uploads',
        'models',
        'train',
        'inference',
        'api'
    ]
    
    all_ok = True
    for dir_path in required_dirs:
        if os.path.exists(dir_path):
            print(f"✓ {dir_path}/")
        else:
            print(f"✗ {dir_path}/ - Creating...")
            os.makedirs(dir_path, exist_ok=True)
    
    print("\n✓ Directory structure OK!")
    return True


def generate_sample_data():
    """Generate sample data for quick testing"""
    print("\n" + "="*60)
    print("BONUS: Generating Sample Data")
    print("="*60)
    
    try:
        from utils import create_sample_dataset
        
        df = create_sample_dataset()
        df.to_csv('data/sensors.csv', index=False)
        print(f"✓ Created data/sensors.csv with {len(df)} samples")
        
        # Show sample
        print("\nSample data:")
        print(df.head())
        
        return True
        
    except Exception as e:
        print(f"✗ Sample data generation failed: {e}")
        return False


def run_all_tests():
    """Run all tests"""
    print("\n" + "#"*60)
    print("SMART CABLE HEALTH MONITOR - SYSTEM TEST")
    print("#"*60)
    
    results = {}
    
    # Run tests
    results['dependencies'] = test_imports()
    results['model_imports'] = test_model_imports()
    results['directory_structure'] = test_directory_structure()
    results['sensor_model'] = test_sensor_model()
    results['image_model'] = test_image_model()
    results['fusion_model'] = test_fusion_model()
    results['api'] = test_api_imports()
    results['sample_data'] = generate_sample_data()
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name:20} {status}")
    
    print("="*60)
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! System is ready to use.")
        print("\nNext steps:")
        print("1. Add thermal images to data/images/normal/ and data/images/fault/")
        print("2. Run: python train/train_sensor.py")
        print("3. Run: python train/train_image.py")
        print("4. Run: python api/app.py")
    else:
        print("\n⚠ Some tests failed. Please check the errors above.")
    
    print("="*60)


if __name__ == "__main__":
    run_all_tests()
