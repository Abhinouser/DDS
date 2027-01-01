"""Train from a licensed CSV with columns url,label where label is 1=phishing, 0=legitimate."""
import argparse
from pathlib import Path
import joblib, pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from urllib.parse import urlsplit
from .feature_extraction import FEATURE_NAMES, extract_features
ROOT = Path(__file__).resolve().parents[2]
def main():
    p=argparse.ArgumentParser(); p.add_argument("csv", nargs="?", default=str(ROOT / "datasets/url/urls.csv")); a=p.parse_args()
    df=pd.read_csv(a.csv)
    if not {"url","label"}.issubset(df.columns): raise SystemExit("CSV must contain url,label columns (1=phishing, 0=legitimate).")
    df=df.dropna(subset=["url","label"]).drop_duplicates("url")
    X=[extract_features(str(u)) for u in df.url]; y=df.label.astype(int)
    # Keep every URL from a hostname in a single partition to reduce near-duplicate leakage.
    groups=[urlsplit(str(u) if "://" in str(u) else "http://"+str(u)).hostname or str(u) for u in df.url]
    if set(y.unique()) != {0,1}: raise SystemExit("Both label classes 0 and 1 are required.")
    split=GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42)
    train_idx,test_idx=next(split.split(X,y,groups))
    Xtr=[X[i] for i in train_idx];Xte=[X[i] for i in test_idx];ytr=y.iloc[train_idx];yte=y.iloc[test_idx]
    if set(ytr.unique()) != {0,1} or set(yte.unique()) != {0,1}: raise SystemExit("The host-grouped split must contain both classes; review dataset composition.")
    model=RandomForestClassifier(n_estimators=300,class_weight="balanced",random_state=42,n_jobs=-1); model.fit(Xtr,ytr); pred=model.predict(Xte)
    tn,fp,fn,tp=confusion_matrix(yte,pred,labels=[0,1]).ravel()
    metrics={"accuracy":accuracy_score(yte,pred),"precision":precision_score(yte,pred,zero_division=0),"recall":recall_score(yte,pred,zero_division=0),"f1":f1_score(yte,pred,zero_division=0),"confusion_matrix":[[int(tn),int(fp)],[int(fn),int(tp)]],"false_positive_rate":fp/(fp+tn) if fp+tn else 0,"test_size":len(yte),"test_hosts":len(set(groups[i] for i in test_idx)),"dataset":Path(a.csv).name}
    out=ROOT/"ml/saved_models"; out.mkdir(exist_ok=True); joblib.dump({"model":model,"feature_names":FEATURE_NAMES,"metrics":metrics},out/"url_model.joblib")
    print(metrics)
if __name__=="__main__": main()
