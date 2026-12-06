/*
 * ESP32 Code for Smart Cable Health Monitor
 * Sends sensor data to the monitoring API
 * 
 * Hardware Connections:
 * - DHT22 Sensor (Temperature & Humidity) -> GPIO 4
 * - ACS712 Current Sensor -> GPIO 34 (ADC)
 * - SW-420 Vibration Sensor -> GPIO 5
 * 
 * Wi-Fi Required: Update SSID and PASSWORD below
 */

#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <DHT.h>

// ===== Wi-Fi Configuration =====
const char* ssid = "ESP32";          // Change this
const char* password = "12345678";   // Change this
const char* serverURL = "http://10.174.103.250:8000/sensor-data";  // Change YOUR_PC_IP

// ===== Pin Definitions =====
#define DHT_PIN 4           // DHT22 Data Pin
#define CURRENT_PIN 34      // Current Sensor (Analog)
#define VIBRATION_PIN 5     // Vibration Sensor (Digital)
#define DHT_TYPE DHT22

// ===== Sensor Objects =====
DHT dht(DHT_PIN, DHT_TYPE);

// ===== Global Variables =====
unsigned long lastSendTime = 0;
const unsigned long sendInterval = 3000;  // Send every 3 seconds

// ===== Setup Function =====
void setup() {
  Serial.begin(115200);
  Serial.println("\n\nSmart Cable Health Monitor - ESP32");
  Serial.println("=====================================");
  
  // Initialize sensors
  dht.begin();
  pinMode(VIBRATION_PIN, INPUT);
  
  // Connect to Wi-Fi
  connectWiFi();
}

// ===== Main Loop =====
void loop() {
  unsigned long currentTime = millis();
  
  // Send data every 3 seconds
  if (currentTime - lastSendTime >= sendInterval) {
    lastSendTime = currentTime;
    
    // Read sensors
    float temperature = readTemperature();
    float humidity = readHumidity();
    float current = readCurrent();
    int vibration = readVibration();
    
    // Display on Serial Monitor
    printSensorData(temperature, humidity, current, vibration);
    
    // Send to server
    sendSensorData(temperature, humidity, current, vibration);
  }
}

// ===== Wi-Fi Connection =====
void connectWiFi() {
  Serial.print("Connecting to WiFi");
  WiFi.begin(ssid, password);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\nWiFi Connected!");
    Serial.print("IP Address: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\nWiFi Connection Failed!");
  }
}

// ===== Read Temperature =====
float readTemperature() {
  float temp = dht.readTemperature();
  if (isnan(temp)) {
    Serial.println("Failed to read temperature!");
    return 25.0;  // Default value
  }
  return temp;
}

// ===== Read Humidity =====
float readHumidity() {
  float humid = dht.readHumidity();
  if (isnan(humid)) {
    Serial.println("Failed to read humidity!");
    return 60.0;  // Default value
  }
  return humid;
}

// ===== Read Current (ACS712) =====
float readCurrent() {
  // Read analog value (0-4095 for ESP32)
  int rawValue = analogRead(CURRENT_PIN);
  
  // Convert to voltage (0-3.3V)
  float voltage = (rawValue / 4095.0) * 3.3;
  
  // ACS712-30A: Sensitivity = 66mV/A, Zero current output = 2.5V
  // Adjust these values based on your ACS712 model:
  // - ACS712-05A: 185 mV/A
  // - ACS712-20A: 100 mV/A
  // - ACS712-30A: 66 mV/A
  
  float current = (voltage - 2.5) / 0.066;  // For ACS712-30A
  return abs(current);  // Return absolute value
}

// ===== Read Vibration =====
int readVibration() {
  // SW-420 outputs HIGH when vibration detected
  return digitalRead(VIBRATION_PIN);
}

