#!/usr/bin/env python3
"""Research-only six-ticket test of prior course-specific racer experience.

Uses only completed racer_history rows from calendar dates strictly before each
target date. Baseline top-four order is frozen from the existing hierarchical
ST combo research file. No production predictions are changed.
"""
import csv, json, math, statistics
from collections import defaultdict
from itertools import permutations
from pathlib import Path

HISTORY = Path("data/racer_history.csv")
PICKS = Path("data/second_gen_hierarchical_st_combo.csv")
CSV_OUT = Path("data/course_experience_six_ticket_validation.csv")
JSON_OUT = Path("data/course_experience_six_ticket_validation.json")
WEIGHTS = (0.0, 0.25, 0.5, 1.0, 2.0, 4.0)
PRIOR_STRENGTH = 8.0
PRIOR_MEAN = 1.0 / 6.0

def num(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None

def read(path):
    if not path.exists():
        raise SystemExit(f"Missing input: {path}")
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def key(r):
    return (r.get("date", ""), str(r.get("stadium_number", "")), str(r.get("race_number", "")))

def split(s):
    return [x.strip() for x in (s or "").split(";") if x.strip()]

def tickets(order):
    top4 = order[:4]
    rank = {x:i for i,x in enumerate(top4)}
    all_combos = sorted(permutations(top4, 3),
        key=lambda p:(3*rank[p[0]] + 2*rank[p[1]] + rank[p[2]], tuple(map(int,p))))
    return ["-".join(x) for x in all_combos[:6]]

def score_stats(rows):
    n = len(rows)
    if not n: return {"races":0}
    hits = sum(x["hit"] for x in rows)
    stake = n * 600
    ret = sum(x["payout"] for x in rows if x["hit"])
    return {"races":n, "hits":hits, "hit_rate_percent":round(hits/n*100,2),
            "top1_percent":round(sum(x["top1"] for x in rows)/n*100,2),
            "top4_percent":round(sum(x["top4"] for x in rows)/n*100,2),
            "assumed_stake_yen":stake, "assumed_return_yen":ret,
            "assumed_profit_yen":ret-stake, "assumed_roi_percent":round(ret/stake*100,2)}

def main():
    hist = read(HISTORY); picks = read(PICKS)
    hist_by_date = defaultdict(list)
    for r in hist:
        if r.get("date"): hist_by_date[r["date"]].append(r)
    grouped = defaultdict(dict)
    for r in picks:
        if r.get("variant") in {"base_only","base_plus_hier_t1_mean","base_plus_hier_t1_combined",
                               "base_plus_hier_t3_mean","base_plus_hier_t3_combined",
                               "base_plus_hier_t5_mean","base_plus_hier_t5_combined"}:
            grouped[key(r)][r["variant"]] = r

    race_rows = []
    for k, models in sorted(grouped.items()):
        if "base_only" not in models: continue
        base = models["base_only"]
        field = [r for r in hist_by_date.get(k[0],[])
                 if str(r.get("stadium_number",""))==k[1] and str(r.get("race_number",""))==k[2]]
        if len(field)!=6: continue
        top4 = split(base.get("top4_candidates"))
        actual = base.get("winning_combination","")
        payout = num(base.get("payout_yen"))
        if len(top4)!=4 or len(set(top4))!=4 or not actual or payout is None: continue
        prior = [r for d, rs in hist_by_date.items() if d < k[0] for r in rs]
        records={}
        for boat in field:
            lane=str(boat.get("entry_number","")).strip()
            racer=str(boat.get("racer_number","")).strip()
            course=str(boat.get("snapshot_course_number","")).strip()
            if course not in {"1","2","3","4","5","6"}: course=lane
            if lane not in {"1","2","3","4","5","6"} or not racer: records={}; break
            own=[r for r in prior if str(r.get("racer_number",""))==racer
                 and num(r.get("place_number")) is not None
                 and 1 <= num(r.get("place_number")) <= 6]
            wins=sum(num(r.get("place_number"))==1 for r in own)
            course_rows=[]
            for r in own:
                hc=str(r.get("snapshot_course_number","")).strip()
                if hc not in {"1","2","3","4","5","6"}: hc=str(r.get("entry_number","")).strip()
                if hc==course: course_rows.append(r)
            cw=sum(num(r.get("place_number"))==1 for r in course_rows)
            overall=(wins+PRIOR_STRENGTH*PRIOR_MEAN)/(len(own)+PRIOR_STRENGTH)
            course_rate=(cw+PRIOR_STRENGTH*overall)/(len(course_rows)+PRIOR_STRENGTH)
            records[lane]={"overall":overall,"course":course_rate,"course_n":len(course_rows)}
        if set(records)!={"1","2","3","4","5","6"}: continue
        base_order=top4+[x for x in ("1","2","3","4","5","6") if x not in top4]
        base_points={lane:4-i for i,lane in enumerate(top4)}
        winner=actual.split("-")[0]
        for mode in ("overall","course"):
            # Relative six-boat ranks keep the feature scale comparable to baseline points.
            ranked = sorted(records, key=lambda lane: (-records[lane][mode], int(lane)))
            signal_points = {lane: 6-i for i, lane in enumerate(ranked)}
            for w in WEIGHTS:
                order=sorted(records,key=lambda lane:(
                    -(base_points.get(lane,0)+w*signal_points[lane]),int(lane)))
                ts=tickets(order)
                race_rows.append({"date":k[0],"stadium_number":k[1],"race_number":k[2],
                    "mode":mode,"weight":w,"actual":actual,"payout":int(payout),
                    "top1":int(winner==order[0]),"top4":int(winner in order[:4]),
                    "hit":int(actual in ts),"course_history_boats":sum(v["course_n"]>0 for v in records.values()),
                    "tickets":";".join(ts)})
    if not race_rows: raise SystemExit("No paired races available")
    # Paired rows share same race; use calendar-date split (earliest 70% train, latest 30% holdout).
    dates=sorted({r["date"] for r in race_rows})
    cut=max(1,min(len(dates)-1,int(len(dates)*0.7))) if len(dates)>1 else 1
    train_dates=set(dates[:cut]); test_dates=set(dates[cut:])
    by_policy=defaultdict(list)
    for r in race_rows: by_policy[(r["mode"],r["weight"])].append(r)
    summaries={}
    for policy, rows in by_policy.items():
        train=[r for r in rows if r["date"] in train_dates]
        test=[r for r in rows if r["date"] in test_dates]
        summaries[f"{policy[0]}|{policy[1]}"]={"all":score_stats(rows),"train":score_stats(train),"holdout":score_stats(test)}
    # Select course weight using training hit rate, then ROI; compare to overall at same weight.
    course_candidates=[(w,summaries[f"course|{w}"]["train"]) for w in WEIGHTS]
    selected_weight=max(course_candidates,key=lambda z:(z[1].get("hit_rate_percent",-1),z[1].get("assumed_roi_percent",-1)))[0]
    # Daily walk-forward: select course weight using only earlier calendar dates.
    daily_course=[]; daily_overall=[]
    daily_weights={}
    for day in dates:
        prior_days=[d for d in dates if d < day]
        prior_course=[r for r in race_rows if r["mode"]=="course" and r["date"] in prior_days]
        if len(prior_course)>=200 and len(prior_days)>=2:
            train_by_weight=[]
            for w in WEIGHTS:
                subset=[r for r in prior_course if r["weight"]==w]
                train_by_weight.append((w, score_stats(subset)))
            chosen=max(train_by_weight,key=lambda z:(z[1].get("hit_rate_percent",-1),
                                                       z[1].get("assumed_roi_percent",-1)))[0]
        else:
            chosen=0.0
        daily_weights[day]=chosen
        daily_course.extend([r for r in race_rows if r["mode"]=="course" and r["date"]==day and r["weight"]==chosen])
        daily_overall.extend([r for r in race_rows if r["mode"]=="overall" and r["date"]==day and r["weight"]==chosen])
    daily_walk_forward={
      "selection_rule":"prior dates only; require >=200 prior races and >=2 prior dates; maximize prior hit rate, ROI tie-break; otherwise weight 0",
      "course_selected":score_stats(daily_course),
      "overall_same_daily_weight":score_stats(daily_overall),
      "daily_selected_weights":daily_weights
    }
    result={
      "research_only":True,"does_not_change_live_predictions":True,
      "strictly_prior_calendar_dates_only":True,"same_day_results_excluded_from_features":True,
      "same_race_set_and_six_ticket_method":True,"baseline_top4_order_frozen":True,
      "course_experience_is_snapshot_course_matched_with_entry_fallback":True,
      "prior_strength":PRIOR_STRENGTH,"prior_mean":PRIOR_MEAN,"weights":list(WEIGHTS),
      "paired_races":len({key(r) for r in race_rows}),"target_dates":dates,
      "train_dates":sorted(train_dates),"holdout_dates":sorted(test_dates),
      "selected_course_weight_on_train_only":selected_weight,
      "selected_course_holdout":summaries[f"course|{selected_weight}"]["holdout"],
      "overall_same_weight_holdout":summaries[f"overall|{selected_weight}"]["holdout"],
      "weight_summaries":summaries,
      "daily_walk_forward":daily_walk_forward,
      "caveats":["Six-ticket generation is a controlled research construction, not the production ticket generator.",
        "Payout and ROI are hypothetical at six tickets x 100 yen per race; not actual bets.",
        "Short date history makes holdout estimates exploratory; no production changes.",
        "Ties are resolved by lane number; no odds, motor, or exhibition inputs are used."]
    }
    CSV_OUT.parent.mkdir(exist_ok=True)
    with CSV_OUT.open("w",newline="",encoding="utf-8-sig") as f:
        writer=csv.DictWriter(f,fieldnames=list(race_rows[0])); writer.writeheader(); writer.writerows(race_rows)
    JSON_OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=="__main__": main()
