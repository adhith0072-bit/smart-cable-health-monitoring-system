# Working with Single-Folder Image Dataset

## Your Current Situation

You have **114 FLIR thermal images** in `data/images/` but they're not organized into `normal/` and `fault/` subdirectories.

---

## 🎯 **Three Solutions for You**

### **Option 1: Anomaly Detection (AI-Powered, No Manual Labeling)**

✅ **Best if:** You don't want to manually label images  
✅ **How it works:** Trains on your images as "normal", detects anomalies as "faults"  
✅ **Ready to use:** Just run the script!

**Run this:**
```powershell
python train_anomaly_detector.py
```

**What it does:**
- Learns normal thermal patterns from your images
- Any image significantly different = potential fault
- Uses autoencoder neural network
- Training time: ~5-10 minutes

**Output files:**
- `models/thermal_anomaly_detector.h5`
- `models/thermal_anomaly_detector_threshold.npy`

---

### **Option 2: Auto-Split by Filename Pattern**

✅ **Best if:** Your filenames indicate the type (e.g., FLIR2xxx=normal, FLIR4xxx=fault)  
✅ **Quick:** Automatic splitting based on patterns  

**Run this:**
```powershell
python label_images.py
```

Then choose **Option 2** and enter:
- Normal pattern: `FLIR2` (images with FLIR2 in name = normal)
- Fault pattern: `FLIR4` (images with FLIR4 in name = fault)

**What it does:**
- Copies images to `data/images_labeled/normal/` and `data/images_labeled/fault/`
- You then update training script to use labeled folder

---

### **Option 3: Quick 50/50 Split (For Testing)**

✅ **Best if:** You want to quickly test the system  
✅ **Fastest:** Splits images 50/50 without manual review  

**Run this:**
```powershell
python label_images.py
```

Then choose **Option 3**

**What it does:**
- First 57 images → normal
- Last 57 images → fault
- Good for testing, not for production

---

### **Option 4: Manual Interactive Labeling (Most Accurate)**

✅ **Best if:** You want precise control  
✅ **Most accurate:** You decide each image's label  

**Run this:**
```powershell
python label_images.py
```

Then choose **Option 1** and label images one by one

---

## 🚀 **My Recommendation**

### **For Quick Demo/Testing:**
```powershell
# Use anomaly detection - works immediately!
python train_anomaly_detector.py
```

### **For Better Accuracy:**
```powershell
# Auto-split if your FLIR2xxx and FLIR4xxx represent different states
python label_images.py  # Choose option 2
```

---

## 📊 **What Happens Next**

### If you use Anomaly Detection:
1. ✅ Model trains on all your images as "normal baseline"
2. ✅ Predicts anomalies (faults) based on reconstruction error
3. ✅ Works with your current folder structure
4. ✅ Can integrate with existing sensor model

### If you use Labeling Tool:
1. Images organized into `normal/` and `fault/` folders
2. Run regular CNN training: `python train/train_image.py`
3. Get supervised classification model
4. Can train fusion model combining image + sensor

---

## 🎯 **Try This First (Recommended)**

Since you have images ready, let's train the **anomaly detector** right now:

```powershell
python train_anomaly_detector.py
```

This will:
- ✅ Work with your current folder structure
- ✅ Train in 5-10 minutes
- ✅ Give you a working image model immediately
- ✅ No manual labeling needed

Then you'll have:
- ✅ Sensor model (trained, working)
- ✅ Image model (anomaly detector)
- ✅ Can create simple fusion logic

---

## ❓ Need Help Deciding?

**Answer these questions:**

1. **Do FLIR2xxx and FLIR4xxx represent different cable states?**
   - YES → Use auto-split (Option 2)
   - NO → Use anomaly detection (Option 1)

2. **Do you have time to manually review images?**
   - YES → Use interactive labeling (Option 4)
   - NO → Use anomaly detection (Option 1)

3. **Is this for testing or final project?**
   - Testing → Use 50/50 split (Option 3)
   - Final → Use anomaly detection (Opt 1) or manual (Opt 4)

---

## 📝 **Summary**

You have **114 thermal images** ready to use!

**Fastest path to working system:**
```powershell
# Already done: Sensor model trained ✅
# Now train image model:
python train_anomaly_detector.py

# You'll have a complete dual-pipeline system!
```

**Let me know which option you'd like to try!** 🚀
