from pathlib import Path
import joblib
from .feature_extraction import FEATURE_NAMES, extract_features, feature_dict
MODEL_PATH = Path(__file__).resolve().parents[1] / "saved_models" / "url_model.joblib"
class ModelUnavailable(Exception): pass
def predict(url):
    if not MODEL_PATH.exists(): raise ModelUnavailable("URL model is not trained. Follow the dataset and training setup instructions in README.md.")
    artifact = joblib.load(MODEL_PATH)
    if artifact.get("feature_names") != FEATURE_NAMES: raise ModelUnavailable("URL model feature configuration is incompatible; retrain it.")
    model = artifact["model"]; row = [extract_features(url)]; pred = int(model.predict(row)[0])
    indicators = feature_dict(url)
    # Random forest class probabilities are not calibration-tested here, so do not present them as confidence.
    risk = "high" if pred == 1 else "low"
    return {"prediction": "Potentially Phishing" if pred == 1 else "Potentially Legitimate", "risk_level": risk, "confidence": None, "indicators": indicators}
