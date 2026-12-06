"""
Anomaly Detection Approach for Thermal Images
Works with single-class data (all normal OR all fault images)
Uses Autoencoder to learn normal patterns
"""

import os
import sys
import numpy as np
from PIL import Image
import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import matplotlib.pyplot as plt

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')


class ThermalAnomalyDetector:
    """Autoencoder-based anomaly detection for thermal images"""
    
    def __init__(self, img_size=128):
        """
        Initialize anomaly detector
        
        Args:
            img_size: Input image size (reduced from 224 for faster training)
        """
        self.img_size = img_size
        self.model = None
        self.threshold = None
        
    def build_autoencoder(self):
        """Build autoencoder model"""
        # Encoder
        encoder_input = layers.Input(shape=(self.img_size, self.img_size, 3))
        
        x = layers.Conv2D(32, (3, 3), activation='relu', padding='same')(encoder_input)
        x = layers.MaxPooling2D((2, 2), padding='same')(x)
        x = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(x)
        x = layers.MaxPooling2D((2, 2), padding='same')(x)
        x = layers.Conv2D(128, (3, 3), activation='relu', padding='same')(x)
        encoded = layers.MaxPooling2D((2, 2), padding='same')(x)
        
        # Decoder
        x = layers.Conv2D(128, (3, 3), activation='relu', padding='same')(encoded)
        x = layers.UpSampling2D((2, 2))(x)
        x = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(x)
        x = layers.UpSampling2D((2, 2))(x)
        x = layers.Conv2D(32, (3, 3), activation='relu', padding='same')(x)
        x = layers.UpSampling2D((2, 2))(x)
        decoded = layers.Conv2D(3, (3, 3), activation='sigmoid', padding='same')(x)
        
        # Autoencoder model
        self.model = models.Model(encoder_input, decoded)
        self.model.compile(optimizer='adam', loss='mse', metrics=['mae'])
        
        return self.model
    
    def load_images(self, image_dir, max_images=100):
        """
        Load images from directory
        
        Args:
            image_dir: Directory containing images
            max_images: Maximum number of images to load
        
        Returns:
            Numpy array of images
        """
        print(f"Loading images from {image_dir}...")
        
        image_files = [f for f in os.listdir(image_dir) 
                      if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        if len(image_files) == 0:
            raise ValueError(f"No images found in {image_dir}")
        
        # Limit number of images for faster training
        image_files = image_files[:max_images]
        
        images = []
        for img_file in image_files:
            img_path = os.path.join(image_dir, img_file)
            try:
                img = Image.open(img_path)
                img = img.convert('RGB')
                img = img.resize((self.img_size, self.img_size))
                img_array = np.array(img) / 255.0
                images.append(img_array)
            except Exception as e:
                print(f"Warning: Failed to load {img_file}: {e}")
        
        print(f"[OK] Loaded {len(images)} images")
        return np.array(images)
    
    def train(self, images, epochs=50, batch_size=16, validation_split=0.2):
        """
        Train autoencoder on normal images
        
        Args:
            images: Training images
            epochs: Number of epochs
            batch_size: Batch size
            validation_split: Validation split ratio
        """
        if self.model is None:
            self.build_autoencoder()
        
        print(f"\nTraining autoencoder on {len(images)} images...")
        print(f"Epochs: {epochs}, Batch size: {batch_size}")
        
        # Data augmentation
        datagen = ImageDataGenerator(
            rotation_range=10,
            width_shift_range=0.1,
            height_shift_range=0.1,
            horizontal_flip=True,
            validation_split=validation_split
        )
        
        # Create training generator
        train_generator = datagen.flow(
            images, images,  # Input = Output for autoencoder
            batch_size=batch_size,
            subset='training'
        )
        
        val_generator = datagen.flow(
            images, images,
            batch_size=batch_size,
            subset='validation'
        )
        
        # Callbacks
        callbacks = [
            tf.keras.callbacks.EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True
            ),
            tf.keras.callbacks.ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=5,
                min_lr=1e-7
            )
        ]
        
        # Train
        history = self.model.fit(
            train_generator,
            validation_data=val_generator,
            epochs=epochs,
            callbacks=callbacks,
            verbose=1
        )
        
        # Calculate reconstruction error threshold
        self._set_threshold(images[:int(len(images) * (1 - validation_split))])
        
        return history
    
    def _set_threshold(self, images):
        """Calculate anomaly detection threshold"""
        reconstructions = self.model.predict(images, verbose=0)
        mse = np.mean(np.square(images - reconstructions), axis=(1, 2, 3))
        
        # Set threshold at 95th percentile
        self.threshold = np.percentile(mse, 95)
        print(f"\n[OK] Anomaly threshold set to: {self.threshold:.6f}")
    
    def predict(self, image_path):
        """
        Predict if image is anomalous (fault)
        
        Args:
            image_path: Path to image
        
        Returns:
            Tuple of (is_fault, anomaly_score)
        """
        # Load and preprocess image
        img = Image.open(image_path)
        img = img.convert('RGB')
        img = img.resize((self.img_size, self.img_size))
        img_array = np.array(img) / 255.0
        img_array = np.expand_dims(img_array, axis=0)
        
        # Reconstruct
        reconstruction = self.model.predict(img_array, verbose=0)
        
        # Calculate error
        mse = np.mean(np.square(img_array - reconstruction))
        
        # Determine if fault (anomaly score > threshold)
        is_fault = mse > self.threshold if self.threshold else False
        
        # Normalize score to 0-1
        anomaly_score = min(mse / (self.threshold * 2), 1.0) if self.threshold else 0.5
        
        return is_fault, float(anomaly_score)
    
    def save_model(self, model_path='models/thermal_anomaly_detector.h5'):
        """Save model and threshold"""
        if self.model is None:
            raise ValueError("No model to save")
        
        self.model.save(model_path)
        
        # Save threshold
        threshold_path = model_path.replace('.h5', '_threshold.npy')
        np.save(threshold_path, self.threshold)
        
        print(f"[OK] Model saved to {model_path}")
        print(f"[OK] Threshold saved to {threshold_path}")
    
    def load_model(self, model_path='models/thermal_anomaly_detector.h5'):
        """Load model and threshold"""
        self.model = tf.keras.models.load_model(model_path)
        
        # Load threshold
        threshold_path = model_path.replace('.h5', '_threshold.npy')
        self.threshold = np.load(threshold_path)
        
        print(f"[OK] Model loaded from {model_path}")
        print(f"[OK] Threshold loaded: {self.threshold:.6f}")


