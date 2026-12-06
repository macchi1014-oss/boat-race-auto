#!/usr/bin/env python3
"""Frozen prospective third-position/backup-axis test. Research only; live picks unchanged."""
import csv, json, os, random
from datetime import datetime
from itertools import permutations

DATA = "data"
PRED = os.path.join(DATA, "predictions.csv")
RESULT = os.path.join(DATA, "race_results.csv")
OUT = os.path.join(DATA, "third_position_forward_audit.csv")
START_DATE = "2026-12-07"
STAKE = 600

def read(path):
    if not os.path.exists(path): return []
    with open(path, newline="", encoding="utf-8-sig") as f: return list(csv.DictReader(f))

def key(r):
    return (str(r.get("date","")), str(r.get("stadium_number","")), str(r.get("race_number","")))

def valid_winner(v):
    p = str(v or "").split("-")
    return len(p)==3 and len(set(p))==3 and all(x in "123456" for x in p)

def score_pool(details):
    scores = {str(i):0.0 for i in range(1,7)}
    for metric in details.values():
        if not isinstance(metric,dict): continue
        for lane,value in (metric.get("points") or {}).items():
            if str(lane) in scores:
                try: scores[str(lane)] += float(value or 0)
                except (TypeError,ValueError): pass
    return scores

def ranked(scores):
    pool = sorted(scores,key=lambda x:(-scores[x],int(x)))[:4]
    rows = [(scores[a]*3+scores[b]*2+scores[c],a,b,c)
            for a,b,c in permutations(pool,3)]
    return sorted(rows,key=lambda x:(-x[0],int(x[1]),int(x[2]),int(x[3])))

def ticket_text(rows):
    return [f"{a}-{b}-{c}" for _,a,b,c in rows]

def bootstrap(rows, iterations=20000):
    by_date={}
    for r in rows:
        delta=(int(r["candidate_return_yen"])-int(r["baseline_return_yen"]))/STAKE*100
        by_date.setdefault(r["date"],[]).append(delta)
    dates=sorted(by_date)
    if len(dates)<2: return {"cluster_count":len(dates),"mean_roi_delta_pp":None,"ci95_pp":None}
    rng=random.Random(20261207); estimates=[]
    for _ in range(iterations):
        sampled=[dates[rng.randrange(len(dates))] for _ in dates]
        vals=[v for d in sampled for v in by_date[d]]
        estimates.append(sum(vals)/len(vals))
    estimates.sort()
    vals=[v for d in dates for v in by_date[d]]
    return {"cluster_count":len(dates),"mean_roi_delta_pp":round(sum(vals)/len(vals),2),
            "ci95_pp":[round(estimates[int(iterations*.025)],2),round(estimates[min(iterations-1,int(iterations*.975))],2)],
            "iterations":iterations}

def main():
    results={key(r):r for r in read(RESULT) if r.get("winning_combination")}
    audit=[]; skip={"no_result":0,"invalid":0,"time":0,"details":0,"baseline_mismatch":0}
    for p in read(PRED):
        if str(p.get("date","")) < START_DATE: continue
        res=results.get(key(p))
        if not res: skip["no_result"]+=1; continue
        try:
            gen=datetime.strptime(p.get("generated_at",""),"%Y-%m-%d %H:%M:%S")
            close=datetime.strptime(p.get("closed_at",""),"%Y-%m-%d %H:%M:%S")
        except (TypeError,ValueError): skip["time"]+=1; continue
        if gen>=close: skip["time"]+=1; continue
        try: details=json.loads(p.get("evaluation_details") or "{}")
        except (TypeError,json.JSONDecodeError): skip["details"]+=1; continue
        if not isinstance(details,dict) or not details: skip["details"]+=1; continue
        winner=res.get("winning_combination","")
        if not valid_winner(winner): skip["invalid"]+=1; continue
        rows=ranked(score_pool(details))
        if not rows: skip["details"]+=1; continue
        axis=rows[0][1]
        main=rows[:3]
        backup=[r for r in rows if r[1]!=axis][:3]
        baseline=main+backup
        actual=[x.strip() for x in ((p.get("main_candidates") or "")+";"+(p.get("backup_candidates") or "")).split(";") if x.strip()]
        if len(baseline)!=6 or set(ticket_text(baseline))!=set(actual):
            skip["baseline_mismatch"]+=1; continue
        alt_axis=backup[0][1]
        two=[r for r in rows if r[1]==alt_axis][:2]
        next_axis=next((r[1] for r in rows if r[1]!=axis and r[1]!=alt_axis),None)
        third=next((r for r in rows if r[1]==next_axis),None) if next_axis else None
        candidate=main+two+([third] if third else [])
        if len(candidate)!=6 or len(set(ticket_text(candidate)))!=6: continue
        payout=int(float(res.get("payout_yen") or 0))
        base_hit=int(winner in ticket_text(baseline)); cand_hit=int(winner in ticket_text(candidate))
        audit.append({"date":key(p)[0],"stadium_number":key(p)[1],"race_number":key(p)[2],
            "generated_at":p.get("generated_at",""),"closed_at":p.get("closed_at",""),
            "winning_combination":winner,"payout_yen":payout,"baseline_tickets":";".join(ticket_text(baseline)),
            "candidate_tickets":";".join(ticket_text(candidate)),"baseline_hit":base_hit,"candidate_hit":cand_hit,
            "baseline_return_yen":payout if base_hit else 0,"candidate_return_yen":payout if cand_hit else 0})
    audit.sort(key=lambda r:(r["date"],int(r["stadium_number"]),int(r["race_number"])))
    os.makedirs(DATA,exist_ok=True)
    fields=list(audit[0]) if audit else ["date","stadium_number","race_number","generated_at","closed_at","winning_combination","payout_yen","baseline_tickets","candidate_tickets","baseline_hit","candidate_hit","baseline_return_yen","candidate_return_yen"]
    with open(OUT,"w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(audit)
    n=len(audit); stake=n*STAKE
    print("===== 3着・バックアップ軸 前向き固定検証（研究専用） =====")
    print(f"開始日: {START_DATE} / 対象: {n}R / 未結果: {skip['no_result']} / 時刻除外: {skip['time']} / 詳細不備: {skip['details']} / 現行買い目再現不可: {skip['baseline_mismatch']} / 結果不正: {skip['invalid']}")
    for label,hk,rk in [("現行再現","baseline_hit","baseline_return_yen"),("候補","candidate_hit","candidate_return_yen")]:
        hits=sum(int(r[hk]) for r in audit); ret=sum(int(r[rk]) for r in audit)
        print(f"{label}: {n}R / {hits}的中 ({hits/n*100:.1f}%) / 払戻{ret:,}円 / 投資{stake:,}円 / 回収率{ret/stake*100:.1f}%" if n else f"{label}: データなし")
    print("日付クラスター・ペアブートストラップ:",json.dumps(bootstrap(audit),ensure_ascii=False))
    print(f"保存先: {OUT} / 本番予想・投票ロジックは変更なし")
if __name__=="__main__": main()
