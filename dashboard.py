import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import random
from streamlit_autorefresh import st_autorefresh
from geopy.geocoders import Nominatim

# Auto refresh
st_autorefresh(interval=5000, key="refresh")

st.set_page_config(page_title="Traffic AI System", layout="wide")

st.title("🚦 AI Smart Traffic System")
st.markdown("### Real-time Traffic Monitoring & Adaptive Signal Control")

# Sidebar
st.sidebar.header("⚙️ Control Panel")

location_input = st.sidebar.text_input("📍 Location", "Bangalore")
hour = st.sidebar.slider("Hour", 0, 23, 12)
vehicle_count = st.sidebar.number_input("Vehicles", 0, 500, 50)
avg_speed = st.sidebar.slider("Speed (km/h)", 0, 100, 60)
weather = st.sidebar.selectbox("Weather", ["Clear", "Rain"])

weather_val = 0 if weather == "Clear" else 1

manual_signal = st.sidebar.checkbox("Manual Signal Control")

# Geolocation
geolocator = Nominatim(user_agent="traffic_app")
try:
    loc = geolocator.geocode(location_input)
    if loc:
        lat, lon = loc.latitude, loc.longitude
    else:
        lat, lon = 12.9716, 77.5946
except:
    lat, lon = 12.9716, 77.5946

# API call
try:
    res = requests.post(
        "http://127.0.0.1:8000/predict",
        params={
            "hour": hour,
            "vehicle_count": vehicle_count,
            "avg_speed": avg_speed,
            "weather": weather_val
        }
    )
    result = res.json()
except:
    st.error("API not running")
    st.stop()

# Values
congestion = result.get("congestion", 0)

if manual_signal:
    signal = st.sidebar.slider("Signal Time", 10, 120, 60)
else:
    signal = result.get("green_signal_time", 60)

# Status
if congestion > 80:
    status = "🔴 Heavy Traffic"
elif congestion > 50:
    status = "🟡 Moderate Traffic"
else:
    status = "🟢 Smooth Traffic"

# Metrics
col1, col2, col3 = st.columns(3)
col1.metric("Congestion", congestion)
col2.metric("Signal Time", f"{signal}s")
col3.metric("Status", status)

st.progress(int(congestion))

# Map
st.subheader("🗺️ Traffic Map")
data = pd.DataFrame({
    "lat": [lat + random.uniform(-0.01, 0.01) for _ in range(vehicle_count // 5 + 1)],
    "lon": [lon + random.uniform(-0.01, 0.01) for _ in range(vehicle_count // 5 + 1)],
})
st.map(data)

# Graph
st.subheader("📊 Traffic Trend")
if "history" not in st.session_state:
    st.session_state.history = []

st.session_state.history.append(congestion)

df = pd.DataFrame({
    "Time": list(range(len(st.session_state.history))),
    "Congestion": st.session_state.history
})

fig = px.line(df, x="Time", y="Congestion")
st.plotly_chart(fig, use_container_width=True)

# Decision explanation
st.subheader("🧠 Decision")
if manual_signal:
    st.info("Manual control enabled")
elif congestion > 80:
    st.error("High congestion → Increase signal time")
elif congestion > 50:
    st.warning("Moderate traffic → Balance signal")
else:
    st.success("Smooth traffic → Reduce signal time")