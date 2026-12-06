"""
Training Script for Thermal Image Model
Trains CNN on thermal images of cables (NORMAL vs FAULT)
"""

import os
import sys
import numpy as np
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
import matplotlib.pyplot as plt

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.image_model import ThermalImageModel


class ImageTrainer:
    """Handles training of thermal image model"""
    
    def __init__(self, data_dir='data/images', img_size=224, batch_size=32):
        """
        Initialize trainer
        
        Args:
            data_dir: Directory containing 'normal' and 'fault' subdirectories
            img_size: Image size for training
            batch_size: Batch size for training
        """
        self.data_dir = data_dir
        self.img_size = img_size
        self.batch_size = batch_size
        self.model = ThermalImageModel(input_shape=(img_size, img_size, 3))
        
    def prepare_data_generators(self, validation_split=0.2):
        """
        Create data generators with augmentation
        
        Args:
            validation_split: Fraction of data for validation
        
        Returns:
            train_generator, validation_generator
        """
        # Training data augmentation
        train_datagen = ImageDataGenerator(
            rescale=1./255,
            rotation_range=20,
            width_shift_range=0.2,
            height_shift_range=0.2,
            horizontal_flip=True,
            zoom_range=0.2,
            shear_range=0.15,
            fill_mode='nearest',
            validation_split=validation_split
        )
        
        # Validation data (only rescaling)
        val_datagen = ImageDataGenerator(
            rescale=1./255,
            validation_split=validation_split
        )
        
        # Create generators
        train_generator = train_datagen.flow_from_directory(
            self.data_dir,
            target_size=(self.img_size, self.img_size),
            batch_size=self.batch_size,
            class_mode='binary',
            subset='training',
            shuffle=True,
            seed=42
        )
        
        validation_generator = val_datagen.flow_from_directory(
            self.data_dir,
            target_size=(self.img_size, self.img_size),
            batch_size=self.batch_size,
            class_mode='binary',
            subset='validation',
            shuffle=False,
            seed=42
        )
        
        print(f"\n{'='*60}")
        print("Data Preparation Complete")
        print(f"{'='*60}")
        print(f"Training samples: {train_generator.samples}")
        print(f"Validation samples: {validation_generator.samples}")
        print(f"Classes: {train_generator.class_indices}")
        print(f"{'='*60}\n")
        
        return train_generator, validation_generator
    
    def train(self, epochs=50, use_pretrained=True):
        """
        Train the image model
        
        Args:
            epochs: Number of training epochs
            use_pretrained: Use transfer learning if True
        
        Returns:
            Training history
        """
        # Build model
        print("Building model...")
        self.model.build_model(use_pretrained=use_pretrained)
        
        # Prepare data
        train_gen, val_gen = self.prepare_data_generators()
        
        # Callbacks
        callbacks = [
            # Early stopping if validation loss doesn't improve
            EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True,
                verbose=1
            ),
            
            # Save best model
            ModelCheckpoint(
                filepath='models/image_model_best.h5',
                monitor='val_accuracy',
                save_best_only=True,
                verbose=1
            ),
            
            # Reduce learning rate on plateau
            ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=5,
                min_lr=1e-7,
                verbose=1
            )
        ]
        
        # Train
        print(f"\n{'='*60}")
        print("Starting Training...")
        print(f"{'='*60}\n")
        
        history = self.model.model.fit(
            train_gen,
            validation_data=val_gen,
            epochs=epochs,
            callbacks=callbacks,
            verbose=1
        )
        
        # Save final model
        self.model.save_model('models/image_model.h5')
        
        # Print results
        print(f"\n{'='*60}")
        print("Training Complete!")
        print(f"{'='*60}")
        print(f"Final Training Accuracy: {history.history['accuracy'][-1]:.4f}")
        print(f"Final Validation Accuracy: {history.history['val_accuracy'][-1]:.4f}")
        print(f"Best Validation Accuracy: {max(history.history['val_accuracy']):.4f}")
        print(f"{'='*60}\n")
        
        return history
    
    def plot_training_history(self, history, save_path='models/training_history.png'):
        """Plot and save training history"""
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        # Accuracy plot
        axes[0].plot(history.history['accuracy'], label='Train Accuracy')
        axes[0].plot(history.history['val_accuracy'], label='Val Accuracy')
        axes[0].set_title('Model Accuracy', fontsize=14, fontweight='bold')
        axes[0].set_xlabel('Epoch')
        axes[0].set_ylabel('Accuracy')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        # Loss plot
        axes[1].plot(history.history['loss'], label='Train Loss')
        axes[1].plot(history.history['val_loss'], label='Val Loss')
        axes[1].set_title('Model Loss', fontsize=14, fontweight='bold')
        axes[1].set_xlabel('Epoch')
        axes[1].set_ylabel('Loss')
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"✓ Training history plot saved to {save_path}")
        
        plt.show()


def main():
    """Main training function"""
    print(f"\n{'#'*60}")
    print("THERMAL IMAGE MODEL TRAINING")
    print(f"{'#'*60}\n")
    
    # Configuration
    DATA_DIR = 'data/images_labeled'  # Should contain 'normal/' and 'fault/' folders
    IMG_SIZE = 224
    BATCH_SIZE = 16  # Reduced for faster training
    EPOCHS = 30  # Reduced for faster initial training
    USE_PRETRAINED = True
    
    # Check if data directory exists
    if not os.path.exists(DATA_DIR):
        print(f"❌ Error: Data directory '{DATA_DIR}' not found!")
        print("\nExpected structure:")
        print(f"{DATA_DIR}/")
        print("  ├── normal/")
        print("  │   ├── img1.jpg")
        print("  │   ├── img2.jpg")
        print("  │   └── ...")
        print("  └── fault/")
        print("      ├── img1.jpg")
        print("      ├── img2.jpg")
        print("      └── ...")
        return
    
    # Create trainer
    trainer = ImageTrainer(
        data_dir=DATA_DIR,
        img_size=IMG_SIZE,
        batch_size=BATCH_SIZE
    )
    
    # Train model
    history = trainer.train(
        epochs=EPOCHS,
        use_pretrained=USE_PRETRAINED
    )
    
    # Plot results
    trainer.plot_training_history(history)
    
    print("\n✓ Training pipeline completed successfully!")
    print("✓ Model saved to: models/image_model.h5")
    print("✓ Best model saved to: models/image_model_best.h5")


if __name__ == "__main__":
    main()
