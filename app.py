import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from simulation import run_simulation

# --- Page Configuration ---
st.set_page_config(
    page_title="PID Controller Simulator",
    page_icon="🌡️",
    layout="wide"
)

st.title("🌡️ PID Controller Simulator")
st.markdown("Control a virtual furnace using a PID controller. Tune the gains and compare settings in real time.")

# ─────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────
st.sidebar.header("⚙️ PID Settings — Simulation 1")
Kp1 = st.sidebar.slider("Kp", 0.0, 10.0, 2.0, 0.1, key="kp1")
Ki1 = st.sidebar.slider("Ki", 0.0,  2.0, 0.1, 0.01, key="ki1")
Kd1 = st.sidebar.slider("Kd", 0.0,  5.0, 1.0, 0.1, key="kd1")

st.sidebar.markdown("---")
st.sidebar.header("⚙️ PID Settings — Simulation 2")
Kp2 = st.sidebar.slider("Kp", 0.0, 10.0, 4.0, 0.1, key="kp2")
Ki2 = st.sidebar.slider("Ki", 0.0,  2.0, 0.3, 0.01, key="ki2")
Kd2 = st.sidebar.slider("Kd", 0.0,  5.0, 2.0, 0.1, key="kd2")

st.sidebar.markdown("---")
st.sidebar.header("🎯 Process Settings")
setpoint = st.sidebar.slider("Setpoint Temperature (°C)", 50, 250, 150, 5)
duration = st.sidebar.slider("Simulation Duration (s)",  100, 500, 200, 50)
noise    = st.sidebar.slider("Sensor Noise Level",        0.0,  5.0, 0.0, 0.5,
                              help="0 = perfect sensor. Higher = noisy like a real sensor.")

# ─────────────────────────────────────────
# RUN BOTH SIMULATIONS
# ─────────────────────────────────────────
with st.spinner("Running simulations..."):
    r1 = run_simulation(Kp1, Ki1, Kd1, setpoint, duration, noise_level=noise)
    r2 = run_simulation(Kp2, Ki2, Kd2, setpoint, duration, noise_level=noise)

time = r1["time"]

# ─────────────────────────────────────────
# HELPER: CALCULATE METRICS
# ─────────────────────────────────────────
def calc_metrics(r, sp, dur):
    final_temp    = r["temp"][-1]
    final_error   = abs(r["error"][-1])
    max_temp      = max(r["temp"])
    overshoot     = max(0, max_temp - sp)
    overshoot_pct = round((overshoot / sp) * 100, 2)
    band          = 0.02 * sp
    settled_time  = dur
    for i in range(len(r["temp"])):
        if all(abs(r["temp"][j] - sp) <= band
               for j in range(i, min(i + 50, len(r["temp"])))):
            settled_time = round(r["time"][i], 1)
            break
    return round(final_temp, 1), round(final_error, 2), overshoot_pct, settled_time

ft1, fe1, os1, st1 = calc_metrics(r1, setpoint, duration)
ft2, fe2, os2, st2 = calc_metrics(r2, setpoint, duration)

# ─────────────────────────────────────────
# METRICS TABLE
# ─────────────────────────────────────────
st.markdown("### 📊 Performance Comparison")

col1, col2, col3, col4, col5 = st.columns(5)
col1.markdown("**Metric**")
col2.markdown("**Sim 1**")
col3.markdown("**Sim 2**")
col4.markdown("**Better**")

def winner(v1, v2, lower_is_better=True):
    if lower_is_better:
        return "Sim 1 ✅" if v1 <= v2 else "Sim 2 ✅"
    return "Sim 1 ✅" if v1 >= v2 else "Sim 2 ✅"

metrics = [
    ("Final Temp (°C)",     ft1,  ft2,  False),
    ("Steady-State Error",  fe1,  fe2,  True),
    ("Overshoot (%)",       os1,  os2,  True),
    ("Settling Time (s)",   st1,  st2,  True),
]

for label, v1, v2, lib in metrics:
    c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
    c1.write(label)
    c2.write(str(v1))
    c3.write(str(v2))
    c4.write(winner(v1, v2, lib))

st.markdown("---")

