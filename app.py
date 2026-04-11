import streamlit as st
import numpy as np
from skyfield.api import load, EarthSatellite, wgs84
import requests
import plotly.graph_objects as go

st.set_page_config(page_title="OrbitAI Pro", page_icon="🚀", layout="wide")

st.title("🚀 OrbitAI Pro")
st.subheader("AI-Powered Orbital Mechanics for SmallSats & CubeSats")
st.caption("Live TLE propagation • Real-time 3D orbits")

# Sidebar controls
st.sidebar.header("Satellite Selector")
url = "https://celestrak.org/NORAD/elements/gp.php?GROUP=active&FORMAT=tle"
response = requests.get(url)

# Robust TLE parsing (this is what fixes the missing selector)
tle_lines = [line.strip() for line in response.text.strip().splitlines() if line.strip()]

sat_options = []
name_to_tle = {}

for i in range(0, len(tle_lines), 3):
    if i + 2 < len(tle_lines) and tle_lines[i]:
        name = tle_lines[i]
        sat_options.append(name)
        name_to_tle[name] = (tle_lines[i + 1], tle_lines[i + 2])

sat_name = st.sidebar.selectbox("Choose a satellite", sat_options[:30])

# Get correct TLE
line1, line2 = name_to_tle[sat_name]

hours = st.sidebar.slider("Propagate for how many hours?", 1, 72, 24)

# Run propagation
ts = load.timescale()
satellite = EarthSatellite(line1, line2, sat_name, ts)

t = ts.now() + np.linspace(0, hours, hours * 60) * 60   # minutes
geocentric = satellite.at(t)
positions = geocentric.position.km
lat, lon = wgs84.latlon_of(geocentric)

# 3D Orbit Plot
fig = go.Figure()
fig.add_trace(go.Scatter3d(
    x=positions[0], y=positions[1], z=positions[2],
    mode='lines', line=dict(color='cyan', width=4), name=sat_name
))
fig.add_trace(go.Scatter3d(
    x=[0], y=[0], z=[0], mode='markers',
    marker=dict(size=12, color='blue'), name='Earth'
))
fig.update_layout(
    title=f"Live {sat_name} Orbit — Next {hours} hours",
    scene=dict(xaxis_title='X (km)', yaxis_title='Y (km)', zaxis_title='Z (km)'),
    height=700
)
st.plotly_chart(fig, use_container_width=True)

# Ground Track
st.subheader("Ground Track (Latitude vs Longitude)")
st.line_chart({"Latitude": lat.degrees, "Longitude": lon.degrees})

st.success("✅ OrbitAI Pro Week 2 MVP is live!")
st.caption("Built as part of my AI journey • Week 2 complete")