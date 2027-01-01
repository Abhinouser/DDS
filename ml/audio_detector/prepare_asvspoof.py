"""Extract labeled ASVspoof 2019 LA train/dev clips and build project metadata."""
import argparse
import csv
from pathlib import Path
import shutil
import zipfile

PROTOCOLS = (
    ("LA/ASVspoof2019_LA_cm_protocols/ASVspoof2019.LA.cm.train.trn.txt", "LA/ASVspoof2019_LA_train/flac/"),
    ("LA/ASVspoof2019_LA_cm_protocols/ASVspoof2019.LA.cm.dev.trl.txt", "LA/ASVspoof2019_LA_dev/flac/"),
)

def rows_from_protocol(text, audio_prefix):
    rows=[]
    for line_number,line in enumerate(text.splitlines(),1):
        fields=line.split()
        if len(fields)<5: raise ValueError(f"Invalid protocol row {line_number}: expected at least five fields.")
        speaker,utterance,label=fields[0],fields[1],fields[-1].lower()
        if label not in {"bonafide","spoof"}: raise ValueError(f"Unexpected ASVspoof label {label!r} at row {line_number}.")
        if not utterance.startswith(("LA_T_","LA_D_")) or "/" in utterance or "\\" in utterance:
            raise ValueError(f"Unexpected utterance ID {utterance!r} at row {line_number}.")
        rows.append((f"{audio_prefix}{utterance}.flac",speaker,1 if label=="spoof" else 0))
    return rows

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",nargs="?",default="LA-1.zip",help="ASVspoof LA ZIP archive")
    parser.add_argument("--output-root",default="datasets/audio/asvspoof2019")
    parser.add_argument("--metadata",default="datasets/audio/asvspoof_metadata.csv")
    args=parser.parse_args();archive_path=Path(args.archive);root=Path(args.output_root);metadata_path=Path(args.metadata)
    if not archive_path.is_file(): raise SystemExit(f"Archive not found: {archive_path}")
    root.mkdir(parents=True,exist_ok=True); metadata_path.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(archive_path) as archive:
        names=set(archive.namelist()); all_rows=[]
        for protocol,audio_prefix in PROTOCOLS:
            if protocol not in names: raise SystemExit(f"Expected protocol file is missing from archive: {protocol}")
            content=archive.read(protocol).decode("utf-8")
            all_rows.extend(rows_from_protocol(content,audio_prefix))
        missing=[member for member,_,_ in all_rows if member not in names]
        if missing: raise SystemExit(f"Archive is missing {len(missing)} protocol-listed audio files; first: {missing[0]}")
        for index,(member,_,_) in enumerate(all_rows,1):
            destination=root/member
            destination.parent.mkdir(parents=True,exist_ok=True)
            if not destination.exists():
                with archive.open(member) as src,destination.open("wb") as dst: shutil.copyfileobj(src,dst)
            if index%5000==0: print(f"Extracted/checked {index} of {len(all_rows)} clips")
    with metadata_path.open("w",newline="",encoding="utf-8") as output:
        writer=csv.writer(output);writer.writerow(["filepath","speaker_id","label"])
        for member,speaker,label in all_rows: writer.writerow([member,speaker,label])
    print(f"Metadata: {metadata_path} ({len(all_rows)} train/dev clips)")
    print(f"Audio extracted under: {root}")
    print("Labels: 0=bonafide, 1=spoof")

if __name__=="__main__": main()
