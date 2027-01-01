"""Extract the inference-time acoustic features from a licensed metadata CSV."""
import argparse
from pathlib import Path
import pandas as pd
from .feature_extraction import FEATURE_NAMES, extract_features

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", help="CSV with filepath,speaker_id,label columns; label 0=natural, 1=synthetic")
    parser.add_argument("--audio-root", default=".", help="Base directory for relative audio paths")
    parser.add_argument("--output", default="datasets/audio/features.csv")
    args=parser.parse_args(); metadata=pd.read_csv(args.metadata)
    required={"filepath","speaker_id","label"}
    if not required.issubset(metadata.columns): raise SystemExit("Metadata CSV must have filepath,speaker_id,label columns.")
    root=Path(args.audio_root); rows=[]
    for index,row in metadata.iterrows():
        path=Path(str(row.filepath)); path=path if path.is_absolute() else root/path
        try:
            features,_=extract_features(str(path))
            rows.append({"speaker_id":row.speaker_id,"label":int(row.label),**dict(zip(FEATURE_NAMES,features))})
        except (ValueError,RuntimeError) as exc:
            print(f"Skipped row {index} ({path.name}): {exc}")
    if not rows: raise SystemExit("No readable audio files produced features.")
    out=Path(args.output); out.parent.mkdir(parents=True,exist_ok=True); pd.DataFrame(rows).to_csv(out,index=False); print(f"Saved {len(rows)} rows to {out}")
if __name__=="__main__": main()
