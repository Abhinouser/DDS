"""Train on speaker-separated feature CSV: columns speaker_id,label, then feature columns matching FEATURE_NAMES."""
import argparse
from pathlib import Path
import joblib,pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import accuracy_score,precision_score,recall_score,f1_score,confusion_matrix,roc_curve
from .feature_extraction import FEATURE_NAMES
ROOT=Path(__file__).resolve().parents[2]
def main():
    p=argparse.ArgumentParser();p.add_argument("csv",nargs="?",default=str(ROOT/"datasets/audio/features.csv"));a=p.parse_args();df=pd.read_csv(a.csv)
    required={"speaker_id","label",*FEATURE_NAMES}
    if not required.issubset(df.columns): raise SystemExit("CSV requires speaker_id,label and all documented audio feature columns.")
    df=df.dropna(subset=list(required)); groups=df.speaker_id; X=df[FEATURE_NAMES]; y=df.label.astype(int)
    if set(y.unique())!={0,1}: raise SystemExit("Both labels required: 1=synthetic, 0=natural.")
    outer=GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42)
    trainval_idx,test_idx=next(outer.split(X,y,groups))
    inner=GroupShuffleSplit(n_splits=1,test_size=.2,random_state=43)
    train_rel,val_rel=next(inner.split(X.iloc[trainval_idx],y.iloc[trainval_idx],groups.iloc[trainval_idx]))
    train_idx=trainval_idx[train_rel];val_idx=trainval_idx[val_rel]
    model=RandomForestClassifier(n_estimators=300,class_weight="balanced",random_state=42,n_jobs=-1)
    model.fit(X.iloc[train_idx],y.iloc[train_idx])
    positive_index=list(model.classes_).index(1)
    val_scores=model.predict_proba(X.iloc[val_idx])[:,positive_index]
    val_labels=y.iloc[val_idx]
    val_fpr,val_tpr,val_thresholds=roc_curve(val_labels,val_scores,pos_label=1)
    # Fit balanced Platt calibration on validation speakers so 50% separates natural vs synthetic speech
    calibrator=LogisticRegression(class_weight="balanced")
    calibrator.fit(val_scores.reshape(-1,1),val_labels)
    raw_threshold=float(-calibrator.intercept_[0]/calibrator.coef_[0][0])
    threshold=min(max(raw_threshold,0.0),1.0)
    # Closest validation point for reporting
    best=min(range(len(val_thresholds)),key=lambda i:abs(float(val_thresholds[i])-threshold))
    test_scores=model.predict_proba(X.iloc[test_idx])[:,positive_index]
    test_cal_scores=calibrator.predict_proba(test_scores.reshape(-1,1))[:,1]
    pred=(test_cal_scores>=0.5).astype(int)
    tn,fp,fn,tp=confusion_matrix(y.iloc[test_idx],pred,labels=[0,1]).ravel()
    metrics={"accuracy":accuracy_score(y.iloc[test_idx],pred),"precision":precision_score(y.iloc[test_idx],pred,zero_division=0),"recall":recall_score(y.iloc[test_idx],pred,zero_division=0),"f1":f1_score(y.iloc[test_idx],pred,zero_division=0),"confusion_matrix":[[int(tn),int(fp)],[int(fn),int(tp)]],"false_positive_rate":float(fp/(fp+tn)) if fp+tn else 0.0,"validation_target_false_positive_rate":None,"validation_false_positive_rate":float(val_fpr[best]),"decision_threshold":threshold,"calibration_method":"balanced_platt","test_size":len(test_idx),"dataset":Path(a.csv).name,"test_speakers":int(groups.iloc[test_idx].nunique()),"validation_speakers":int(groups.iloc[val_idx].nunique())}
    out=ROOT/"ml/saved_models";out.mkdir(exist_ok=True);joblib.dump({"model":model,"calibrator":calibrator,"feature_names":FEATURE_NAMES,"decision_threshold":threshold,"metrics":metrics},out/"audio_model.joblib");print(metrics)
if __name__=="__main__":main()
