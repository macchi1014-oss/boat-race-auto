#!/usr/bin/env python3
"""Conditional destination model: predict where a boat moves, given that it changes course."""
import csv, json, math
from collections import defaultdict
from pathlib import Path

SOURCE=Path("data/racer_history.csv")
OUT_JSON=Path("data/entry_course_destination_conditional_shadow.json")
OUT_CSV=Path("data/entry_course_destination_conditional_shadow_predictions.csv")
HOLDOUT_DATES=5
SHRINK_STRENGTH=8.0
ALPHA=0.5

def lane(v):
    try:
        n=int(float(v)); return n if 1<=n<=6 else None
    except (TypeError,ValueError): return None

def observations(rows):
    out=[]
    for r in rows:
        d=str(r.get("date","")).strip(); racer=str(r.get("racer_number","")).strip()
        venue=str(r.get("stadium_number","")).strip()
        e=lane(r.get("entry_number")); c=lane(r.get("course_number"))
        if d and racer and venue and e and c and e!=c:
            out.append({"date":d,"racer":racer,"venue":venue,"entry":e,"course":c})
    return sorted(out,key=lambda x:(x["date"],x["venue"],x["entry"],x["racer"]))

def norm(counts, entry):
    vals=[(counts[i]+ALPHA if i+1!=entry else 0.0) for i in range(6)]
    total=sum(vals)
    if total<=0:
        vals=[1.0 if i+1!=entry else 0.0 for i in range(6)]
        total=sum(vals)
    return [x/total for x in vals]

def fit(history):
    ve=defaultdict(lambda:[0]*6); eg=defaultdict(lambda:[0]*6); rve=defaultdict(lambda:[0]*6); re=defaultdict(lambda:[0]*6); rg=defaultdict(lambda:[0]*6)
    for r in history:
        ve[(r["venue"],r["entry"])][r["course"]-1]+=1
        eg[r["entry"]][r["course"]-1]+=1
        rve[(r["racer"],r["venue"],r["entry"])][r["course"]-1]+=1
        re[(r["racer"],r["entry"])][r["course"]-1]+=1
        rg[r["racer"]][r["course"]-1]+=1
    return ve,eg,rve,re,rg

def predict(history, day_rows):
    ve,eg,rve,re,rg=fit(history); out=[]
    for r in day_rows:
        bc=ve[(r["venue"],r["entry"])]
        if sum(bc)==0: bc=eg[r["entry"]]
        base=norm(bc,r["entry"])
        rc=rve[(r["racer"],r["venue"],r["entry"])]
        # Only prior observations where this racer actually changed entry/course are in history.
        n=sum(rc)
        cand=[(rc[i]+SHRINK_STRENGTH*base[i])/(n+SHRINK_STRENGTH) for i in range(6)]
        # Re-normalize after excluding the registered entry lane.
        cand=norm([cand[i]*100000 for i in range(6)],r["entry"])
        re_counts=re[(r["racer"],r["entry"])]
        re_n=sum(re_counts)
        cand_entry=[(re_counts[i]+SHRINK_STRENGTH*base[i])/(re_n+SHRINK_STRENGTH) for i in range(6)]
        cand_entry=norm([cand_entry[i]*100000 for i in range(6)],r["entry"])
        rg_counts=rg[r["racer"]]
        rg_n=sum(rg_counts)
        cand_global=[(rg_counts[i]+SHRINK_STRENGTH*base[i])/(rg_n+SHRINK_STRENGTH) for i in range(6)]
        cand_global=norm([cand_global[i]*100000 for i in range(6)],r["entry"])
        out.append({**r,"baseline":base,"candidate":cand,"candidate_entry":cand_entry,
                    "candidate_global":cand_global,"prior_racer_changes":n,
                    "prior_racer_entry_changes":re_n,"prior_racer_global_changes":rg_n})
    return out

def score(rows, field):
    if not rows: return {"n":0,"top1_percent":0.0,"top2_percent":0.0,"logloss":None,"brier":None}
    ll=br=0.0; h1=h2=0
    for r in rows:
        p=r[field]; y=r["course"]-1
        ll-=math.log(max(1e-12,p[y])); br+=sum((p[j]-(j==y))**2 for j in range(6))
        order=sorted(range(6),key=lambda j:p[j],reverse=True)
        h1+=order[0]==y; h2+=y in order[:2]
    n=len(rows)
    return {"n":n,"top1_percent":round(100*h1/n,3),"top2_percent":round(100*h2/n,3),
            "logloss":round(ll/n,6),"brier":round(br/n,6)}

