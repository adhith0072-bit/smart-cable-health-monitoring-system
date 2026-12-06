"""
Training Script for Sensor Data Model
Trains ML model on sensor readings (temperature, humidity, current, vibration)
"""

import os
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, roc_curve

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.sensor_model import SensorModel


class SensorTrainer:
    """Handles training of sensor data model"""
    
    def __init__(self, data_path='data/sensors.csv'):
        """
        Initialize trainer
        
        Args:
            data_path: Path to CSV file with sensor data
        """
        self.data_path = data_path
        self.model = SensorModel()
        self.data = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        
    def load_data(self):
        """
        Load sensor data from CSV
        
        Expected columns: temperature, humidity, current, vibration, label
        """
        print(f"Loading data from {self.data_path}...")
        
        self.data = pd.read_csv(self.data_path)
        
        # Verify required columns
        required_cols = ['temperature', 'humidity', 'current', 'vibration', 'label']
        missing_cols = set(required_cols) - set(self.data.columns)
        
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")
        
        print(f"✓ Data loaded: {len(self.data)} samples")
        print(f"\nDataset info:")
        print(f"  - Features: {self.model.feature_names}")
        print(f"  - Target: label (0=NORMAL, 1=FAULT)")
        print(f"\nClass distribution:")
        print(self.data['label'].value_counts())
        print(f"\nData statistics:")
        print(self.data.describe())
        
        return self.data
    
    def prepare_data(self, test_size=0.2):
        """
        Split data into train and test sets
        
        Args:
            test_size: Fraction of data for testing
        """
        if self.data is None:
            self.load_data()
        
        # Separate features and labels
        X = self.data[self.model.feature_names]
        y = self.data['label']
        
        # Split data
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, 
            test_size=test_size, 
            random_state=42, 
            stratify=y
        )
        
        print(f"\n{'='*60}")
        print("Data Split Complete")
        print(f"{'='*60}")
        print(f"Training samples: {len(self.X_train)}")
        print(f"Test samples: {len(self.X_test)}")
        print(f"{'='*60}\n")
        
        return self.X_train, self.X_test, self.y_train, self.y_test
    
    def train(self, model_type='random_forest', validation_split=0.2):
        """
        Train sensor model
        
        Args:
            model_type: Type of model to train
            validation_split: Fraction of training data for validation
        
        Returns:
            Training history
        """
        if self.X_train is None:
            self.prepare_data()
        
        print(f"\n{'='*60}")
        print(f"Training {model_type.upper()} Model")
        print(f"{'='*60}\n")
        
        # Build and train
        self.model.build_model(model_type=model_type)
        history = self.model.train(self.X_train, self.y_train, validation_split=validation_split)
        
        # Cross-validation
        print("\nPerforming 5-fold cross-validation...")
        X_scaled = self.model.preprocess_data(self.X_train, fit_scaler=True)
        cv_scores = cross_val_score(self.model.model, X_scaled, self.y_train, cv=5)
        
        print(f"Cross-validation scores: {cv_scores}")
        print(f"Mean CV accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        
        # Save model
        self.model.save_model()
        
        return history
    
    def evaluate(self):
        """Evaluate model on test set"""
        if self.model.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        print(f"\n{'='*60}")
        print("Model Evaluation on Test Set")
        print(f"{'='*60}\n")
        
        # Preprocess test data
        X_test_scaled = self.model.preprocess_data(self.X_test, fit_scaler=False)
        
        # Predictions
        y_pred = self.model.model.predict(X_test_scaled)
        y_pred_proba = self.model.model.predict_proba(X_test_scaled)[:, 1]
        
        # Metrics
        print("Classification Report:")
        print(classification_report(self.y_test, y_pred, target_names=['NORMAL', 'FAULT']))
        
        # ROC AUC
        auc_score = roc_auc_score(self.y_test, y_pred_proba)
        print(f"\nROC AUC Score: {auc_score:.4f}")
        
        # Confusion Matrix
        cm = confusion_matrix(self.y_test, y_pred)
        print(f"\nConfusion Matrix:")
        print(cm)
        
        # Feature importance
        importance = self.model.get_feature_importance()
        if importance:
            print(f"\nFeature Importance:")
            for feature, score in sorted(importance.items(), key=lambda x: x[1], reverse=True):
                print(f"  {feature}: {score:.4f}")
        
        return {
            'predictions': y_pred,
            'probabilities': y_pred_proba,
            'confusion_matrix': cm,
            'auc_score': auc_score
        }
    
    def plot_results(self, results, save_path='models/sensor_evaluation.png'):
        """Plot evaluation results"""
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        # Confusion Matrix
        sns.heatmap(
            results['confusion_matrix'], 
            annot=True, 
            fmt='d', 
            cmap='Blues',
            xticklabels=['NORMAL', 'FAULT'],
            yticklabels=['NORMAL', 'FAULT'],
            ax=axes[0]
        )
        axes[0].set_title('Confusion Matrix', fontsize=14, fontweight='bold')
        axes[0].set_ylabel('True Label')
        axes[0].set_xlabel('Predicted Label')
        
        # ROC Curve
        fpr, tpr, _ = roc_curve(self.y_test, results['probabilities'])
        axes[1].plot(fpr, tpr, linewidth=2, label=f"AUC = {results['auc_score']:.4f}")
        axes[1].plot([0, 1], [0, 1], 'k--', linewidth=1, label='Random')
        axes[1].set_title('ROC Curve', fontsize=14, fontweight='bold')
        axes[1].set_xlabel('False Positive Rate')
        axes[1].set_ylabel('True Positive Rate')
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"\n✓ Evaluation plots saved to {save_path}")
        
        plt.show()


def main():
    """Main training function"""
    print(f"\n{'#'*60}")
    print("SENSOR DATA MODEL TRAINING")
    print(f"{'#'*60}\n")
    
    # Configuration
    DATA_PATH = 'data/sensors.csv'
    MODEL_TYPE = 'random_forest'  # or 'mlp'
    TEST_SIZE = 0.2
    
    # Check if data file exists
    if not os.path.exists(DATA_PATH):
        print(f"❌ Error: Data file '{DATA_PATH}' not found!")
        print("\nExpected format (CSV with header):")
        print("temperature,humidity,current,vibration,label")
        print("25.5,60.2,5.1,0,0")
        print("85.3,45.1,12.5,1,1")
        print("...")
        return
    
    # Create trainer
    trainer = SensorTrainer(data_path=DATA_PATH)
    
    # Load and prepare data
    trainer.load_data()
    trainer.prepare_data(test_size=TEST_SIZE)
    
    # Train model
    trainer.train(model_type=MODEL_TYPE)
    
    # Evaluate
    results = trainer.evaluate()
    
    # Plot results
    trainer.plot_results(results)
    
    print("\n✓ Training pipeline completed successfully!")
    print("✓ Model saved to: models/sensor_model.pkl")
    print("✓ Scaler saved to: models/sensor_scaler.pkl")


if __name__ == "__main__":
    main()
