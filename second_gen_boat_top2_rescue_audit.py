#!/usr/bin/env python3
"""Research-only audit of a boat win-rate rescue candidate outside current top four."""
import csv, json, math
from collections import defaultdict
from pathlib import Path

HISTORY=Path("data/racer_history.csv")
PREDICTIONS=Path("data/second_gen_hierarchical_st_combo.csv")
OUT_JSON=Path("data/second_gen_boat_top2_rescue_audit.json")
OUT_CSV=Path("data/second_gen_boat_top2_rescue_audit.csv")
VARIANT="base_only"
HIGH_PAYOUT=10000

def num(v):
    try:
        x=float(v)
        return x if math.isfinite(x) else None
    except (TypeError,ValueError):
        return None

def key(r):
    return (r.get("date",""),str(r.get("stadium_number","")),str(r.get("race_number","")))

def read(p):
    with p.open(newline="",encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def summarize(rows):
    n=len(rows)
    misses=[r for r in rows if not r["base_top4_hit"]]
    rescued=[r for r in misses if r["rescue_hit"]]
    high=[r for r in misses if r["high_payout"]]
    return {
      "races":n,"base_top4_hits":n-len(misses),
      "base_top4_hit_rate_percent":round(100*(n-len(misses))/n,2) if n else None,
      "base_top4_misses":len(misses),"rescue_hits_among_misses":len(rescued),
      "expanded_top5_hits":n-len(misses)+len(rescued),
      "expanded_top5_hit_rate_percent":round(100*(n-len(misses)+len(rescued))/n,2) if n else None,
      "high_payout_misses_10000_plus":len(high),
      "high_payout_misses_rescued":sum(r["rescue_hit"] for r in high)
    }

def main():
    if not HISTORY.exists() or not PREDICTIONS.exists():
        raise SystemExit("Required input files missing")
    history=defaultdict(list)
    for r in read(HISTORY):
        if all(key(r)): history[key(r)].append(r)
    out=[]; seen=set()
    for p in read(PREDICTIONS):
        if p.get("variant")!=VARIANT: continue
        k=key(p)
        if k in seen: continue
        seen.add(k); entrants=history.get(k,[]); payout=num(p.get("payout_yen"))
        if len(entrants)!=6 or payout is None: continue
        winner=next((r for r in entrants if num(r.get("place_number"))==1),None)
        if winner is None: continue
        top4=[x.strip() for x in (p.get("top4_candidates") or "").split(";") if x.strip()]
        if len(top4)!=4 or len(set(top4))!=4: continue
        lanes=[]
        for r in entrants:
            lane=num(r.get("entry_number")); rate=num(r.get("boat_top_2_percent"))
            if lane is None or rate is None: lanes=[]; break
            lanes.append((str(int(lane)),rate))
        if len(lanes)!=6 or len({x[0] for x in lanes})!=6: continue
        ranked=sorted(lanes,key=lambda x:(-x[1],int(x[0])))
        rescue=next(lane for lane,_ in ranked if lane not in top4)
        winner_lane=str(int(num(winner.get("entry_number"))))
        out.append({"date":k[0],"stadium_number":k[1],"race_number":k[2],
          "payout_yen":int(payout),"high_payout":int(payout>=HIGH_PAYOUT),
          "winner_lane":winner_lane,"current_top4":";".join(top4),
          "base_top4_hit":int(winner_lane in top4),"rescue_lane":rescue,
          "rescue_hit":int(rescue==winner_lane),
          "winner_boat_top2_rank":next(i for i,x in enumerate(ranked,1) if x[0]==winner_lane)})
    out.sort(key=lambda r:(r["date"],int(r["stadium_number"]),int(r["race_number"])))
    dates=sorted({r["date"] for r in out})
    if len(dates)<4: raise SystemExit(f"Need 4+ dates, found {len(dates)}")
    split=max(1,min(len(dates)-1,math.floor(len(dates)*.7)))
    train_dates,test_dates=dates[:split],dates[split:]
    train=[r for r in out if r["date"] in set(train_dates)]
    test=[r for r in out if r["date"] in set(test_dates)]
    result={"research_only":True,"does_not_change_live_predictions":True,
      "pre_race_boat_top2_only_for_rescue_selection":True,
      "payout_and_finish_used_only_as_evaluation_labels":True,
      "strict_chronological_whole_date_split":True,
      "exploratory_rule_selected_after_initial_holdout_inspection":True,
      "rescue_rule":"Highest boat_top_2_percent among lanes outside current top four; ties break by lower lane.",
      "variant":VARIANT,"high_payout_threshold_yen":HIGH_PAYOUT,
      "paired_races":len(out),"train_dates":train_dates,"test_dates":test_dates,
      "train":summarize(train),"test":summarize(test),
      "caveats":["Candidate coverage is not six-ticket trifecta hit rate or profitability.",
      "This hypothesis was prompted by inspection of an earlier holdout; results are exploratory, not confirmatory.",
      "A later untouched forward date block is required before adoption.",
      "Production predictions, ticket construction and main.py remain unchanged."]}
    OUT_JSON.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    with OUT_CSV.open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
    print(json.dumps({"paired_races":len(out),"train":result["train"],"test":result["test"],
      "train_dates":train_dates,"test_dates":test_dates},ensure_ascii=False))

if __name__=="__main__": main()