def main():
    """Main training function"""
    print("\n" + "="*60)
    print("THERMAL ANOMALY DETECTION TRAINING")
    print("="*60 + "\n")
    
    # Configuration
    IMAGE_DIR = 'data/images'
    IMG_SIZE = 128  # Smaller for faster training
    MAX_IMAGES = 100  # Use subset for quick training
    EPOCHS = 30
    BATCH_SIZE = 8
    
    # Check if images exist
    if not os.path.exists(IMAGE_DIR):
        print(f"[ERROR] Image directory not found: {IMAGE_DIR}")
        return
    
    # Initialize detector
    detector = ThermalAnomalyDetector(img_size=IMG_SIZE)
    
    # Build model
    print("Building autoencoder model...")
    detector.build_autoencoder()
    print("[OK] Model built")
    print(f"Total parameters: {detector.model.count_params():,}")
    
    # Load images
    try:
        images = detector.load_images(IMAGE_DIR, max_images=MAX_IMAGES)
    except Exception as e:
        print(f"[ERROR] Failed to load images: {e}")
        return
    
    if len(images) == 0:
        print("[ERROR] No images loaded")
        return
    
    print(f"\nDataset shape: {images.shape}")
    
    # Train
    print("\n" + "="*60)
    print("Starting Training...")
    print("="*60 + "\n")
    
    history = detector.train(
        images,
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        validation_split=0.2
    )
    
    # Save model
    print("\n" + "="*60)
    print("Saving Model...")
    print("="*60)
    detector.save_model()
    
    # Test on a sample image
    print("\n" + "="*60)
    print("Testing Prediction...")
    print("="*60)
    
    test_image = os.path.join(IMAGE_DIR, os.listdir(IMAGE_DIR)[0])
    is_fault, score = detector.predict(test_image)
    
    print(f"\nTest image: {test_image}")
    print(f"Is fault: {is_fault}")
    print(f"Anomaly score: {score:.4f}")
    
    print("\n" + "="*60)
    print("TRAINING COMPLETE!")
    print("="*60)
    print("\nModel Type: Autoencoder-based Anomaly Detection")
    print("How it works:")
    print("  1. Model learns to reconstruct NORMAL thermal patterns")
    print("  2. High reconstruction error = ANOMALY (potential fault)")
    print("  3. Low reconstruction error = NORMAL")
    print("\nSaved files:")
    print("  - models/thermal_anomaly_detector.h5")
    print("  - models/thermal_anomaly_detector_threshold.npy")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
