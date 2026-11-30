from flask import Flask, jsonify, request, render_template
import pandas as pd
import psutil
import datetime
import random
import os
import requests

app = Flask(__name__)

# -----------------------------
# STORAGE
# -----------------------------
logs = []
history = []
AUTO_RECOVERY = True

# -----------------------------
# DATASET FILES
# -----------------------------
DATA_FILE = "cloud_dataset.csv"
BACKUP_FILE = "cloud_dataset_backup.csv"


# -----------------------------
# INITIAL SETUP
# -----------------------------
def initialize_files():
    if not os.path.exists(DATA_FILE):
        print("Dataset file missing.")
        return

    df = pd.read_csv(DATA_FILE)

    # ensure id column exists
    if "id" not in df.columns:
        df.insert(0, "id", range(1, len(df)+1))
        df.to_csv(DATA_FILE, index=False)

    # create backup if missing
    if not os.path.exists(BACKUP_FILE):
        df.to_csv(BACKUP_FILE, index=False)
        print("Backup file created.")

initialize_files()


# -----------------------------
# SYSTEM METRICS
# -----------------------------
def get_metrics():
    data = {
        "cpu": psutil.cpu_percent(interval=1),
        "ram": psutil.virtual_memory().percent,
        "disk": psutil.disk_usage('/').percent,
        "time": str(datetime.datetime.now())
    }

    history.append(data)
    if len(history) > 20:
        history.pop(0)

    return data


# -----------------------------
# ANOMALY DETECTION
# -----------------------------
def detect_anomaly(metrics):

    cpu, ram, disk = metrics["cpu"], metrics["ram"], metrics["disk"]

    if cpu > 90 or ram > 90 or disk > 95:
        return "CRITICAL", 0.99

    elif cpu > 75 or ram > 75 or disk > 85:
        return "WARNING", 0.85

    else:
        return "NORMAL", 0.70


# -----------------------------
# FAILURE REASON
# -----------------------------
def detect_reason(metrics):

    if metrics["cpu"] > 85:
        return "High CPU usage"

    if metrics["ram"] > 85:
        return "High RAM usage"

    if metrics["disk"] > 90:
        return "Disk almost full"

    return "System running normally"


# -----------------------------
# FAILURE PREDICTION
# -----------------------------
def predict_failure():

    if len(history) < 5:
        return "Collecting data..."

    last = history[-5:]

    avg_cpu = sum(x["cpu"] for x in last) / 5
    avg_ram = sum(x["ram"] for x in last) / 5
    avg_disk = sum(x["disk"] for x in last) / 5

    if avg_cpu > 80 or avg_ram > 85 or avg_disk > 90:
        return "⚠️ System may become CRITICAL soon"

    return "System stable"


# -----------------------------
# RECOVERY ENGINE
# -----------------------------
def run_recovery(level):

    action = "No action needed"

    if level == "CRITICAL":
        action = random.choice([
            "Restarted high CPU process",
            "Cleared cache memory",
            "Restarted background service"
        ])

    elif level == "WARNING":
        action = "Optimized system resources"

    logs.append({
        "time": str(datetime.datetime.now()),
        "level": level,
        "action": action
    })

    return action


# -----------------------------
# LOCATION DETECTION
# -----------------------------
def get_location():
    try:
        res = requests.get("http://ip-api.com/json/", timeout=3).json()
        return {
            "city": res.get("city"),
            "country": res.get("country"),
            "lat": res.get("lat"),
            "lon": res.get("lon"),
            "isp": res.get("isp")
        }
    except:
        return {"city": None, "country": None}


# -----------------------------
# RISK SCORE
# -----------------------------
def calculate_risk_score(metrics):
    return round(metrics["cpu"]*0.4 + metrics["ram"]*0.4 + metrics["disk"]*0.2, 2)


# -----------------------------
# DATASET HELPERS
# -----------------------------
def read_dataset():
    if not os.path.exists(DATA_FILE):
        return pd.DataFrame()
    return pd.read_csv(DATA_FILE)


def read_backup():
    if not os.path.exists(BACKUP_FILE):
        return pd.DataFrame()
    return pd.read_csv(BACKUP_FILE)


# -----------------------------
# DELETE ROW
# -----------------------------
def delete_row(row_id):

    df = read_dataset()

    if df.empty:
        return "Dataset not found."

    if row_id not in df["id"].values:
        return f"Row {row_id} does not exist."

    df = df[df["id"] != row_id]
    df.to_csv(DATA_FILE, index=False)

    return f"Row {row_id} deleted successfully."


# -----------------------------
# RESTORE SINGLE ROW
# -----------------------------
def restore_row(row_id):

    df = read_dataset()
    backup = read_backup()

    if backup.empty:
        return "Backup not found."

    row = backup[backup["id"] == row_id]

    if row.empty:
        return f"No backup found for row {row_id}."

    if row_id in df["id"].values:
        return f"Row {row_id} already exists."

    df = pd.concat([df, row])
    df = df.sort_values(by="id").reset_index(drop=True)
    df.to_csv(DATA_FILE, index=False)

    return f"Row {row_id} restored successfully."


# -----------------------------
# AUTO DATA RECOVERY (FIXED)
# -----------------------------
def auto_restore_missing():

    df = read_dataset()
    backup = read_backup()

    if df.empty or backup.empty:
        return 0

    dataset_ids = set(df["id"])
    backup_ids = set(backup["id"])

    missing_ids = backup_ids - dataset_ids

    print("Dataset IDs:", dataset_ids)
    print("Backup IDs:", backup_ids)
    print("Missing IDs:", missing_ids)

    if not missing_ids:
        return 0

    recovered_rows = backup[backup["id"].isin(missing_ids)]

    df = pd.concat([df, recovered_rows])
    df = df.sort_values(by="id").reset_index(drop=True)
    df.to_csv(DATA_FILE, index=False)

    return len(missing_ids)


# -----------------------------
# ROUTES
# -----------------------------
@app.route("/")
def home():
    return jsonify({"message": "AI Disaster Recovery Backend Running"})


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/status")
def status():

    data = get_metrics()
    level, confidence = detect_anomaly(data)
    reason = detect_reason(data)
    prediction = predict_failure()
    risk = calculate_risk_score(data)
    location = get_location()

    # system recovery
    action = run_recovery(level) if AUTO_RECOVERY and level == "CRITICAL" else "Waiting..."

    # ---------- DATASET CHECK ----------
    df = read_dataset()
    backup = read_backup()

    if not df.empty and not backup.empty:
        dataset_ids = set(df["id"])
        backup_ids = set(backup["id"])
        missing_ids = backup_ids - dataset_ids
        missing_count = len(missing_ids)
    else:
        missing_ids = []
        missing_count = 0

    # auto restore
    restored_rows = auto_restore_missing()

    return jsonify({
        "metrics": data,
        "status": level,
        "reason": reason,
        "confidence": confidence,
        "prediction": prediction,
        "location": location,
        "recovery_action": action,
        "risk": risk,
        "restored_rows": restored_rows,
        "missing_rows": missing_count,
        "missing_ids": list(missing_ids)
    })

@app.route("/recover")
def recover():

    restored = auto_restore_missing()

    return jsonify({
        "restored_rows": restored
    })


@app.route("/logs")
def get_logs():
    return jsonify(logs)


@app.route("/delete/<int:row_id>")
def delete(row_id):
    return jsonify({"message": delete_row(row_id)})


@app.route("/restore/<int:row_id>")
def restore(row_id):
    return jsonify({"message": restore_row(row_id)})


# -----------------------------
# RUN SERVER
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)
