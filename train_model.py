import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
import pickle

# Load data
df = pd.read_csv("data.csv")

# ---------- FEATURE ENGINEERING ----------
df["is_peak"] = df["hour"].apply(lambda x: 1 if (7 <= x <= 10 or 17 <= x <= 20) else 0)
df["density"] = df["vehicle_count"] / (df["avg_speed"] + 1)

# Features
X = df[['hour', 'vehicle_count', 'avg_speed', 'weather', 'is_peak', 'density']]
y = df['congestion']

# Train model
model = RandomForestRegressor(n_estimators=100)
model.fit(X, y)

# ---------- EVALUATION ----------
pred = model.predict(X)
mae = mean_absolute_error(y, pred)
print("✅ Model trained")
print("📊 MAE:", round(mae, 2))

# Save model
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)
    print("FEATURES USED:", X.columns)