#!/usr/bin/env python3
"""Audit course-hybrid signal under explicit pre-deadline freshness gates.

Research only. Requires all six unique snapshot_course_number values and all six
snapshots at least the selected number of minutes before deadline. Course weights
are selected on earlier whole dates only; later dates are untouched.
"""
import csv, json, math, statistics
from collections import defaultdict
from pathlib import Path

SOURCE=Path("data/racer_history.csv")
OUT=Path("data/course_hybrid_timeliness_validation.json")
START_DATE="2026-12-02"
CUTOFFS=[5,10]
WEIGHTS=[i/10 for i in range(11)]

def num(x):
    try:
        v=float(x)
        return v if math.isfinite(v) else None
    except (TypeError,ValueError):
        return None

def ranks(rows,field,higher=True):
    vals=[(r["entry_number"],num(r.get(field))) for r in rows]
    if any(v is None for _,v in vals): return None
    vals.sort(key=lambda x:x[1],reverse=higher)
    out={}
    for i,(lane,_) in enumerate(vals,1): out.setdefault(lane,[]).append(i)
    return {k:statistics.mean(v) for k,v in out.items()}

def course_ranks(rows,cutoff):
    mins=[num(r.get("snapshot_minutes_before_deadline")) for r in rows]
    if any(v is None or v<cutoff for v in mins): return None
    if any(not r.get("snapshot_captured_at") for r in rows): return None
    vals=[(r["entry_number"],num(r.get("snapshot_course_number"))) for r in rows]
    if any(v is None or not v.is_integer() or not 1<=v<=6 for _,v in vals): return None
    if {int(v) for _,v in vals}!=set(range(1,7)): return None
    vals.sort(key=lambda x:(x[1],int(x[0])))
    return {lane:i for i,(lane,_) in enumerate(vals,1)}

def score(r,w):
    s={lane:(1-w)*r["base"][lane]+w*r["course"][lane] for lane in r["base"]}
    order=sorted(s,key=lambda lane:(s[lane],int(lane)))
    rank=order.index(r["winner"])+1
    return rank

def metrics(rows,w):
    if not rows:return {"n":0}
    rr=[score(r,w) for r in rows]
    n=len(rr)
    return {"n":n,"top1_percent":round(100*sum(x==1 for x in rr)/n,2),
            "top2_percent":round(100*sum(x<=2 for x in rr)/n,2),
            "top4_percent":round(100*sum(x<=4 for x in rr)/n,2),
            "mean_winner_rank":round(statistics.mean(rr),3),
            "mrr":round(statistics.mean(1/x for x in rr),4)}

def main():
    grouped=defaultdict(list)
    with SOURCE.open(newline="",encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            key=(row.get("date",""),str(row.get("stadium_number","")),str(row.get("race_number","")))
            if all(key):grouped[key].append(row)
    races=[]
    for key,rows in grouped.items():
        if key[0]<START_DATE or len(rows)!=6:continue
        lanes=[str(int(num(r.get("entry_number")))) if num(r.get("entry_number")) is not None else "" for r in rows]
        if len(set(lanes))!=6 or "" in lanes:continue
        winners=[r for r in rows if num(r.get("place_number"))==1]
        if len(winners)!=1:continue
        nr=ranks(rows,"national_win_rate");lr=ranks(rows,"local_win_rate")
        if nr is None or lr is None:continue
        races.append({"date":key[0],"winner":str(int(num(winners[0]["entry_number"]))),
          "base":{lane:statistics.mean([nr[lane],lr[lane]]) for lane in lanes},
          "rows":rows})
    races.sort(key=lambda x:(x["date"]))
    dates=sorted({r["date"] for r in races})
    split=max(1,min(len(dates)-1,int(len(dates)*.7)))
    train_dates=set(dates[:split]);test_dates=set(dates[split:])
    train_all=[r for r in races if r["date"] in train_dates]
    test_all=[r for r in races if r["date"] in test_dates]
    results={}
    for cutoff in CUTOFFS:
        eligible=[]
        for r in races:
            c=course_ranks(r["rows"],cutoff)
            if c is not None:
                eligible.append({**r,"course":c})
        tr=[r for r in eligible if r["date"] in train_dates]
        te=[r for r in eligible if r["date"] in test_dates]
        if len(tr)<30 or not te:
            results[str(cutoff)]={"status":"insufficient","train_n":len(tr),"test_n":len(te)}
            continue
        leaderboard=[{"weight":w,"metrics":metrics(tr,w)} for w in WEIGHTS]
        chosen=max(leaderboard,key=lambda x:(x["metrics"]["top1_percent"],x["metrics"]["mrr"],x["metrics"]["top4_percent"],-x["weight"]))
        w=chosen["weight"]
        results[str(cutoff)]={"status":"completed","minimum_minutes_before_deadline":cutoff,
          "train_n_all":len(train_all),"test_n_all":len(test_all),
          "train_n_eligible":len(tr),"test_n_eligible":len(te),
          "train_coverage_percent":round(100*len(tr)/len(train_all),2),
          "test_coverage_percent":round(100*len(te)/len(test_all),2),
          "selected_weight_train_only":w,"train_selected":chosen["metrics"],
          "test_baseline_same_eligible":metrics(te,0.0),
          "test_hybrid_same_eligible":metrics(te,w),
          "test_baseline_all":metrics([{**r,"course":{k:0 for k in r["base"]}} for r in test_all if r["date"] in test_dates],0.0),
          "test_gain_pp":{"top1":round(metrics(te,w)["top1_percent"]-metrics(te,0)["top1_percent"],2),
                          "top2":round(metrics(te,w)["top2_percent"]-metrics(te,0)["top2_percent"],2),
                          "top4":round(metrics(te,w)["top4_percent"]-metrics(te,0)["top4_percent"],2)},
          "training_weight_grid":leaderboard}
    out={"status":"completed","research_only":True,"does_not_change_live_predictions":True,
      "strict_chronological_whole_date_split":True,"start_date":START_DATE,
      "train_dates":sorted(train_dates),"test_dates":sorted(test_dates),
      "base":"mean within-race ranks of national_win_rate and local_win_rate",
      "course_feature":"snapshot_course_number; all six boats must have a unique 1-6 course assignment",
      "freshness_gate":"all six snapshot_minutes_before_deadline values must be >= cutoff; all six snapshot_captured_at values nonblank",
      "cutoffs":results,
      "caveats":["This evaluates winner ranking, not six-ticket hit rate or ROI.",
       "Cutoff thresholds are predeclared sensitivity checks; no threshold or weight is approved for production.",
       "A positive minutes-before-deadline value and capture timestamp are the available pre-deadline provenance fields; no post-start data is used.",
       "Only weights selected on training dates are evaluated on later untouched dates."]}
    OUT.parent.mkdir(exist_ok=True);OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
