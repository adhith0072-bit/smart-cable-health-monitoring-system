# SMART CABLE HEALTH MONITOR - BLOCK DIAGRAM

## System Architecture

---

## 📊 VISUAL BLOCK DIAGRAM

**Location:** `data/BLOCK_DIAGRAM.png`

A comprehensive visual diagram showing all system components and data flow.

---

## 🏗️ TEXT-BASED BLOCK DIAGRAM

```
┌──────────────────────────────────────────────────────────────────────────┐
│                    SMART CABLE HEALTH MONITOR                            │
│              AI-Enabled IoT Fault Detection System                       │
└──────────────────────────────────────────────────────────────────────────┘

                                    ▼

┌──────────────────────────────────────────────────────────────────────────┐
│                         LAYER 1: HARDWARE                                │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐ │
│  │  DHT22  │──▶│ ACS712  │──▶│ SW-420  │──▶│ Thermal │──▶│  WiFi   │ │
│  │ Temp/   │   │ Current │   │Vibration│   │ Camera  │   │ Module  │ │
│  │ Humidity│   │ Sensor  │   │ Sensor  │   │         │   │         │ │
│  └────┬────┘   └────┬────┘   └────┬────┘   └────┬────┘   └────┬────┘ │
│       │             │              │             │             │        │
│       └─────────────┴──────────────┴─────────────┴─────────────┘        │
│                              │                                          │
│                       ┌──────▼──────┐                                   │
│                       │    ESP32    │                                   │
│                       │ Controller  │                                   │
│                       └──────┬──────┘                                   │
└──────────────────────────────┼───────────────────────────────────────────┘
                               │
                               │ HTTP POST (JSON)
                               ▼

┌──────────────────────────────────────────────────────────────────────────┐
│                    LAYER 2: DATA TRANSMISSION                            │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│                     ┌─────────────────────────┐                         │
│                     │    JSON Data Packet     │                         │
│                     │  {                      │                         │
│                     │    temperature: 85.5,   │                         │
│                     │    humidity: 45.0,      │                         │
│                     │    current: 12.5,       │                         │
│                     │    vibration: 1,        │                         │
│                     │    image: [binary]      │                         │
│                     │  }                      │                         │
│                     └────────────┬────────────┘                         │
└──────────────────────────────────┼───────────────────────────────────────┘
                                   │
                                   ▼

┌──────────────────────────────────────────────────────────────────────────┐
│                   LAYER 3: BACKEND API SERVER                            │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│                    ┌──────────────────────────┐                         │
│                    │   FASTAPI REST SERVER    │                         │
│                    │   Python 3.13            │                         │
│                    │   Port: 8000             │                         │
│                    └──────────┬───────────────┘                         │
│                               │                                          │
│         ┌────────────────────┴────────────────────┐                     │
│         │                                          │                     │
│  ┌──────▼──────┐  ┌──────────────┐  ┌───────────▼──────┐              │
│  │  /predict   │  │ /sensor-data │  │   /live-data     │              │
│  │  /health    │  │ /batch       │  │   /predict-image │              │
│  └──────┬──────┘  └──────┬───────┘  └───────────┬──────┘              │
└─────────┼────────────────┼──────────────────────┼────────────────────────┘
          │                │                      │
          └────────────────┴──────────────────────┘
                           │
                           ▼

┌──────────────────────────────────────────────────────────────────────────┐
│                     LAYER 4: ML PIPELINE                                 │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐                │
│  │   SENSOR    │    │    IMAGE    │    │   FUSION    │                │
│  │    MODEL    │    │    MODEL    │    │    MODEL    │                │
│  ├─────────────┤    ├─────────────┤    ├─────────────┤                │
│  │   Random    │    │     CNN     │    │  Logistic   │                │
│  │   Forest    │    │ MobileNetV2 │    │ Regression  │                │
│  ├─────────────┤    ├─────────────┤    ├─────────────┤                │
│  │  99.84%     │    │    100%     │    │    100%     │                │
│  │  Accuracy   │    │  Accuracy   │    │  Accuracy   │                │
│  └──────┬──────┘    └──────┬──────┘    └──────┬──────┘                │
│         │                   │                   │                        │
│         └───────────────────┴───────────────────┘                        │
│                             │                                            │
│                      ┌──────▼──────┐                                    │
│                      │  PREDICTION │                                    │
│                      │   ENGINE    │                                    │
│                      │  Real-time  │                                    │
│                      │   Analysis  │                                    │
│                      └──────┬──────┘                                    │
└─────────────────────────────┼────────────────────────────────────────────┘
                              │
                ┌─────────────┴─────────────┐
                │                           │
                ▼                           ▼

┌──────────────────────────┐    ┌──────────────────────────┐
│    ALERT SYSTEM          │    │    LOGGING SYSTEM        │
├──────────────────────────┤    ├──────────────────────────┤
│  🚨 Notifications        │    │  📊 Detection History    │
│  ⚠️  Fault Alerts        │    │  📝 Event Logs           │
│  📧 Email/SMS (Future)   │    │  📈 Analytics            │
└──────────────────────────┘    └──────────────────────────┘

                              │
                              ▼

┌──────────────────────────────────────────────────────────────────────────┐
│                    LAYER 5: FRONTEND INTERFACE                           │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌────────────────────┐  ┌────────────────────┐  ┌──────────────────┐ │
│  │   TESTING          │  │   LIVE MONITORING  │  │   MOBILE APP     │ │
│  │   DASHBOARD        │  │   DASHBOARD        │  │   (Future)       │ │
│  ├────────────────────┤  ├────────────────────┤  ├──────────────────┤ │
│  │  Manual Controls   │  │  Real-time Updates │  │  Remote Access   │ │
│  │  Slider Inputs     │  │  Auto-refresh 3s   │  │  Push Alerts     │ │
│  │  Test Scenarios    │  │  Notifications     │  │  Analytics       │ │
│  │  Image Upload      │  │  History Log       │  │                  │ │
│  └────────────────────┘  └────────────────────┘  └──────────────────┘ │
│                                                                          │
│  Technologies: HTML5, CSS3, JavaScript, Bootstrap                       │
└──────────────────────────────────────────────────────────────────────────┘

                              │
                              ▼

                    ┌──────────────────┐
                    │   END USERS      │
                    │  - Operators     │
                    │  - Engineers     │
                    │  - Managers      │
                    └──────────────────┘
```