# ─────────────────────────────────────────
# CHART 1: TEMPERATURE COMPARISON
# ─────────────────────────────────────────
st.markdown("### 🌡️ Temperature Response — Sim 1 vs Sim 2")

fig1 = go.Figure()
fig1.add_trace(go.Scatter(x=time, y=r1["setpoint"], mode="lines", name="Setpoint",
                           line=dict(color="gray", dash="dash", width=1.5)))
fig1.add_trace(go.Scatter(x=time, y=r1["temp"], mode="lines", name="Sim 1 Temp",
                           line=dict(color="royalblue", width=2)))
fig1.add_trace(go.Scatter(x=time, y=r2["temp"], mode="lines", name="Sim 2 Temp",
                           line=dict(color="tomato", width=2)))
fig1.update_layout(xaxis_title="Time (s)", yaxis_title="Temperature (°C)",
                   height=380, margin=dict(l=0, r=0, t=10, b=0),
                   legend=dict(orientation="h", yanchor="bottom", y=1.02))
st.plotly_chart(fig1, use_container_width=True)

# ─────────────────────────────────────────
# CHART 2: HEATER POWER COMPARISON
# ─────────────────────────────────────────
st.markdown("### ⚡ Heater Power — Sim 1 vs Sim 2")

fig2 = go.Figure()
fig2.add_trace(go.Scatter(x=time, y=r1["output"], mode="lines", name="Sim 1 Power",
                           line=dict(color="royalblue", width=2)))
fig2.add_trace(go.Scatter(x=time, y=r2["output"], mode="lines", name="Sim 2 Power",
                           line=dict(color="tomato", width=2)))
fig2.update_layout(xaxis_title="Time (s)", yaxis_title="Heater Power (%)",
                   yaxis=dict(range=[0, 105]), height=300,
                   margin=dict(l=0, r=0, t=10, b=0),
                   legend=dict(orientation="h", yanchor="bottom", y=1.02))
st.plotly_chart(fig2, use_container_width=True)

# ─────────────────────────────────────────
# CHART 3: ERROR COMPARISON
# ─────────────────────────────────────────
st.markdown("### ❌ Error Signal — Sim 1 vs Sim 2")

fig3 = go.Figure()
fig3.add_trace(go.Scatter(x=time, y=r1["error"], mode="lines", name="Sim 1 Error",
                           line=dict(color="royalblue", width=1.5)))
fig3.add_trace(go.Scatter(x=time, y=r2["error"], mode="lines", name="Sim 2 Error",
                           line=dict(color="tomato", width=1.5)))
fig3.add_hline(y=0, line_dash="dash", line_color="gray")
fig3.update_layout(xaxis_title="Time (s)", yaxis_title="Error (°C)", height=280,
                   margin=dict(l=0, r=0, t=10, b=0),
                   legend=dict(orientation="h", yanchor="bottom", y=1.02))
st.plotly_chart(fig3, use_container_width=True)

# ─────────────────────────────────────────
# CSV DOWNLOAD
# ─────────────────────────────────────────
st.markdown("---")
st.markdown("### 💾 Download Results as CSV")

df = pd.DataFrame({
    "Time (s)"         : time,
    "Sim1 Temp (°C)"   : r1["temp"],
    "Sim2 Temp (°C)"   : r2["temp"],
    "Setpoint (°C)"    : r1["setpoint"],
    "Sim1 Output (%)"  : r1["output"],
    "Sim2 Output (%)"  : r2["output"],
    "Sim1 Error (°C)"  : r1["error"],
    "Sim2 Error (°C)"  : r2["error"],
    "Sim1 P Term"      : r1["P"],
    "Sim1 I Term"      : r1["I"],
    "Sim1 D Term"      : r1["D"],
    "Sim2 P Term"      : r2["P"],
    "Sim2 I Term"      : r2["I"],
    "Sim2 D Term"      : r2["D"],
})

csv = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download CSV",
    data=csv,
    file_name="pid_simulation_results.csv",
    mime="text/csv"
)

st.markdown("---")
st.markdown("**Tips:** Use the sidebar to tune both simulations independently. "
            "Increase noise to see how a real sensor behaves. "
            "Download the CSV and open it in Excel for your report.")