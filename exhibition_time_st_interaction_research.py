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

def main():
    pred={}
    for p in rows(DATA+"/predictions.csv"):
        k=key(p);g=dt(p.get("generated_at"));deadline=dt(p.get("closed_at"))
        if g and deadline and g<deadline and (k not in pred or g>pred[k][0]):pred[k]=(g,p)
    results={key(r):r for r in rows(DATA+"/race_results.csv")}
    snaps=defaultdict(list);path=DATA+"/official_beforeinfo_snapshots.jsonl"
    if os.path.exists(path):
        with open(path,encoding="utf-8") as f:
            for line in f:
                try:
                    s=json.loads(line);t=dt(s.get("captured_at"))
                    if t:snaps[key(s)].append((t,s))
                except (ValueError,TypeError,json.JSONDecodeError):pass
    for v in snaps.values():v.sort(key=lambda x:x[0])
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
    report={"research_only":True,"production_model_changed":False,"policy":"Additive interaction bonus only when official exhibition ST rank and exhibition-time rank are both top two; weights 0.5, 1.0, 2.0; six NORMAL ST and six valid times; snapshot no later than prediction timestamp.","strict_asof_only":True,"skip_counts":dict(skips),"variants":{}}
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
    # Freeze the 2.0-point interaction prospectively after the retrospective discovery window.
    forward=[x for x in audits[2.0] if x["date"]>"2026-12-06"]
    report["frozen_forward_policy"]={"cutoff_date":"2026-12-06","weight":2.0,"baseline":summary(forward,"baseline"),"candidate":summary(forward,"candidate"),"changed_ticket_races":sum(x["changed"] for x in forward),"hit_gains":sum(x["candidate_hit"]>x["baseline_hit"] for x in forward),"hit_losses":sum(x["candidate_hit"]<x["baseline_hit"] for x in forward)}
    with open(DATA+"/exhibition_time_st_interaction_forward.csv","w",encoding="utf-8-sig",newline="") as f:
        fields=list(forward[0]) if forward else ["date","stadium","race","winner","payout","baseline_hit","candidate_hit"]
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(forward)
    with open(DATA+"/exhibition_time_st_interaction_audit.json","w",encoding="utf-8") as f:
        json.dump(report,f,ensure_ascii=False,indent=2);f.write(chr(10))
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
