#!/usr/bin/env python3
"""Audit term-growth signals by pre-race course provenance; research only."""
import csv, json, math, random
from collections import defaultdict
from pathlib import Path
from racer_term_features import latest_available_development, development_features

TERM=Path("data/racer_term_development/official_racer_term_changes.csv")
RACES=Path("data/second_gen_prior_racer_features.csv")
OUT=Path("data/racer_term_course_quality_audit.json")
CSV_OUT=Path("data/racer_term_course_quality_audit.csv")

def read(path):
    with path.open(newline="",encoding="utf-8-sig") as f: return list(csv.DictReader(f))
def num(x):
    try:
        v=float(x); return v if math.isfinite(v) else None
    except (TypeError,ValueError): return None
def ranks(items):
    ordered=sorted(items.items(),key=lambda x:(-x[1],x[0]))
    out={}; i=0
    while i<len(ordered):
        j=i+1
        while j<len(ordered) and ordered[j][1]==ordered[i][1]: j+=1
        r=(i+1+j)/2
        for k,_ in ordered[i:j]: out[k]=r
        i=j
    return out
def metrics(records):
    if not records: return {"races":0,"boats":0}
    n=len(records)
    return {"races":n,"boats":sum(x["boats"] for x in records),
      "winner_top1_pct":round(100*sum(x["top1"] for x in records)/n,2),
      "winner_top2_pct":round(100*sum(x["top2"] for x in records)/n,2),
      "winner_top3_pct":round(100*sum(x["top3"] for x in records)/n,2),
      "top_ranked_mean_finish":round(sum(x["top_finish"] for x in records)/n,3)}
def paired_comparison(details, metric, reps=10000):
    by_race=defaultdict(dict)
    for x in details:
        if x["group"]=="snapshot_verified" and x["feature"] in {
            "ability_only_paired_cohort","ability_plus_course_top2_snapshot"}:
            key=(x["date"],x["stadium"],x["race"])
            by_race[key][x["feature"]]=x
    pairs=[]
    for v in by_race.values():
        a=v.get("ability_only_paired_cohort"); c=v.get("ability_plus_course_top2_snapshot")
        if a and c: pairs.append((c[metric]-a[metric], c["top_finish"]-a["top_finish"]))
    if not pairs: return {"paired_races":0}
    rng=random.Random(20261204)
    vals=[p[0] for p in pairs]
    boots=[]
    for _ in range(reps):
        sample=[vals[rng.randrange(len(vals))] for _ in vals]
        boots.append(sum(sample)/len(sample))
    boots.sort()
    lo=boots[int(0.025*reps)]
    hi=boots[min(reps-1,int(0.975*reps))]
    return {"paired_races":len(pairs),"metric":metric,
      "mean_delta_percentage_points":round(100*sum(vals)/len(vals),2),
      "bootstrap_95pct_ci_percentage_points":[round(100*lo,2),round(100*hi,2)],
      "mean_top_ranked_finish_delta_composite_minus_ability":round(sum(p[1] for p in pairs)/len(pairs),3),
      "bootstrap_replicates":reps,
      "interpretation":"Positive hit-rate delta favors composite; negative finish delta favors composite. Descriptive bootstrap only."}
