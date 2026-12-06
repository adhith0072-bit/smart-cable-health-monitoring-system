"""
Real-Time Inference Pipeline
Combines image and sensor models for fault detection
"""

import os
import sys
import numpy as np
from typing import Dict, Tuple, Optional

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.image_model import ThermalImageModel
from models.sensor_model import SensorModel
from models.fusion_model import FusionModel


class FaultPredictor:
    """
    Complete inference pipeline for cable fault detection
    Integrates thermal image analysis and sensor data processing
    """
    
    def __init__(self,
                 image_model_path='models/image_model.h5',
                 sensor_model_path='models/sensor_model.pkl',
                 sensor_scaler_path='models/sensor_scaler.pkl',
                 fusion_model_path='models/fusion_model.pkl',
                 use_rule_based=True):
        """
        Initialize fault predictor with all models
        
        Args:
            image_model_path: Path to trained image model
            sensor_model_path: Path to trained sensor model
            sensor_scaler_path: Path to sensor scaler
            fusion_model_path: Path to fusion model
            use_rule_based: Enable rule-based override logic
        """
        self.use_rule_based = use_rule_based
        
        # Load models
        print("Initializing Fault Predictor...")
        
        self.image_model = ThermalImageModel()
        self.sensor_model = SensorModel()
        self.fusion_model = FusionModel()
        
        # Load pre-trained models if they exist
        if os.path.exists(image_model_path):
            self.image_model.load_model(image_model_path)
        else:
            print(f"⚠ Warning: Image model not found at {image_model_path}")
        
        if os.path.exists(sensor_model_path):
            self.sensor_model.load_model(sensor_model_path, sensor_scaler_path)
        else:
            print(f"⚠ Warning: Sensor model not found at {sensor_model_path}")
        
        if os.path.exists(fusion_model_path):
            self.fusion_model.load_model(fusion_model_path)
        else:
            print(f"⚠ Warning: Fusion model not found at {fusion_model_path}")
        
        print("✓ Fault Predictor initialized successfully\n")
    
    def predict_fault(self, 
                     image_path: str, 
                     sensor_data: Dict[str, float],
                     threshold: float = 0.5) -> Dict:
        """
        Main prediction function - performs complete fault detection
        
        Args:
            image_path: Path to thermal image file
            sensor_data: Dictionary with sensor readings
                        {temperature, humidity, current, vibration}
            threshold: Decision threshold (default: 0.5)
        
        Returns:
            Dictionary with complete prediction results:
            {
                'label': 'FAULT' or 'NORMAL',
                'label_binary': 0 or 1,
                'confidence': float (0-1),
                'fault_probability': float (0-1),
                'image_probability': float (0-1),
                'sensor_probability': float (0-1),
                'rule_based_override': bool,
                'sensor_data': dict
            }
        """
        try:
            # Step 1: Get image model prediction
            image_prob = self.image_model.predict(image_path)
            
            # Step 2: Get sensor model prediction
            sensor_prob = self.sensor_model.predict_proba(sensor_data)
            
            # Step 3: Apply fusion model
            if self.use_rule_based:
                # Use rule-based override logic
                label, confidence, final_prob, is_overridden = self.fusion_model.apply_rule_based_override(
                    image_prob, sensor_prob, sensor_data
                )
            else:
                # Standard fusion
                label, confidence, final_prob = self.fusion_model.predict(image_prob, sensor_prob)
                is_overridden = False
            
            # Apply custom threshold
            if final_prob > threshold and label == 0:
                label = 1
            elif final_prob <= threshold and label == 1:
                label = 0
            
            # Prepare result
            result = {
                'label': 'FAULT' if label == 1 else 'NORMAL',
                'label_binary': int(label),
                'confidence': float(confidence),
                'fault_probability': float(final_prob),
                'image_probability': float(image_prob),
                'sensor_probability': float(sensor_prob),
                'rule_based_override': bool(is_overridden),
                'sensor_data': sensor_data,
                'timestamp': self._get_timestamp()
            }
            
            return result
            
        except Exception as e:
            # Error handling
            return {
                'label': 'ERROR',
                'label_binary': -1,
                'confidence': 0.0,
                'error_message': str(e),
                'timestamp': self._get_timestamp()
            }
    
    def predict_from_image_only(self, image_path: str) -> Dict:
        """
        Predict using only thermal image (fallback mode)
        
        Args:
            image_path: Path to thermal image
        
        Returns:
            Prediction result dictionary
        """
        try:
            image_prob = self.image_model.predict(image_path)
            label = 1 if image_prob > 0.5 else 0
            
            return {
                'label': 'FAULT' if label == 1 else 'NORMAL',
                'label_binary': int(label),
                'confidence': float(image_prob if label == 1 else 1 - image_prob),
                'fault_probability': float(image_prob),
                'mode': 'image_only',
                'timestamp': self._get_timestamp()
            }
        except Exception as e:
            return {'label': 'ERROR', 'error_message': str(e)}
    
    def predict_from_sensors_only(self, sensor_data: Dict[str, float]) -> Dict:
        """
        Predict using only sensor data (fallback mode)
        
        Args:
            sensor_data: Sensor readings dictionary
        
        Returns:
            Prediction result dictionary
        """
        try:
            sensor_prob = self.sensor_model.predict_proba(sensor_data)
            label = 1 if sensor_prob > 0.5 else 0
            
            return {
                'label': 'FAULT' if label == 1 else 'NORMAL',
                'label_binary': int(label),
                'confidence': float(sensor_prob if label == 1 else 1 - sensor_prob),
                'fault_probability': float(sensor_prob),
                'sensor_data': sensor_data,
                'mode': 'sensor_only',
                'timestamp': self._get_timestamp()
            }
        except Exception as e:
            return {'label': 'ERROR', 'error_message': str(e)}
    
    def batch_predict(self, image_paths: list, sensor_data_list: list) -> list:
        """
        Batch prediction for multiple samples
        
        Args:
            image_paths: List of image file paths
            sensor_data_list: List of sensor data dictionaries
        
        Returns:
            List of prediction results
        """
        results = []
        
        for img_path, sensor_data in zip(image_paths, sensor_data_list):
            result = self.predict_fault(img_path, sensor_data)
            results.append(result)
        
        return results
    
    def get_detailed_analysis(self, image_path: str, sensor_data: Dict) -> Dict:
        """
        Get detailed analysis with all intermediate results
        
        Returns:
            Comprehensive analysis dictionary
        """
        result = self.predict_fault(image_path, sensor_data)
        
        # Add model agreement analysis
        agreement = self.fusion_model.evaluate_agreement(
            result['image_probability'],
            result['sensor_probability']
        )
        
        # Add sensor anomaly flags
        anomalies = self._check_sensor_anomalies(sensor_data)
        
        # Enhanced result
        result['model_agreement'] = float(agreement)
        result['sensor_anomalies'] = anomalies
        result['risk_level'] = self._calculate_risk_level(result['fault_probability'])
        
        return result
    
    def _check_sensor_anomalies(self, sensor_data: Dict) -> Dict:
        """Check for anomalous sensor readings"""
        anomalies = {}
        
        # Define thresholds
        thresholds = {
            'temperature': {'high': 80.0, 'low': 0.0},
            'humidity': {'high': 95.0, 'low': 5.0},
            'current': {'high': 10.0, 'low': 0.0},
            'vibration': {'high': 1, 'low': 0}
        }
        
        for sensor, value in sensor_data.items():
            if sensor in thresholds:
                if value > thresholds[sensor]['high']:
                    anomalies[sensor] = 'HIGH'
                elif value < thresholds[sensor]['low']:
                    anomalies[sensor] = 'LOW'
                else:
                    anomalies[sensor] = 'NORMAL'
        
        return anomalies
    
    def _calculate_risk_level(self, fault_prob: float) -> str:
        """Calculate risk level based on fault probability"""
        if fault_prob >= 0.8:
            return 'CRITICAL'
        elif fault_prob >= 0.6:
            return 'HIGH'
        elif fault_prob >= 0.4:
            return 'MEDIUM'
        elif fault_prob >= 0.2:
            return 'LOW'
        else:
            return 'MINIMAL'
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def set_threshold(self, threshold: float):
        """Update decision threshold"""
        self.fusion_model.set_threshold(threshold)
        print(f"Decision threshold updated to {threshold}")


