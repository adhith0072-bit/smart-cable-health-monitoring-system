"""
Manual Image Labeling Tool
Helps you manually label thermal images as NORMAL or FAULT
Then organizes them into proper folders for training
"""

import os
import sys
import shutil
from PIL import Image
import matplotlib.pyplot as plt

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')


class ImageLabeler:
    """Interactive tool to label images"""
    
    def __init__(self, source_dir='data/images', dest_base='data/images_labeled'):
        self.source_dir = source_dir
        self.dest_base = dest_base
        self.normal_dir = os.path.join(dest_base, 'normal')
        self.fault_dir = os.path.join(dest_base, 'fault')
        
        # Create destination directories
        os.makedirs(self.normal_dir, exist_ok=True)
        os.makedirs(self.fault_dir, exist_ok=True)
    
    def get_unlabeled_images(self):
        """Get list of images that haven't been labeled yet"""
        all_images = [f for f in os.listdir(self.source_dir) 
                     if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        labeled_normal = set(os.listdir(self.normal_dir))
        labeled_fault = set(os.listdir(self.fault_dir))
        labeled = labeled_normal | labeled_fault
        
        unlabeled = [img for img in all_images if img not in labeled]
        return unlabeled
    
    def label_images_interactive(self, batch_size=10):
        """Interactively label images"""
        unlabeled = self.get_unlabeled_images()
        
        print(f"\nTotal unlabeled images: {len(unlabeled)}")
        print(f"Processing batch of {min(batch_size, len(unlabeled))} images")
        print("\nInstructions:")
        print("  - Look at each thermal image")
        print("  - Type 'n' for NORMAL (healthy cable)")
        print("  - Type 'f' for FAULT (overheating/damaged)")
        print("  - Type 's' to skip")
        print("  - Type 'q' to quit")
        print("\n" + "="*60 + "\n")
        
        for i, img_file in enumerate(unlabeled[:batch_size]):
            img_path = os.path.join(self.source_dir, img_file)
            
            # Display image
            try:
                img = Image.open(img_path)
                plt.figure(figsize=(8, 6))
                plt.imshow(img)
                plt.title(f"Image {i+1}/{min(batch_size, len(unlabeled))}: {img_file}")
                plt.axis('off')
                plt.show(block=False)
                plt.pause(0.1)
            except Exception as e:
                print(f"Error displaying {img_file}: {e}")
                continue
            
            # Get label
            while True:
                label = input(f"\nLabel for {img_file} (n/f/s/q): ").lower().strip()
                
                if label == 'q':
                    print("Quitting labeling session...")
                    plt.close('all')
                    return
                elif label == 's':
                    print("Skipped")
                    break
                elif label == 'n':
                    # Copy to normal folder
                    shutil.copy2(img_path, os.path.join(self.normal_dir, img_file))
                    print(f"[OK] Labeled as NORMAL")
                    break
                elif label == 'f':
                    # Copy to fault folder
                    shutil.copy2(img_path, os.path.join(self.fault_dir, img_file))
                    print(f"[OK] Labeled as FAULT")
                    break
                else:
                    print("Invalid input. Please enter 'n', 'f', 's', or 'q'")
            
            plt.close()
        
        # Summary
        normal_count = len(os.listdir(self.normal_dir))
        fault_count = len(os.listdir(self.fault_dir))
        remaining = len(self.get_unlabeled_images())
        
        print("\n" + "="*60)
        print("LABELING SESSION COMPLETE")
        print("="*60)
        print(f"Normal images: {normal_count}")
        print(f"Fault images: {fault_count}")
        print(f"Remaining unlabeled: {remaining}")
        print("="*60 + "\n")
    
    def auto_split_by_name(self, normal_pattern='FLIR2', fault_pattern='FLIR4'):
        """
        Automatically split images based on filename pattern
        Useful if your images follow a naming convention
        """
        print(f"\nAuto-splitting images...")
        print(f"Normal pattern: '{normal_pattern}'")
        print(f"Fault pattern: '{fault_pattern}'")
        
        images = [f for f in os.listdir(self.source_dir) 
                 if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        normal_count = 0
        fault_count = 0
        unknown_count = 0
        
        for img_file in images:
            img_path = os.path.join(self.source_dir, img_file)
            
            if normal_pattern in img_file:
                shutil.copy2(img_path, os.path.join(self.normal_dir, img_file))
                normal_count += 1
            elif fault_pattern in img_file:
                shutil.copy2(img_path, os.path.join(self.fault_dir, img_file))
                fault_count += 1
            else:
                unknown_count += 1
        
        print(f"\n[OK] Auto-split complete:")
        print(f"  Normal: {normal_count}")
        print(f"  Fault: {fault_count}")
        print(f"  Unknown: {unknown_count}")
    
    def simple_split_half(self):
        """Simply split images 50/50 for quick testing"""
        print("\nSplitting images 50/50 (first half = normal, second half = fault)")
        
        images = sorted([f for f in os.listdir(self.source_dir) 
                        if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
        
        mid = len(images) // 2
        
        for img_file in images[:mid]:
            shutil.copy2(
                os.path.join(self.source_dir, img_file),
                os.path.join(self.normal_dir, img_file)
            )
        
        for img_file in images[mid:]:
            shutil.copy2(
                os.path.join(self.source_dir, img_file),
                os.path.join(self.fault_dir, img_file)
            )
        
        print(f"\n[OK] Split complete:")
        print(f"  Normal: {mid}")
        print(f"  Fault: {len(images) - mid}")


def main():
    """Main function with options"""
    print("\n" + "="*60)
    print("THERMAL IMAGE LABELING TOOL")
    print("="*60 + "\n")
    
    labeler = ImageLabeler()
    
    print("Choose labeling method:")
    print("1. Interactive labeling (view each image, label manually)")
    print("2. Auto-split by filename pattern (e.g., FLIR2xxx=normal, FLIR4xxx=fault)")
    print("3. Quick 50/50 split (first half=normal, second half=fault)")
    print("4. Exit")
    
    choice = input("\nEnter choice (1-4): ").strip()
    
    if choice == '1':
        batch_size = int(input("How many images to label in this session? (default 10): ") or "10")
        labeler.label_images_interactive(batch_size=batch_size)
    
    elif choice == '2':
        normal_pattern = input("Enter pattern for NORMAL images (default 'FLIR2'): ") or "FLIR2'"
        fault_pattern = input("Enter pattern for FAULT images (default 'FLIR4'): ") or "FLIR4"
        labeler.auto_split_by_name(normal_pattern, fault_pattern)
    
    elif choice == '3':
        confirm = input("This will split all images 50/50. Continue? (y/n): ")
        if confirm.lower() == 'y':
            labeler.simple_split_half()
    
    else:
        print("Exiting...")
        return
    
    print("\n" + "="*60)
    print("NEXT STEPS:")
    print("="*60)
    print("\n1. Verify labeled images in:")
    print("   - data/images_labeled/normal/")
    print("   - data/images_labeled/fault/")
    print("\n2. Update train/train_image.py to use 'data/images_labeled'")
    print("\n3. Or manually move images to:")
    print("   - data/images/normal/")
    print("   - data/images/fault/")
    print("\n4. Then run: python train/train_image.py")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
