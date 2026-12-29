#!/usr/bin/env python3
"""Research-only incremental test of racer top-three residual signal.

All racer features use strictly earlier calendar dates. The residual removes a
simple expectation from existing overall-win/top-two form; it is not a claim
of a causal exhibition response. Candidate weights are selected on the first
70% of dates and frozen for the chronological test period.
"""
import csv, json, math
from collections import defaultdict
from itertools import permutations
from pathlib import Path

HISTORY=Path("data/racer_history.csv")
PICKS=Path("data/second_gen_hierarchical_st_combo.csv")
OUT_JSON=Path("data/racer_top3_residual_forward.json")
OUT_CSV=Path("data/racer_top3_residual_forward.csv")
WEIGHTS=(0.0,0.25,0.5,1.0,2.0)

def read(path):
    with path.open(newline="",encoding="utf-8-sig") as f: return list(csv.DictReader(f))
def num(v):
    try:
        x=float(v)
        return x if math.isfinite(x) else None
    except (TypeError,ValueError): return None
def split(v): return [x.strip() for x in (v or "").split(";") if x.strip()]
def key(r): return (r.get("date",""),str(r.get("stadium_number","")),str(r.get("race_number","")))
def rank_points(values,higher=True):
    ordered=sorted(values,key=lambda lane:(-values[lane] if higher else values[lane],int(lane)))
    return {lane:len(ordered)-i for i,lane in enumerate(ordered)}
def tickets(order):
    top4=order[:4]
    ps=sorted(permutations(top4,3),key=lambda p:(3*top4.index(p[0])+2*top4.index(p[1])+top4.index(p[2]),tuple(map(int,p))))
    return ["-".join(p) for p in ps[:6]]
def metric(rows):
    n=len(rows); hits=sum(r["hit"] for r in rows); returned=sum(r["return"] for r in rows)
    stake=n*600
    return {"races":n,"hits":hits,"hit_rate_percent":round(100*hits/n,2) if n else None,
            "stake_yen":stake,"return_yen":returned,"profit_yen":returned-stake,
            "roi_percent":round(100*returned/stake,2) if stake else None}
