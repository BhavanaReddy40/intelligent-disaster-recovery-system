import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

# Generate synthetic training data
np.random.seed(42)

data = []
for _ in range(1000):
    cpu = np.random.randint(0,100)
    ram = np.random.randint(0,100)
    disk = np.random.randint(0,100)

    if cpu > 85 or ram > 85 or disk > 90:
        label = "CRITICAL"
    elif cpu > 70 or ram > 75 or disk > 80:
        label = "WARNING"
    else:
        label = "STABLE"

    data.append([cpu,ram,disk,label])

df = pd.DataFrame(data, columns=["cpu","ram","disk","status"])

X = df[["cpu","ram","disk"]]
y = df["status"]

# Train model
model = RandomForestClassifier()
model.fit(X,y)

# Save model
joblib.dump(model,"model.pkl")

print("Model trained and saved as model.pkl")
