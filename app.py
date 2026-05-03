from fastapi import FastAPI
import pickle
import numpy as np

app = FastAPI()

# Load model
with open("model.pkl", "rb") as f:
    model = pickle.load(f)

print("MODEL LOADED SUCCESSFULLY")
@app.get("/")
def home():
    return {"message": "Traffic Prediction API Running"}

@app.post("/predict")
def predict(hour: int, vehicle_count: int, avg_speed: float, weather: int):
    try:
        # Feature engineering (same as training)
        is_peak = 1 if (7 <= hour <= 10 or 17 <= hour <= 20) else 0
        density = vehicle_count / (avg_speed + 1)

        data = np.array([[hour, vehicle_count, avg_speed, weather, is_peak, density]])

        prediction = model.predict(data)[0]

        # Signal logic
        if prediction > 80:
            signal = 90
        elif prediction > 50:
            signal = 60
        else:
            signal = 30

        return {
            "congestion": round(prediction, 2),
            "green_signal_time": signal
        }

    except Exception as e:
        return {"error": str(e)}
    print("MODEL LOADED")