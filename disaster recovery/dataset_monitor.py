import pandas as pd

data = pd.read_csv("system_data.csv")

last_row = data.iloc[-1]

cpu = last_row["cpu"]
memory = last_row["memory"]

if cpu > 90 or memory > 95:
    print("SYSTEM FAILURE DETECTED FROM DATA!")
else:
    print("System Healthy According to Dataset")
