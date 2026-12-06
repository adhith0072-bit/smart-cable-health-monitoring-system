"""
Block Diagram Generator for Smart Cable Health Monitor
Creates a professional system architecture diagram
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.lines as mlines

# Create figure
fig, ax = plt.subplots(1, 1, figsize=(16, 10))
ax.set_xlim(0, 16)
ax.set_ylim(0, 10)
ax.axis('off')

# Color scheme
COLOR_HARDWARE = '#FF6B6B'
COLOR_BACKEND = '#4ECDC4'
COLOR_ML = '#95E1D3'
COLOR_FRONTEND = '#F38181'
COLOR_DATA = '#FEC859'

# Title
ax.text(8, 9.5, 'SMART CABLE HEALTH MONITOR', 
        ha='center', va='center', fontsize=20, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.5', facecolor='#2C3E50', edgecolor='black', linewidth=2))
ax.text(8, 9, 'AI-Enabled IoT Fault Detection System',
        ha='center', va='center', fontsize=12, style='italic', color='#555')

# ========== LAYER 1: HARDWARE (Bottom) ==========
y_hardware = 1.5

# ESP32
esp32_box = FancyBboxPatch((0.5, y_hardware-0.3), 2, 1.2,
                           boxstyle="round,pad=0.1", 
                           facecolor=COLOR_HARDWARE, 
                           edgecolor='black', linewidth=2)
ax.add_patch(esp32_box)
ax.text(1.5, y_hardware+0.5, 'ESP32', ha='center', va='center', 
        fontsize=11, fontweight='bold')
ax.text(1.5, y_hardware+0.1, 'Microcontroller', ha='center', va='center', fontsize=8)

# Sensors
sensors_y = y_hardware
sensors = [
    ('DHT22\nTemp & Humidity', 3.5),
    ('ACS712\nCurrent Sensor', 5.5),
    ('SW-420\nVibration', 7.5),
    ('Thermal\nCamera', 9.5)
]

for sensor_name, x_pos in sensors:
    sensor_box = FancyBboxPatch((x_pos-0.6, sensors_y-0.3), 1.2, 1.2,
                                boxstyle="round,pad=0.05",
                                facecolor=COLOR_HARDWARE,
                                edgecolor='black', linewidth=1.5)
    ax.add_patch(sensor_box)
    ax.text(x_pos, sensors_y+0.3, sensor_name, ha='center', va='center',
            fontsize=8, fontweight='bold')

# WiFi Module
wifi_box = FancyBboxPatch((11.5, y_hardware-0.3), 1.5, 1.2,
                          boxstyle="round,pad=0.1",
                          facecolor=COLOR_DATA,
                          edgecolor='black', linewidth=2)
ax.add_patch(wifi_box)
ax.text(12.25, y_hardware+0.5, 'WiFi', ha='center', va='center',
        fontsize=11, fontweight='bold')
ax.text(12.25, y_hardware+0.1, 'Communication', ha='center', va='center', fontsize=8)

# Connection lines from sensors to ESP32
for _, x_pos in sensors:
    arrow = FancyArrowPatch((x_pos, y_hardware-0.4), (1.5, y_hardware-0.4),
                           arrowstyle='->', mutation_scale=15, 
                           linewidth=1.5, color='#333')
    ax.add_patch(arrow)

# ESP32 to WiFi
arrow = FancyArrowPatch((2.5, y_hardware+0.3), (11.5, y_hardware+0.3),
                       arrowstyle='->', mutation_scale=20,
                       linewidth=2, color='#2C3E50')
ax.add_patch(arrow)
ax.text(7, y_hardware+0.6, 'HTTP POST', ha='center', fontsize=8,
        bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))

# ========== LAYER 2: DATA TRANSMISSION ==========
y_transmission = 3.5

# Data Packet
data_box = FancyBboxPatch((5.5, y_transmission-0.4), 5, 1,
                          boxstyle="round,pad=0.1",
                          facecolor=COLOR_DATA,
                          edgecolor='black', linewidth=2)
ax.add_patch(data_box)
ax.text(8, y_transmission+0.3, 'JSON Data Packet', ha='center', va='center',
        fontsize=10, fontweight='bold')
ax.text(8, y_transmission-0.1, 'Temp, Humidity, Current, Vibration, Image', 
        ha='center', va='center', fontsize=7)

# Arrow from WiFi to Data
arrow = FancyArrowPatch((12.25, y_hardware+0.9), (8, y_transmission-0.5),
                       arrowstyle='->', mutation_scale=20,
                       linewidth=2.5, color='#2C3E50')
ax.add_patch(arrow)

# ========== LAYER 3: BACKEND API ==========
y_backend = 5

# FastAPI Backend
backend_box = FancyBboxPatch((3, y_backend-0.5), 10, 1.5,
                            boxstyle="round,pad=0.15",
                            facecolor=COLOR_BACKEND,
                            edgecolor='black', linewidth=2.5)
ax.add_patch(backend_box)
ax.text(8, y_backend+0.6, 'FASTAPI BACKEND SERVER', ha='center', va='center',
        fontsize=12, fontweight='bold')
ax.text(8, y_backend+0.2, 'Python REST API with CORS', ha='center', va='center', fontsize=8)

# API Endpoints
endpoints = [
    ('/predict', 4.5),
    ('/sensor-data', 6.5),
    ('/live-data', 8.5),
    ('/health', 10.5)
]
for endpoint, x_pos in endpoints:
    ax.text(x_pos, y_backend-0.2, endpoint, ha='center', va='center',
            fontsize=7, bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.9))

# Arrow from Data to Backend
arrow = FancyArrowPatch((8, y_transmission+0.6), (8, y_backend-0.6),
                       arrowstyle='->', mutation_scale=20,
                       linewidth=2.5, color='#2C3E50')
ax.add_patch(arrow)

# ========== LAYER 4: ML PIPELINE ==========
y_ml = 6.8

# ML Models
ml_models = [
    ('Sensor Model\nRandom Forest\n99.84%', 2.5),
    ('Image Model\nCNN (MobileNetV2)\n100%', 6),
    ('Fusion Model\nLogistic Regression\n100%', 9.5)
]

for model_name, x_pos in ml_models:
    model_box = FancyBboxPatch((x_pos-1, y_ml-0.4), 2, 1.3,
                               boxstyle="round,pad=0.1",
                               facecolor=COLOR_ML,
                               edgecolor='black', linewidth=2)
    ax.add_patch(model_box)
    ax.text(x_pos, y_ml+0.4, model_name, ha='center', va='center',
            fontsize=8, fontweight='bold')

# Prediction Engine
pred_box = FancyBboxPatch((12.2, y_ml-0.4), 2.2, 1.3,
                         boxstyle="round,pad=0.1",
                         facecolor='#F9CA24',
                         edgecolor='black', linewidth=2)
ax.add_patch(pred_box)
ax.text(13.3, y_ml+0.5, 'Prediction\nEngine', ha='center', va='center',
        fontsize=9, fontweight='bold')
ax.text(13.3, y_ml-0.05, 'Real-time\nAnalysis', ha='center', va='center', fontsize=7)

# Arrows from Backend to ML
for _, x_pos in ml_models:
    arrow = FancyArrowPatch((x_pos, y_backend+1), (x_pos, y_ml-0.5),
                           arrowstyle='<->', mutation_scale=15,
                           linewidth=1.5, color='#555')
    ax.add_patch(arrow)

# Arrow to Prediction Engine
arrow = FancyArrowPatch((11.5, y_ml+0.2), (12.2, y_ml+0.2),
                       arrowstyle='->', mutation_scale=20,
                       linewidth=2, color='#E74C3C')
ax.add_patch(arrow)

# ========== LAYER 5: FRONTEND ==========
y_frontend = 8.5

# Frontend Dashboards
dashboards = [
    ('Testing\nDashboard', 3, 'Manual Control'),
    ('Live Monitoring\nDashboard', 8, 'Real-time Updates'),
    ('Mobile\nApp (Future)', 13, 'Remote Access')
]

for dash_name, x_pos, subtitle in dashboards:
    dash_box = FancyBboxPatch((x_pos-1.3, y_frontend-0.4), 2.6, 1.2,
                              boxstyle="round,pad=0.1",
                              facecolor=COLOR_FRONTEND,
                              edgecolor='black', linewidth=2)
    ax.add_patch(dash_box)
    ax.text(x_pos, y_frontend+0.4, dash_name, ha='center', va='center',
            fontsize=9, fontweight='bold')
    ax.text(x_pos, y_frontend-0.05, subtitle, ha='center', va='center', fontsize=7)

# Arrows from Backend to Frontend
for _, x_pos, _ in dashboards[:2]:  # Only first 2
    arrow = FancyArrowPatch((8, y_backend+1.1), (x_pos, y_frontend-0.5),
                           arrowstyle='<->', mutation_scale=15,
                           linewidth=2, color='#9B59B6')
    ax.add_patch(arrow)
    
# Web Technologies label
ax.text(5.5, y_frontend-0.8, 'HTML/CSS/JavaScript', ha='center', fontsize=7,
        bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.8))

# ========== SIDE PANEL: OUTPUT ==========
output_y_start = 5.5

# Alert System
alert_box = FancyBboxPatch((14.2, output_y_start+1.8), 1.6, 0.8,
                          boxstyle="round,pad=0.08",
                          facecolor='#E74C3C',
                          edgecolor='black', linewidth=2)
ax.add_patch(alert_box)
ax.text(15, output_y_start+2.4, '🚨 ALERTS', ha='center', va='center',
        fontsize=9, fontweight='bold', color='white')
ax.text(15, output_y_start+2, 'Notifications', ha='center', va='center',
        fontsize=7, color='white')

# History Log
history_box = FancyBboxPatch((14.2, output_y_start+0.7), 1.6, 0.8,
                            boxstyle="round,pad=0.08",
                            facecolor='#3498DB',
                            edgecolor='black', linewidth=2)
ax.add_patch(history_box)
ax.text(15, output_y_start+1.3, '📊 LOGS', ha='center', va='center',
        fontsize=9, fontweight='bold', color='white')
ax.text(15, output_y_start+0.9, 'History', ha='center', va='center',
        fontsize=7, color='white')

# Arrows from Prediction to Output
arrow = FancyArrowPatch((13.3, y_ml+0.9), (15, output_y_start+0.6),
                       arrowstyle='->', mutation_scale=20,
                       linewidth=2, color='#E74C3C')
ax.add_patch(arrow)

# ========== LEGEND ==========
legend_elements = [
    mpatches.Patch(facecolor=COLOR_HARDWARE, edgecolor='black', label='Hardware Layer'),
    mpatches.Patch(facecolor=COLOR_DATA, edgecolor='black', label='Data Layer'),
    mpatches.Patch(facecolor=COLOR_BACKEND, edgecolor='black', label='Backend API'),
    mpatches.Patch(facecolor=COLOR_ML, edgecolor='black', label='ML Models'),
    mpatches.Patch(facecolor=COLOR_FRONTEND, edgecolor='black', label='Frontend UI'),
    mlines.Line2D([], [], color='#2C3E50', marker='>', markersize=8, 
                  label='Data Flow', linewidth=2)
]

ax.legend(handles=legend_elements, loc='upper left', fontsize=8, 
          framealpha=0.9, edgecolor='black')

# Footer
ax.text(8, 0.3, 'Smart Cable Health Monitor - Dual Pipeline ML Architecture', 
        ha='center', va='center', fontsize=10, style='italic', color='#555')
ax.text(8, 0.05, '© 2026 - Final Year Project', 
        ha='center', va='center', fontsize=8, color='#888')

plt.tight_layout()
plt.savefig('data/BLOCK_DIAGRAM.png', dpi=300, bbox_inches='tight', 
            facecolor='white', edgecolor='none')
print("\n" + "="*60)
print("BLOCK DIAGRAM CREATED SUCCESSFULLY!")
print("="*60)
print(f"\nSaved to: data/BLOCK_DIAGRAM.png")
print("\nDiagram shows:")
print("  - Hardware components (ESP32 + Sensors)")
print("  - Data transmission layer")
print("  - FastAPI backend server")
print("  - 3 ML models (99.84%, 100%, 100% accuracy)")
print("  - Frontend dashboards")
print("  - Alert and logging system")
print("="*60 + "\n")

plt.show()
