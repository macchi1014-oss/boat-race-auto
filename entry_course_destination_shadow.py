#!/usr/bin/env python3
"""Leakage-safe multiclass shadow model for actual course destination (1-6)."""
import csv, json, math
from collections import defaultdict
from pathlib import Path

SOURCE=Path("data/racer_history.csv")
OUT_JSON=Path("data/entry_course_destination_shadow.json")
OUT_CSV=Path("data/entry_course_destination_shadow_predictions.csv")
HOLDOUT_DATES=5
SHRINK_STRENGTH=12.0
ALPHA=0.5

def valid_lane(v):
    try:
        n=int(float(v)); return n if 1<=n<=6 else None
    except (TypeError,ValueError): return None

def observations(rows):
    out=[]
    for r in rows:
        date=str(r.get("date","")).strip()
        racer=str(r.get("racer_number","")).strip()
        entry=valid_lane(r.get("entry_number"))
        course=valid_lane(r.get("course_number"))
        venue=str(r.get("stadium_number","")).strip()
        if date and racer and entry and course and venue:
            out.append({"date":date,"racer":racer,"venue":venue,"entry":entry,"course":course})
    return sorted(out,key=lambda x:(x["date"],x["venue"],x["entry"],x["racer"]))

def normalized(counts):
    total=sum(counts)
    den=total+6*ALPHA
    return [(x+ALPHA)/den for x in counts]

def fit_history(history):
    venue_entry=defaultdict(lambda:[0]*6)
    entry_global=defaultdict(lambda:[0]*6)
    racer_venue_entry=defaultdict(lambda:[0]*6)
    for r in history:
        venue_entry[(r["venue"],r["entry"])][r["course"]-1]+=1
        entry_global[r["entry"]][r["course"]-1]+=1
        racer_venue_entry[(r["racer"],r["venue"],r["entry"])][r["course"]-1]+=1
    return venue_entry,entry_global,racer_venue_entry

def predict(history, day_rows):
    ve,eg,rve=fit_history(history)
    out=[]
    for r in day_rows:
        base_counts=ve[(r["venue"],r["entry"])]
        if sum(base_counts)<1:
            base_counts=eg[r["entry"]]
        base=normalized(base_counts)
        rc=rve[(r["racer"],r["venue"],r["entry"])]
        n=sum(rc)
        candidate=[(rc[i]+SHRINK_STRENGTH*base[i])/(n+SHRINK_STRENGTH) for i in range(6)]
        out.append({**r,"changed":int(r["entry"]!=r["course"]),
                    "baseline":base,"candidate":candidate,"prior_racer_samples":n,
                    "baseline_n":sum(ve[(r["venue"],r["entry"])])})
    return out

def score(rows, field):
    if not rows: return {"n":0}
    n=len(rows); logloss=0.0; brier=0.0; top1=top2=0
    changed_n=changed_hit1=changed_hit2=0
    for r in rows:
        p=r[field]; y=r["course"]-1
        logloss-=math.log(max(1e-12,p[y]))
        brier+=sum((p[j]-(1.0 if j==y else 0.0))**2 for j in range(6))
        order=sorted(range(6),key=lambda j:p[j],reverse=True)
        top1+=order[0]==y; top2+=y in order[:2]
        if r["changed"]:
            changed_n+=1; changed_hit1+=order[0]==y; changed_hit2+=y in order[:2]
    return {"n":n,"logloss":round(logloss/n,6),"multiclass_brier":round(brier/n,6),
            "top1_percent":round(top1/n*100,3),"top2_percent":round(top2/n*100,3),
            "changed_n":changed_n,
            "changed_top1_percent":round(changed_hit1/changed_n*100,3) if changed_n else None,
            "changed_top2_percent":round(changed_hit2/changed_n*100,3) if changed_n else None}

def comparison(rows, group_field):
    groups=defaultdict(list)
    for r in rows: groups[r[group_field]].append(r)
    reports=[]
    for key,items in sorted(groups.items(),key=lambda x:str(x[0])):
        if len(items)<30: continue
        a=score(items,"baseline"); b=score(items,"candidate")
        reports.append({"group":key,"n":len(items),
                        "logloss_delta":round(b["logloss"]-a["logloss"],6),
                        "brier_delta":round(b["multiclass_brier"]-a["multiclass_brier"],6),
                        "top1_delta_pp":round(b["top1_percent"]-a["top1_percent"],3),
                        "changed_top1_delta_pp":round((b["changed_top1_percent"] or 0)-(a["changed_top1_percent"] or 0),3)})
    return reports

def main():
    with SOURCE.open(newline="",encoding="utf-8-sig") as f: raw=list(csv.DictReader(f))
    obs=observations(raw)
    dates=sorted({r["date"] for r in obs})
    if len(dates)<=HOLDOUT_DATES: raise SystemExit("Not enough dates for chronological holdout")
    holdout=dates[-HOLDOUT_DATES:]; history=[]; scored=[]
    for d in dates:
        today=[r for r in obs if r["date"]==d]
        if d in holdout: scored.extend(predict(history,today))
        history.extend(today)
    base=score(scored,"baseline"); cand=score(scored,"candidate")
    by_date=comparison(scored,"date"); by_entry=comparison(scored,"entry"); by_venue=comparison(scored,"venue")
    report={"research_only":True,"does_not_change_live_predictions":True,
      "outcome":"actual_course_1_to_6","source_rows":len(raw),"valid_observations":len(obs),
      "date_count":len(dates),"holdout_dates":holdout,"strict_prior_date_only":True,
      "baseline_venue_entry_model":base,"racer_venue_entry_shrunk_model":cand,
      "deltas_candidate_minus_baseline":{"logloss":round(cand["logloss"]-base["logloss"],6),
       "multiclass_brier":round(cand["multiclass_brier"]-base["multiclass_brier"],6),
       "top1_pp":round(cand["top1_percent"]-base["top1_percent"],3),
       "changed_top1_pp":round((cand["changed_top1_percent"] or 0)-(base["changed_top1_percent"] or 0),3)},
      "stability":{"by_date":by_date,"by_entry":by_entry,
       "venue_groups_n_at_least_30":len(by_venue),
       "venue_logloss_improved":sum(x["logloss_delta"]<0 for x in by_venue),
       "venue_brier_improved":sum(x["brier_delta"]<0 for x in by_venue),
       "venue_top1_improved":sum(x["top1_delta_pp"]>0 for x in by_venue),
       "venue_details":by_venue},
      "decision_rule":"Research candidate only. Require better multiclass logloss and Brier, improved actual-course top1/top2 on changed boats, and venue/entry stability before testing any frozen trifecta portfolio. No ROI claim from this classification test."}
    OUT_JSON.parent.mkdir(exist_ok=True)
    OUT_JSON.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    fields=["date","venue","racer","entry","course","changed","prior_racer_samples","baseline_n"]
    with OUT_CSV.open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=fields+["baseline_p"+str(i) for i in range(1,7)]+["candidate_p"+str(i) for i in range(1,7)])
        w.writeheader()
        for r in scored:
            row={k:r[k] for k in fields}
            row.update({"baseline_p"+str(i+1):r["baseline"][i] for i in range(6)})
            row.update({"candidate_p"+str(i+1):r["candidate"][i] for i in range(6)})
            w.writerow(row)
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__": main()
