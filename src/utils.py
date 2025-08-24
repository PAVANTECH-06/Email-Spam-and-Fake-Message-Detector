from pathlib import Path
import joblib

def save_joblib(obj, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(obj, path)

def load_joblib(path):
    return joblib.load(path)