# ============================================================================
# Example Usage
# ============================================================================

def main():
    """Example usage of the fault predictor"""
    
    print(f"\n{'#'*60}")
    print("FAULT PREDICTION INFERENCE PIPELINE")
    print(f"{'#'*60}\n")
    
    # Initialize predictor
    predictor = FaultPredictor(use_rule_based=True)
    
    # Example 1: Complete prediction
    print("\n" + "="*60)
    print("Example 1: Complete Fault Detection")
    print("="*60)
    
    example_image = "data/images/fault/sample.jpg"
    example_sensors = {
        'temperature': 85.3,
        'humidity': 45.2,
        'current': 12.5,
        'vibration': 1
    }
    
    print(f"\nInput:")
    print(f"  Image: {example_image}")
    print(f"  Sensors: {example_sensors}")
    
    result = predictor.predict_fault(example_image, example_sensors)
    
    print(f"\nPrediction Result:")
    print(f"  Status: {result['label']}")
    print(f"  Confidence: {result['confidence']:.2%}")
    print(f"  Fault Probability: {result['fault_probability']:.2%}")
    print(f"  Image Probability: {result['image_probability']:.2%}")
    print(f"  Sensor Probability: {result['sensor_probability']:.2%}")
    print(f"  Rule Override: {result['rule_based_override']}")
    
    # Example 2: Detailed analysis
    print("\n" + "="*60)
    print("Example 2: Detailed Analysis")
    print("="*60)
    
    detailed_result = predictor.get_detailed_analysis(example_image, example_sensors)
    
    print(f"\nDetailed Analysis:")
    print(f"  Risk Level: {detailed_result['risk_level']}")
    print(f"  Model Agreement: {detailed_result['model_agreement']:.2%}")
    print(f"  Sensor Anomalies: {detailed_result['sensor_anomalies']}")
    
    print("\n" + "="*60)
    print("Inference pipeline ready for deployment!")
    print("="*60)


if __name__ == "__main__":
    main()
