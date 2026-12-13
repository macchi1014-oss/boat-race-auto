#!/usr/bin/env python3
"""Research-only rolling-window course-ST gate for early races (R1-R8)."""
import csv, json
from collections import defaultdict
from pathlib import Path

SOURCE=Path("data/second_gen_course_st_reliability.csv")
OUT_JSON=Path("data/second_gen_course_st_early_rolling_gate.json")
OUT_CSV=Path("data/second_gen_course_st_early_rolling_gate.csv")
STAKE=600
WARMUP_DATES=5
WINDOWS=(3,5,7)


def load():
    grouped=defaultdict(dict)
    with SOURCE.open(newline="",encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            key=(row["date"],str(row["stadium_number"]),int(row["race_number"]))
            grouped[key][row["policy"]]=row
    races=[]
    for (date,venue,rn),p in grouped.items():
        if "baseline" not in p or "course_st_raw" not in p: continue
        b,raw=p["baseline"],p["course_st_raw"]
        if (b["winning_combination"],b["payout_yen"])!=(raw["winning_combination"],raw["payout_yen"]):
            raise ValueError(f"Outcome mismatch: {date}/{venue}/{rn}")
        races.append({"date":date,"venue":venue,"race":rn,"early":rn<=8,
          "baseline_hit":int(b["combo_hit"]),"raw_hit":int(raw["combo_hit"]),
          "payout":int(float(b["payout_yen"] or 0))})
    return sorted(races,key=lambda x:(x["date"],int(x["venue"]),x["race"]))


def metric(rows,key):
    n=len(rows); hits=sum(x[key] for x in rows)
    ret=sum(x["payout"] for x in rows if x[key]); inv=n*STAKE
    return {"races":n,"hits":hits,"hit_rate_pct":round(hits/n*100,2) if n else None,
      "investment_yen":inv,"return_yen":ret,"profit_yen":ret-inv,
      "roi_pct":round(ret/inv*100,2) if inv else None}


def main():
    races=load(); dates=sorted({x["date"] for x in races}); test_dates=dates[WARMUP_DATES:]
    test=[x for x in races if x["date"] in set(test_dates)]
    report={"research_only":True,"production_model_changed":False,"strict_past_only":True,
      "late_races_always_baseline":True,"source_races":len(races),"test_races":len(test),
      "warmup_dates":dates[:WARMUP_DATES],"test_dates":test_dates,"summaries":{},
      "daily":{},"decisions":[]}
    csv_rows=[]
    report["summaries"]["baseline_all"]=metric(test,"baseline_hit")
    report["summaries"]["raw_all"]=metric(test,"raw_hit")
    for window in WINDOWS:
        name=f"early_raw_rolling{window}dates_late_baseline"
        chosen_all=[]; report["daily"][name]={}
        for i,date in enumerate(test_dates):
            prior_dates=dates[max(0,dates.index(date)-window):dates.index(date)]
            train=[x for x in races if x["date"] in set(prior_dates) and x["early"]]
            b=metric(train,"baseline_hit"); raw=metric(train,"raw_hit")
            enabled=len(train)>0 and raw["hits"]>=b["hits"]+1 and raw["return_yen"]>b["return_yen"]
            day=[]
            for x in [r for r in races if r["date"]==date]:
                use_raw=x["early"] and enabled
                key="raw_hit" if use_raw else "baseline_hit"
                y={**x,"chosen_hit":x[key]}; day.append(y); chosen_all.append(y)
                csv_rows.append({"date":date,"policy":name,"training_dates":";".join(prior_dates),
                  "training_early_races":len(train),"gate_enabled_for_early":int(enabled),
                  "venue":x["venue"],"race_number":x["race"],
                  "segment":"R1-R8" if x["early"] else "R9-R12",
                  "chosen_policy":"course_st_raw" if use_raw else "baseline",
                  "baseline_hit":x["baseline_hit"],"raw_hit":x["raw_hit"],
                  "selected_hit":y["chosen_hit"],"payout_yen":x["payout"]})
            report["daily"][name][date]={"training_dates":prior_dates,
              "training_early_races":len(train),"gate_enabled_for_early":enabled,
              "baseline":metric(day,"baseline_hit"),"selected":metric(day,"chosen_hit")}
            report["decisions"].append({"date":date,"policy":name,"enabled":enabled,
              "training_dates":prior_dates,"training_early_races":len(train),
              "baseline_hits":b["hits"],"raw_hits":raw["hits"],
              "baseline_return_yen":b["return_yen"],"raw_return_yen":raw["return_yen"]})
        report["summaries"][name]=metric(chosen_all,"chosen_hit")
        report["summaries"][name]["raw_selected_races"]=sum(
          1 for x in csv_rows if x["policy"]==name and x["chosen_policy"]=="course_st_raw")
    report["method"]="For each date, inspect only early races from the preceding 3/5/7 calendar data dates. Enable raw course-ST for R1-R8 only if it has at least one more hit and higher return than baseline in that window. R9-R12 always baseline."
    report["caveat"]="Small historical sample and adaptive policy selection; shadow research only. ROI below 100% is unprofitable."
    OUT_JSON.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    with OUT_CSV.open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=list(csv_rows[0]) if csv_rows else [])
        w.writeheader();w.writerows(csv_rows)
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__": main()
