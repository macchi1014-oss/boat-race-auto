#!/usr/bin/env python3
"""Prospective shadow test of official term-level racer growth; production-safe."""
import csv, json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import adaptive_profile_shadow as model
from racer_term_features import latest_available_development, development_features

JST=ZoneInfo("Asia/Tokyo")
DATA=Path("data")
TERM=DATA/"racer_term_development"/"official_racer_term_changes.csv"
SHADOW=DATA/"term_growth_live_shadow.csv"
EVAL=DATA/"term_growth_live_shadow_evaluation.csv"
REPORT=DATA/"term_growth_live_shadow_evaluation.json"
WEIGHT=0.25
MIN_COURSE_COVERAGE=4
FIELDS=["date","stadium_number","race_number","closed_at","generated_at","weight",
"baseline_main","baseline_backup","ability_main","ability_backup","course_main","course_backup",
"combined_main","combined_backup","eligible_ability_boats","eligible_course_boats",
"eligible_combined_boats","term_labels"]

def read(path):
    if not path.exists(): return []
    with path.open(newline="",encoding="utf-8-sig") as f: return list(csv.DictReader(f))
def write(path,fields,rows):
    with path.open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
def deadline(value):
    try:
        dt=datetime.fromisoformat(value)
        return dt.replace(tzinfo=JST) if dt.tzinfo is None else dt.astimezone(JST)
    except (TypeError,ValueError): return None
def tickets(scores):
    a,b=model.make_six_tickets(scores); all_t=a+b
    if len(all_t)!=6 or len(set(all_t))!=6: raise ValueError("Invalid six-ticket set")
    return a,b
def course_coverage_ready(course_features, minimum=MIN_COURSE_COVERAGE):
    """Do not freeze a race until enough pre-deadline course snapshots exist."""
    return sum(value is not None for value in course_features.values()) >= minimum

def metrics(rows,field):
    n=len(rows); hits=sum(int(r[field]) for r in rows)
    returned=sum(int(r["payout_yen"]) for r in rows if int(r[field])); stake=n*600
    return {"races":n,"hits":hits,"hit_rate_percent":round(100*hits/n,2) if n else 0,
    "stake_yen":stake,"return_yen":returned,"profit_yen":returned-stake,
    "roi_percent":round(100*returned/stake,2) if n else 0}

