#!/usr/bin/env python3
"""Research-only exhibition-time x official-ST interaction audit."""
import csv,json,os
from collections import defaultdict
from datetime import datetime,timezone,timedelta
from itertools import permutations
DATA="data"; JST=timezone(timedelta(hours=9)); STAKE=600

def dt(v):
    if not v:return None
    try:
        x=datetime.fromisoformat(str(v).strip().replace("Z","+00:00"))
        return x.replace(tzinfo=JST) if x.tzinfo is None else x
    except (ValueError,TypeError):return None

def rows(path):
    if not os.path.exists(path):return []
    with open(path,encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))

def key(r):return tuple(str(r.get(x,"")) for x in ("date","stadium_number","race_number"))

def ranks(values):
    ordered=sorted(values.items(),key=lambda x:(x[1],int(x[0])))
    out={};i=0;n=len(ordered)
    while i<n:
        j=i+1
        while j<n and ordered[j][1]==ordered[i][1]:j+=1
        for lane,_ in ordered[i:j]:out[lane]=1+i
        i=j
    return out

def rank_points(values):
    ordered=sorted(values.items(),key=lambda x:(x[1],int(x[0])))
    out={};i=0;n=len(ordered)
    while i<n:
        j=i+1
        while j<n and ordered[j][1]==ordered[i][1]:j+=1
        pts=((n-i)+(n-j+1))/2
        for lane,_ in ordered[i:j]:out[lane]=pts
        i=j
    return out

def combos(scores):
    pool=sorted(scores,key=lambda x:(-scores[x],int(x)))[:4]
    cs=sorted([(scores[a]*3+scores[b]*2+scores[c],a,b,c) for a,b,c in permutations(pool,3)],key=lambda x:(-x[0],int(x[1]),int(x[2]),int(x[3])))
    main=cs[:3];axis=main[0][1];mainset={f"{a}-{b}-{c}" for _,a,b,c in main};backup=[]
    for item in cs:
        _,a,b,c=item;combo=f"{a}-{b}-{c}"
        if a==axis or combo in mainset:continue
        backup.append(item)
        if len(backup)==3:break
    return [f"{a}-{b}-{c}" for _,a,b,c in main+backup]

def summary(items,prefix):
    n=len(items);ret=sum(x[prefix+"_return"] for x in items);hits=sum(x[prefix+"_hit"] for x in items);stake=n*STAKE
    return {"races":n,"hits":hits,"hit_rate_pct":round(hits/n*100,2) if n else None,"return_yen":ret,"stake_yen":stake,"roi_pct":round(ret/stake*100,2) if stake else None,"profit_yen":ret-stake}


def build_frozen_forecasts(pred, snaps):
    """Append immutable forecasts using only pre-result prediction/snapshot inputs."""
    path=DATA+"/exhibition_time_st_frozen_forecasts.csv"
    existing=rows(path)
    fields=["date","stadium","race","prediction_at","snapshot_at","frozen_at","weight","baseline_tickets","candidate_tickets"]
    # Upgrade a previously created header-only file; never rewrite any frozen data rows.
    if not existing and os.path.exists(path) and os.path.getsize(path)>0:
        with open(path,encoding="utf-8-sig") as f:
            header=f.readline()
        if "frozen_at" not in header:
            with open(path,"w",encoding="utf-8-sig",newline="") as f:
                csv.DictWriter(f,fieldnames=fields).writeheader()
    known={(str(x.get("date","")),str(x.get("stadium","")),str(x.get("race",""))) for x in existing}
    added=[]
    now=datetime.now(JST)
    for k,(g,p) in sorted(pred.items(),key=lambda x:x[1][0]):
        if k in known or k[0] <= "2026-12-06":
            continue
        deadline=dt(p.get("closed_at"))
        if not deadline or now>=deadline:
            continue
        # Prediction must predate the official snapshot, which must predate the deadline.
        eligible=[(t,s) for t,s in snaps.get(k,[]) if deadline and g<=t<deadline]
        if not eligible:
            continue
        captured,snap=eligible[-1]
        boats=snap.get("boats") or {}
        if set(boats)!={str(i) for i in range(1,7)}:
            continue
        if any(str(boats[str(i)].get("start_timing_flag") or "").upper()!="NORMAL" for i in range(1,7)):
            continue
        try:
            st={str(i):float(boats[str(i)]["start_timing_value"]) for i in range(1,7)}
            et={str(i):float(boats[str(i)]["exhibition_time"]) for i in range(1,7)}
            details=json.loads(p.get("evaluation_details") or "{}")
        except (KeyError,TypeError,ValueError):
            continue
        if len(st)!=6 or len(et)!=6:
            continue
        base={str(i):0.0 for i in range(1,7)}
        for metric in details.values():
            if isinstance(metric,dict):
                for lane,val in (metric.get("points") or {}).items():
                    if str(lane) in base:
                        try: base[str(lane)]+=float(val or 0)
                        except (TypeError,ValueError): pass
        baseline=combos(base)
        saved=[x.strip() for x in ((p.get("main_candidates") or "")+";"+(p.get("backup_candidates") or "")).split(";") if x.strip()]
        if len(baseline)!=6 or len(saved)!=6 or set(baseline)!=set(saved):
            continue
        sr=ranks(st);er=ranks(et)
        adjusted={lane:base[lane]+(2.0 if sr[lane]<=2 and er[lane]<=2 else 0.0) for lane in base}
        candidate=combos(adjusted)
        added.append({"date":k[0],"stadium":k[1],"race":k[2],"prediction_at":g.isoformat(),"snapshot_at":captured.isoformat(),"frozen_at":now.isoformat(),"weight":"2.0","baseline_tickets":";".join(baseline),"candidate_tickets":";".join(candidate)})
        known.add(k)
    if added or not os.path.exists(path) or os.path.getsize(path)==0:
        write_header=not os.path.exists(path) or os.path.getsize(path)==0
        with open(path,"a",encoding="utf-8-sig",newline="") as f:
            w=csv.DictWriter(f,fieldnames=fields)
            if write_header:w.writeheader()
            if added:w.writerows(added)
    return rows(path)

