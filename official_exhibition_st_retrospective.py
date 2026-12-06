#!/usr/bin/env python3
"""Leakage-safe retrospective audit for an official exhibition-ST score shadow.

Research only. Uses only official snapshots captured at/before each saved prediction,
requires all six boats to have NORMAL numeric exhibition ST, and settles after scoring.
No live prediction files are modified.
"""
import csv, json, os
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from itertools import permutations

DATA="data"
JST=timezone(timedelta(hours=9))
STAKE=600


def dt(v):
    if not v: return None
    try:
        x=datetime.fromisoformat(str(v).strip().replace("Z","+00:00"))
        return x.replace(tzinfo=JST) if x.tzinfo is None else x
    except (ValueError,TypeError): return None


def rows(path):
    if not os.path.exists(path): return []
    with open(path,encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))


def key(r): return (str(r.get("date","")),str(r.get("stadium_number","")),str(r.get("race_number","")))


def rank_points(values):
    ordered=sorted(values.items(),key=lambda x:(x[1],int(x[0])))
    out={}; i=0; n=len(ordered)
    while i<n:
        j=i+1
        while j<n and ordered[j][1]==ordered[i][1]: j+=1
        pts=((n-i)+(n-j+1))/2
        for lane,_ in ordered[i:j]: out[lane]=pts
        i=j
    return out


def combos(scores):
    pool=sorted(scores,key=lambda x:(-scores[x],int(x)))[:4]
    cs=sorted([(scores[a]*3+scores[b]*2+scores[c],a,b,c)
               for a,b,c in permutations(pool,3)],
              key=lambda x:(-x[0],int(x[1]),int(x[2]),int(x[3])))
    main=cs[:3]; axis=main[0][1]
    main_set={f"{a}-{b}-{c}" for _,a,b,c in main}
    backup=[]
    for item in cs:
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


def main():
    pred={}
    for p in rows(DATA+"/predictions.csv"):
        k=key(p); g=dt(p.get("generated_at")); deadline=dt(p.get("closed_at"))
        if not g or not deadline or g>=deadline: continue
        if k not in pred or g>pred[k][0]: pred[k]=(g,p)
    result={key(r):r for r in rows(DATA+"/race_results.csv")}
    snapshots=defaultdict(list)
    path=DATA+"/official_beforeinfo_snapshots.jsonl"
    if os.path.exists(path):
        with open(path,encoding="utf-8") as f:
            for line in f:
                try:
                    s=json.loads(line); captured=dt(s.get("captured_at"))
                    if captured: snapshots[key(s)].append((captured,s))
                except (ValueError,TypeError,json.JSONDecodeError): pass
    for v in snapshots.values(): v.sort(key=lambda x:x[0])

    audit=[]; skips=defaultdict(int); mismatch_examples=[]
    for k,(generated,p) in sorted(pred.items()):
        r=result.get(k)
        if not r: skips["unsettled"]+=1; continue
        eligible=[(t,s) for t,s in snapshots.get(k,[]) if t<=generated]
        if not eligible: skips["no_asof_snapshot"]+=1; continue
        captured,snap=eligible[-1]
        boats=snap.get("boats") or {}
        if set(boats)!={str(i) for i in range(1,7)}: skips["not_six_boats"]+=1; continue
        if any(str(boats[str(i)].get("start_timing_flag") or "").upper()!="NORMAL" for i in range(1,7)):
            skips["flagged_or_unknown_st"]+=1; continue
        try: st={str(i):float(boats[str(i)]["start_timing_value"]) for i in range(1,7)}
        except (KeyError,TypeError,ValueError): skips["missing_st"]+=1; continue
        try: details=json.loads(p.get("evaluation_details") or "{}")
        except (ValueError,TypeError): skips["bad_details"]+=1; continue
        base={str(i):0.0 for i in range(1,7)}
        for m in details.values():
            if not isinstance(m,dict): continue
            for lane,val in (m.get("points") or {}).items():
                if str(lane) in base:
                    try: base[str(lane)]+=float(val or 0)
                    except (ValueError,TypeError): pass
        bt=combos(base)
        saved=[x.strip() for x in ((p.get("main_candidates") or "")+";"+(p.get("backup_candidates") or "")).split(";") if x.strip()]
        if set(bt)!=set(saved) or len(bt)!=6:
            skips["baseline_reconstruction_mismatch"]+=1
            if len(mismatch_examples)<12:
                mismatch_examples.append({
                    "date":k[0],"stadium":k[1],"race":k[2],
                    "saved_main":p.get("main_candidates",""),
                    "saved_backup":p.get("backup_candidates",""),
                    "reconstructed":bt,
                    "scores":base,
                    "detail_keys":list(details.keys()),
                    "metric_point_keys":{name:list((metric.get("points") or {}).keys()) for name,metric in details.items() if isinstance(metric,dict)}
                })
            continue
        cp={lane:base[lane]+rank_points(st)[lane] for lane in base}
        ct=combos(cp)
        winner=str(r.get("winning_combination") or "")
        if len(winner.split("-"))!=3: skips["bad_result"]+=1; continue
        payout=int(float(r.get("payout_yen") or 0))
        bh=int(winner in bt); ch=int(winner in ct)
        audit.append({"date":k[0],"stadium":k[1],"race":k[2],"snapshot_at":captured.isoformat(),
                      "generated_at":generated.isoformat(),"winner":winner,"payout":payout,
                      "baseline_tickets":";".join(bt),"candidate_tickets":";".join(ct),
                      "baseline_hit":bh,"candidate_hit":ch,
                      "baseline_return":payout if bh else 0,"candidate_return":payout if ch else 0,
                      "changed":int(set(bt)!=set(ct))})
    fields=list(audit[0]) if audit else ["date","stadium","race","snapshot_at","generated_at","winner","payout","baseline_tickets","candidate_tickets","baseline_hit","candidate_hit","baseline_return","candidate_return","changed"]
    with open(DATA+"/official_exhibition_st_retrospective_audit.csv","w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(audit)
    bydate=defaultdict(list)
    for x in audit: bydate[x["date"]].append(x)
    report={"research_only":True,"production_model_changed":False,
            "policy":"Add official exhibition ST rank points (6..1; ties averaged), weight 1, to saved metric scores.",
            "strict_asof_only":True,"requires_six_normal_official_st_values":True,
            "baseline":summary(audit,"baseline"),"candidate":summary(audit,"candidate"),
            "changed_ticket_races":sum(x["changed"] for x in audit),
            "hit_status_gains":sum(x["candidate_hit"]>x["baseline_hit"] for x in audit),
            "hit_status_losses":sum(x["candidate_hit"]<x["baseline_hit"] for x in audit),
            "skip_counts":dict(skips),"mismatch_examples":mismatch_examples,"daily":{}}
    for date,items in sorted(bydate.items()):
        report["daily"][date]={"baseline":summary(items,"baseline"),"candidate":summary(items,"candidate")}
    with open(DATA+"/official_exhibition_st_retrospective_audit.json","w",encoding="utf-8") as f:
        json.dump(report,f,ensure_ascii=False,indent=2); f.write("\n")
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=="__main__": main()