def main():
    now=datetime.now(JST); predictions=model.read_csv(model.PREDICTIONS)
    results=model.read_csv(model.RESULTS); term_rows=read(TERM)
    if not predictions or not term_rows: raise SystemExit("Predictions or official term data missing")
    by_racer=defaultdict(list)
    for row in term_rows:
        racer=str(row.get("racer_number","")).strip()
        if racer: by_racer[racer].append(row)
    race_map={}
    for path in sorted(DATA.glob("????????.json")):
        for d,v,n,race in model.parse_races(path): race_map[model.key(d,v,n)]=race
    existing=read(SHADOW)
    keys={model.key(r["date"],r["stadium_number"],r["race_number"]) for r in existing}
    if len(keys)!=len(existing): raise SystemExit("Duplicate term-growth shadow keys")
    added=[]
    for pred in predictions:
        key=model.key(pred.get("date"),pred.get("stadium_number"),pred.get("race_number"))
        if key in keys: continue
        date,venue,rno=key; dt=deadline(pred.get("closed_at"))
        if dt is None or dt<=now: continue
        race=race_map.get(key)
        if not race: continue
        bm=model.split(pred.get("main_candidates")); bb=model.split(pred.get("backup_candidates"))
        if len(bm)!=3 or len(bb)!=3 or len(set(bm+bb))!=6: continue
        base=model.current_base_scores(pred)
        if not any(base.values()) or model.make_six_tickets(base)!=(bm,bb): continue
        racers=race.get("racers") or {}; previews=(race.get("preview") or {}).get("racers") or {}
        ability={}; course={}; terms=set()
        for lane in map(str,range(1,7)):
            boat=racers.get(lane) or {}; preview=previews.get(lane) or {}
            rid=str(boat.get("number",boat.get("racer_number",""))).strip()
            if not rid: ability={}; break
            selected=latest_available_development(by_racer.get(rid,[]),rid,date)
            features=development_features(selected)
            ability[lane]=features.get("term_ability_change")
            c=str(preview.get("course_number","")).strip()
            course[lane]=features.get(f"course{c}_top2_change") if c in {"1","2","3","4","5","6"} else None
            if selected: terms.add(str(selected.get("to_term","")))
        if set(ability)!=set(map(str,range(1,7))): continue
        eligible_ability={lane:value for lane,value in ability.items() if value is not None}
        eligible_course={lane:value for lane,value in course.items() if value is not None}
        # The schedule can run before exhibition/entry data is published. If we
        # freeze the race now, append-only storage would permanently lose its
        # course-growth signal. Wait for >=4 verified pre-race course numbers;
        # a later scheduled run will capture the same race before its deadline.
        if not course_coverage_ready(eligible_course): continue
        ap=model.average_rank_points(eligible_ability,higher=True) if len(eligible_ability)>=4 else {}
        cp=model.average_rank_points(eligible_course,higher=True) if len(eligible_course)>=4 else {}
        both={lane for lane in ability if ability[lane] is not None and course[lane] is not None}
        # Re-rank both signals on the identical cohort; require four boats so
        # a one- or two-boat fragment cannot move the candidate order.
        paired_ability=model.average_rank_points({lane:ability[lane] for lane in both},higher=True) if len(both)>=4 else {}
        paired_course=model.average_rank_points({lane:course[lane] for lane in both},higher=True) if len(both)>=4 else {}
        rank_sums={lane:paired_ability[lane]+paired_course[lane] for lane in both} if len(both)>=4 else {}
        xp=model.average_rank_points(rank_sums,higher=False) if len(both)>=4 else {}
        am,ab=tickets({k:base[k]+WEIGHT*ap.get(k,0) for k in base})
        cm,cb=tickets({k:base[k]+WEIGHT*cp.get(k,0) for k in base})
        xm,xb=tickets({k:base[k]+WEIGHT*xp.get(k,0) for k in base})
        added.append({"date":date,"stadium_number":venue,"race_number":rno,
        "closed_at":pred.get("closed_at",""),"generated_at":now.strftime("%Y-%m-%d %H:%M:%S"),
        "weight":WEIGHT,"baseline_main":";".join(bm),"baseline_backup":";".join(bb),
        "ability_main":";".join(am),"ability_backup":";".join(ab),
        "course_main":";".join(cm),"course_backup":";".join(cb),
        "combined_main":";".join(xm),"combined_backup":";".join(xb),
        "eligible_ability_boats":sum(x is not None for x in ability.values()),
        "eligible_course_boats":sum(x is not None for x in course.values()),
        "eligible_combined_boats":len(both),"term_labels":";".join(sorted(terms))})
    if added:
        existing.extend(added); existing.sort(key=lambda r:(r["date"],int(r["stadium_number"]),int(r["race_number"])))
        write(SHADOW,FIELDS,existing)
    result_map={model.key(r.get("date"),r.get("stadium_number"),r.get("race_number")):r for r in results}
    evaluated=[]
    for row in existing:
        key=model.key(row["date"],row["stadium_number"],row["race_number"]); result=result_map.get(key)
        if not result: continue
        win=result.get("winning_combination",""); payout=model.num(result.get("payout_yen"))
        if not win or payout is None: continue
        item={**row,"winning_combination":win,"payout_yen":int(payout)}
        for prefix in ("baseline","ability","course","combined"):
            ts=model.split(row[prefix+"_main"])+model.split(row[prefix+"_backup"])
            if len(ts)!=6 or len(set(ts))!=6: raise SystemExit(f"Invalid frozen {prefix} tickets: {key}")
            item[prefix+"_hit"]=int(win in set(ts))
        evaluated.append(item)
    evaluated.sort(key=lambda r:(r["date"],int(r["stadium_number"]),int(r["race_number"])))
    write(EVAL,FIELDS+["winning_combination","payout_yen","baseline_hit","ability_hit","course_hit","combined_hit"],evaluated)
    summary={"research_only":True,"does_not_change_live_predictions":True,
    "shadow_predictions_append_only":True,"created_strictly_before_deadline":True,
    "term_rows_selected_only_after_effective_date":True,
    "course_signal_requires_pre_race_preview_course":True,"minimum_course_coverage_boats":MIN_COURSE_COVERAGE,\n    "waits_for_course_snapshot_before_freezing":True,"same_settled_race_sample":True,
    "weight":WEIGHT,"shadow_predictions_total":len(existing),"new_shadow_predictions_this_run":len(added),
    "settled_paired_races":len(evaluated),"baseline":metrics(evaluated,"baseline_hit"),
    "ability_growth":metrics(evaluated,"ability_hit"),"course_growth":metrics(evaluated,"course_hit"),
    "ability_plus_course_growth":metrics(evaluated,"combined_hit"),
    "roi_delta_percentage_points":round(metrics(evaluated,"combined_hit")["roi_percent"]-metrics(evaluated,"baseline_hit")["roi_percent"],2) if evaluated else None,
    "caveat":"Six tickets x 100 yen are simulated. Term growth is not short-term form; research only, no production picks changed."}
    REPORT.write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"new":len(added),"total":len(existing),"settled":len(evaluated),
    "baseline_roi":summary["baseline"]["roi_percent"],"combined_roi":summary["ability_plus_course_growth"]["roi_percent"],
    "roi_delta":summary["roi_delta_percentage_points"]},ensure_ascii=False))
if __name__=="__main__": main()
