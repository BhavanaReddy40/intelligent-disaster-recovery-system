import os
import shutil
import time

while True:
    print("Checking system status...")

    if os.path.exists("app_server/app.txt"):
        print("System Healthy\n")

    else:
        print("FAILURE DETECTED — Recovering...")

        if os.path.exists("backup_storage/app.txt"):
            shutil.copy("backup_storage/app.txt", "app_server/app.txt")
            print("System Restored Successfully!\n")
        else:
            print("Backup missing — Cannot recover\n")

    time.sleep(5)
