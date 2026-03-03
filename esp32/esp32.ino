#include <WiFi.h>
#include <WebServer.h>

const char* ssid = "team4";
const char* password = "12345678";

WebServer server(80);

// Giả lập giá trị sensor (sau này thay bằng đọc sensor thật)
float temperature = 18.5;
float humidity = 5.2;
int lightLevel = 350;

void handleSensor() {

  // Tạo JSON trả về
  String json = "{";
  json += "\"temperature\":" + String(temperature) + ",";
  json += "\"humidity\":" + String(humidity) + ",";
  json += "\"light\":" + String(lightLevel);
  json += "}";

  server.send(200, "application/json", json);
}

void setup() {
  Serial.begin(115200);
  delay(1000);

  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nWiFi connected!");
  Serial.print("ESP32 IP address: ");
  Serial.println(WiFi.localIP());

  // Tạo endpoint /sensor
  server.on("/sensor", HTTP_GET, handleSensor);

  server.begin();
  Serial.println("HTTP server started");
}

void loop() {
  server.handleClient();

  // (tuỳ chọn) cập nhật sensor giả lập mỗi 5s
  static unsigned long lastUpdate = 0;
  if (millis() - lastUpdate > 5000) {
    temperature += random(-5, 6) * 0.1;
    humidity += random(-5, 6) * 0.1;
    lightLevel += random(-20, 21);
    lastUpdate = millis();
  }
}