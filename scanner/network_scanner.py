"""
scanner/network_scanner.py
Scans the local WiFi network and extracts device features.
 
IMPORTANT: Only scan networks YOU own (home/lab WiFi).
For class demo, use demo_scan() which returns simulated devices safely.
"""
 
import socket
import random
import time
from datetime import datetime
 
# ── MAC vendor lookup (mini offline database) ─────────────────────
MAC_VENDOR_MAP = {
    "A4:C3": "Apple",    "F8:FF": "Apple",    "00:1A": "Apple",
    "00:1C": "Apple",    "8C:85": "Samsung",  "F0:25": "Samsung",
    "14:AB": "Google",   "94:B2": "HP",       "C8:BC": "Dell",
    "B8:27": "Raspberry Pi", "00:E0": "Xiaomi",
    "DC:A6": "Amazon",   "FC:65": "Espressif","18:FE": "Espressif",
}
 
def get_manufacturer(mac: str) -> str:
    prefix = mac[:5].upper()
    for k, v in MAC_VENDOR_MAP.items():
        if mac.upper().startswith(k):
            return v
    return "Unknown"
 
def get_hostname(ip: str) -> str:
    try:
        return socket.gethostbyaddr(ip)[0].split(".")[0]
    except Exception:
        return "Unknown"
 
def simulate_ports(label: int) -> list:
    """Return realistic port list based on device safety label."""
    if label == 0:  # safe
        base = random.choice([
            [80, 443], [80, 443, 5353], [80, 443, 135],
            [443, 8080], [80, 443, 22],
        ])
    else:           # suspicious
        base = random.choice([
            [554, 8554, 80], [23, 80, 9999], [554, 37777, 8080],
            [8080, 9999, 23], [554, 8554, 22, 80],
        ])
    return base
 
def extract_features(device: dict) -> dict:
    """Convert raw device info into ML features."""
    ports = device.get("ports", [])
    mfr   = device.get("manufacturer", "Unknown")
 
    # Device type encoding
    name  = device.get("name", "").lower()
    dtype = 9  # unknown default
    if any(k in name for k in ["iphone","android","galaxy","phone","mi ","redmi"]):
        dtype = 0
    elif any(k in name for k in ["macbook","laptop","thinkpad","dell","hp envy"]):
        dtype = 1
    elif any(k in name for k in ["desktop","pc","imac","tower"]):
        dtype = 2
    elif any(k in name for k in ["printer","laserjet","officejet"]):
        dtype = 3
    elif any(k in name for k in ["echo","speaker","homepod"]):
        dtype = 4
    elif any(k in name for k in ["camera","cam","hikvision","dahua"]):
        dtype = 7
    elif any(k in name for k in ["esp","nodemcu","arduino","raspi","raspberry"]):
        dtype = 8
 
    known_mfrs = {"Apple","Samsung","Microsoft","HP","Amazon",
                  "Google","Dell","Xiaomi","Sony","LG"}
 
    return {
        "device_type":            dtype,
        "port_count":             len(ports),
        "has_camera_port":        int(554 in ports or 8554 in ports or 37777 in ports),
        "has_telnet":             int(23 in ports),
        "has_smb":                int(445 in ports),
        "is_known_manufacturer":  int(mfr in known_mfrs),
        "traffic_mb":             device.get("traffic_mb", 1.0),
        "signal_strength":        device.get("signal_strength", -60),
    }
 
# ── Demo scan (safe for classroom use) ───────────────────────────
DEMO_DEVICES = [
    # (name, mac, label, traffic)
    ("iPhone 13",        "A4:C3:F0:11:22:33", 0, 1.2),
    ("Samsung Galaxy",   "8C:85:90:AA:BB:CC", 0, 0.8),
    ("HP LaserJet",      "94:B2:53:DD:EE:FF", 0, 0.3),
    ("Unknown_Camera",   "FC:65:DE:01:02:03", 1, 7.5),
    ("MacBook Pro",      "F8:FF:C2:44:55:66", 0, 2.1),
    ("ESP8266-Device",   "18:FE:34:77:88:99", 1, 4.2),
    ("Amazon Echo",      "DC:A6:32:12:AB:CD", 0, 0.5),
    ("HiCamera-01",      "00:E0:4C:34:56:78", 1, 9.1),
    ("Dell-Laptop",      "C8:BC:C8:AA:00:11", 0, 1.7),
    ("Unknown_Device",   "FC:65:DE:FF:EE:DD", 1, 5.8),
]
 
def demo_scan(delay: float = 0.3) -> list:
    """
    Returns simulated device list — great for classroom demo.
    No real network scanning, works on any machine.
    """
    results = []
    base_ip = "192.168.1."
 
    for i, (name, mac, label, traffic) in enumerate(DEMO_DEVICES, start=2):
        time.sleep(delay)  # simulate scanning time
        ip    = base_ip + str(i)
        mfr   = get_manufacturer(mac)
        ports = simulate_ports(label)
        signal= random.randint(-80, -30)
 
        device = {
            "ip":           ip,
            "mac":          mac,
            "name":         name,
            "manufacturer": mfr,
            "ports":        ports,
            "traffic_mb":   traffic,
            "signal_strength": signal,
            "scan_time":    datetime.now().strftime("%H:%M:%S"),
        }
        device["features"] = extract_features(device)
        results.append(device)
 
    return results
 
 
def try_live_scan() -> list:
    """
    Attempt a real scan using nmap if available.
    Falls back to demo_scan() automatically.
    """
    try:
        import nmap
        nm  = nmap.PortScanner()
        nm.scan(hosts="192.168.1.0/24", arguments="-sn --host-timeout 5s")
 
        results = []
        for host in nm.all_hosts():
            name  = nm[host].hostname() or "Unknown"
            mac   = nm[host]["addresses"].get("mac", "00:00:00:00:00:00")
            mfr   = nm[host].get("vendor", {}).get(mac, get_manufacturer(mac))
 
            device = {
                "ip":           host,
                "mac":          mac,
                "name":         name or get_hostname(host),
                "manufacturer": mfr,
                "ports":        [80, 443],   # basic — extend if needed
                "traffic_mb":   round(random.uniform(0.1, 5.0), 2),
                "signal_strength": random.randint(-80, -30),
                "scan_time":    datetime.now().strftime("%H:%M:%S"),
            }
            device["features"] = extract_features(device)
            results.append(device)
 
        return results if results else demo_scan()
 
    except Exception:
        # nmap not available or failed → use demo
        return demo_scan()