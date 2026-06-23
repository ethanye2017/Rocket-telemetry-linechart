import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="Rocket Telemetry Grapher", layout="wide")

st.title("🚀 Rocket Telemetry Grapher")
st.write("Type rocket info, then choose which data lines to show.")

st.sidebar.header("Rocket Info")

rocket_name = st.sidebar.text_input("Rocket name", "G80 Test Rocket")
burn_time = st.sidebar.number_input("Motor burn time (seconds)", 0.1, 20.0, 2.5)
max_time = st.sidebar.number_input("Graph time (seconds)", 1.0, 120.0, 30.0)
max_thrust = st.sidebar.number_input("Max thrust (N)", 1.0, 500.0, 120.0)
rocket_mass = st.sidebar.number_input("Rocket mass (kg)", 0.05, 20.0, 0.7)
drag_strength = st.sidebar.slider("Drag strength", 0.0, 1.0, 0.12)

show_altitude = st.sidebar.checkbox("Show altitude", True)
show_speed = st.sidebar.checkbox("Show speed", True)
show_acceleration = st.sidebar.checkbox("Show acceleration", True)
show_thrust = st.sidebar.checkbox("Show thrust", True)
show_battery = st.sidebar.checkbox("Show battery", True)

dt = 0.1
times = np.arange(0, max_time + dt, dt)

altitude = []
speed = []
acceleration = []
thrust = []
battery = []

v = 0
h = 0
g = 9.81

for t in times:
    if t <= burn_time:
        current_thrust = max_thrust * np.sin((t / burn_time) * np.pi)
    else:
        current_thrust = 0

    drag = drag_strength * v * abs(v)
    a = (current_thrust / rocket_mass) - g - drag

    v = v + a * dt
    h = h + v * dt

    if h < 0:
        h = 0
        v = 0

    altitude.append(h)
    speed.append(v)
    acceleration.append(a)
    thrust.append(current_thrust)
    battery.append(max(0, 100 - t * 0.4))

df = pd.DataFrame({
    "Time (s)": times,
    "Altitude (m)": altitude,
    "Speed (m/s)": speed,
    "Acceleration (m/s²)": acceleration,
    "Thrust (N)": thrust,
    "Battery (%)": battery
})

st.subheader(rocket_name)

selected_data = []

if show_altitude:
    selected_data.append("Altitude (m)")
if show_speed:
    selected_data.append("Speed (m/s)")
if show_acceleration:
    selected_data.append("Acceleration (m/s²)")
if show_thrust:
    selected_data.append("Thrust (N)")
if show_battery:
    selected_data.append("Battery (%)")

if selected_data:
    long_df = df.melt(
        id_vars="Time (s)",
        value_vars=selected_data,
        var_name="Data",
        value_name="Value"
    )

    fig = px.line(
        long_df,
        x="Time (s)",
        y="Value",
        color="Data",
        title="Rocket Telemetry Line Graph"
    )

    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("Choose at least one data line.")

st.subheader("Data Table")
st.dataframe(df)
