 #include <WiFi.h>
#include <HTTPClient.h>
#include "DHT.h"

// -------- WIFI CONFIG --------
const char* ssid = "ESP32";          // 🔁 Your hotspot name
const char* password = "12345678";   // 🔁 Your hotspot password

// -------- SERVER URL --------
const char* serverName = "http://10.174.103.250:8000/sensor-data"; 
// 🔁 CHANGE to your laptop IP

// -------- DHT11 --------
#define DHTPIN 4
#define DHTTYPE DHT11
DHT dht(DHTPIN, DHTTYPE);

// -------- ACS712 --------
#define ACS_PIN 34

// -------- SW420 --------
#define VIB_PIN 27

void setup() {
  Serial.begin(115200);

  dht.begin();
  pinMode(VIB_PIN, INPUT);

  // -------- WIFI CONNECT --------
  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");

  int attempts = 0;

  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(500);
    Serial.print(".");
    attempts++;
  }

  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\n✅ WiFi Connected!");
    Serial.print("IP Address: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\n❌ WiFi FAILED!");
  }
}

void loop() {

  // -------- SENSOR READ --------
  float temp = dht.readTemperature();
  float hum = dht.readHumidity();
  int raw = analogRead(ACS_PIN);

// Convert to voltage
float voltage = raw * (3.3 / 4095.0);

// ACS712 offset ~2.5V (no current)
float current = (voltage - 2.5) / 0.185;  // for ACS712-5A

// Make positive
if (current < 0) current = -current;
  int vibration = digitalRead(VIB_PIN);

  // Fix NaN issue
if (isnan(temp) || isnan(hum)) {
  Serial.println("DHT Error! Skipping...");
  delay(2000);
  return;  // skip sending
}
  // -------- PRINT --------
  Serial.println("\n------ SENSOR DATA ------");

  Serial.print("Temperature: ");
  Serial.print(temp);
  Serial.println(" °C");

  Serial.print("Humidity: ");
  Serial.print(hum);
  Serial.println(" %");

  Serial.print("Current (Raw): ");
  Serial.println(current);

  if (vibration == 1) {
    Serial.println("Vibration: DETECTED");
  } else {
    Serial.println("Vibration: NO");
  }

  Serial.println("-------------------------");

  // -------- SEND DATA --------
  if (WiFi.status() == WL_CONNECTED) {

    HTTPClient http;
    http.begin(serverName);
    http.addHeader("Content-Type", "application/json");

String jsonData = "{";
jsonData += "\"temperature\":" + String(temp) + ",";
jsonData += "\"humidity\":" + String(hum) + ",";
jsonData += "\"current\":" + String(current) + ",";
jsonData += "\"vibration\":" + String(vibration);
jsonData += "}";

Serial.println("JSON:");
Serial.println(jsonData);

    int response = http.POST(jsonData);

    Serial.print("Server Response: ");
    Serial.println(response);

    http.end();

  } else {
    Serial.println("⚠ WiFi not connected!");
  }

  delay(5000); // send every 5 sec
}