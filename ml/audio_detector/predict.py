from pathlib import Path
import joblib
import numpy as np
from .feature_extraction import FEATURE_NAMES, extract_features

MODEL_PATH = Path(__file__).resolve().parents[1] / "saved_models" / "audio_model.joblib"


class ModelUnavailable(Exception):
    pass


def _compute_music_metrics(path):
    """Fast pure-NumPy acoustic indicators for distinguishing music/songs from speech."""
    if not Path(path).is_file():
        return None
    try:
        import librosa
        y, sr = librosa.load(path, sr=22050, mono=True, duration=30)
    except Exception:
        return None
    if y is None or y.size < sr // 2:
        return None
    y = y.astype(np.float64)
    hop = max(1, int(sr * 0.023))
    win = max(hop, int(sr * 0.046))
    if y.size < win + hop * 10:
        return None
    frames = np.lib.stride_tricks.sliding_window_view(y, win)[::hop]
    rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-12)
    rms_mean = float(np.mean(rms))
    p95 = float(np.percentile(rms, 95)) + 1e-9
    silence_ratio = float(np.mean(rms < 0.15 * p95))

    env = np.maximum(0.0, np.diff(rms))
    env = env - env.mean()
    denom = float(np.dot(env, env)) + 1e-12
    lag_min = int(0.30 * sr / hop)
    lag_max = min(len(env) // 2, int(1.00 * sr / hop))
    beat_periodicity = 0.0
    if lag_max > lag_min:
        ac = np.correlate(env, env, mode="full")[len(env) - 1:]
        beat_periodicity = float(np.max(ac[lag_min:lag_max]) / denom)

    window = np.hanning(win)
    spec = np.abs(np.fft.rfft(frames * window, axis=1)) + 1e-12
    freqs = np.fft.rfftfreq(win, 1.0 / sr)
    spec_sum = np.sum(spec, axis=1)
    centroid = float(np.mean(np.sum(spec * freqs, axis=1) / spec_sum))
    roll_idx = np.argmax(np.cumsum(spec, axis=1) >= 0.85 * spec_sum[:, None], axis=1)
    rolloff = float(np.mean(freqs[roll_idx]))
    zcr = float(np.mean(np.abs(np.diff(np.signbit(y)))))
    flatness = float(np.mean(np.exp(np.mean(np.log(spec), axis=1)) / np.mean(spec, axis=1)))

    return {
        "rms_mean": rms_mean,
        "silence_ratio": silence_ratio,
        "beat_periodicity": beat_periodicity,
        "centroid": centroid,
        "rolloff": rolloff,
        "zcr": zcr,
        "flatness": flatness,
    }


def _is_music(metrics, feature_summary):
    """Detect song/music tracks using rhythmic beat and wideband spectral cues."""
    if metrics is None:
        return False
    beat = metrics["beat_periodicity"]
    silence = metrics["silence_ratio"]
    flatness = metrics["flatness"]
    # 1. Strong repeating beat with continuous energy (pop, hip-hop, instrumental)
    if beat >= 0.45 and silence <= 0.25 and flatness <= 0.50:
        return True
    # 2. Very strong beat periodicity regardless of pauses
    if beat >= 0.58 and flatness <= 0.50:
        return True
    # 3. Wideband percussive music (e.g., rap/hi-hats) excluding quiet mic noise floor
    centroid = max(metrics["centroid"], feature_summary.get("spectral_centroid", 0.0))
    rolloff = max(metrics["rolloff"], feature_summary.get("spectral_rolloff", 0.0))
    zcr = max(metrics["zcr"], feature_summary.get("zero_crossing_rate", 0.0))
    rms = max(metrics["rms_mean"], feature_summary.get("rms_energy", 0.0))
    if centroid >= 3800 and rolloff >= 7000 and zcr >= 0.28 and rms >= 0.015 and flatness <= 0.55:
        return True
    return False


def predict(path):
    if not MODEL_PATH.exists():
        raise ModelUnavailable("Audio model is not trained. Follow dataset and training setup instructions in README.md.")
    artifact = joblib.load(MODEL_PATH)
    if artifact.get("feature_names") != FEATURE_NAMES or "decision_threshold" not in artifact:
        raise ModelUnavailable("Audio model uses an older feature/threshold setup. Retrain it with: python -m ml.audio_detector.train")
    values, duration = extract_features(path)
    feature_summary = {k: round(float(v), 4) for k, v in zip(FEATURE_NAMES, values)}
    model = artifact["model"]
    positive_index = list(model.classes_).index(1)
    raw_score = float(model.predict_proba([values])[0][positive_index])

    calibrator = artifact.get("calibrator")
    if calibrator is not None:
        cal_score = float(calibrator.predict_proba([[raw_score]])[0][1])
        ai_voice_score = round(min(max(cal_score * 100.0, 0.0), 100.0), 1)
        is_high_risk = cal_score >= 0.5
    else:
        ai_voice_score = round(min(max(raw_score * 100.0, 0.0), 100.0), 1)
        is_high_risk = raw_score >= artifact["decision_threshold"]

    music_metrics = _compute_music_metrics(path)
    is_song = _is_music(music_metrics, feature_summary)

    if is_song:
        audio_type = "Song / Music"
        prediction = "Song / Music Detected"
        risk_level = "low"
    elif is_high_risk:
        audio_type = "AI Voice"
        prediction = "Synthetic-like Speech Indicators"
        risk_level = "high"
    else:
        audio_type = "Human Voice"
        prediction = "Natural-like Speech Indicators"
        risk_level = "low"

    return {
        "prediction": prediction,
        "audio_type": audio_type,
        "risk_level": risk_level,
        "ai_voice_score": ai_voice_score,
        "confidence": ai_voice_score,
        "duration": duration,
        "feature_summary": feature_summary,
    }
