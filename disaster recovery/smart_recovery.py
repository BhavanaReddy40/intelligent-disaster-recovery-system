import pandas as pd
import os
import shutil
import time

while True:
    print("Checking system health from dataset...")

    data = pd.read_csv("system_data.csv")
    last = data.iloc[-1]

    cpu = last["cpu"]
    memory = last["memory"]

    if cpu > 90 or memory > 95:
        print("ANOMALY DETECTED — SYSTEM FAILURE")

        if os.path.exists("backup_storage/app.txt"):
            shutil.copy("backup_storage/app.txt", "app_server/app.txt")
            print("Recovery Completed Successfully\n")
        else:
            print("Backup Missing — Cannot Recover\n")
    else:
        print("System Healthy\n")

    time.sleep(5)