---

## 🔄 DATA FLOW DIAGRAM

```
┌─────────┐     ┌─────────┐     ┌─────────┐     ┌─────────┐
│ Sensors │ ──▶ │  ESP32  │ ──▶ │  WiFi   │ ──▶ │ Backend │
└─────────┘     └─────────┘     └─────────┘     └────┬────┘
                                                      │
                                                      ▼
                                            ┌──────────────────┐
                                            │   ML Pipeline    │
                                            │   3 Models       │
                                            └────┬─────────────┘
                                                 │
                              ┌──────────────────┴──────────────────┐
                              ▼                                     ▼
                    ┌──────────────────┐                 ┌──────────────────┐
                    │   Alert if       │                 │   Update         │
                    │   FAULT          │                 │   Dashboard      │
                    └──────────────────┘                 └──────────────────┘
```

---

## 🏢 COMPONENT BREAKDOWN

### **Hardware Layer**
- **ESP32**: Main microcontroller (Wi-Fi enabled)
- **DHT22**: Temperature & Humidity sensor
- **ACS712**: Current measurement sensor
- **SW-420**: Vibration detection sensor
- **Thermal Camera**: Infrared imaging (optional)

### **Communication Layer**
- **Protocol**: HTTP/HTTPS
- **Format**: JSON
- **Frequency**: Real-time (3-second intervals)
- **Network**: Wi-Fi 2.4GHz

### **Backend Layer**
- **Framework**: FastAPI (Python)
- **Server**: Uvicorn ASGI
- **Port**: 8000
- **Features**: CORS enabled, RESTful API

### **ML Pipeline**
1. **Sensor Model**
   - Algorithm: Random Forest
   - Inputs: 4 features
   - Accuracy: 99.84%
   
2. **Image Model**
   - Architecture: CNN (MobileNetV2)
   - Input: 224x224 RGB images
   - Accuracy: 100%
   
3. **Fusion Model**
   - Algorithm: Logistic Regression
   - Inputs: Combined predictions
   - Accuracy: 100%

### **Frontend Layer**
- **Testing Dashboard**: Manual input and testing
- **Live Dashboard**: Real-time monitoring
- **Technologies**: HTML, CSS, JavaScript
- **Features**: Responsive, dark theme, notifications

---

## 🎯 KEY FEATURES

1. **Real-time Monitoring**: Updates every 3 seconds
2. **Dual-Pipeline ML**: Image + Sensor fusion
3. **High Accuracy**: 99%+ accuracy across all models
4. **Instant Alerts**: Notifications on fault detection
5. **Historical Data**: Complete detection logs
6. **IoT Integration**: ESP32 wireless connectivity
7. **Web Interface**: Accessible from any browser
8. **Scalable**: Designed for expansion

---

## 📈 TECHNICAL SPECIFICATIONS

| Component | Specification |
|-----------|--------------|
| **Microcontroller** | ESP32 (240MHz dual-core) |
| **Sensors** | DHT22, ACS712, SW-420 |
| **Communication** | WiFi 802.11 b/g/n |
| **Backend** | Python 3.13, FastAPI |
| **ML Framework** | TensorFlow 2.x, scikit-learn |
| **Frontend** | HTML5, CSS3, ES6+ |
| **Database** | CSV (expandable to SQL) |
| **Update Rate** | 3 seconds |
| **API Latency** | <100ms |

---

## 🔐 SECURITY FEATURES

- CORS enabled for authorized domains
- Input validation on all endpoints
- Secure Wi-Fi authentication
- Rate limiting (future)
- User authentication (future)

---

## 🚀 DEPLOYMENT OPTIONS

1. **Local Deployment** (Current)
   - PC as server
   - ESP32 on local network
   - Dashboard via localhost

2. **Cloud Deployment** (Future)
   - AWS/Azure/GCP hosting
   - IoT device management
   - Remote monitoring

3. **Edge Deployment** (Future)
   - Raspberry Pi server
   - Local ML inference
   - Reduced latency

---

## 📊 PERFORMANCE METRICS

| Metric | Value |
|--------|-------|
| **Sensor Model Accuracy** | 99.84% |
| **Image Model Accuracy** | 100% |
| **Fusion Model Accuracy** | 100% |
| **Response Time** | <100ms |
| **Data Update Rate** | 3 seconds |
| **Model Inference Time** | ~50ms |
| **API Throughput** | 100+ req/sec |

---

## 📝 FUTURE ENHANCEMENTS

- [ ] Mobile application (iOS/Android)
- [ ] Email/SMS notifications
- [ ] Cloud database integration
- [ ] Historical analytics dashboard
- [ ] Multiple cable monitoring
- [ ] Predictive maintenance
- [ ] Integration with SCADA systems

---

**Created for:** Final Year Project  
**Technology:** IoT + AI/ML  
**Year:** 2026  

**Diagram Location:** `data/BLOCK_DIAGRAM.png`
