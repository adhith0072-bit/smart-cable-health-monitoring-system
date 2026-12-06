"""
Thermal Image CNN Model for Cable Fault Detection
Input: 224x224 thermal images
Output: Binary classification (NORMAL/FAULT) with probability
"""

import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.applications import MobileNetV2
import numpy as np
from PIL import Image


class ThermalImageModel:
    """CNN-based thermal image classifier for cable fault detection"""
    
    def __init__(self, input_shape=(224, 224, 3)):
        """
        Initialize the thermal image model
        
        Args:
            input_shape: Input image dimensions (height, width, channels)
        """
        self.input_shape = input_shape
        self.model = None
        
    def build_model(self, use_pretrained=True):
        """
        Build CNN architecture for thermal image classification
        
        Args:
            use_pretrained: Use MobileNetV2 transfer learning if True
        
        Returns:
            Compiled Keras model
        """
        if use_pretrained:
            # Transfer learning with MobileNetV2
            base_model = MobileNetV2(
                input_shape=self.input_shape,
                include_top=False,
                weights='imagenet'
            )
            base_model.trainable = False  # Freeze base layers
            
            model = models.Sequential([
                base_model,
                layers.GlobalAveragePooling2D(),
                layers.Dense(128, activation='relu'),
                layers.Dropout(0.5),
                layers.Dense(64, activation='relu'),
                layers.Dropout(0.3),
                layers.Dense(1, activation='sigmoid')  # Binary output
            ])
        else:
            # Custom CNN from scratch
            model = models.Sequential([
                layers.Conv2D(32, (3, 3), activation='relu', input_shape=self.input_shape),
                layers.MaxPooling2D((2, 2)),
                
                layers.Conv2D(64, (3, 3), activation='relu'),
                layers.MaxPooling2D((2, 2)),
                
                layers.Conv2D(128, (3, 3), activation='relu'),
                layers.MaxPooling2D((2, 2)),
                
                layers.Conv2D(128, (3, 3), activation='relu'),
                layers.MaxPooling2D((2, 2)),
                
                layers.Flatten(),
                layers.Dense(256, activation='relu'),
                layers.Dropout(0.5),
                layers.Dense(128, activation='relu'),
                layers.Dropout(0.3),
                layers.Dense(1, activation='sigmoid')
            ])
        
        # Compile model
        model.compile(
            optimizer='adam',
            loss='binary_crossentropy',
            metrics=['accuracy', tf.keras.metrics.AUC(name='auc')]
        )
        
        self.model = model
        return model
    
    def preprocess_image(self, image_path):
        """
        Preprocess thermal image for prediction
        
        Args:
            image_path: Path to thermal image file
        
        Returns:
            Preprocessed numpy array ready for model input
        """
        # Load image
        img = Image.open(image_path)
        
        # Convert to RGB if needed
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Resize to model input shape
        img = img.resize((self.input_shape[0], self.input_shape[1]))
        
        # Convert to numpy array and normalize to [0, 1]
        img_array = np.array(img) / 255.0
        
        # Add batch dimension
        img_array = np.expand_dims(img_array, axis=0)
        
        return img_array
    
    def predict(self, image_path):
        """
        Predict fault probability for a thermal image
        
        Args:
            image_path: Path to thermal image
        
        Returns:
            Fault probability (0-1)
        """
        if self.model is None:
            raise ValueError("Model not built or loaded. Call build_model() or load_model() first.")
        
        # Preprocess image
        img_array = self.preprocess_image(image_path)
        
        # Get prediction
        prediction = self.model.predict(img_array, verbose=0)
        
        return float(prediction[0][0])
    
    def save_model(self, filepath='models/image_model.h5'):
        """Save trained model to disk"""
        if self.model is None:
            raise ValueError("No model to save. Build and train the model first.")
        
        self.model.save(filepath)
        print(f"[OK] Image model saved to {filepath}")
    
    def load_model(self, filepath='models/image_model.h5'):
        """Load pre-trained model from disk"""
        self.model = tf.keras.models.load_model(filepath)
        print(f"[OK] Image model loaded from {filepath}")
        return self.model


if __name__ == "__main__":
    # Example usage
    print("Building Thermal Image Model...")
    
    img_model = ThermalImageModel()
    model = img_model.build_model(use_pretrained=True)
    
    print("\nModel Summary:")
    model.summary()
    
    print(f"\nModel ready for training with input shape: {img_model.input_shape}")
