#!/usr/bin/env python3
"""Research-only expanding-window validation for role-specific ticket weights."""
import csv, json
from collections import defaultdict
from pathlib import Path

SOURCE=Path("data/second_gen_role_specific_shadow.csv")
PICKS=Path("data/second_gen_hierarchical_st_combo.csv")
OUT=Path("data/second_gen_role_specific_walkforward.json")
CSV_OUT=Path("data/second_gen_role_specific_walkforward.csv")
STAKE=600
MIN_DATES=3
MIN_RACES=100

def read(path):
    if not path.exists(): raise SystemExit(f"Missing input: {path}")
    with path.open(newline="",encoding="utf-8-sig") as f: return list(csv.DictReader(f))
def key(r): return (r.get("date",""),str(r.get("stadium_number","")),str(r.get("race_number","")))
def split(s): return [x.strip() for x in (s or "").split(";") if x.strip()]
def evaluate(rows):
    n=len(rows); hits=sum(int(r.get("hit",0)) for r in rows)
    ret=sum(int(float(r.get("return_yen",0) or 0)) for r in rows); stake=n*STAKE
    return {"races":n,"hits":hits,"hit_percent":round(100*hits/n,2) if n else None,
            "stake_yen":stake,"return_yen":ret,"profit_yen":ret-stake,
            "roi_percent":round(100*ret/stake,2) if stake else None,
            "first_position_coverage_percent":round(100*sum(int(r.get("first_covered",0)) for r in rows)/n,2) if n else None,
            "second_position_coverage_percent":round(100*sum(int(r.get("second_covered",0)) for r in rows)/n,2) if n else None,
            "third_position_coverage_percent":round(100*sum(int(r.get("third_covered",0)) for r in rows)/n,2) if n else None}

