#!/usr/bin/env python3
"""Walk-forward ACTUAL ENTRY COURSE-conditioned official exhibition ST shadow.

Research only. Each test race is scored using official six-boat NORMAL ST
captured no later than its prediction timestamp. The actual entry-course x ST-rank effect is
estimated only from settled races on strictly earlier dates. No production
files are changed.
"""
import csv, json, os
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from itertools import permutations

DATA="data"
JST=timezone(timedelta(hours=9))
STAKE=600
MIN_COURSE_HISTORY=10
SHRINK_PRIOR=20.0
BONUS_SCALE=0.5
BONUS_CAP=1.0


def parse_dt(v):
    if not v: return None
    try:
        x=datetime.fromisoformat(str(v).strip().replace("Z","+00:00"))
        return x.replace(tzinfo=JST) if x.tzinfo is None else x
    except (ValueError,TypeError): return None


def read_csv(path):
    if not os.path.exists(path): return []
    with open(path,encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))


def key(r): return (str(r.get("date","")),str(r.get("stadium_number","")),str(r.get("race_number","")))


def rank_st(values):
    ordered=sorted(values.items(),key=lambda x:(x[1],int(x[0])))
    out={}; i=0; n=len(ordered)
    while i<n:
        j=i+1
        while j<n and ordered[j][1]==ordered[i][1]: j+=1
        rank=1+i
        for lane,_ in ordered[i:j]: out[lane]=rank
        i=j
    return out


def combos(scores):
    pool=sorted(scores,key=lambda x:(-scores[x],int(x)))[:4]
    ranked=sorted([(scores[a]*3+scores[b]*2+scores[c],a,b,c)
                   for a,b,c in permutations(pool,3)],
                  key=lambda x:(-x[0],int(x[1]),int(x[2]),int(x[3])))
    main=ranked[:3]; axis=main[0][1]
    main_set={f"{a}-{b}-{c}" for _,a,b,c in main}
    backup=[]
    for item in ranked:
        _,first,second,third=item
        combo=f"{first}-{second}-{third}"
        if first==axis or combo in main_set:
            continue
        backup.append(item)
        if len(backup)==3:
            break
    return [f"{a}-{b}-{c}" for _,a,b,c in main+backup]


def summary(items,prefix):
    n=len(items); hits=sum(x[prefix+"_hit"] for x in items)
    returned=sum(x[prefix+"_return"] for x in items); stake=n*STAKE
    return {"races":n,"hits":hits,"hit_rate_pct":round(hits/n*100,2) if n else None,
            "return_yen":returned,"stake_yen":stake,
            "roi_pct":round(returned/stake*100,2) if stake else None,
            "profit_yen":returned-stake}


def load_snapshots():
    out=defaultdict(list); path=DATA+"/official_beforeinfo_snapshots.jsonl"
    if os.path.exists(path):
        with open(path,encoding="utf-8") as f:
            for line in f:
                try:
                    s=json.loads(line); t=parse_dt(s.get("captured_at"))
                    if t: out[key(s)].append((t,s))
                except (ValueError,TypeError,json.JSONDecodeError): pass
    for v in out.values(): v.sort(key=lambda x:x[0])
    return out


def get_asof_st(snapshots,k,generated):
    eligible=[(t,s) for t,s in snapshots.get(k,[]) if t<=generated]
    if not eligible: return None
    captured,s=eligible[-1]
    boats=s.get("boats") or {}
    if set(boats)!={str(i) for i in range(1,7)}: return None
    if any(str(boats[str(i)].get("start_timing_flag") or "").upper()!="NORMAL" for i in range(1,7)): return None
    try:
        values={str(i):float(boats[str(i)]["start_timing_value"]) for i in range(1,7)}
        courses={str(i):int(boats[str(i)]["course_number"]) for i in range(1,7)}
    except (KeyError,TypeError,ValueError): return None
    if set(courses.values()) != set(range(1,7)): return None
    return captured,rank_st(values),courses


def base_scores(pred):
    try: details=json.loads(pred.get("evaluation_details") or "{}")
    except (ValueError,TypeError): return None
    scores={str(i):0.0 for i in range(1,7)}
    for metric in details.values():
        if not isinstance(metric,dict): continue
        for lane,value in (metric.get("points") or {}).items():
            if str(lane) in scores:
                try: scores[str(lane)]+=float(value or 0)
                except (TypeError,ValueError): pass
    return scores


def fit_course_effects(history):
    # history entries: {course, st_rank, win}; all from strictly earlier dates
    by_course=defaultdict(list); by_cell=defaultdict(list)
    for x in history:
        by_course[x["course"]].append(x["win"])
        by_cell[(x["course"],x["st_rank"])].append(x["win"])
    effects={}
    for course,finishes in by_course.items():
        if len(finishes)<MIN_COURSE_HISTORY: continue
        course_mean=sum(finishes)/len(finishes)
        for rank in range(1,7):
            cell=by_cell.get((course,rank),[])
            if not cell: continue
            # Shrink rank-specific mean toward the course-wide mean.
            rate=(sum(cell)+SHRINK_PRIOR*course_mean)/(len(cell)+SHRINK_PRIOR)
            bonus=max(-BONUS_CAP,min(BONUS_CAP,(rate-course_mean)*5.0*BONUS_SCALE))
            effects[(course,rank)]=bonus
    return effects,dict((c,len(v)) for c,v in by_course.items())


