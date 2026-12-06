# Quick Start Guide - Smart Cable Health Monitor

## 🚀 Get Started in 5 Steps

### Step 1: Install Dependencies (2 minutes)
```bash
cd "f:\portable cable"
pip install -r requirements.txt
```

### Step 2: Generate Sample Data (1 minute)
```bash
python utils.py
```
This creates `data/sensors.csv` with 1000 sample records.

### Step 3: Train Models (10-15 minutes)

**⚠️ For Image Model**: First add thermal images to:
- `data/images/normal/` - Normal cable images
- `data/images/fault/` - Faulty cable images

Then train:
```bash
# Train sensor model (works immediately with sample data)
python train/train_sensor.py

# Train image model (requires real images)
python train/train_image.py

# Train fusion model (requires both models + fusion dataset)
python train/train_fusion.py
```

### Step 4: Test Inference
```bash
python inference/predict.py
```

### Step 5: Run API Server
```bash
python api/app.py
```
API available at: http://localhost:8000

---

## 📝 Quick Test Commands

### Test API (Windows PowerShell)
```powershell
# Health check
Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get

# Sensor-only prediction
$body = @{
    temperature = 85.3
    humidity = 45.2
    current = 12.5
    vibration = 1
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/predict-sensors" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

### Test API (curl)
```bash
# Health check
curl http://localhost:8000/health

# Sensor-only prediction
curl -X POST http://localhost:8000/predict-sensors \
  -H "Content-Type: application/json" \
  -d '{
    "temperature": 85.3,
    "humidity": 45.2,
    "current": 12.5,
    "vibration": 1
  }'
```

---

## 📊 Working Without Real Images

If you don't have thermal images yet, you can:

1. **Use sensor-only mode** (works immediately):
```python
from inference.predict import FaultPredictor

predictor = FaultPredictor()
result = predictor.predict_from_sensors_only({
    'temperature': 85.3,
    'humidity': 45.2,
    'current': 12.5,
    'vibration': 1
})
```

2. **Download sample thermal images** from:
   - Kaggle thermal imaging datasets
   - FLIR thermal dataset
   - Generate synthetic heat maps using matplotlib

---

## 🎯 Minimum Viable Demo

For a quick demo without training:

```python
from models.sensor_model import SensorModel
import pandas as pd

# Load sample data
df = pd.read_csv('data/sensors.csv')
X = df[['temperature', 'humidity', 'current', 'vibration']]
y = df['label']

# Quick train
model = SensorModel()
model.build_model()
model.train(X, y)

# Test
result = model.predict_proba({
    'temperature': 85,
    'humidity': 45,
    'current': 12,
    'vibration': 1
})

print(f"Fault probability: {result:.2%}")
```

---

## ⚡ Troubleshooting

**Issue**: TensorFlow installation fails
**Fix**: Use CPU-only version:
```bash
pip install tensorflow-cpu==2.15.0
```

**Issue**: No thermal images available
**Fix**: Use sensor-only mode in API:
```python
POST /predict-sensors
```

**Issue**: Training takes too long
**Fix**: Reduce dataset size or use pre-trained models

---

## 📞 Quick Support

- Check `README.md` for detailed documentation
- All training scripts have helpful error messages
- API returns descriptive error responses

**Good luck! 🎉**
