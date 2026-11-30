import shutil
import os

source = "app_server"
destination = "backup_storage"

if os.path.exists(source):
    shutil.copytree(source, destination, dirs_exist_ok=True)
    print("Backup completed successfully!")
else:
    print("Source folder not found.")
