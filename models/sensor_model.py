"""
Sensor Data ML Model for Cable Fault Detection
Input: temperature, humidity, current, vibration (4 features)
Output: Binary classification (NORMAL/FAULT) with probability
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import joblib


class SensorModel:
    """Machine learning model for sensor-based fault detection"""
    
    def __init__(self):
        """Initialize sensor model with scaler and classifier"""
        self.scaler = StandardScaler()
        self.model = None
        self.feature_names = ['temperature', 'humidity', 'current', 'vibration']
    
    def build_model(self, model_type='random_forest'):
        """
        Build classifier for sensor data
        
        Args:
            model_type: Type of model ('random_forest' or 'mlp')
        
        Returns:
            Initialized classifier
        """
        if model_type == 'random_forest':
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1
            )
        elif model_type == 'mlp':
            from sklearn.neural_network import MLPClassifier
            self.model = MLPClassifier(
                hidden_layer_sizes=(64, 32, 16),
                activation='relu',
                solver='adam',
                max_iter=500,
                random_state=42
            )
        else:
            raise ValueError(f"Unknown model type: {model_type}")
        
        return self.model
    
    def preprocess_data(self, data, fit_scaler=False):
        """
        Preprocess sensor data with normalization
        
        Args:
            data: DataFrame or dict with sensor readings
            fit_scaler: Whether to fit the scaler (True for training data only)
        
        Returns:
            Normalized numpy array
        """
        # Convert dict to DataFrame if needed
        if isinstance(data, dict):
            data = pd.DataFrame([data])
        
        # Ensure correct feature order
        data = data[self.feature_names]
        
        # Scale features
        if fit_scaler:
            scaled_data = self.scaler.fit_transform(data)
        else:
            scaled_data = self.scaler.transform(data)
        
        return scaled_data
    
    def train(self, X, y, validation_split=0.2):
        """
        Train the sensor model
        
        Args:
            X: Feature matrix (DataFrame or numpy array)
            y: Target labels (0=NORMAL, 1=FAULT)
            validation_split: Fraction of data for validation
        
        Returns:
            Training history with metrics
        """
        if self.model is None:
            self.build_model()
        
        # Convert to DataFrame if needed
        if isinstance(X, np.ndarray):
            X = pd.DataFrame(X, columns=self.feature_names)
        
        # Split data
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=validation_split, random_state=42, stratify=y
        )
        
        # Preprocess
        X_train_scaled = self.preprocess_data(X_train, fit_scaler=True)
        X_val_scaled = self.preprocess_data(X_val, fit_scaler=False)
        
        # Train model
        print("Training sensor model...")
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate
        train_score = self.model.score(X_train_scaled, y_train)
        val_score = self.model.score(X_val_scaled, y_val)
        
        history = {
            'train_accuracy': train_score,
            'val_accuracy': val_score,
            'n_samples_train': len(X_train),
            'n_samples_val': len(X_val)
        }
        
        print(f"[OK] Training completed:")
        print(f"  - Training accuracy: {train_score:.4f}")
        print(f"  - Validation accuracy: {val_score:.4f}")
        
        return history
    
    def predict_proba(self, sensor_data):
        """
        Predict fault probability from sensor readings
        
        Args:
            sensor_data: Dict or DataFrame with sensor values
                        {temperature, humidity, current, vibration}
        
        Returns:
            Fault probability (0-1)
        """
        if self.model is None:
            raise ValueError("Model not built or loaded. Call build_model() or load_model() first.")
        
        # Preprocess
        scaled_data = self.preprocess_data(sensor_data, fit_scaler=False)
        
        # Get probability of fault class (class 1)
        prob = self.model.predict_proba(scaled_data)[0][1]
        
        return float(prob)
    
    def predict(self, sensor_data):
        """
        Predict binary label (0=NORMAL, 1=FAULT)
        
        Args:
            sensor_data: Dict or DataFrame with sensor values
        
        Returns:
            Binary prediction (0 or 1)
        """
        scaled_data = self.preprocess_data(sensor_data, fit_scaler=False)
        prediction = self.model.predict(scaled_data)[0]
        return int(prediction)
    
    def save_model(self, model_path='models/sensor_model.pkl', scaler_path='models/sensor_scaler.pkl'):
        """Save trained model and scaler to disk"""
        if self.model is None:
            raise ValueError("No model to save. Build and train the model first.")
        
        joblib.dump(self.model, model_path)
        joblib.dump(self.scaler, scaler_path)
        print(f"[OK] Sensor model saved to {model_path}")
        print(f"[OK] Scaler saved to {scaler_path}")
    
    def load_model(self, model_path='models/sensor_model.pkl', scaler_path='models/sensor_scaler.pkl'):
        """Load pre-trained model and scaler from disk"""
        self.model = joblib.load(model_path)
        self.scaler = joblib.load(scaler_path)
        print(f"[OK] Sensor model loaded from {model_path}")
        print(f"[OK] Scaler loaded from {scaler_path}")
        return self.model
    
    def get_feature_importance(self):
        """Get feature importance scores (for Random Forest)"""
        if isinstance(self.model, RandomForestClassifier):
            importance = self.model.feature_importances_
            return dict(zip(self.feature_names, importance))
        else:
            return None


if __name__ == "__main__":
    # Example usage
    print("Building Sensor Model...")
    
    sensor_model = SensorModel()
    model = sensor_model.build_model(model_type='random_forest')
    
    print("\nModel initialized and ready for training")
    print(f"Expected features: {sensor_model.feature_names}")
    
    # Example prediction format
    example_data = {
        'temperature': 25.0,
        'humidity': 60.0,
        'current': 5.2,
        'vibration': 1
    }
    print(f"\nExample input format: {example_data}")
