"""
app.py  ——  Spy Detector AI Dashboard
Run with:  python -m streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib, json, sys, os, time
from datetime import datetime
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

sys.path.insert(0, os.path.dirname(__file__))
from scanner.network_scanner import demo_scan, try_live_scan, extract_features

# ─────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Spy Detector AI",
    page_icon="🕵️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────
# CSS — FULL REDESIGN
# ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Exo+2:wght@300;400;600;700;900&family=Share+Tech+Mono&family=Rajdhani:wght@400;600;700&display=swap');

/* ── BASE ── */
html, body, [class*="css"] {
  font-family: 'Rajdhani', sans-serif;
  background: #020810;
  color: #e0eeff;
}

/* ── ANIMATED BACKGROUND GRID ── */
[data-testid="stAppViewContainer"] {
  background:
    linear-gradient(rgba(0,200,255,0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0,200,255,0.03) 1px, transparent 1px),
    radial-gradient(ellipse at 20% 50%, rgba(0,100,255,0.08) 0%, transparent 60%),
    radial-gradient(ellipse at 80% 20%, rgba(0,200,150,0.06) 0%, transparent 50%),
    #020810;
  background-size: 40px 40px, 40px 40px, 100% 100%, 100% 100%;
}

/* ── SIDEBAR ── */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #040f1e 0%, #071628 60%, #040f1e 100%) !important;
  border-right: 1px solid rgba(0,200,255,0.2) !important;
}
[data-testid="stSidebar"] * {
  color: #c0d8f0 !important;
}
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stRadio label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] div {
  color: #c0d8f0 !important;
  font-size: 14px !important;
  font-weight: 500 !important;
}
[data-testid="stSidebar"] h3 {
  color: #00d4ff !important;
  font-size: 16px !important;
  font-weight: 700 !important;
}
[data-testid="stSidebar"] .stCheckbox label {
  color: #c0d8f0 !important;
}

/* ── HEADER ── */
.spy-header {
  background: linear-gradient(135deg, #020d1f 0%, #041828 50%, #020d1f 100%);
  border: 1px solid rgba(0,212,255,0.3);
  border-radius: 16px;
  padding: 24px 36px;
  margin-bottom: 28px;
  position: relative;
  overflow: hidden;
  box-shadow: 0 0 40px rgba(0,212,255,0.1), inset 0 1px 0 rgba(255,255,255,0.05);
}
.spy-header::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 2px;
  background: linear-gradient(90deg, transparent, #00d4ff, #00ff88, #00d4ff, transparent);
}
.spy-header::after {
  content: '🔍';
  position: absolute; right: 36px; top: 50%;
  transform: translateY(-50%);
  font-size: 64px; opacity: 0.08;
}
.spy-title {
  font-family: 'Exo 2', sans-serif;
  font-size: 36px; font-weight: 900;
  background: linear-gradient(135deg, #00d4ff 0%, #00ff88 50%, #00d4ff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: 4px;
  text-transform: uppercase;
}
.spy-subtitle {
  font-family: 'Share Tech Mono', monospace;
  font-size: 13px; color: #4a9fc0;
  letter-spacing: 3px; margin-top: 6px;
  text-transform: uppercase;
}
.live-indicator {
  display: inline-flex; align-items: center; gap: 8px;
  background: rgba(0,255,136,0.1);
  border: 1px solid rgba(0,255,136,0.3);
  border-radius: 20px; padding: 4px 14px;
  margin-top: 10px;
}
.live-dot {
  width: 8px; height: 8px; border-radius: 50%;
  background: #00ff88;
  box-shadow: 0 0 8px #00ff88;
  animation: blink 1.2s infinite;
}
@keyframes blink {
  0%,100%{opacity:1} 50%{opacity:0.3}
}

/* ── 3D METRIC CARDS ── */
.metric-3d {
  background: linear-gradient(145deg, #0a1f35, #071525);
  border-radius: 16px;
  padding: 24px 20px;
  text-align: center;
  position: relative;
  overflow: hidden;
  border: 1px solid rgba(255,255,255,0.05);
  box-shadow:
    0 8px 32px rgba(0,0,0,0.4),
    0 2px 8px rgba(0,0,0,0.3),
    inset 0 1px 0 rgba(255,255,255,0.07),
    inset 0 -1px 0 rgba(0,0,0,0.3);
  transform: perspective(800px) rotateX(2deg);
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}
.metric-3d:hover {
  transform: perspective(800px) rotateX(0deg) translateY(-4px);
  box-shadow: 0 16px 48px rgba(0,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.1);
}
.metric-3d::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 3px;
  border-radius: 16px 16px 0 0;
}
.m-blue::before  { background: linear-gradient(90deg, #00d4ff, #0088cc); box-shadow: 0 0 20px #00d4ff; }
.m-green::before { background: linear-gradient(90deg, #00ff88, #00cc66); box-shadow: 0 0 20px #00ff88; }
.m-red::before   { background: linear-gradient(90deg, #ff4444, #cc0000); box-shadow: 0 0 20px #ff4444; }
.m-yellow::before{ background: linear-gradient(90deg, #ffcc00, #ff9900); box-shadow: 0 0 20px #ffcc00; }

.metric-3d .m-label {
  font-family: 'Share Tech Mono', monospace;
  font-size: 11px; letter-spacing: 3px;
  text-transform: uppercase; color: #4a7fa5;
  margin-bottom: 8px;
}
.metric-3d .m-value {
  font-family: 'Exo 2', sans-serif;
  font-size: 52px; font-weight: 900; line-height: 1;
  margin: 4px 0;
}
.m-blue  .m-value { color: #00d4ff; text-shadow: 0 0 30px rgba(0,212,255,0.6), 0 0 60px rgba(0,212,255,0.2); }
.m-green .m-value { color: #00ff88; text-shadow: 0 0 30px rgba(0,255,136,0.6), 0 0 60px rgba(0,255,136,0.2); }
.m-red   .m-value { color: #ff4444; text-shadow: 0 0 30px rgba(255,68,68,0.6), 0 0 60px rgba(255,68,68,0.2); }
.m-yellow .m-value{ color: #ffcc00; text-shadow: 0 0 30px rgba(255,204,0,0.6), 0 0 60px rgba(255,204,0,0.2); }

/* ── DEVICE CARDS 3D ── */
.dev-card {
  background: linear-gradient(135deg, #071828 0%, #0a1f30 100%);
  border-radius: 14px;
  padding: 20px 24px;
  margin-bottom: 14px;
  border: 1px solid rgba(255,255,255,0.05);
  border-left: 4px solid transparent;
  box-shadow: 0 4px 24px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.05);
  position: relative; overflow: hidden;
  transition: transform 0.2s;
}
.dev-card::before {
  content: '';
  position: absolute; top: 0; right: 0;
  width: 120px; height: 120px;
  border-radius: 50%;
  opacity: 0.04;
}
.dev-card.safe    { border-left-color: #00ff88; }
.dev-card.safe::before { background: #00ff88; }
.dev-card.suspicious {
  border-left-color: #ff4444;
  background: linear-gradient(135deg, #1a0808 0%, #0f1520 100%);
  box-shadow: 0 4px 24px rgba(255,68,68,0.1), inset 0 1px 0 rgba(255,255,255,0.03);
}
.dev-card.suspicious::before { background: #ff4444; }
.dev-card.unknown { border-left-color: #ffcc00; }
.dev-card.unknown::before { background: #ffcc00; }

.dev-name {
  font-family: 'Exo 2', sans-serif;
  font-size: 17px; font-weight: 700;
  color: #e0eeff; margin-bottom: 8px;
  letter-spacing: 1px;
}
.dev-info {
  font-family: 'Rajdhani', sans-serif;
  font-size: 14px; color: #6a9fc0;
  margin: 3px 0; font-weight: 500;
}
.dev-info b { color: #b0d0f0; font-weight: 600; }

.badge {
  display: inline-block; padding: 5px 16px;
  border-radius: 20px; font-size: 11px;
  font-family: 'Share Tech Mono', monospace;
  letter-spacing: 2px; text-transform: uppercase;
  font-weight: 700;
}
.b-safe       { background: rgba(0,255,136,0.12); color: #00ff88; border: 1px solid rgba(0,255,136,0.4); }
.b-suspicious { background: rgba(255,68,68,0.15);  color: #ff6666; border: 1px solid rgba(255,68,68,0.5); }
.b-unknown    { background: rgba(255,204,0,0.12);  color: #ffcc00; border: 1px solid rgba(255,204,0,0.4); }

.threat-score-val {
  font-family: 'Exo 2', sans-serif;
  font-size: 28px; font-weight: 900;
  line-height: 1;
}
.threat-bar-bg {
  background: rgba(255,255,255,0.05);
  border-radius: 6px; height: 6px;
  margin-top: 14px; overflow: hidden;
}
.threat-bar-fill {
  height: 100%; border-radius: 6px;
}

/* ── SECTION TITLES ── */
.sec-title {
  font-family: 'Exo 2', sans-serif;
  font-size: 15px; font-weight: 700;
  color: #00d4ff; letter-spacing: 3px;
  text-transform: uppercase;
  border-bottom: 1px solid rgba(0,212,255,0.15);
  padding-bottom: 10px; margin: 28px 0 18px;
  display: flex; align-items: center; gap: 10px;
}

/* ── ALERT BANNER ── */
.alert-box {
  background: linear-gradient(135deg, #1f0505 0%, #150a0a 100%);
  border: 1px solid rgba(255,68,68,0.4);
  border-left: 4px solid #ff4444;
  border-radius: 12px; padding: 16px 22px;
  margin-bottom: 20px;
  box-shadow: 0 4px 20px rgba(255,68,68,0.1);
  display: flex; align-items: center; gap: 14px;
}
.alert-text { font-size: 15px; color: #ff8888; font-weight: 600; }
.alert-text b { color: #ff4444; font-size: 16px; }

/* ── SCAN BUTTON ── */
.stButton > button {
  background: linear-gradient(135deg, #003d5c, #005580) !important;
  color: #00d4ff !important;
  border: 1px solid rgba(0,212,255,0.5) !important;
  border-radius: 10px !important;
  font-family: 'Exo 2', sans-serif !important;
  font-size: 14px !important; font-weight: 700 !important;
  letter-spacing: 3px !important;
  padding: 14px 28px !important;
  text-transform: uppercase !important;
  box-shadow: 0 4px 20px rgba(0,100,200,0.3), inset 0 1px 0 rgba(255,255,255,0.1) !important;
  transition: all 0.2s !important;
}
.stButton > button:hover {
  background: linear-gradient(135deg, #005580, #0077aa) !important;
  box-shadow: 0 8px 30px rgba(0,150,255,0.4), 0 0 0 1px rgba(0,212,255,0.3) !important;
  transform: translateY(-2px) !important;
}

/* ── TABS ── */
.stTabs [data-baseweb="tab-list"] {
  background: rgba(255,255,255,0.02) !important;
  border-radius: 10px !important; padding: 4px !important;
  border: 1px solid rgba(255,255,255,0.05) !important;
}
.stTabs [data-baseweb="tab"] {
  font-family: 'Exo 2', sans-serif !important;
  font-size: 13px !important; font-weight: 600 !important;
  letter-spacing: 1px !important; color: #5a8aaa !important;
  border-radius: 8px !important;
}
.stTabs [aria-selected="true"] {
  background: rgba(0,212,255,0.1) !important;
  color: #00d4ff !important;
}

/* ── INFO BOXES ── */
.info-box {
  background: linear-gradient(135deg, #071828, #091e30);
  border: 1px solid rgba(0,212,255,0.15);
  border-radius: 14px; padding: 22px 26px;
  margin-bottom: 14px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.3), inset 0 1px 0 rgba(255,255,255,0.04);
}
.info-box-title {
  font-family: 'Exo 2', sans-serif;
  font-size: 16px; font-weight: 700;
  color: #00d4ff; margin-bottom: 8px;
  letter-spacing: 1px;
}
.info-box-text {
  font-size: 14px; color: #7aaac8;
  line-height: 1.8; font-weight: 500;
}

::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #020810; }
::-webkit-scrollbar-thumb { background: #1a3a5c; border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────
# LOAD MODEL
# ─────────────────────────────────────────────────────────────────
@st.cache_resource
def load_model():
    try:
        model  = joblib.load("model/rf_model.pkl")
        scaler = joblib.load("model/scaler.pkl")
        with open("model/metrics.json") as f:
            metrics = json.load(f)
        return model, scaler, metrics
    except FileNotFoundError:
        return None, None, None

model, scaler, metrics = load_model()

FEATURE_COLS = [
    "device_type","port_count","has_camera_port",
    "has_telnet","has_smb","is_known_manufacturer",
    "traffic_mb","signal_strength",
]

def predict_device(features):
    if model is None:
        return "Unknown", 50.0
    X   = np.array([[features[c] for c in FEATURE_COLS]])
    X_s = scaler.transform(X)
    pred  = model.predict(X_s)[0]
    proba = model.predict_proba(X_s)[0]
    score = round(proba[1] * 100, 1)
    if pred == 0 and score < 30:   status = "Safe"
    elif pred == 1 or score >= 60: status = "Suspicious"
    else:                           status = "Unknown"
    return status, score

# ─────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding:16px 0 24px;
                border-bottom:1px solid rgba(0,212,255,0.15); margin-bottom:20px;'>
      <div style='font-family:Exo 2,sans-serif; font-size:22px; font-weight:900;
                  background:linear-gradient(135deg,#00d4ff,#00ff88);
                  -webkit-background-clip:text; -webkit-text-fill-color:transparent;
                  letter-spacing:4px;'>SPY DETECTOR</div>
      <div style='font-family:Share Tech Mono,monospace; font-size:10px;
                  color:#2a6a8a; letter-spacing:3px; margin-top:6px;'>
        AI SECURITY SYSTEM v1.0
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### ⚙️ Scan Settings")
    scan_mode = st.radio(
        "Scan Mode",
        ["🖥️  Demo Mode (Recommended)", "📡  Live Network Scan"],
        index=0,
    )
    scan_speed = st.slider("Scan Speed", 1, 5, 3)
    show_safe  = st.checkbox("Show safe devices", value=True)

    st.markdown("---")

    if metrics:
        st.markdown("### 📊 Model Info")
        st.markdown(f"""
        <div style='background:rgba(0,212,255,0.05); border:1px solid rgba(0,212,255,0.15);
                    border-radius:10px; padding:14px 16px; font-size:14px; line-height:2;'>
          <span style='color:#4a9fc0;'>Algorithm:</span>
          <b style='color:#c0d8f0; float:right;'>Random Forest</b><br>
          <span style='color:#4a9fc0;'>Accuracy:</span>
          <b style='color:#00ff88; float:right;'>{metrics.get('accuracy','—')}%</b><br>
          <span style='color:#4a9fc0;'>Trees:</span>
          <b style='color:#c0d8f0; float:right;'>{metrics.get('n_estimators','—')}</b><br>
          <span style='color:#4a9fc0;'>Training data:</span>
          <b style='color:#c0d8f0; float:right;'>{metrics.get('training_samples','—')} samples</b>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("""
    <div style='font-size:12px; color:#2a5a7a; text-align:center; line-height:2;'>
      ⚠️ Only scan networks you own<br>
      Use Demo Mode for presentations<br><br>
      <span style='color:#1a4a6a;'>Built with Python + Scikit-learn</span>
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="spy-header">
  <div class="spy-title">🕵️ Spy Detector AI</div>
  <div class="spy-subtitle">ML-Powered Suspicious Device Detection System</div>
  <div class="live-indicator">
    <div class="live-dot"></div>
    <span style='font-family:Share Tech Mono,monospace; font-size:11px;
                 color:#00ff88; letter-spacing:2px;'>SYSTEM ONLINE</span>
  </div>
</div>
""", unsafe_allow_html=True)

