#!/usr/bin/env python3
"""Paired chronological six-ticket challenger for non-lane-1 first axes.

Reconstructs the exact score-ranked top-four ticket generator used by main.py.
Only races where reconstructed baseline tickets exactly match stored tickets
are retained. No production code or predictions are modified.
"""
import csv, json, math
from collections import defaultdict
from itertools import permutations
from pathlib import Path

PRED = Path("data/predictions.csv")
RES = Path("data/race_results.csv")
OUT = Path("data/non_lane1_axis_challenger.csv")
SUMMARY = Path("data/non_lane1_axis_challenger_summary.json")
STAKE = 600

def read(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def key(r):
    return (r.get("date",""), str(r.get("stadium_number","")), str(r.get("race_number","")))

def winner(v):
    p = str(v or "").replace(" ","").split("-")
    return p if len(p)==3 and len(set(p))==3 and all(x in "123456" and len(x)==1 for x in p) else None

def scores_from(details):
    scores={str(i):0.0 for i in range(1,7)}
    used=0
    for metric in details.values():
        pts=metric.get("points") if isinstance(metric,dict) else None
        if not isinstance(pts,dict) or not pts: continue
        used+=1
        for lane,val in pts.items():
            if str(lane) in scores:
                try: scores[str(lane)]+=float(val or 0)
                except (TypeError,ValueError): pass
    return scores,used

def tickets(scores, forced_axis=None):
    top=sorted(scores,key=lambda x:(-scores[x],int(x)))[:4]
    combos=[]
    for a,b,c in permutations(top,3):
        combos.append((scores[a]*3+scores[b]*2+scores[c],a,b,c))
    combos.sort(key=lambda z:(-z[0],int(z[1]),int(z[2]),int(z[3])))
    axis=forced_axis or combos[0][1]
    main=[x for x in combos if x[1]==axis][:3]
    backup=[x for x in combos if x[1]!=axis][:3]
    if len(main)!=3 or len(backup)!=3: return None
    return ([f"{a}-{b}-{c}" for _,a,b,c in main],
            [f"{a}-{b}-{c}" for _,a,b,c in backup])

def metric(rows):
    n=len(rows)
    if not n: return {"races":0}
    hits=sum(x["hit"] for x in rows)
    ret=sum(x["return_yen"] for x in rows)
    stake=n*STAKE
    cumulative=peak=dd=0
    streak=longest=0
    daily=defaultdict(int)
    venue=defaultdict(lambda:[0,0,0])
    for x in sorted(rows,key=lambda z:(z["date"],int(z["stadium_number"]),int(z["race_number"]))):
        profit=x["return_yen"]-STAKE
        cumulative+=profit; peak=max(peak,cumulative); dd=max(dd,peak-cumulative)
        streak=streak+1 if not x["hit"] else 0; longest=max(longest,streak)
        daily[x["date"]]+=profit
        v=venue[x["stadium_number"]]; v[0]+=1; v[1]+=int(x["hit"]); v[2]+=profit
    return {
      "races":n,"hits":hits,"hit_rate_pct":round(100*hits/n,2),
      "stake_yen":stake,"return_yen":ret,"net_yen":ret-stake,
      "roi_pct":round(100*ret/stake,2),"max_drawdown_yen":dd,
      "longest_losing_streak":longest,
      "positive_days":sum(v>0 for v in daily.values()),"days":len(daily),
      "positive_venues":sum(v[2]>0 for v in venue.values()),"venues":len(venue)
    }

def main():
    results={key(r):r for r in read(RES) if r.get("winning_combination")}
    predictions=read(PRED)
    rows=[]; counts=defaultdict(int)
    for p in predictions:
        k=key(p); r=results.get(k)
        if not r: counts["unsettled"]+=1; continue
        try:
            if p["generated_at"]>=p["closed_at"]: counts["late_prediction"]+=1; continue
            d=json.loads(p.get("evaluation_details") or "{}")
            scores,used=scores_from(d)
            if used<3: counts["insufficient_metrics"]+=1; continue
            rank=sorted(scores,key=lambda x:(-scores[x],int(x)))
            base=tickets(scores)
            if not base: counts["invalid_tickets"]+=1; continue
            bm=";".join(base[0]); bb=";".join(base[1])
            if bm!=(p.get("main_candidates") or "") or bb!=(p.get("backup_candidates") or ""):
                counts["baseline_reconstruction_mismatch"]+=1; continue
            if rank[0]=="1": counts["lane1_axis"]+=1; continue
            alt=tickets(scores,rank[1])
            if not alt: counts["invalid_challenger"]+=1; continue
            w=winner(r.get("winning_combination"))
            if not w: counts["invalid_result"]+=1; continue
            win="-".join(w); payout=int(float(r.get("payout_yen") or 0))
            conf=float(p.get("confidence_score") or 0)
            for label,picks in (("baseline",base),("runner_up_axis",alt)):
                allp=picks[0]+picks[1]
                hit=win in allp
                rows.append({"date":p["date"],"stadium_number":str(p["stadium_number"]),
                  "race_number":str(p["race_number"]),"strategy":label,
                  "confidence_score":conf,"score_gap":scores[rank[0]]-scores[rank[1]],
                  "winning_combination":win,"hit":int(hit),
                  "return_yen":payout if hit else 0,
                  "main_candidates":";".join(picks[0]),"backup_candidates":";".join(picks[1])})
            counts["paired_races"]+=1
        except Exception as e:
            counts["parse_or_row_error"]+=1
    by={s:[r for r in rows if r["strategy"]==s] for s in ("baseline","runner_up_axis")}
    summary={"scope":"non-lane-1 axes only; exact six-ticket comparison; ¥100 per ticket",
      "method":"Reconstructed baseline must exactly match stored main.py tickets; challenger forces score-ranked runner-up as main axis, then selects the same top-3-per-axis ticket rule.",
      "counts":dict(counts),"baseline":metric(by["baseline"]),"runner_up_axis":metric(by["runner_up_axis"])}
    # Confidence abstention thresholds, evaluated on identical paired races.
    for threshold in (0,2,4,6,8,10,12,15):
        for s in ("baseline","runner_up_axis"):
            subset=[r for r in by[s] if r["confidence_score"]>=threshold]
            summary.setdefault("confidence_filters",{}).setdefault(str(threshold),{})[s]=metric(subset)
    # Chronological halves; no tuning or threshold selection on the later half.
    dates=sorted({r["date"] for r in by["baseline"]})
    if dates:
        cut=dates[len(dates)//2]
        summary["chronological_split"]={"cut_date":cut,
          "early":{"baseline":metric([r for r in by["baseline"] if r["date"]<cut]),
                   "runner_up_axis":metric([r for r in by["runner_up_axis"] if r["date"]<cut])},
          "late":{"baseline":metric([r for r in by["baseline"] if r["date"]>=cut]),
                  "runner_up_axis":metric([r for r in by["runner_up_axis"] if r["date"]>=cut])}}
    with OUT.open("w",newline="",encoding="utf-8-sig") as f:
        fields=["date","stadium_number","race_number","strategy","confidence_score","score_gap",
          "winning_combination","hit","return_yen","main_candidates","backup_candidates"]
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    SUMMARY.write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
