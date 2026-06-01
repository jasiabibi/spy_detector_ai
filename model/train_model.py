"""
Step 2: ML Model Trainer
Run AFTER create_dataset.py
Command: python model/train_model.py
"""
 
import pandas as pd
import numpy as np
import joblib, os, json
from sklearn.ensemble           import RandomForestClassifier
from sklearn.model_selection    import train_test_split
from sklearn.metrics            import (accuracy_score, classification_report,
                                        confusion_matrix)
from sklearn.preprocessing      import StandardScaler
 
# ── Load data ────────────────────────────────────────────────────
df = pd.read_csv("dataset/devices.csv")
 
FEATURES = [
    "device_type", "port_count", "has_camera_port",
    "has_telnet", "has_smb", "is_known_manufacturer",
    "traffic_mb", "signal_strength",
]
 
X = df[FEATURES]
y = df["label"]
 
# ── Split ─────────────────────────────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)
 
# ── Scale ─────────────────────────────────────────────────────────
scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s  = scaler.transform(X_test)
 
# ── Train ─────────────────────────────────────────────────────────
model = RandomForestClassifier(
    n_estimators=150,
    max_depth=10,
    min_samples_split=4,
    random_state=42,
    class_weight="balanced",
)
model.fit(X_train_s, y_train)
 
# ── Evaluate ──────────────────────────────────────────────────────
y_pred = model.predict(X_test_s)
acc    = accuracy_score(y_test, y_pred)
cm     = confusion_matrix(y_test, y_pred)
report = classification_report(y_test, y_pred,
                                target_names=["Safe", "Suspicious"])
 
print("=" * 50)
print("       MODEL TRAINING COMPLETE")
print("=" * 50)
print(f"  Accuracy : {acc*100:.2f}%")
print(f"\nConfusion Matrix:\n{cm}")
print(f"\nClassification Report:\n{report}")
 
# ── Feature importance ────────────────────────────────────────────
importances = dict(zip(FEATURES, model.feature_importances_))
print("Feature Importances:")
for feat, imp in sorted(importances.items(), key=lambda x: -x[1]):
    bar = "█" * int(imp * 50)
    print(f"  {feat:<25} {bar} {imp:.3f}")
 
# ── Save ──────────────────────────────────────────────────────────
os.makedirs("model", exist_ok=True)
joblib.dump(model,  "model/rf_model.pkl")
joblib.dump(scaler, "model/scaler.pkl")
 
metrics = {
    "accuracy":     round(acc * 100, 2),
    "features":     FEATURES,
    "n_estimators": 150,
    "training_samples": len(X_train),
    "test_samples":     len(X_test),
}
with open("model/metrics.json", "w") as f:
    json.dump(metrics, f, indent=2)
 
print("\n✅ Saved: model/rf_model.pkl")
print("✅ Saved: model/scaler.pkl")
print("✅ Saved: model/metrics.json")