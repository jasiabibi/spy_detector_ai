"""
Step 1: Dataset Creator
Run this FIRST to generate your training data CSV.
Command: python dataset/create_dataset.py
"""
 
import pandas as pd
import numpy as np
import os
 
np.random.seed(42)
 
# ── Device profiles ──────────────────────────────────────────────
SAFE_DEVICES = [
    ("iPhone",        [80, 443, 5353],       "Apple",         "phone"),
    ("Samsung Galaxy",[80, 443, 8080],        "Samsung",       "phone"),
    ("MacBook",       [80, 443, 22, 548],     "Apple",         "laptop"),
    ("Windows PC",    [80, 443, 135, 445],    "Microsoft",     "desktop"),
    ("HP Printer",    [80, 443, 9100, 515],   "HP",            "printer"),
    ("Amazon Echo",   [80, 443, 4070],        "Amazon",        "speaker"),
    ("Nest Thermostat",[80, 443],             "Google",        "thermostat"),
    ("iPad",          [80, 443, 5353],        "Apple",         "tablet"),
    ("Xiaomi Phone",  [80, 443, 8080],        "Xiaomi",        "phone"),
    ("Dell Laptop",   [80, 443, 22],          "Dell",          "laptop"),
]
 
SUSPICIOUS_DEVICES = [
    ("Unknown Camera", [554, 8554, 80, 8080], "Unknown",   "camera"),
    ("ESP8266",        [80, 23, 8080, 9999],  "Espressif", "microcontroller"),
    ("HiCamera",       [554, 8554, 37777],    "Hikvision", "camera"),
    ("Hidden_Device",  [23, 80, 443, 8888],   "Unknown",   "unknown"),
    ("RasPi-cam",      [80, 554, 22, 8080],   "Raspberry", "camera"),
    ("WIFI_SPY",       [8080, 9999, 554],     "Unknown",   "unknown"),
    ("SmartCam-01",    [554, 80, 8554],       "Unknown",   "camera"),
    ("NodeMCU",        [80, 23, 9999],        "Espressif", "microcontroller"),
]
 
def port_count(ports):      return len(ports)
def has_camera_port(ports): return int(554 in ports or 8554 in ports or 37777 in ports)
def has_telnet(ports):      return int(23 in ports)
def has_smb(ports):         return int(445 in ports)
def is_known_mfr(mfr):
    known = {"Apple","Samsung","Microsoft","HP","Amazon","Google","Dell","Xiaomi","Sony","LG"}
    return int(mfr in known)
 
def device_type_enc(dtype):
    mapping = {"phone":0,"laptop":1,"desktop":2,"printer":3,
               "speaker":4,"thermostat":5,"tablet":6,"camera":7,
               "microcontroller":8,"unknown":9}
    return mapping.get(dtype, 9)
 
rows = []
 
# Generate SAFE samples
for _ in range(200):
    name, ports, mfr, dtype = SAFE_DEVICES[np.random.randint(len(SAFE_DEVICES))]
    # Add slight variation
    extra_ports = list(ports) + [np.random.randint(1024, 9000)] if np.random.rand() > 0.6 else ports
    traffic = round(np.random.uniform(0.1, 3.5), 2)   # MB/s — normal usage
    signal  = np.random.randint(-75, -30)              # dBm
    rows.append({
        "device_name":       name,
        "manufacturer":      mfr,
        "device_type":       device_type_enc(dtype),
        "port_count":        port_count(extra_ports),
        "has_camera_port":   has_camera_port(extra_ports),
        "has_telnet":        has_telnet(extra_ports),
        "has_smb":           has_smb(extra_ports),
        "is_known_manufacturer": is_known_mfr(mfr),
        "traffic_mb":        traffic,
        "signal_strength":   signal,
        "label":             0,   # 0 = Safe
    })
 
# Generate SUSPICIOUS samples
for _ in range(150):
    name, ports, mfr, dtype = SUSPICIOUS_DEVICES[np.random.randint(len(SUSPICIOUS_DEVICES))]
    extra_ports = list(ports) + [np.random.randint(9000, 65000)] if np.random.rand() > 0.4 else ports
    traffic = round(np.random.uniform(3.0, 15.0), 2)  # Higher than normal
    signal  = np.random.randint(-90, -20)
    rows.append({
        "device_name":       name,
        "manufacturer":      mfr,
        "device_type":       device_type_enc(dtype),
        "port_count":        port_count(extra_ports),
        "has_camera_port":   has_camera_port(extra_ports),
        "has_telnet":        has_telnet(extra_ports),
        "has_smb":           has_smb(extra_ports),
        "is_known_manufacturer": is_known_mfr(mfr),
        "traffic_mb":        traffic,
        "signal_strength":   signal,
        "label":             1,   # 1 = Suspicious
    })
 
df = pd.DataFrame(rows).sample(frac=1, random_state=42).reset_index(drop=True)
 
os.makedirs("dataset", exist_ok=True)
df.to_csv("dataset/devices.csv", index=False)
 
print(f"✅ Dataset created: {len(df)} rows")
print(f"   Safe devices:       {len(df[df.label==0])}")
print(f"   Suspicious devices: {len(df[df.label==1])}")
print(f"   Saved to: dataset/devices.csv")
 