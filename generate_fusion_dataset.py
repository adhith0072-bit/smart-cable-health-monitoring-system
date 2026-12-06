"""
Generate Fusion Dataset
Creates a CSV matching thermal images with sensor data for fusion model training
"""

import os
import sys
import pandas as pd
import numpy as np

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')


def generate_fusion_dataset():
    """Generate fusion dataset matching images with sensor data"""
    
    print("\n" + "="*60)
    print("GENERATING FUSION DATASET")
    print("="*60 + "\n")
    
    # Paths
    normal_dir = 'data/images_labeled/normal'
    fault_dir = 'data/images_labeled/fault'
    output_file = 'data/fusion_dataset.csv'
    
    # Check directories exist
    if not os.path.exists(normal_dir):
        print(f"[ERROR] Normal images directory not found: {normal_dir}")
        return
    
    if not os.path.exists(fault_dir):
        print(f"[ERROR] Fault images directory not found: {fault_dir}")
        return
    
    # Get image files
    normal_images = sorted([f for f in os.listdir(normal_dir) 
                           if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
    fault_images = sorted([f for f in os.listdir(fault_dir) 
                          if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
    
    print(f"Found {len(normal_images)} normal images")
    print(f"Found {len(fault_images)} fault images")
    
    # Generate dataset
    records = []
    
    # Normal images with normal sensor data
    print("\nGenerating normal samples...")
    for img_file in normal_images:
        img_path = os.path.join(normal_dir, img_file)
        
        # Generate normal sensor readings
        temperature = np.random.uniform(20, 40)  # Normal temp range
        humidity = np.random.uniform(50, 70)     # Normal humidity
        current = np.random.uniform(3, 7)        # Normal current
        vibration = 0 if np.random.random() > 0.1 else 1  # Mostly no vibration
        
        records.append({
            'image_path': img_path,
            'temperature': round(temperature, 2),
            'humidity': round(humidity, 2),
            'current': round(current, 2),
            'vibration': vibration,
            'label': 0  # NORMAL
        })
    
    # Fault images with fault sensor data
    print("Generating fault samples...")
    for img_file in fault_images:
        img_path = os.path.join(fault_dir, img_file)
        
        # Generate fault sensor readings
        # Mix of different fault scenarios
        scenario = np.random.choice(['high_temp', 'high_current', 'both'])
        
        if scenario == 'high_temp':
            temperature = np.random.uniform(70, 100)
            humidity = np.random.uniform(30, 50)
            current = np.random.uniform(5, 9)
            vibration = 1 if np.random.random() > 0.3 else 0
        elif scenario == 'high_current':
            temperature = np.random.uniform(50, 75)
            humidity = np.random.uniform(35, 55)
            current = np.random.uniform(10, 16)
            vibration = 1
        else:  # both
            temperature = np.random.uniform(80, 105)
            humidity = np.random.uniform(25, 45)
            current = np.random.uniform(11, 17)
            vibration = 1
        
        records.append({
            'image_path': img_path,
            'temperature': round(temperature, 2),
            'humidity': round(humidity, 2),
            'current': round(current, 2),
            'vibration': vibration,
            'label': 1  # FAULT
        })
    
    # Create DataFrame
    df = pd.DataFrame(records)
    
    # Shuffle
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Save
    df.to_csv(output_file, index=False)
    
    print(f"\n[OK] Fusion dataset created: {output_file}")
    print(f"\nDataset statistics:")
    print(f"  Total samples: {len(df)}")
    print(f"  Normal samples: {(df['label'] == 0).sum()}")
    print(f"  Fault samples: {(df['label'] == 1).sum()}")
    print(f"\nColumns: {', '.join(df.columns)}")
    
    print("\nSample rows:")
    print(df.head(3).to_string())
    
    print("\n" + "="*60)
    print("Dataset generation complete!")
    print("="*60)
    print(f"\nYou can now train the fusion model:")
    print("  python train/train_fusion.py")
    print("="*60 + "\n")
    
    return df


if __name__ == "__main__":
    generate_fusion_dataset()
