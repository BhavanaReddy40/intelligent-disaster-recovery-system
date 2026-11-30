import joblib
import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(BASE_DIR, "model.pkl")

model = joblib.load(model_path)

def predict(cpu, ram, disk):

    data = pd.DataFrame([[cpu, ram, disk]],
                        columns=["cpu","ram","disk"])

    prediction = model.predict(data)[0]
    probability = model.predict_proba(data).max()

    return prediction, round(probability*100,2)