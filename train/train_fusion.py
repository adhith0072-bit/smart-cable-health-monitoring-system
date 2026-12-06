"""
Training Script for Fusion Model
Combines outputs from image and sensor models
Requires both models to be pre-trained
"""

import os
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import seaborn as sns

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.image_model import ThermalImageModel
from models.sensor_model import SensorModel
from models.fusion_model import FusionModel


class FusionTrainer:
    """Handles training of fusion model"""
    
    def __init__(self, 
                 image_model_path='models/image_model.h5',
                 sensor_model_path='models/sensor_model.pkl',
                 sensor_scaler_path='models/sensor_scaler.pkl'):
        """
        Initialize fusion trainer
        
        Args:
            image_model_path: Path to trained image model
            sensor_model_path: Path to trained sensor model
            sensor_scaler_path: Path to sensor scaler
        """
        self.image_model = ThermalImageModel()
        self.sensor_model = SensorModel()
        self.fusion_model = None
        
        # Load pre-trained models
        print("Loading pre-trained models...")
        self.image_model.load_model(image_model_path)
        self.sensor_model.load_model(sensor_model_path, sensor_scaler_path)
        print("✓ Models loaded successfully\n")
        
    def generate_predictions(self, image_paths, sensor_data):
        """
        Generate predictions from both models
        
        Args:
            image_paths: List of image file paths
            sensor_data: DataFrame with sensor readings
        
        Returns:
            image_probs, sensor_probs (numpy arrays)
        """
        print("Generating predictions from base models...")
        
        # Image predictions
        image_probs = []
        for i, img_path in enumerate(image_paths):
            if i % 100 == 0:
                print(f"  Processing image {i+1}/{len(image_paths)}...")
            
            try:
                prob = self.image_model.predict(img_path)
                image_probs.append(prob)
            except Exception as e:
                print(f"  Warning: Failed to process {img_path}: {e}")
                image_probs.append(0.5)  # Default neutral prediction
        
        image_probs = np.array(image_probs)
        
        # Sensor predictions
        sensor_probs = []
        for idx, row in sensor_data.iterrows():
            sensor_dict = row[self.sensor_model.feature_names].to_dict()
            prob = self.sensor_model.predict_proba(sensor_dict)
            sensor_probs.append(prob)
        
        sensor_probs = np.array(sensor_probs)
        
        print(f"✓ Generated predictions for {len(image_probs)} samples\n")
        
        return image_probs, sensor_probs
    
    def train(self, image_probs, sensor_probs, labels, fusion_type='logistic', image_weight=0.5):
        """
        Train fusion model
        
        Args:
            image_probs: Array of image model predictions
            sensor_probs: Array of sensor model predictions
            labels: True labels (0=NORMAL, 1=FAULT)
            fusion_type: Type of fusion model
            image_weight: Weight for image model (only for weighted fusion)
        
        Returns:
            Trained fusion model
        """
        print(f"{'='*60}")
        print(f"Training {fusion_type.upper()} Fusion Model")
        print(f"{'='*60}\n")
        
        # Create fusion model
        self.fusion_model = FusionModel(fusion_type=fusion_type)
        
        # Train
        accuracy = self.fusion_model.train(
            image_probs, 
            sensor_probs, 
            labels, 
            image_weight=image_weight
        )
        
        # Save model
        self.fusion_model.save_model()
        
        return self.fusion_model
    
    def evaluate(self, image_probs, sensor_probs, labels):
        """
        Evaluate fusion model
        
        Args:
            image_probs: Test set image predictions
            sensor_probs: Test set sensor predictions
            labels: True labels
        
        Returns:
            Evaluation metrics
        """
        print(f"\n{'='*60}")
        print("Fusion Model Evaluation")
        print(f"{'='*60}\n")
        
        # Generate predictions
        predictions = []
        confidences = []
        final_probs = []
        
        for img_prob, sens_prob in zip(image_probs, sensor_probs):
            label, conf, prob = self.fusion_model.predict(img_prob, sens_prob)
            predictions.append(label)
            confidences.append(conf)
            final_probs.append(prob)
        
        predictions = np.array(predictions)
        final_probs = np.array(final_probs)
        
        # Metrics
        print("Classification Report:")
        print(classification_report(labels, predictions, target_names=['NORMAL', 'FAULT']))
        
        # ROC AUC
        auc_score = roc_auc_score(labels, final_probs)
        print(f"\nROC AUC Score: {auc_score:.4f}")
        
        # Confusion Matrix
        cm = confusion_matrix(labels, predictions)
        print(f"\nConfusion Matrix:")
        print(cm)
        
        # Analyze agreement
        agreements = []
        for img_prob, sens_prob in zip(image_probs, sensor_probs):
            agreement = self.fusion_model.evaluate_agreement(img_prob, sens_prob)
            agreements.append(agreement)
        
        print(f"\nModel Agreement Statistics:")
        print(f"  Mean agreement: {np.mean(agreements):.4f}")
        print(f"  Std agreement: {np.std(agreements):.4f}")
        
        return {
            'predictions': predictions,
            'probabilities': final_probs,
            'confidences': confidences,
            'confusion_matrix': cm,
            'auc_score': auc_score,
            'agreements': agreements
        }
    
    def compare_models(self, image_probs, sensor_probs, labels):
        """Compare performance of individual models vs fusion"""
        print(f"\n{'='*60}")
        print("Model Comparison")
        print(f"{'='*60}\n")
        
        # Image model performance
        img_preds = (image_probs > 0.5).astype(int)
        img_acc = np.mean(img_preds == labels)
        img_auc = roc_auc_score(labels, image_probs)
        
        # Sensor model performance
        sens_preds = (sensor_probs > 0.5).astype(int)
        sens_acc = np.mean(sens_preds == labels)
        sens_auc = roc_auc_score(labels, sensor_probs)
        
        # Fusion model performance
        fusion_results = self.evaluate(image_probs, sensor_probs, labels)
        fusion_acc = np.mean(fusion_results['predictions'] == labels)
        fusion_auc = fusion_results['auc_score']
        
        # Print comparison
        print("Performance Comparison:")
        print(f"{'Model':<20} {'Accuracy':<12} {'AUC':<10}")
        print("-" * 42)
        print(f"{'Image Model':<20} {img_acc:<12.4f} {img_auc:<10.4f}")
        print(f"{'Sensor Model':<20} {sens_acc:<12.4f} {sens_auc:<10.4f}")
        print(f"{'Fusion Model':<20} {fusion_acc:<12.4f} {fusion_auc:<10.4f}")
        print("-" * 42)
        
        # Calculate improvements
        acc_improvement = fusion_acc - max(img_acc, sens_acc)
        auc_improvement = fusion_auc - max(img_auc, sens_auc)
        
        print(f"\nFusion Improvement:")
        print(f"  Accuracy: {acc_improvement:+.4f}")
        print(f"  AUC: {auc_improvement:+.4f}")
        
        return fusion_results
    
    def plot_results(self, results, save_path='models/fusion_evaluation.png'):
        """Plot fusion model results"""
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        # Confusion Matrix
        sns.heatmap(
            results['confusion_matrix'],
            annot=True,
            fmt='d',
            cmap='Greens',
            xticklabels=['NORMAL', 'FAULT'],
            yticklabels=['NORMAL', 'FAULT'],
            ax=axes[0]
        )
        axes[0].set_title('Fusion Model - Confusion Matrix', fontsize=14, fontweight='bold')
        axes[0].set_ylabel('True Label')
        axes[0].set_xlabel('Predicted Label')
        
        # Confidence Distribution
        axes[1].hist(results['confidences'], bins=30, edgecolor='black', alpha=0.7)
        axes[1].set_title('Prediction Confidence Distribution', fontsize=14, fontweight='bold')
        axes[1].set_xlabel('Confidence Score')
        axes[1].set_ylabel('Frequency')
        axes[1].axvline(np.mean(results['confidences']), color='red', 
                       linestyle='--', linewidth=2, label=f"Mean: {np.mean(results['confidences']):.3f}")
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"\n✓ Evaluation plots saved to {save_path}")
        
        plt.show()


