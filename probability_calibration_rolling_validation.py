#!/usr/bin/env python3
"""Expanding-window calibration stability check; research-only."""
import csv, json, math
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import numpy as np
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression

PRED=Path("data/predictions_probability_shadow.csv")
RESULT=Path("data/results_probability_shadow.csv")
OUT=Path("data/probability_calibration_rolling_validation.json")

def key(r):
    return (r.get("date",""),r.get("stadium_number",""),r.get("race_number",""))

def read(p):
    with p.open(newline="",encoding="utf-8-sig") as f: return list(csv.DictReader(f))

def metric(y,p):
    y=np.asarray(y,dtype=int); p=np.clip(np.asarray(p,dtype=float),1e-6,1-1e-6)
    return {"n":int(len(y)),"hits":int(y.sum()),
      "hit_rate_percent":round(float(y.mean()*100),3),
      "mean_predicted_percent":round(float(p.mean()*100),3),
      "brier":round(float(np.mean((p-y)**2)),6),
      "log_loss":round(float(-np.mean(y*np.log(p)+(1-y)*np.log(1-p))),6)}

def main():
    preds={key(r):r for r in read(PRED)}
    rows=defaultdict(list); seen=set(); excluded={"partial_course":0,"invalid_probability":0,"unsupported_course":0}
    for result in read(RESULT):
        k=key(result); pred=preds.get(k)
        if not pred or k in seen: continue
        seen.add(k)
        try:
            p=float(pred["six_ticket_probability"]); c=int(float(pred.get("course_known_count") or 0))
            y=int(result.get("main_hit")=="1" or result.get("backup_hit")=="1")
            d=datetime.strptime(k[0],"%Y-%m-%d").date()
            if not math.isfinite(p) or not 0<p<1: raise ValueError()
        except (ValueError,TypeError,KeyError):
            excluded["invalid_probability"]+=1; continue
        if 0<c<6: excluded["partial_course"]+=1; continue
        if c not in (0,6): excluded["unsupported_course"]+=1; continue
        rows[c].append({"date":d,"p":p,"y":y})
    cohorts={}
    for c, cohort in rows.items():
        dates=sorted({r["date"] for r in cohort})
        # Five non-overlapping two-date test windows, expanding training origin.
        first_test=9
        windows=[]; pooled={m:{"y":[],"p":[]} for m in ("raw","sigmoid","isotonic")}
        for start in range(first_test,len(dates),2):
            train_dates=set(dates[:start]); test_dates=set(dates[start:start+2])
            if len(test_dates)<2: continue
            train=[r for r in cohort if r["date"] in train_dates]
            test=[r for r in cohort if r["date"] in test_dates]
            if len(train)<100 or len({r["y"] for r in train})<2 or not test: continue
            x=np.array([r["p"] for r in train]).reshape(-1,1); yt=np.array([r["y"] for r in train])
            xt=np.array([r["p"] for r in test]); yy=np.array([r["y"] for r in test])
            sig=LogisticRegression(C=1.0,solver="lbfgs",random_state=0).fit(x,yt)
            iso=IsotonicRegression(y_min=.001,y_max=.999,out_of_bounds="clip").fit(x.ravel(),yt)
            forecasts={"raw":xt,"sigmoid":sig.predict_proba(xt.reshape(-1,1))[:,1],"isotonic":iso.predict(xt)}
            window={"train_through":max(train_dates).isoformat(),"test_dates":[d.isoformat() for d in sorted(test_dates)],"train_n":len(train),"test_n":len(test),"test_hits":int(yy.sum()),"methods":{}}
            for m,p in forecasts.items():
                window["methods"][m]=metric(yy,p)
                pooled[m]["y"].extend(yy.tolist()); pooled[m]["p"].extend(np.asarray(p).tolist())
            windows.append(window)
        cohorts[str(c)]={"unique_dates":len(dates),"rows":len(cohort),"windows":windows,
            "pooled_nonoverlap_test":{m:metric(v["y"],v["p"]) for m,v in pooled.items() if v["y"]}}
    out={"status":"completed","research_only":True,"does_not_change_live_predictions":True,
         "method":"expanding chronological train; five possible non-overlapping two-calendar-date test windows starting after first nine dates; calibrators refit each origin",
         "cohort_policy":"course_known_count 0 and 6 evaluated separately; partial 1-5 excluded",
         "cohorts":cohorts,"excluded":excluded,
         "caveats":["Small per-window samples; compare pooled proper scores and direction of change, not isolated best windows.",
                    "Pooled tests combine forecasts from sequentially refit calibrators; no test labels enter earlier fits.",
                    "Calibration does not imply hit-rate or ROI improvement; no production logic is changed."]}
    OUT.parent.mkdir(exist_ok=True); OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
