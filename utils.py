"""
Utility functions for data processing and model evaluation
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    confusion_matrix, 
    classification_report,
    roc_curve, 
    roc_auc_score,
    precision_recall_curve
)


def create_sample_dataset():
    """
    Create sample sensor dataset for testing
    Generates synthetic data for cable fault detection
    """
    np.random.seed(42)
    
    n_normal = 500
    n_fault = 500
    
    # Normal cable samples
    normal_data = pd.DataFrame({
        'temperature': np.random.normal(25, 5, n_normal),
        'humidity': np.random.normal(60, 10, n_normal),
        'current': np.random.normal(5, 1, n_normal),
        'vibration': np.random.choice([0, 1], n_normal, p=[0.9, 0.1]),
        'label': 0
    })
    
    # Fault cable samples
    fault_data = pd.DataFrame({
        'temperature': np.random.normal(75, 15, n_fault),
        'humidity': np.random.normal(50, 15, n_fault),
        'current': np.random.normal(12, 3, n_fault),
        'vibration': np.random.choice([0, 1], n_fault, p=[0.3, 0.7]),
        'label': 1
    })
    
    # Combine and shuffle
    dataset = pd.concat([normal_data, fault_data], ignore_index=True)
    dataset = dataset.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Ensure realistic bounds
    dataset['temperature'] = dataset['temperature'].clip(0, 120)
    dataset['humidity'] = dataset['humidity'].clip(0, 100)
    dataset['current'] = dataset['current'].clip(0, 20)
    
    return dataset


def plot_confusion_matrix(y_true, y_pred, class_names=['NORMAL', 'FAULT'], 
                          save_path=None, figsize=(8, 6)):
    """
    Plot confusion matrix with enhanced visualization
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
        class_names: List of class names
        save_path: Path to save figure
        figsize: Figure size
    """
    cm = confusion_matrix(y_true, y_pred)
    
    plt.figure(figsize=figsize)
    sns.heatmap(
        cm, 
        annot=True, 
        fmt='d', 
        cmap='Blues',
        xticklabels=class_names,
        yticklabels=class_names,
        cbar_kws={'label': 'Count'}
    )
    
    plt.title('Confusion Matrix', fontsize=16, fontweight='bold', pad=20)
    plt.ylabel('True Label', fontsize=12)
    plt.xlabel('Predicted Label', fontsize=12)
    
    # Add accuracy text
    accuracy = (cm[0, 0] + cm[1, 1]) / cm.sum()
    plt.text(
        1, -0.3, 
        f'Accuracy: {accuracy:.2%}', 
        ha='center', 
        fontsize=12,
        transform=plt.gca().transAxes
    )
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"✓ Confusion matrix saved to {save_path}")
    
    plt.show()


def plot_roc_curve(y_true, y_proba, save_path=None, figsize=(8, 6)):
    """
    Plot ROC curve with AUC score
    
    Args:
        y_true: True labels
        y_proba: Predicted probabilities
        save_path: Path to save figure
        figsize: Figure size
    """
    fpr, tpr, thresholds = roc_curve(y_true, y_proba)
    auc = roc_auc_score(y_true, y_proba)
    
    plt.figure(figsize=figsize)
    plt.plot(fpr, tpr, linewidth=2, label=f'ROC Curve (AUC = {auc:.4f})')
    plt.plot([0, 1], [0, 1], 'k--', linewidth=1, label='Random Classifier')
    
    plt.xlabel('False Positive Rate', fontsize=12)
    plt.ylabel('True Positive Rate', fontsize=12)
    plt.title('ROC Curve', fontsize=16, fontweight='bold', pad=20)
    plt.legend(loc='lower right', fontsize=10)
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"✓ ROC curve saved to {save_path}")
    
    plt.show()


def plot_precision_recall_curve(y_true, y_proba, save_path=None, figsize=(8, 6)):
    """Plot Precision-Recall curve"""
    precision, recall, thresholds = precision_recall_curve(y_true, y_proba)
    
    plt.figure(figsize=figsize)
    plt.plot(recall, precision, linewidth=2, label='PR Curve')
    
    plt.xlabel('Recall', fontsize=12)
    plt.ylabel('Precision', fontsize=12)
    plt.title('Precision-Recall Curve', fontsize=16, fontweight='bold', pad=20)
    plt.legend(loc='lower left', fontsize=10)
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"✓ PR curve saved to {save_path}")
    
    plt.show()


def evaluate_model(y_true, y_pred, y_proba=None, class_names=['NORMAL', 'FAULT']):
    """
    Comprehensive model evaluation
    
    Args:
        y_true: True labels
        y_pred: Predicted labels  
        y_proba: Predicted probabilities (optional)
        class_names: List of class names
    
    Returns:
        Dictionary with metrics
    """
    print("="*60)
    print("MODEL EVALUATION REPORT")
    print("="*60)
    
    # Classification report
    print("\nClassification Report:")
    print(classification_report(y_true, y_pred, target_names=class_names))
    
    # Confusion matrix
    cm = confusion_matrix(y_true, y_pred)
    print("\nConfusion Matrix:")
    print(cm)
    
    # Calculate metrics
    tn, fp, fn, tp = cm.ravel()
    
    accuracy = (tp + tn) / (tp + tn + fp + fn)
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
    
    print("\n" + "="*60)
    print("SUMMARY METRICS")
    print("="*60)
    print(f"Accuracy:    {accuracy:.4f}")
    print(f"Precision:   {precision:.4f}")
    print(f"Recall:      {recall:.4f}")
    print(f"F1-Score:    {f1:.4f}")
    print(f"Specificity: {specificity:.4f}")
    
    metrics = {
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1_score': f1,
        'specificity': specificity,
        'confusion_matrix': cm
    }
    
    # ROC AUC if probabilities provided
    if y_proba is not None:
        auc = roc_auc_score(y_true, y_proba)
        print(f"ROC AUC:     {auc:.4f}")
        metrics['roc_auc'] = auc
    
    print("="*60)
    
    return metrics


def plot_feature_distribution(df, features, target_col='label', 
                              class_names=['NORMAL', 'FAULT'],
                              save_path=None):
    """
    Plot feature distributions for each class
    
    Args:
        df: DataFrame with features and target
        features: List of feature column names
        target_col: Name of target column
        class_names: List of class names
        save_path: Path to save figure
    """
    n_features = len(features)
    fig, axes = plt.subplots(1, n_features, figsize=(5*n_features, 4))
    
    if n_features == 1:
        axes = [axes]
    
    for idx, feature in enumerate(features):
        for label, class_name in enumerate(class_names):
            data = df[df[target_col] == label][feature]
            axes[idx].hist(data, bins=30, alpha=0.6, label=class_name)
        
        axes[idx].set_xlabel(feature.capitalize(), fontsize=10)
        axes[idx].set_ylabel('Frequency', fontsize=10)
        axes[idx].set_title(f'{feature.capitalize()} Distribution', fontsize=12, fontweight='bold')
        axes[idx].legend()
        axes[idx].grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"✓ Feature distribution plot saved to {save_path}")
    
    plt.show()


def check_data_quality(df, target_col='label'):
    """
    Check dataset quality and print statistics
    
    Args:
        df: DataFrame to check
        target_col: Name of target column
    """
    print("="*60)
    print("DATA QUALITY REPORT")
    print("="*60)
    
    print(f"\nDataset Shape: {df.shape}")
    print(f"Total Samples: {len(df)}")
    
    # Missing values
    missing = df.isnull().sum()
    if missing.sum() > 0:
        print("\n⚠ Missing Values:")
        print(missing[missing > 0])
    else:
        print("\n✓ No missing values")
    
    # Class distribution
    print(f"\nClass Distribution:")
    print(df[target_col].value_counts())
    
    class_balance = df[target_col].value_counts(normalize=True)
    print(f"\nClass Balance:")
    for label, ratio in class_balance.items():
        print(f"  Class {label}: {ratio:.2%}")
    
    # Feature statistics
    print(f"\nFeature Statistics:")
    print(df.describe())
    
    print("="*60)


def save_predictions_to_csv(y_true, y_pred, y_proba=None, 
                           metadata=None, filepath='predictions.csv'):
    """
    Save predictions to CSV file
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
        y_proba: Predicted probabilities
        metadata: Additional columns (dict)
        filepath: Output file path
    """
    results = pd.DataFrame({
        'true_label': y_true,
        'predicted_label': y_pred,
        'correct': y_true == y_pred
    })
    
    if y_proba is not None:
        results['probability'] = y_proba
    
    if metadata:
        for key, values in metadata.items():
            results[key] = values
    
    results.to_csv(filepath, index=False)
    print(f"✓ Predictions saved to {filepath}")


if __name__ == "__main__":
    # Example usage
    print("\nGenerating sample dataset...")
    df = create_sample_dataset()
    
    print("\nSaving to data/sensors.csv...")
    os.makedirs('data', exist_ok=True)
    df.to_csv('data/sensors.csv', index=False)
    
    print("\nChecking data quality...")
    check_data_quality(df)
    
    print("\nPlotting feature distributions...")
    plot_feature_distribution(
        df, 
        features=['temperature', 'humidity', 'current', 'vibration'],
        save_path='data/feature_distributions.png'
    )
    
    print("\n✓ Utility functions ready to use!")
