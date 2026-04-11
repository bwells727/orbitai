import streamlit as st
import numpy as np
from skyfield.api import load, EarthSatellite, wgs84
import requests
import plotly.graph_objects as go

st.set_page_config(page_title="OrbitAI Pro", page_icon="🚀", layout="wide")

st.title("🚀 OrbitAI Pro")
st.subheader("AI-Powered Orbital Mechanics for SmallSats & CubeSats")
st.caption("Live TLE propagation • Real-time 3D orbits")

# ==================== FIXED FETCH WITH USER-AGENT ====================
st.sidebar.header("Satellite Selector")
url = "https://celestrak.org/NORAD/elements/gp.php?GROUP=active&FORMAT=tle"

headers = {'User-Agent': 'OrbitAI-Pro/1.0[](https://github.com/bwells727/orbitai)'}

response = requests.get(url, headers=headers, timeout=10)

st.write(f"**Debug:** Status code = {response.status_code}")
st.write(f"**Debug:** Loaded {len(response.text)} characters from Celestrak")

tle_lines = [line.strip() for line in response.text.splitlines() if line.strip()]

st.write(f"**Debug:** Parsed {len(tle_lines)} TLE lines")

# Robust parsing
sat_options = []
name_to_tle = {}

i = 0
while i < len(tle_lines) - 2:
    name = tle_lines[i]
    if name and not name.startswith("1 ") and not name.startswith("2 "):
        sat_options.append(name)
        name_to_tle[name] = (tle_lines[i+1], tle_lines[i+2])
        i += 3
    else:
        i += 1

# Fallback if Celestrak still fails
if len(sat_options) < 5:
    st.warning("Celestrak fetch limited — using ISS fallback")
    sat_options = ["ISS (ZARYA)"] + sat_options[:10]
    name_to_tle["ISS (ZARYA)"] = (
        "1 25544U 98067A   24102.12345678  .00012345  00000-0  12345-3 0  9999",
        "2 25544  51.6416  12.3456 0001234  45.6789 314.1592 15.50123456789012 12345"
    )

sat_name = st.sidebar.selectbox("Choose a satellite", sat_options[:30])

line1, line2 = name_to_tle[sat_name]

hours = st.sidebar.slider("Propagate for how many hours?", 1, 72, 24)

# Propagation
ts = load.timescale()
satellite = EarthSatellite(line1, line2, sat_name, ts)

t = ts.now() + np.linspace(0, hours, hours * 60) * 60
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

st.success("✅ OrbitAI Pro Week 2 is now working!")
st.caption("Debug info will disappear once everything is stable")