from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
import os

app = FastAPI()

LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_URL = "https://openrouter.ai/api/v1/chat/completions"

# 🔧 ĐỔI IP ESP32 Ở ĐÂY
ESP32_URL = "http://192.168.137.24/sensor"

latest_sensor_data = None

class SensorData(BaseModel):
    temperature: float
    humidity: float
    light: int


@app.get("/")
def root():
    return {"message": "LLM API running"}


@app.post("/analyze")
def analyze():
    global latest_sensor_data

    try:
        # 1️⃣ Server gọi xuống ESP32
        esp_response = requests.get(ESP32_URL, timeout=5)

        if esp_response.status_code != 200:
            raise HTTPException(status_code=500, detail="Cannot get data from ESP32")

        sensor_json = esp_response.json()

        # 2️⃣ Validate dữ liệu
        data = SensorData(**sensor_json)
        latest_sensor_data = data

    except Exception:
        raise HTTPException(status_code=500, detail="ESP32 not reachable")

    # ⚠️ GIỮ NGUYÊN PROMPT CỦA BẠN
    prompt = f"""
    Sensor data:
    Temperature: {data.temperature}
    Humidity: {data.humidity}
    Light: {data.light}

    Just answer. 
    Regarding hydroponic cabbage cultivation:
    - Are there any unusual environmental conditions? 
    - Are there any potential diseases? 
    - What can be done to improve the situation?
    """

    response = requests.post(
        LLM_URL,
        headers={
            "Authorization": f"Bearer {LLM_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "google/gemma-3-4b-it",
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
    )

    if response.status_code != 200:
        raise HTTPException(status_code=500, detail="LLM API error")

    result = response.json()

    return {
        "sensor_received": data,
        "analysis": result["choices"][0]["message"]["content"]
    }