def main():
    with SOURCE.open(newline="",encoding="utf-8-sig") as f: raw=list(csv.DictReader(f))
    obs=observations(raw); dates=sorted({r["date"] for r in obs})
    if len(dates)<=HOLDOUT_DATES: raise SystemExit("Not enough dates")
    holdout=dates[-HOLDOUT_DATES:]; rolling_dates=set(dates[-15:]); hist=[]; scored=[]; rolling=[]
    for d in dates:
        today=[r for r in obs if r["date"]==d]
        if d in rolling_dates:
            day_predictions=predict(hist,today)
            rolling.extend(day_predictions)
            if d in holdout: scored.extend(day_predictions)
        hist.extend(today)
    base=score(scored,"baseline"); cand=score(scored,"candidate")
    cand_entry=score(scored,"candidate_entry"); cand_global=score(scored,"candidate_global")
    rolling_report={"n":len(rolling),"baseline":score(rolling,"baseline"),
      "racer_global":score(rolling,"candidate_global"),"racer_entry":score(rolling,"candidate_entry")}
    rolling_report["racer_global_delta"]={
      "top1_pp":round(rolling_report["racer_global"]["top1_percent"]-rolling_report["baseline"]["top1_percent"],3),
      "top2_pp":round(rolling_report["racer_global"]["top2_percent"]-rolling_report["baseline"]["top2_percent"],3),
      "logloss":round(rolling_report["racer_global"]["logloss"]-rolling_report["baseline"]["logloss"],6),
      "brier":round(rolling_report["racer_global"]["brier"]-rolling_report["baseline"]["brier"],6)}
    rolling_report["folds"]=[]
    for start in range(0,15,5):
        block_dates=dates[len(dates)-15+start:len(dates)-15+start+5]
        block=[r for r in rolling if r["date"] in block_dates]
        rolling_report["folds"].append({"dates":block_dates,"n":len(block),
          "baseline":score(block,"baseline"),"racer_global":score(block,"candidate_global")})
    bydate=[]
    for d in holdout:
        x=[r for r in scored if r["date"]==d]
        a=score(x,"baseline"); b=score(x,"candidate")
        bydate.append({"date":d,"n":len(x),"baseline_top1":a["top1_percent"],"candidate_top1":b["top1_percent"],
                       "baseline_top2":a["top2_percent"],"candidate_top2":b["top2_percent"],
                       "logloss_delta":round(b["logloss"]-a["logloss"],6)})
    report={"research_only":True,"does_not_change_live_predictions":True,
      "target":"actual_course_conditional_on_entry_change","source_rows":len(raw),"changed_observations":len(obs),
      "holdout_dates":holdout,"strict_prior_date_only":True,
      "baseline_venue_entry_changed_only":base,"candidate_racer_venue_entry_shrunk":cand,
      "candidate_racer_entry_shrunk":cand_entry,
      "candidate_racer_global_shrunk":cand_global,
      "delta_candidate_minus_baseline":{"top1_pp":round(cand["top1_percent"]-base["top1_percent"],3),
       "top2_pp":round(cand["top2_percent"]-base["top2_percent"],3),
       "logloss":round(cand["logloss"]-base["logloss"],6),"brier":round(cand["brier"]-base["brier"],6)},
      "racer_entry_delta":{"top1_pp":round(cand_entry["top1_percent"]-base["top1_percent"],3),
       "top2_pp":round(cand_entry["top2_percent"]-base["top2_percent"],3),
       "logloss":round(cand_entry["logloss"]-base["logloss"],6),
       "brier":round(cand_entry["brier"]-base["brier"],6)},
      "racer_global_delta":{"top1_pp":round(cand_global["top1_percent"]-base["top1_percent"],3),
       "top2_pp":round(cand_global["top2_percent"]-base["top2_percent"],3),
       "logloss":round(cand_global["logloss"]-base["logloss"],6),
       "brier":round(cand_global["brier"]-base["brier"],6)},
      "by_date":bydate,"rolling_15day_walk_forward":rolling_report,
      "decision":"Research only. Compare conditional destination accuracy; this is not trifecta ROI and cannot be deployed without a frozen ticket backtest."}
    OUT_JSON.parent.mkdir(exist_ok=True)
    OUT_JSON.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    fields=["date","venue","racer","entry","course","prior_racer_changes","prior_racer_entry_changes","prior_racer_global_changes"]
    with OUT_CSV.open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=fields+[f"baseline_p{i}" for i in range(1,7)]+[f"candidate_p{i}" for i in range(1,7)]+[f"candidate_entry_p{i}" for i in range(1,7)]+[f"candidate_global_p{i}" for i in range(1,7)])
        w.writeheader()
        for r in scored:
            row={k:r[k] for k in fields}
            row.update({f"baseline_p{i+1}":r["baseline"][i] for i in range(6)})
            row.update({f"candidate_p{i+1}":r["candidate"][i] for i in range(6)})
            row.update({f"candidate_entry_p{i+1}":r["candidate_entry"][i] for i in range(6)})
            row.update({f"candidate_global_p{i+1}":r["candidate_global"][i] for i in range(6)})
            w.writerow(row)
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__": main()