def main():
    hist=read(HISTORY); picks=read(PICKS)
    by_date=defaultdict(list)
    for r in hist:
        if r.get("date"): by_date[r["date"]].append(r)
    grouped=defaultdict(dict)
    for r in picks:
        if r.get("variant")=="base_only":
            k=key(r)
            if k in grouped: raise SystemExit(f"Duplicate baseline pick row: {k}")
            grouped[k]=r
    dates=sorted(by_date)
    cache={}
    for date in dates:
        prior=[r for d in dates if d<date for r in by_date[d]]
        by_racer=defaultdict(list)
        for r in prior:
            place=num(r.get("place_number"))
            if place is not None and 1<=place<=6: by_racer[str(r.get("racer_number",""))].append((r,int(place)))
        cache[date]=by_racer

    race_rows=[]
    for k,b in sorted(grouped.items()):
        date,stadium,race=k
        field=[r for r in by_date.get(date,[]) if str(r.get("stadium_number",""))==stadium and str(r.get("race_number",""))==race]
        if len(field)!=6: continue
        rec={}; racer_ids=set()
        for boat in field:
            lane=str(boat.get("entry_number","")).strip(); racer=str(boat.get("racer_number","")).strip()
            course=str(boat.get("snapshot_course_number","")).strip()
            if course not in {"1","2","3","4","5","6"}: course=lane
            if lane not in {"1","2","3","4","5","6"} or not racer or lane in rec or racer in racer_ids:
                rec={}; break
            racer_ids.add(racer)
            own=cache[date].get(racer,[])
            if not own: rec[lane]=None; continue
            n=len(own); wins=sum(p==1 for _,p in own); top2=sum(p<=2 for _,p in own); podium=sum(p<=3 for _,p in own)
            lane_own=[]
            for rr,p in own:
                hc=str(rr.get("snapshot_course_number","")).strip()
                if hc not in {"1","2","3","4","5","6"}: hc=str(rr.get("entry_number","")).strip()
                if hc==course: lane_own.append(p)
            st=[num(rr.get("result_start_timing")) for rr,_ in own]
            st=[x for x in st if x is not None and 0<x<=1]
            ow=(wins+3)/(n+18); ew=(sum(p==1 for p in lane_own)+2)/(len(lane_own)+12)
            t2=(top2+6)/(n+18); avg=(sum(p for _,p in own)+18*3.5)/(n+18)
            stm=(sum(st)+20*.17)/(len(st)+20)
            # Top-three propensity minus the portion expected from existing
            # top-two/overall-win form. Shrinkage keeps small samples modest.
            top3=(podium+9)/(n+18)
            expected=.60*t2+.25*ow+.15*.50
            rec[lane]={"overall_win":ow,"entry_win":ew,"top2":t2,"avg_finish":avg,"st_mean":stm,
                       "residual":top3-expected}
        if set(rec)!={"1","2","3","4","5","6"} or len(racer_ids)!=6: continue
        metrics={"overall_win":(.30,True),"entry_win":(.25,True),"top2":(.20,True),"avg_finish":(.15,False),"st_mean":(.10,False)}
        prof={lane:0.0 for lane in rec}
        for name,(w,hi) in metrics.items():
            vals={lane:rec[lane][name] for lane in rec if rec[lane] is not None}
            pts=rank_points(vals,hi) if vals else {}
            neutral=3.5
            for lane in rec: prof[lane]+=w*pts.get(lane,neutral)
        residual_vals={lane:rec[lane]["residual"] for lane in rec if rec[lane] is not None}
        residual_pts=rank_points(residual_vals,True) if residual_vals else {}
        base_top4=split(b.get("top4_candidates"))
        main=split(b.get("main_candidates")); backup=split(b.get("backup_candidates"))
        actual=b.get("winning_combination",""); payout=num(b.get("payout_yen"))
        if len(base_top4)!=4 or len(main)!=3 or len(backup)!=3 or not actual or payout is None: continue
        base_pts={lane:4-i for i,lane in enumerate(base_top4)}
        base_mult=(main+backup).count(actual)
        for w in WEIGHTS:
            order=sorted(rec,key=lambda lane:(-(base_pts.get(lane,0)+prof[lane]+w*residual_pts.get(lane,3.5)),int(lane)))
            generated=tickets(order)
            race_rows.append({"date":date,"stadium_number":stadium,"race_number":race,"weight":w,
                "hit":int(actual in set(generated)),"return":int(payout) if actual in set(generated) else 0,
                "baseline_hit":int(base_mult>0),"baseline_return":int(payout)*base_mult,
                "winning_combination":actual,"six_tickets":";".join(generated),
                "residual_rank_order":";".join(sorted(residual_pts,key=lambda x:(-residual_pts[x],int(x))))})
    if not race_rows: raise SystemExit("No complete matched race records.")
    ref={key(r) for r in race_rows if r["weight"]==0.0}
    dts=sorted({k[0] for k in ref})
    if len(dts)<4: raise SystemExit(f"Insufficient dates for chronological holdout: {len(dts)}")
    cut=max(1,min(len(dts)-1,int(len(dts)*.7)))
    train=set(dts[:cut]); test=set(dts[cut:])
    train_by={str(w):metric([{"hit":r["hit"],"return":r["return"]} for r in race_rows if r["weight"]==w and r["date"] in train]) for w in WEIGHTS}
    chosen=sorted(WEIGHTS,key=lambda w:(-(train_by[str(w)]["roi_percent"] or -1),-(train_by[str(w)]["hit_rate_percent"] or -1),w))[0]
    cand=[r for r in race_rows if r["weight"]==chosen and r["date"] in test]
    base=[{"hit":r["baseline_hit"],"return":r["baseline_return"]} for r in race_rows if r["weight"]==0.0 and r["date"] in test]
    if len(cand)!=len(base): raise SystemExit("Candidate/baseline holdout mismatch")
    result={"research_only":True,"production_unchanged":True,"strict_prior_calendar_dates":True,
        "train_dates":sorted(train),"test_dates":sorted(test),"weights":list(WEIGHTS),
        "selected_weight_on_train_only":chosen,"train_metrics_by_weight":train_by,
        "candidate_test":metric([{"hit":r["hit"],"return":r["return"]} for r in cand]),
        "baseline_test":metric(base),"matched_test_races":len(cand),
        "test_roi_delta_points":round(metric([{"hit":r["hit"],"return":r["return"]} for r in cand])["roi_percent"]-metric(base)["roi_percent"],2),
        "feature":"shrunk prior racer top-three rate minus a fixed expectation from existing top-two and overall-win rates; ranked within each six-racer field",
        "caveat":"Research-only heuristic residual; weights selected on train dates; short historical window; six tickets x 100 yen; no live model changes."}
    fields=list(cand[0])
    with OUT_CSV.open("w",newline="",encoding="utf-8-sig") as f:
        wr=csv.DictWriter(f,fieldnames=fields);wr.writeheader();wr.writerows(cand)
    OUT_JSON.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