def main():
    terms=defaultdict(list)
    for x in read(TERM): terms[str(x.get("racer_number","")).strip()].append(x)
    grouped=defaultdict(list)
    for x in read(RACES):
        k=(x.get("date",""),str(x.get("stadium_number","")),str(x.get("race_number","")))
        if all(k): grouped[k].append(x)
    names=("ability_only","ability_only_paired_cohort","course_top2_snapshot_only","course_top3_snapshot_only",
           "course_st_snapshot_only","ability_plus_course_top2_snapshot")
    results={g:[] for g in ("snapshot_verified","entry_fallback_or_other")}
    details=[]
    source_counts=defaultdict(int)
    for key,boats in sorted(grouped.items()):
        if len(boats)!=6: continue
        data={}
        for b in boats:
            racer=str(b.get("racer_number","")).strip()
            selected=latest_available_development(terms.get(racer,[]),racer,key[0])
            f=development_features(selected)
            src=(b.get("feature_course_source") or "missing").strip()
            source_counts[src]+=1
            course=(b.get("feature_course") or "").strip()
            if course not in {"1","2","3","4","5","6"}: course=""
            snap=("snapshot" in src.lower()) and bool(course)
            if snap:
                f["course_top2_snapshot"]=f.get(f"course{course}_top2_change")
                f["course_top3_snapshot"]=f.get(f"course{course}_top3_change")
                f["course_st_snapshot"]=f.get(f"course{course}_st_improvement")
            else:
                f["course_top2_snapshot"]=f["course_top3_snapshot"]=f["course_st_snapshot"]=None
            data[racer]={"finish":num(b.get("actual_finish")),"source":src,"snapshot":snap,"f":f}
        if len(data)!=6 or any(v["finish"] is None for v in data.values()): continue
        for group,eligible in (
            ("snapshot_verified",lambda v:v["snapshot"]),
            ("entry_fallback_or_other",lambda v:not v["snapshot"])):
            subset={r:v for r,v in data.items() if eligible(v)}
            if len(subset)<4: continue
            winner=next((r for r,v in subset.items() if v["finish"]==1),None)
            if winner is None: continue
            specs={
             "ability_only":lambda v:v["f"].get("term_ability_change"),
             "course_top2_snapshot_only":lambda v:v["f"].get("course_top2_snapshot"),
             "course_top3_snapshot_only":lambda v:v["f"].get("course_top3_snapshot"),
             "course_st_snapshot_only":lambda v:v["f"].get("course_st_snapshot")}
            for name,get in specs.items():
                vals={r:get(v) for r,v in subset.items() if get(v) is not None}
                if len(vals)<4 or winner not in vals: continue
                rr=ranks(vals)
                order=sorted(vals,key=lambda r:(-vals[r],r))
                rec={"group":group,"feature":name,"date":key[0],"stadium":key[1],"race":key[2],
                     "boats":len(vals),"top1":int(winner in order[:1]),"top2":int(winner in order[:2]),
                     "top3":int(winner in order[:3]),"top_finish":subset[order[0]]["finish"]}
                results[group].append(rec); details.append(rec)
            # Composite is evaluated only within snapshot-confirmed boats and uses
            # within-race rank sums, avoiding scale mismatch between metrics.
            if group=="snapshot_verified":
                pairs={r:(v["f"].get("term_ability_change"),v["f"].get("course_top2_snapshot"))
                       for r,v in subset.items()}
                pairs={r:p for r,p in pairs.items() if p[0] is not None and p[1] is not None}
                if len(pairs)>=4 and winner in pairs:
                    ar=ranks({r:p[0] for r,p in pairs.items()})
                    cr=ranks({r:p[1] for r,p in pairs.items()})
                    score={r:ar[r]+cr[r] for r in pairs}
                    order=sorted(score,key=lambda r:(score[r],r))
                    # Paired baseline: ability-only on exactly the same boats/races
                    # that have both growth signals. This avoids cohort-size bias.
                    paired_order=sorted(pairs,key=lambda r:(-pairs[r][0],r))
                    paired={"group":group,"feature":"ability_only_paired_cohort","date":key[0],
                         "stadium":key[1],"race":key[2],"boats":len(pairs),
                         "top1":int(winner in paired_order[:1]),"top2":int(winner in paired_order[:2]),
                         "top3":int(winner in paired_order[:3]),"top_finish":subset[paired_order[0]]["finish"]}
                    results[group].append(paired); details.append(paired)
                    rec={"group":group,"feature":"ability_plus_course_top2_snapshot","date":key[0],
                         "stadium":key[1],"race":key[2],"boats":len(score),
                         "top1":int(winner in order[:1]),"top2":int(winner in order[:2]),
                         "top3":int(winner in order[:3]),"top_finish":subset[order[0]]["finish"]}
                    results[group].append(rec); details.append(rec)
    paired={m:paired_comparison(details,m) for m in ("top1","top2","top3")}
    summary={"paired_comparison":paired,"research_only":True,"live_predictions_changed":False,
      "source_counts":dict(sorted(source_counts.items())),
      "groups":{g:{feature:metrics([x for x in rows if x["feature"]==feature])
                   for feature in names} for g,rows in results.items()},
      "notes":["Snapshot-verified means feature_course_source contains 'snapshot'; all other sources are excluded from the strict group.",
       "Composite ranks term ability growth and course-specific top-2 growth separately within each race, then sums ranks.",
       "At least four eligible boats are required; metrics are retrospective ranking associations, not ROI or causal evidence.",
       "No live prediction code is changed."]}
    OUT.write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    with CSV_OUT.open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=["group","feature","date","stadium","race","boats","top1","top2","top3","top_finish"])
        w.writeheader(); w.writerows(details)
    print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