// ===== Print Sensor Data =====
void printSensorData(float temp, float humid, float current, int vib) {
  Serial.println("\n----- Sensor Readings -----");
  Serial.print("Temperature: ");
  Serial.print(temp);
  Serial.println(" °C");
  
  Serial.print("Humidity: ");
  Serial.print(humid);
  Serial.println(" %");
  
  Serial.print("Current: ");
  Serial.print(current);
  Serial.println(" A");
  
  Serial.print("Vibration: ");
  Serial.println(vib ? "DETECTED" : "None");
  Serial.println("---------------------------");
}

// ===== Send Data to Server =====
void sendSensorData(float temp, float humid, float current, int vib) {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi not connected. Reconnecting...");
    connectWiFi();
    return;
  }
  
  HTTPClient http;
  http.begin(serverURL);
  http.addHeader("Content-Type", "application/json");
  
  // Create JSON payload
  StaticJsonDocument<200> doc;
  doc["temperature"] = temp;
  doc["humidity"] = humid;
  doc["current"] = current;
  doc["vibration"] = vib;
  
  String jsonData;
  serializeJson(doc, jsonData);
  
  // Send POST request
  int httpResponseCode = http.POST(jsonData);
  
  if (httpResponseCode > 0) {
    String response = http.getString();
    Serial.print("Server Response: ");
    Serial.println(response);
    
    // Parse response to check for fault detection
    StaticJsonDocument<512> responseDoc;
    DeserializationError error = deserializeJson(responseDoc, response);
    
    if (!error) {
      const char* status = responseDoc["status"];
      if (strcmp(status, "success") == 0) {
        // Check if fault was detected
        if (responseDoc.containsKey("prediction")) {
          const char* label = responseDoc["prediction"]["label"];
          float faultProb = responseDoc["prediction"]["fault_probability"];
          
          if (strcmp(label, "FAULT") == 0) {
            Serial.println("⚠️  FAULT DETECTED!");
            Serial.print("Fault Probability: ");
            Serial.print(faultProb * 100);
            Serial.println("%");
            
            // Optional: Trigger local alarm/LED
            // digitalWrite(LED_PIN, HIGH);
          }
        }
      }
    }
  } else {
    Serial.print("Error sending data. Code: ");
    Serial.println(httpResponseCode);
  }
  
  http.end();
}

/*
 * ========================================
 * INSTALLATION INSTRUCTIONS
 * ========================================
 * 
 * 1. Install Required Libraries in Arduino IDE:
 *    - Tools -> Manage Libraries
 *    - Install: "DHT sensor library" by Adafruit
 *    - Install: "ArduinoJson" by Benoit Blanchon
 * 
 * 2. Configure Wi-Fi:
 *    - Update ssid and password with your Wi-Fi credentials
 * 
 * 3. Configure Server URL:
 *    - Find your PC's IP address (ipconfig in Windows)
 *    - Update serverURL: "http://192.168.x.x:8000/sensor-data"
 * 
 * 4. Hardware Connections:
 *    DHT22 Sensor:
 *      - VCC -> 3.3V
 *      - GND -> GND
 *      - DATA -> GPIO 4
 *    
 *    ACS712 Current Sensor:
 *      - VCC -> 5V
 *      - GND -> GND
 *      - OUT -> GPIO 34
 *    
 *    SW-420 Vibration Sensor:
 *      - VCC -> 3.3V
 *      - GND -> GND
 *      - DO -> GPIO 5
 * 
 * 5. Upload and Monitor:
 *    - Select Board: "ESP32 Dev Module"
 *    - Select Port
 *    - Upload code
 *    - Open Serial Monitor (115200 baud)
 * 
 * ========================================
 * TROUBLESHOOTING
 * ========================================
 * 
 * Problem: WiFi connection failed
 * Solution: Check SSID and password, ensure 2.4GHz network
 * 
 * Problem: Server not responding
 * Solution: 
 *   - Ensure PC and ESP32 are on same network
 *   - Check firewall settings
 *   - Verify server is running (python api/app.py)
 *   - Test URL in browser: http://YOUR_PC_IP:8000/health
 * 
 * Problem: Sensor readings are NaN or incorrect
 * Solution:
 *   - Check sensor wiring
 *   - Verify sensor power supply
 *   - Test sensors individually
 * 
 * ========================================
 */
