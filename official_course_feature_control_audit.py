#!/usr/bin/env python3
"""Paired control audit: does official course_number change legacy predict_race?

Replays the same race and exact official snapshot under no official fields,
course-only, exhibition-only, and both. Research-only; no live picks changed.
"""
import json
from pathlib import Path

from official_beforeinfo_12_20_shadow import read_races, read_snapshots, race_key, parse_time, tickets
from official_beforeinfo_ablation import HISTORY, variant_picks, summarize

OUT=Path("data/official_course_feature_control_audit.json")

def main():
    history=[]
    import csv
    with HISTORY.open(newline="",encoding="utf-8-sig") as f:
        history=list(csv.DictReader(f))
    races=read_races()
    snapshots=read_snapshots()
    paired=[]
    missing={"race":0,"snapshot":0,"scorer":0}
    for row in history:
        key=race_key(row)
        race=races.get(key)
        if not race:
            missing["race"]+=1; continue
        target=parse_time(row.get("snapshot_at"))
        snapshot=None
        for captured,item in snapshots.get(key,[]):
            if target and captured==target:
                snapshot=item; break
        if snapshot is None:
            missing["snapshot"]+=1; continue
        variants={}
        for name,fields in (
            ("no_official_fields",()),
            ("course_only",("course_number",)),
            ("exhibition_only",("exhibition_time",)),
            ("both",("course_number","exhibition_time")),
        ):
            pick=variant_picks(race,snapshot,fields)
            if pick is None:
                break
            variants[name]=pick
        if len(variants)!=4:
            missing["scorer"]+=1; continue
        item={"date":row["date"],"winning_combination":row.get("winning_combination",""),
              "payout_yen":row.get("payout_yen","")}
        for name,(main,backup) in variants.items():
            item[name+"_main"]=main;item[name+"_backup"]=backup
            hit=bool(item["winning_combination"] and item["winning_combination"] in tickets(main,backup))
            item[name+"_hit"]=str(int(hit))
            item[name+"_return_yen"]=int(item["payout_yen"] or 0) if hit else 0
        paired.append(item)
    names=("no_official_fields","course_only","exhibition_only","both")
    summaries={name:summarize(paired,name) for name in names}
    equality={
      "course_only_equals_no_official_fields":sum(
        r["course_only_main"]==r["no_official_fields_main"] and r["course_only_backup"]==r["no_official_fields_backup"] for r in paired),
      "both_equals_exhibition_only":sum(
        r["both_main"]==r["exhibition_only_main"] and r["both_backup"]==r["exhibition_only_backup"] for r in paired),
      "paired_races":len(paired),
    }
    report={"research_only":True,"does_not_change_live_predictions":True,
      "same_race_same_snapshot_control":True,"paired_races":len(paired),
      "settled_races":sum(bool(r["winning_combination"]) for r in paired),
      "missing":missing,"equality":equality,"summary":summaries,
      "interpretation":"If course_only equals no_official_fields and both equals exhibition_only, the current rank scorer does not consume official course_number as a feature; previous saved-baseline comparisons cannot be called a course-only feature test."}
    if equality["course_only_equals_no_official_fields"]!=len(paired) or equality["both_equals_exhibition_only"]!=len(paired):
        raise SystemExit("Unexpected course feature effect: inspect scorer and snapshot mapping before interpretation")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__":main()