if model is None:
    st.error("⚠️ Model not found! Run: python dataset/create_dataset.py → python model/train_model.py")
    st.stop()

# ─────────────────────────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "🔍  Network Scanner",
    "📊  Analytics",
    "🧠  How ML Works",
    "🔒  Safety Tips",
])

# ═══════════════════════════════════════════════════════════════════
# TAB 1
# ═══════════════════════════════════════════════════════════════════
with tab1:
    col_btn, col_info = st.columns([2, 3])
    with col_btn:
        scan_clicked = st.button("⚡  START NETWORK SCAN", use_container_width=True)
    with col_info:
        st.markdown(f"""
        <div style='padding-top:12px; font-family:Share Tech Mono,monospace;
                    font-size:12px; color:#2a6a8a; letter-spacing:1px;'>
          LAST SCAN: {st.session_state.get('last_scan','NEVER')} &nbsp;|&nbsp;
          MODE: {'DEMO' if 'Demo' in scan_mode else 'LIVE'}
        </div>
        """, unsafe_allow_html=True)

    if scan_clicked:
        st.session_state["last_scan"] = datetime.now().strftime("%H:%M:%S")
        delay = 0.4 / scan_speed
        with st.spinner(""):
            prog = st.progress(0, text="🔍 Initialising scan engine...")
            time.sleep(0.3)
            prog.progress(20, text="📡 Broadcasting discovery packets...")
            time.sleep(0.3)
            devices = demo_scan(delay=delay) if "Demo" in scan_mode else try_live_scan()
            prog.progress(65, text="🤖 Running ML threat analysis...")
            results = []
            for d in devices:
                status, score = predict_device(d["features"])
                d["status"] = status
                d["threat_score"] = score
                results.append(d)
            prog.progress(90, text="📊 Generating security report...")
            time.sleep(0.3)
            prog.progress(100, text="✅ Scan complete!")
            time.sleep(0.4)
            prog.empty()
            st.session_state["results"] = results

    if "results" in st.session_state:
        results = st.session_state["results"]
        display = results if show_safe else [r for r in results if r["status"] != "Safe"]
        safe_n  = sum(1 for r in results if r["status"] == "Safe")
        susp_n  = sum(1 for r in results if r["status"] == "Suspicious")
        unk_n   = sum(1 for r in results if r["status"] == "Unknown")

        if susp_n > 0:
            st.markdown(f"""
            <div class="alert-box">
              <span style='font-size:28px;'>🚨</span>
              <div class="alert-text">
                <b>{susp_n} SUSPICIOUS DEVICE{'S' if susp_n>1 else ''} DETECTED</b>
                &nbsp;— Review flagged devices immediately
              </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown('<div class="sec-title">📡 Scan Summary</div>', unsafe_allow_html=True)
        c1,c2,c3,c4 = st.columns(4)
        for col, label, val, cls in [
            (c1,"Total Devices",len(results),"m-blue"),
            (c2,"Safe",safe_n,"m-green"),
            (c3,"Suspicious",susp_n,"m-red"),
            (c4,"Unknown",unk_n,"m-yellow"),
        ]:
            with col:
                st.markdown(f"""
                <div class="metric-3d {cls}">
                  <div class="m-label">{label}</div>
                  <div class="m-value">{val}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown('<div class="sec-title">🖥️ Detected Devices</div>', unsafe_allow_html=True)

        for d in sorted(display, key=lambda x: -x["threat_score"]):
            cls  = d["status"].lower()
            bcls = f"b-{cls}"
            col  = {"safe":"#00ff88","suspicious":"#ff4444","unknown":"#ffcc00"}.get(cls,"#4a7fa5")
            icon = {"safe":"✅","suspicious":"🚨","unknown":"⚠️"}.get(cls,"❓")
            ports_str = ", ".join(map(str, d["ports"])) if d["ports"] else "—"

            st.markdown(f"""
            <div class="dev-card {cls}">
              <div style='display:flex; justify-content:space-between; align-items:flex-start;'>
                <div style='flex:1;'>
                  <div class="dev-name">{icon} &nbsp;{d['name']}</div>
                  <div class="dev-info">
                    📍 IP: <b>{d['ip']}</b> &nbsp;|&nbsp;
                    🔗 MAC: <b>{d['mac']}</b>
                  </div>
                  <div class="dev-info">
                    🏭 Manufacturer: <b>{d['manufacturer']}</b> &nbsp;|&nbsp;
                    🔌 Ports: <b>{ports_str}</b>
                  </div>
                  <div class="dev-info">
                    📶 Traffic: <b>{d['traffic_mb']} MB/s</b> &nbsp;|&nbsp;
                    📡 Signal: <b>{d['signal_strength']} dBm</b>
                  </div>
                </div>
                <div style='text-align:center; min-width:130px; padding-left:20px;'>
                  <div class="badge {bcls}">{d['status']}</div>
                  <div class="threat-score-val" style='color:{col};
                    text-shadow:0 0 20px {col}80; margin:10px 0 2px;'>
                    {d['threat_score']}%
                  </div>
                  <div style='font-family:Share Tech Mono,monospace; font-size:10px;
                              color:#2a6a8a; letter-spacing:2px;'>THREAT SCORE</div>
                </div>
              </div>
              <div class="threat-bar-bg">
                <div class="threat-bar-fill"
                     style='width:{d["threat_score"]}%; background:linear-gradient(90deg,{col}88,{col});'></div>
              </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown('<div class="sec-title">📋 Full Report</div>', unsafe_allow_html=True)
        rows = [{"Device":d["name"],"IP":d["ip"],"MAC":d["mac"],
                 "Manufacturer":d["manufacturer"],"Ports":str(d["ports"]),
                 "Traffic MB/s":d["traffic_mb"],"Signal dBm":d["signal_strength"],
                 "Status":d["status"],"Threat %":d["threat_score"]} for d in results]
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        csv = pd.DataFrame(rows).to_csv(index=False).encode()
        st.download_button("⬇️  Export CSV Report", csv,
                           file_name="spy_detector_report.csv", mime="text/csv")
    else:
        st.markdown("""
        <div style='text-align:center; padding:80px 20px;'>
          <div style='font-size:80px; margin-bottom:20px; opacity:0.3;'>🕵️</div>
          <div style='font-family:Exo 2,sans-serif; font-size:20px; font-weight:700;
                      color:#1a3a5a; letter-spacing:3px; text-transform:uppercase;'>
            Awaiting Scan Command
          </div>
          <div style='font-size:14px; color:#1a3050; margin-top:10px;
                      font-family:Share Tech Mono,monospace;'>
            Press START NETWORK SCAN to begin threat analysis
          </div>
        </div>
        """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════
# TAB 2 — ANALYTICS
# ═══════════════════════════════════════════════════════════════════
with tab2:
    if "results" not in st.session_state:
        st.info("Run a scan first to see analytics.")
    else:
        results = st.session_state["results"]
        st.markdown('<div class="sec-title">📊 Visual Analytics</div>', unsafe_allow_html=True)
        ca, cb = st.columns(2)

        with ca:
            counts = {"Safe":0,"Suspicious":0,"Unknown":0}
            for r in results: counts[r["status"]] = counts.get(r["status"],0)+1
            fig,ax = plt.subplots(figsize=(5,4),facecolor="#071828")
            ax.set_facecolor("#071828")
            vals=[counts["Safe"],counts["Suspicious"],counts["Unknown"]]
            cols=["#00ff88","#ff4444","#ffcc00"]
            wedges,texts,autotexts = ax.pie(
                vals, labels=["Safe","Suspicious","Unknown"],
                colors=cols, autopct="%1.0f%%", startangle=140,
                wedgeprops=dict(edgecolor="#020810",linewidth=3,
                                 shadow=True),
            )
            for t in texts:     t.set_color("#c0d8f0"); t.set_fontsize(12); t.set_fontweight("bold")
            for a in autotexts: a.set_color("#020810"); a.set_fontweight("bold")
            ax.set_title("Device Threat Breakdown",color="#00d4ff",fontsize=14,
                         fontweight="bold",pad=15)
            st.pyplot(fig); plt.close()

        with cb:
            names  = [d["name"][:12] for d in results]
            scores = [d["threat_score"] for d in results]
            bcolors= ["#ff4444" if s>=60 else "#ffcc00" if s>=30 else "#00ff88" for s in scores]
            fig2,ax2 = plt.subplots(figsize=(5,4),facecolor="#071828")
            ax2.set_facecolor("#071828")
            ax2.barh(names, scores, color=bcolors, edgecolor="#020810", height=0.6)
            ax2.set_xlim(0,105)
            ax2.set_xlabel("Threat Score (%)",color="#4a7fa5",fontsize=11)
            ax2.set_title("Threat Score per Device",color="#00d4ff",fontsize=14,fontweight="bold")
            ax2.tick_params(colors="#c0d8f0",labelsize=9)
            for spine in ax2.spines.values(): spine.set_visible(False)
            ax2.axvline(60,color="#ff4444",linestyle="--",alpha=0.4,linewidth=1)
            ax2.axvline(30,color="#ffcc00",linestyle="--",alpha=0.4,linewidth=1)
            legend_els=[
                mpatches.Patch(color="#00ff88",label="Safe (<30%)"),
                mpatches.Patch(color="#ffcc00",label="Unknown (30-60%)"),
                mpatches.Patch(color="#ff4444",label="Suspicious (>60%)"),
            ]
            ax2.legend(handles=legend_els,loc="lower right",facecolor="#071828",
                       edgecolor="#1a3a5c",labelcolor="#c0d8f0",fontsize=9)
            st.pyplot(fig2); plt.close()

        st.markdown('<div class="sec-title">🧠 Feature Importance</div>', unsafe_allow_html=True)
        feat_names=["Device Type","Port Count","Camera Port","Telnet Open",
                    "SMB Open","Known Manufacturer","Traffic MB/s","Signal Strength"]
        imps = model.feature_importances_
        sidx = np.argsort(imps)
        fig3,ax3 = plt.subplots(figsize=(8,3.5),facecolor="#071828")
        ax3.set_facecolor("#071828")
        bars = ax3.barh([feat_names[i] for i in sidx],[imps[i] for i in sidx],
                        color=["#00d4ff" if imps[i]>0.1 else "#1a6a8a" for i in sidx],
                        edgecolor="#020810",height=0.6)
        ax3.set_xlabel("Importance",color="#4a7fa5",fontsize=11)
        ax3.set_title("What does the ML model look at most?",
                      color="#00d4ff",fontsize=13,fontweight="bold")
        ax3.tick_params(colors="#c0d8f0",labelsize=10)
        for spine in ax3.spines.values(): spine.set_visible(False)
        st.pyplot(fig3); plt.close()

# ═══════════════════════════════════════════════════════════════════
# TAB 3 — HOW ML WORKS
# ═══════════════════════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="sec-title">🧠 How The ML Model Works</div>', unsafe_allow_html=True)
    for title, text in [
        ("Step 1 — Data Collection",
         "The system collects device information from the WiFi network: IP address, MAC address, open ports, manufacturer name, and network traffic behavior."),
        ("Step 2 — Feature Engineering",
         "Raw device data is converted into 8 numerical features the ML model understands: device type, port count, camera port presence (port 554), telnet status, SMB status, manufacturer reputation, traffic volume, and signal strength."),
        ("Step 3 — Random Forest Classification",
         "150 decision trees each vote on whether a device is Safe or Suspicious. The majority vote wins. This ensemble approach makes the model highly accurate and resistant to errors."),
        ("Step 4 — Threat Score Generation",
         "The probability of being suspicious (0–100%) becomes the Threat Score. Above 60% = Suspicious 🔴. Between 30–60% = Unknown 🟡. Below 30% = Safe 🟢."),
    ]:
        st.markdown(f"""
        <div class="info-box">
          <div class="info-box-title">🔷 {title}</div>
          <div class="info-box-text">{text}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="sec-title">📐 Model Statistics</div>', unsafe_allow_html=True)
    sc1,sc2,sc3 = st.columns(3)
    for col, label, val in [
        (sc1,"Algorithm","Random Forest"),
        (sc2,"Accuracy",f"{metrics.get('accuracy','—')}%"),
        (sc3,"Decision Trees","150"),
    ]:
        with col:
            st.markdown(f"""
            <div class="metric-3d m-blue" style='text-align:left;'>
              <div class="m-label">{label}</div>
              <div style='font-family:Exo 2,sans-serif; font-size:20px; font-weight:700;
                          color:#00d4ff; margin-top:8px;'>{val}</div>
            </div>
            """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════
# TAB 4 — SAFETY TIPS
# ═══════════════════════════════════════════════════════════════════
with tab4:
    st.markdown('<div class="sec-title">🔒 Network Security Tips</div>', unsafe_allow_html=True)
    tips = [
        ("🔑","Change Default Passwords",
         "Always change router and device default passwords. Default credentials are the number one entry point for attackers and spy devices."),
        ("📡","Monitor Unknown Devices",
         "Regularly scan your network. Any device you do not recognise should be investigated immediately using this tool."),
        ("🔌","Close Dangerous Ports",
         "Port 23 (Telnet) and Port 554 (RTSP camera streaming) should be closed on any device that does not need them."),
        ("🔒","Use WPA3 WiFi Encryption",
         "Upgrade your WiFi security to WPA3. WPA2 has known vulnerabilities that attackers can exploit to place spy devices on your network."),
        ("📷","Secure IP Cameras",
         "IP cameras are the most commonly exploited device. Always use strong unique passwords, update firmware regularly, and disable remote access when not needed."),
        ("🌐","Create a Separate IoT Network",
         "Put smart home devices and cameras on a separate WiFi network (guest network) so they are isolated from your main computers and phones."),
    ]
    for icon, title, desc in tips:
        st.markdown(f"""
        <div class="info-box" style='border-left:3px solid rgba(0,212,255,0.3);'>
          <div class="info-box-title">{icon} {title}</div>
          <div class="info-box-text">{desc}</div>
        </div>
        """, unsafe_allow_html=True)