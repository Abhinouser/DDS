import numpy as np
FEATURE_NAMES = [*[f"mfcc_{i}" for i in range(1,14)], "chroma_mean", "spectral_centroid", "spectral_bandwidth", "zero_crossing_rate", "spectral_rolloff", "rms_energy"]
def extract_features(path):
    try: import librosa
    except ImportError as exc: raise RuntimeError("Install the audio requirements (librosa and soundfile) before analysis.") from exc
    y,sr=librosa.load(path, sr=22050, mono=True, duration=30)
    if y.size < sr: raise ValueError("Audio must contain at least one second of readable speech.")
    mfcc=librosa.feature.mfcc(y=y,sr=sr,n_mfcc=13)
    chroma=librosa.feature.chroma_stft(y=y,sr=sr)
    features=[*np.mean(mfcc,axis=1),np.mean(chroma),np.mean(librosa.feature.spectral_centroid(y=y,sr=sr)),np.mean(librosa.feature.spectral_bandwidth(y=y,sr=sr)),np.mean(librosa.feature.zero_crossing_rate(y)),np.mean(librosa.feature.spectral_rolloff(y=y,sr=sr)),np.mean(librosa.feature.rms(y=y))]
    return np.asarray(features,dtype=float),float(len(y)/sr)