def main():
    predictions={}
    for p in read_csv(DATA+"/predictions.csv"):
        k=key(p); g=parse_dt(p.get("generated_at")); deadline=parse_dt(p.get("closed_at"))
        if not g or not deadline or g>=deadline: continue
        if k not in predictions or g>predictions[k][0]: predictions[k]=(g,p)
    results={key(r):r for r in read_csv(DATA+"/race_results.csv")}
    snapshots=load_snapshots()

    # Build settled historical feature rows using each race's own prediction-time snapshot.
    historical=[]
    for k,(g,p) in predictions.items():
        result=results.get(k)
        if not result: continue
        asof=get_asof_st(snapshots,k,g)
        if not asof: continue
        _,ranks,courses=asof
        winner=str(result.get("winning_combination") or "").split("-")
        if len(winner)!=3 or len(set(winner))!=3: continue
        for lane in map(str,range(1,7)):
            historical.append({"date":k[0],"course":courses[lane],"st_rank":ranks[lane],"win":int(lane==winner[0])})

    audit=[]; skips=defaultdict(int)
    for k,(generated,pred) in sorted(predictions.items()):
        result=results.get(k)
        if not result: skips["unsettled"]+=1; continue
        asof=get_asof_st(snapshots,k,generated)
        if not asof: skips["no_complete_normal_asof_st_or_valid_courses"]+=1; continue
        captured,ranks,courses=asof
        scores=base_scores(pred)
        if not scores: skips["bad_evaluation_details"]+=1; continue
        bt=combos(scores)
        saved=[x.strip() for x in ((pred.get("main_candidates") or "")+";"+(pred.get("backup_candidates") or "")).split(";") if x.strip()]
        if len(bt)!=6 or set(bt)!=set(saved): skips["baseline_reconstruction_mismatch"]+=1; continue
        # Strictly earlier calendar dates only: no same-day outcome leakage.
        history=[x for x in historical if x["date"]<k[0]]
        effects,course_counts=fit_course_effects(history)
        candidate={lane:scores[lane]+effects.get((courses[lane],ranks[lane]),0.0) for lane in scores}
        ct=combos(candidate)
        winner=str(result.get("winning_combination") or "")
        if len(winner.split("-"))!=3: skips["bad_result"]+=1; continue
        payout=int(float(result.get("payout_yen") or 0))
        bh=int(winner in bt); ch=int(winner in ct)
        audit.append({"date":k[0],"stadium":k[1],"race":k[2],"generated_at":generated.isoformat(),
                      "snapshot_at":captured.isoformat(),"winner":winner,"payout":payout,
                      "baseline_tickets":";".join(bt),"candidate_tickets":";".join(ct),
                      "baseline_hit":bh,"candidate_hit":ch,
                      "baseline_return":payout if bh else 0,"candidate_return":payout if ch else 0,
                      "changed":int(set(bt)!=set(ct)),
                      "training_history_boats":len(history),
                      "actual_course_by_entry":json.dumps(courses,sort_keys=True),"course_training_counts":json.dumps(course_counts,sort_keys=True)})
    fields=list(audit[0]) if audit else ["date","stadium","race","generated_at","snapshot_at","winner","payout","baseline_tickets","candidate_tickets","baseline_hit","candidate_hit","baseline_return","candidate_return","changed","training_history_boats","actual_course_by_entry","course_training_counts"]
    with open(DATA+"/official_exhibition_actual_course_st_forward_audit.csv","w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(audit)
    bydate=defaultdict(list)
    for x in audit: bydate[x["date"]].append(x)
    report={"research_only":True,"production_model_changed":False,"course_field":"boats[entry].course_number (actual pre-race entry course), never stadium_number",
            "policy":"Walk-forward actual entry-course x official exhibition-ST-rank win-rate bonus; train only on settled prior calendar dates; shrink rank win rates toward course win rate with 20 pseudo-observations; scale 2.5 score points per 100pp rate gap; cap +/-1 score point.",
            "training_excludes_same_day":True,"baseline":summary(audit,"baseline"),
            "candidate":summary(audit,"candidate"),
            "changed_ticket_races":sum(x["changed"] for x in audit),
            "hit_status_gains":sum(x["candidate_hit"]>x["baseline_hit"] for x in audit),
            "hit_status_losses":sum(x["candidate_hit"]<x["baseline_hit"] for x in audit),
            "skip_counts":dict(skips),"daily":{}}
    for date,items in sorted(bydate.items()):
        report["daily"][date]={"baseline":summary(items,"baseline"),"candidate":summary(items,"candidate")}
    with open(DATA+"/official_exhibition_actual_course_st_forward_audit.json","w",encoding="utf-8") as f:
        json.dump(report,f,ensure_ascii=False,indent=2); f.write("\n")
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=="__main__": main()