def main():
    """Main fusion training function"""
    print(f"\n{'#'*60}")
    print("FUSION MODEL TRAINING")
    print(f"{'#'*60}\n")
    
    # ============================================================================
    # IMPORTANT: You need to provide these files for fusion training
    # ============================================================================
    
    # This is a sample - replace with your actual fusion dataset
    FUSION_DATA_PATH = 'data/fusion_dataset.csv'
    
    # Expected format:
    # image_path,temperature,humidity,current,vibration,label
    # data/images/fault/img1.jpg,85.2,45.3,12.1,1,1
    # data/images/normal/img2.jpg,25.1,60.2,5.2,0,0
    
    if not os.path.exists(FUSION_DATA_PATH):
        print(f"❌ Error: Fusion dataset '{FUSION_DATA_PATH}' not found!")
        print("\nTo create fusion dataset:")
        print("1. Ensure you have trained image and sensor models")
        print("2. Create CSV with columns: image_path,temperature,humidity,current,vibration,label")
        print("3. Each row should have both thermal image and corresponding sensor data")
        return
    
    # Load fusion dataset
    print(f"Loading fusion dataset from {FUSION_DATA_PATH}...")
    fusion_data = pd.read_csv(FUSION_DATA_PATH)
    
    # Split data
    from sklearn.model_selection import train_test_split
    train_data, test_data = train_test_split(fusion_data, test_size=0.2, random_state=42, stratify=fusion_data['label'])
    
    print(f"✓ Loaded {len(fusion_data)} samples")
    print(f"  Training: {len(train_data)}")
    print(f"  Testing: {len(test_data)}\n")
    
    # Initialize trainer
    trainer = FusionTrainer()
    
    # Generate predictions for training data
    train_image_probs, train_sensor_probs = trainer.generate_predictions(
        train_data['image_path'].tolist(),
        train_data[['temperature', 'humidity', 'current', 'vibration']]
    )
    
    # Train fusion model
    fusion_model = trainer.train(
        train_image_probs,
        train_sensor_probs,
        train_data['label'].values,
        fusion_type='logistic',  # Options: 'logistic', 'weighted', 'gradient_boost'
        image_weight=0.6  # Only used for weighted fusion
    )
    
    # Generate predictions for test data
    test_image_probs, test_sensor_probs = trainer.generate_predictions(
        test_data['image_path'].tolist(),
        test_data[['temperature', 'humidity', 'current', 'vibration']]
    )
    
    # Evaluate and compare
    results = trainer.compare_models(
        test_image_probs,
        test_sensor_probs,
        test_data['label'].values
    )
    
    # Plot results
    trainer.plot_results(results)
    
    print("\n✓ Fusion training pipeline completed successfully!")
    print("✓ Fusion model saved to: models/fusion_model.pkl")


if __name__ == "__main__":
    main()