def main():
    source=read(SOURCE); picks=read(PICKS)
    required={"date","stadium_number","race_number","w1","w2","w3","hit","payout_yen","return_yen","first_covered","second_covered","third_covered"}
    if not source or not required.issubset(source[0]): raise SystemExit("Role-specific CSV missing required fields")
    policies=defaultdict(dict)
    for r in source:
        k=key(r); label="|".join(r[x] for x in ("w1","w2","w3"))
        if not all(k) or k in policies[label]: raise SystemExit(f"Invalid/duplicate policy row: {k} {label}")
        policies[label][k]=r
    source_keys=set().union(*(set(v) for v in policies.values()))
    baseline={}
    for r in picks:
        if r.get("variant")!="base_only": continue
        k=key(r)
        if k not in source_keys: continue
        if k in baseline: raise SystemExit(f"Duplicate baseline: {k}")
        actual=str(r.get("winning_combination","")).strip(); parts=actual.split("-")
        tickets=split(r.get("main_candidates"))+split(r.get("backup_candidates"))
        payout=int(float(r.get("payout_yen",0) or 0))
        if len(parts)!=3 or len(tickets)!=6: raise SystemExit(f"Invalid baseline tickets: {k}")
        hit=int(actual in tickets)
        baseline[k]={"date":k[0],"hit":hit,"return_yen":payout*tickets.count(actual) if hit else 0,
          "first_covered":int(any(t.split("-")[0]==parts[0] for t in tickets)),
          "second_covered":int(any(t.split("-")[1]==parts[1] for t in tickets)),
          "third_covered":int(any(t.split("-")[2]==parts[2] for t in tickets))}
    common=set(baseline)
    for m in policies.values(): common &= set(m)
    if len(common)<MIN_RACES+1: raise SystemExit(f"Insufficient paired races: {len(common)}")
    dates=sorted({k[0] for k in common}); labels=sorted(policies)
    folds=[]; selected_oos=[]; baseline_oos=[]; fixed={x:[] for x in labels}; freq=defaultdict(int)
    for i in range(MIN_DATES,len(dates)):
        train_dates=set(dates[:i]); test_date=dates[i]
        train_keys=[k for k in common if k[0] in train_dates]
        test_keys=[k for k in common if k[0]==test_date]
        if len(train_keys)<MIN_RACES or not test_keys: continue
        train_metrics={x:evaluate([policies[x][k] for k in train_keys]) for x in labels}
        selected=max(labels,key=lambda x:(train_metrics[x]["hit_percent"],train_metrics[x]["roi_percent"],
                    train_metrics[x]["second_position_coverage_percent"],train_metrics[x]["third_position_coverage_percent"]))
        test_metrics={x:evaluate([policies[x][k] for k in test_keys]) for x in labels}
        base=evaluate([baseline[k] for k in test_keys])
        folds.append({"train_start":dates[0],"train_end":dates[i-1],"test_date":test_date,
          "train_races":len(train_keys),"test_races":len(test_keys),"selected_policy":selected,
          "selected_train_metrics":train_metrics[selected],"selected_test":test_metrics[selected],
          "baseline_test":base,"test_metrics_all_policies":test_metrics})
        freq[selected]+=1
        selected_oos.extend(policies[selected][k] for k in test_keys)
        baseline_oos.extend(baseline[k] for k in test_keys)
        for x in labels: fixed[x].extend(policies[x][k] for k in test_keys)
    if not folds: raise SystemExit("No eligible expanding-window folds")
    sm=evaluate(selected_oos); bm=evaluate(baseline_oos); fm={x:evaluate(v) for x,v in fixed.items()}
    report={"research_only":True,"does_not_change_live_predictions":True,
      "strictly_prior_calendar_dates_only":True,"same_day_results_excluded_from_policy_selection":True,
      "expanding_window_walk_forward":True,"whole_calendar_dates_only":True,
      "policy_selected_from_prior_dates_only":True,"test_date_never_used_for_its_policy_selection":True,
      "same_test_races_for_selected_and_baseline":True,
      "selection_rule":"Prior-date hit rate, then ROI, then second/third-position coverage; frozen per target date.",
      "minimum_training_dates":MIN_DATES,"minimum_training_races":MIN_RACES,
      "paired_races":len(common),"date_count":len(dates),"dates":dates,
      "out_of_sample_dates":[f["test_date"] for f in folds],"fold_count":len(folds),
      "out_of_sample_races":len(selected_oos),"daily_selected_strategy":sm,
      "baseline_same_dates":bm,"roi_delta_vs_baseline_percentage_points":round(sm["roi_percent"]-bm["roi_percent"],2),
      "hit_delta_vs_baseline_percentage_points":round(sm["hit_percent"]-bm["hit_percent"],2),
      "fixed_policy_metrics_on_same_oos_races":fm,"policy_selection_frequency":dict(sorted(freq.items())),
      "folds":folds,"caveats":["Prior-date selection avoids same-day leakage, but repeated grid comparison can still overfit.",
      "All returns are hypothetical six tickets x 100 yen per race.","Relative improvement does not establish positive expected value.",
      "No live prediction, ticket construction, or main.py logic is changed."]}
    OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV_OUT.open("w",newline="",encoding="utf-8-sig") as f:
        fields=["test_date","train_start","train_end","selected_policy","selected_test_hits","baseline_test_hits",
          "selected_test_hit_percent","baseline_test_hit_percent","selected_test_roi","baseline_test_roi","test_races"]
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for x in folds:
            w.writerow({"test_date":x["test_date"],"train_start":x["train_start"],"train_end":x["train_end"],
              "selected_policy":x["selected_policy"],"selected_test_hits":x["selected_test"]["hits"],
              "baseline_test_hits":x["baseline_test"]["hits"],"selected_test_hit_percent":x["selected_test"]["hit_percent"],
              "baseline_test_hit_percent":x["baseline_test"]["hit_percent"],"selected_test_roi":x["selected_test"]["roi_percent"],
              "baseline_test_roi":x["baseline_test"]["roi_percent"],"test_races":x["test_races"]})
    print(f"Role-specific walk-forward: {len(folds)} folds, {len(selected_oos)} OOS races; selected hit {sm['hit_percent']}%, ROI {sm['roi_percent']}%; baseline hit {bm['hit_percent']}%, ROI {bm['roi_percent']}%")
if __name__=="__main__": main()