def score_frozen_forecasts(ledger, results):
    scored=[]
    for frozen in ledger:
        result=results.get((frozen.get("date",""),frozen.get("stadium",""),frozen.get("race","")))
        if not result:continue
        winner=str(result.get("winning_combination") or "")
        if len(winner.split("-"))!=3:continue
        payout=int(float(result.get("payout_yen") or 0))
        base=[x for x in frozen.get("baseline_tickets","").split(";") if x]
        cand=[x for x in frozen.get("candidate_tickets","").split(";") if x]
        bh=int(winner in base);ch=int(winner in cand)
        scored.append({"date":frozen["date"],"stadium":frozen["stadium"],"race":frozen["race"],"prediction_at":frozen["prediction_at"],"snapshot_at":frozen["snapshot_at"],"frozen_at":frozen.get("frozen_at",""),"winner":winner,"payout":payout,"baseline_hit":bh,"candidate_hit":ch,"baseline_return":payout if bh else 0,"candidate_return":payout if ch else 0,"changed":int(set(base)!=set(cand)),"baseline_tickets":";".join(base),"candidate_tickets":";".join(cand)})
    return scored

def main():
    pred={}
    for p in rows(DATA+"/predictions.csv"):
        k=key(p);g=dt(p.get("generated_at"));deadline=dt(p.get("closed_at"))
        if g and deadline and g<deadline and (k not in pred or g>pred[k][0]):pred[k]=(g,p)
    snaps=defaultdict(list);path=DATA+"/official_beforeinfo_snapshots.jsonl"
    if os.path.exists(path):
        with open(path,encoding="utf-8") as f:
            for line in f:
                try:
                    s=json.loads(line);t=dt(s.get("captured_at"))
                    if t:snaps[key(s)].append((t,s))
                except (ValueError,TypeError,json.JSONDecodeError):pass
    for v in snaps.values():v.sort(key=lambda x:x[0])
    # Freeze prospective tickets before consulting settled outcomes.
    frozen_ledger=build_frozen_forecasts(pred,snaps)
    # Only after the append-only forecast ledger is frozen do we read settlements.
    results={key(r):r for r in rows(DATA+"/race_results.csv")}
    frozen_scored=score_frozen_forecasts(frozen_ledger,results)
    audits={w:[] for w in (0.5,1.0,2.0)};skips=defaultdict(int)
    for k,(g,p) in sorted(pred.items()):
        result=results.get(k)
        if not result:skips["unsettled"]+=1;continue
        eligible=[(t,s) for t,s in snaps.get(k,[]) if t<=g]
        if not eligible:skips["no_asof_snapshot"]+=1;continue
        captured,s=eligible[-1];boats=s.get("boats") or {}
        if set(boats)!={str(i) for i in range(1,7)}:skips["not_six_boats"]+=1;continue
        if any(str(boats[str(i)].get("start_timing_flag") or "").upper()!="NORMAL" for i in range(1,7)):skips["flagged_st"]+=1;continue
        try:
            st={str(i):float(boats[str(i)]["start_timing_value"]) for i in range(1,7)}
            et={str(i):float(boats[str(i)]["exhibition_time"]) for i in range(1,7)}
            details=json.loads(p.get("evaluation_details") or "{}")
        except (KeyError,TypeError,ValueError):skips["missing_feature"]+=1;continue
        base={str(i):0.0 for i in range(1,7)}
        for metric in details.values():
            if isinstance(metric,dict):
                for lane,val in (metric.get("points") or {}).items():
                    if str(lane) in base:
                        try:base[str(lane)]+=float(val or 0)
                        except (TypeError,ValueError):pass
        bt=combos(base)
        saved=[x.strip() for x in ((p.get("main_candidates") or "")+";"+(p.get("backup_candidates") or "")).split(";") if x.strip()]
        if len(bt)!=6 or set(bt)!=set(saved):skips["baseline_mismatch"]+=1;continue
        sr=ranks(st);er=ranks(et);winner=str(result.get("winning_combination") or "")
        if len(winner.split("-"))!=3:skips["bad_result"]+=1;continue
        payout=int(float(result.get("payout_yen") or 0))
        for weight in audits:
            # Interaction-only adjustment: reward a boat only when both independent
            # exhibition indicators rank in the top two; no same-day outcome training.
            candidate={lane:base[lane]+(weight if sr[lane]<=2 and er[lane]<=2 else 0.0) for lane in base}
            ct=combos(candidate);bh=int(winner in bt);ch=int(winner in ct)
            audits[weight].append({"date":k[0],"stadium":k[1],"race":k[2],"winner":winner,"payout":payout,"baseline_hit":bh,"candidate_hit":ch,"baseline_return":payout if bh else 0,"candidate_return":payout if ch else 0,"changed":int(set(bt)!=set(ct)),"baseline_tickets":";".join(bt),"candidate_tickets":";".join(ct)})
    report={"research_only":True,"production_model_changed":False,"policy":"Additive interaction bonus only when official exhibition ST rank and exhibition-time rank are both top two; weights 0.5, 1.0, 2.0; six NORMAL ST and six valid times; prediction timestamp <= official snapshot timestamp < race deadline.","strict_asof_only":True,"skip_counts":dict(skips),"variants":{}}
    for weight,items in audits.items():
        report["variants"][str(weight)]={"baseline":summary(items,"baseline"),"candidate":summary(items,"candidate"),"changed_ticket_races":sum(x["changed"] for x in items),"hit_gains":sum(x["candidate_hit"]>x["baseline_hit"] for x in items),"hit_losses":sum(x["candidate_hit"]<x["baseline_hit"] for x in items)}
        path=f"{DATA}/exhibition_time_st_interaction_{str(weight).replace('.','_')}.csv"
        fields=list(items[0]) if items else ["date","stadium","race"]
        with open(path,"w",encoding="utf-8-sig",newline="") as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(items)
    # Keep date-level results visible so a pooled gain cannot hide instability.
    daily=defaultdict(list)
    for item in audits[2.0]: daily[item["date"]].append(item)
    report["weight_2_0_daily"]={}
    for day,items in sorted(daily.items()):
        report["weight_2_0_daily"][day]={
            "baseline":summary(items,"baseline"),
            "candidate":summary(items,"candidate"),
            "changed_ticket_races":sum(x["changed"] for x in items),
            "hit_gains":sum(x["candidate_hit"]>x["baseline_hit"] for x in items),
            "hit_losses":sum(x["candidate_hit"]<x["baseline_hit"] for x in items)
        }
    # Forward scorecard comes only from the immutable pre-result ledger.
    pending=max(0,len(frozen_ledger)-len(frozen_scored))
    report["frozen_forward_policy"]={"cutoff_date":"2026-12-06","weight":2.0,"forecast_rows_frozen":len(frozen_ledger),"settled_rows":len(frozen_scored),"pending_rows":pending,"baseline":summary(frozen_scored,"baseline"),"candidate":summary(frozen_scored,"candidate"),"changed_ticket_races":sum(x["changed"] for x in frozen_scored),"hit_gains":sum(x["candidate_hit"]>x["baseline_hit"] for x in frozen_scored),"hit_losses":sum(x["candidate_hit"]<x["baseline_hit"] for x in frozen_scored)}
    with open(DATA+"/exhibition_time_st_interaction_forward.csv","w",encoding="utf-8-sig",newline="") as f:
        fields=list(frozen_scored[0]) if frozen_scored else ["date","stadium","race","prediction_at","snapshot_at","winner","payout","baseline_hit","candidate_hit"]
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(frozen_scored)
    with open(DATA+"/exhibition_time_st_interaction_audit.json","w",encoding="utf-8") as f:
        json.dump(report,f,ensure_ascii=False,indent=2);f.write(chr(10))
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
