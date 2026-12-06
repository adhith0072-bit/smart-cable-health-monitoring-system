"""
Fusion Model - Combines Image and Sensor Predictions
Input: image_prob (0-1), sensor_prob (0-1)
Output: Final binary classification (NORMAL/FAULT) with confidence
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier
import joblib


class FusionModel:
    """Fusion layer combining thermal image and sensor model predictions"""
    
    def __init__(self, fusion_type='logistic'):
        """
        Initialize fusion model
        
        Args:
            fusion_type: Type of fusion ('logistic', 'weighted', 'gradient_boost')
        """
        self.fusion_type = fusion_type
        self.model = None
        self.weights = None  # For weighted fusion
        self.threshold = 0.5  # Decision threshold
        
    def build_model(self):
        """Build fusion classifier"""
        if self.fusion_type == 'logistic':
            self.model = LogisticRegression(random_state=42)
        elif self.fusion_type == 'gradient_boost':
            self.model = GradientBoostingClassifier(
                n_estimators=50,
                max_depth=3,
                random_state=42
            )
        elif self.fusion_type == 'weighted':
            # Weighted average doesn't need a model
            # Default weights: equal importance
            self.weights = np.array([0.5, 0.5])  # [image_weight, sensor_weight]
        else:
            raise ValueError(f"Unknown fusion type: {self.fusion_type}")
        
        return self.model
    
    def train(self, image_probs, sensor_probs, labels, image_weight=0.5):
        """
        Train fusion model on combined predictions
        
        Args:
            image_probs: Array of image model predictions (0-1)
            sensor_probs: Array of sensor model predictions (0-1)
            labels: True labels (0=NORMAL, 1=FAULT)
            image_weight: Weight for image model in weighted fusion (0-1)
        
        Returns:
            Training accuracy
        """
        # Prepare fusion input
        X_fusion = np.column_stack([image_probs, sensor_probs])
        
        if self.fusion_type == 'weighted':
            # Set custom weights
            self.weights = np.array([image_weight, 1 - image_weight])
            
            # Calculate weighted predictions
            weighted_probs = np.dot(X_fusion, self.weights)
            predictions = (weighted_probs > self.threshold).astype(int)
            
            # Calculate accuracy
            accuracy = np.mean(predictions == labels)
            print(f"✓ Weighted fusion configured with weights: image={image_weight:.2f}, sensor={1-image_weight:.2f}")
            print(f"  - Accuracy: {accuracy:.4f}")
            
            return accuracy
        else:
            # Train ML-based fusion
            if self.model is None:
                self.build_model()
            
            print(f"Training {self.fusion_type} fusion model...")
            self.model.fit(X_fusion, labels)
            
            accuracy = self.model.score(X_fusion, labels)
            print(f"✓ Fusion model trained")
            print(f"  - Training accuracy: {accuracy:.4f}")
            
            return accuracy
    
    def predict(self, image_prob, sensor_prob, return_confidence=True):
        """
        Predict final fault status from both model outputs
        
        Args:
            image_prob: Image model probability (0-1)
            sensor_prob: Sensor model probability (0-1)
            return_confidence: Whether to return confidence score
        
        Returns:
            If return_confidence=True: (label, confidence)
            If return_confidence=False: label only
            label: 0=NORMAL, 1=FAULT
        """
        # Prepare input
        X = np.array([[image_prob, sensor_prob]])
        
        if self.fusion_type == 'weighted':
            # Weighted average
            final_prob = np.dot(X, self.weights)[0]
            label = 1 if final_prob > self.threshold else 0
            confidence = final_prob if label == 1 else (1 - final_prob)
        else:
            # ML-based fusion
            if self.model is None:
                raise ValueError("Model not trained or loaded. Call train() or load_model() first.")
            
            label = int(self.model.predict(X)[0])
            probs = self.model.predict_proba(X)[0]
            final_prob = probs[1]  # Probability of FAULT
            confidence = probs[label]
        
        if return_confidence:
            return label, float(confidence), float(final_prob)
        else:
            return label
    
    def apply_rule_based_override(self, image_prob, sensor_prob, sensor_data):
        """
        Apply rule-based logic to override ML predictions
        
        Args:
            image_prob: Image model probability
            sensor_prob: Sensor model probability
            sensor_data: Dict with sensor readings
        
        Returns:
            (label, confidence, final_prob, is_overridden)
        """
        # Get base prediction
        label, confidence, final_prob = self.predict(image_prob, sensor_prob)
        is_overridden = False
        
        # Rule 1: High current + vibration = FAULT
        if sensor_data['current'] > 10.0 and sensor_data['vibration'] == 1:
            label = 1  # Force FAULT
            confidence = 0.95
            is_overridden = True
        
        # Rule 2: Very high temperature = FAULT
        if sensor_data['temperature'] > 80.0:
            label = 1  # Force FAULT
            confidence = 0.90
            is_overridden = True
        
        # Rule 3: Both models strongly agree on NORMAL
        if image_prob < 0.2 and sensor_prob < 0.2:
            label = 0  # Force NORMAL
            confidence = max(1 - image_prob, 1 - sensor_prob)
            is_overridden = True
        
        # Rule 4: Both models strongly agree on FAULT
        if image_prob > 0.8 and sensor_prob > 0.8:
            label = 1  # Force FAULT
            confidence = min(image_prob, sensor_prob)
            is_overridden = True
        
        return label, confidence, final_prob, is_overridden
    
    def save_model(self, filepath='models/fusion_model.pkl'):
        """Save trained fusion model"""
        if self.fusion_type == 'weighted':
            # Save weights and threshold
            state = {
                'fusion_type': self.fusion_type,
                'weights': self.weights,
                'threshold': self.threshold
            }
            joblib.dump(state, filepath)
        else:
            if self.model is None:
                raise ValueError("No model to save. Train the model first.")
            
            state = {
                'fusion_type': self.fusion_type,
                'model': self.model,
                'threshold': self.threshold
            }
            joblib.dump(state, filepath)
        
        print(f"✓ Fusion model saved to {filepath}")
    
    def load_model(self, filepath='models/fusion_model.pkl'):
        """Load pre-trained fusion model"""
        state = joblib.load(filepath)
        
        self.fusion_type = state['fusion_type']
        self.threshold = state['threshold']
        
        if self.fusion_type == 'weighted':
            self.weights = state['weights']
        else:
            self.model = state['model']
        
        print(f"✓ Fusion model loaded from {filepath}")
        print(f"  - Type: {self.fusion_type}")
        
        return self
    
    def set_threshold(self, threshold):
        """Set custom decision threshold (default: 0.5)"""
        self.threshold = threshold
        print(f"Decision threshold set to {threshold}")
    
    def evaluate_agreement(self, image_prob, sensor_prob):
        """
        Evaluate agreement between image and sensor models
        
        Returns:
            Agreement metric (0-1, higher = more agreement)
        """
        agreement = 1 - abs(image_prob - sensor_prob)
        return agreement


if __name__ == "__main__":
    # Example usage
    print("Building Fusion Model...")
    
    # Test different fusion types
    for fusion_type in ['weighted', 'logistic']:
        print(f"\n{'='*50}")
        print(f"Testing {fusion_type.upper()} fusion")
        print(f"{'='*50}")
        
        fusion = FusionModel(fusion_type=fusion_type)
        
        # Example predictions
        image_prob = 0.75
        sensor_prob = 0.82
        
        if fusion_type == 'weighted':
            fusion.weights = np.array([0.6, 0.4])  # 60% image, 40% sensor
            label, conf, prob = fusion.predict(image_prob, sensor_prob)
            print(f"\nInput: image={image_prob:.2f}, sensor={sensor_prob:.2f}")
            print(f"Output: label={label}, confidence={conf:.2f}, prob={prob:.2f}")
