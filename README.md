# Spy Detector AI
### ML-Powered Suspicious Device Detection System

---

## What is this project?

Spy Detector AI is a Machine Learning based network security system that scans a WiFi network, analyses every connected device, and predicts whether each device is Safe, Unknown, or Suspicious such as a hidden spy camera or unknown chip.

It uses a Random Forest classifier trained on 350 device samples to detect threats in real time and displays results on a professional dashboard.

---

## Problem Statement

Hidden spy cameras and malicious IoT devices are becoming a serious privacy threat. These devices connect to WiFi networks and are very difficult to detect manually. This project uses Machine Learning to automatically detect suspicious devices by analysing their network behavior and characteristics such as open ports, traffic volume, and manufacturer reputation.

---

## How It Works

```
WiFi Network Scan
      ↓
Collect Device Info (IP, MAC, Ports, Traffic)
      ↓
Extract 8 ML Features per Device
      ↓
Random Forest Model Predicts
      ↓
Threat Score 0 to 100 Percent Assigned
      ↓
Dashboard Shows Results with Color Coding
```

---

## Machine Learning Details

| Property | Value |
|---|---|
| Algorithm | Random Forest Classifier |
| Number of Trees | 150 |
| Total Dataset | 350 device samples |
| Training Samples | 262 samples (75%) |
| Testing Samples | 88 samples (25%) |
| Test Accuracy | 100% |
| Features Used | 8 |

### Features the model analyses:
1. Device Type
2. Port Count
3. Camera Port Present (Port 554)
4. Telnet Port Open (Port 23)
5. SMB Port Open (Port 445)
6. Manufacturer Reputation
7. Network Traffic in MB per second
8. Signal Strength in dBm

---

## Demo Mode vs Live Mode

This project has two scanning modes:

### Demo Mode (Recommended for presentations)
- Uses pre-programmed simulated devices to demonstrate ML classification
- Always shows consistent results with safe and suspicious devices
- Does not require Nmap or administrator access
- Works on any machine without any network setup
- Best choice for classroom presentations and demonstrations
- The ML model runs exactly the same as in live mode

### Live Mode (Real network scanning)
- Uses Nmap software to scan actual WiFi network in real time
- Detects real devices connected to your WiFi such as phones, laptops, routers, and cameras
- Requires Nmap to be installed from nmap.org
- Requires VS Code to be opened as Administrator
- Results depend on what devices are actually connected to the network
- The ML model analyses real device data and gives real threat predictions

The ML classification logic is identical in both modes. Demo mode simply uses simulated device data instead of live network data.

---

## How To Run

### Step 1 — Install libraries
```
pip install -r requirements.txt
```

### Step 2 — Create dataset
```
python dataset/create_dataset.py
```

### Step 3 — Train ML model
```
python model/train_model.py
```

### Step 4 — Launch dashboard
```
python -m streamlit run app.py
```

Browser opens automatically at http://localhost:8501

---

## Project Structure

```
spy_detector/
│
├── dataset/
│   ├── create_dataset.py     generates training data
│   └── devices.csv           generated dataset (350 rows)
│
├── model/
│   ├── train_model.py        trains Random Forest model
│   ├── rf_model.pkl          saved trained model
│   ├── scaler.pkl            saved data scaler
│   └── metrics.json          model performance statistics
│
├── scanner/
│   ├── network_scanner.py    scans network and extracts features
│   └── __init__.py           package initializer
│
├── app.py                    Streamlit dashboard
├── requirements.txt          required Python libraries
└── README.md                 project documentation
```

---

## Dashboard Features

- Real-time network scanning with progress animation
- ML threat prediction for every device
- Threat score 0 to 100 percent per device
- Color coded results Green for Safe, Yellow for Unknown, Red for Suspicious
- Pie chart and bar chart analytics
- Feature importance visualization showing what ML focuses on
- Full report table with CSV export
- Safety tips section for network security awareness
- Demo mode for presentations and Live mode for real scanning

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.8+ | Main programming language |
| Scikit-learn | Random Forest ML model |
| Pandas | Dataset handling |
| NumPy | Numerical processing |
| Streamlit | Web dashboard interface |
| Matplotlib | Charts and graphs |
| Joblib | Saving and loading trained model |
| Python-nmap | Live network device scanning |
| Nmap | Network scanning engine for live mode |

---

## Important Note

This project is built for educational purposes as a semester ML project. Always use Demo Mode for classroom presentations. Only use Live Mode on WiFi networks that you personally own.

---

## Made By

Jasia bibi
Machine Learning Semester Project