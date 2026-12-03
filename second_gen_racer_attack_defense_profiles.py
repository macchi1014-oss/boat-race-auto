#!/usr/bin/env python3
"""Research-only racer attack/defence outcome profiles; not attack-attempt or video labels."""
import csv,json
from collections import defaultdict,Counter
from pathlib import Path
SRC=Path("data/racer_history.csv"); OUT=Path("data/second_gen_racer_attack_defense_profiles.csv"); META=Path("data/second_gen_racer_attack_defense_profiles.json")
TECH={1:"逃げ",2:"差し",3:"まくり",4:"まくり差し",5:"抜き",6:"恵まれ"}
def integer(v):
    try:return int(float(v))
    except (TypeError,ValueError):return None
def main():
    if not SRC.exists():raise SystemExit("racer_history.csv missing")
    with SRC.open(newline="",encoding="utf-8-sig") as f: rows=list(csv.DictReader(f))
    races=defaultdict(list)
    for r in rows:
        k=(r.get("date",""),str(r.get("stadium_number","")),str(r.get("race_number","")))
        if all(k):races[k].append(r)
    prof=defaultdict(lambda:{"starts":0,"wins":0,"seconds":0,"thirds":0,"methods":Counter(),"c1loss":0,"c1methods":Counter(),"otherloss":0,"sts":[],"last":""})
    valid=skipped=0
    for key,rs in sorted(races.items()):
        boats=[]
        for r in rs:
            p=integer(r.get("place_number")); c=integer(r.get("course_number")); n=str(r.get("racer_number","")).strip()
            if p is not None and c in range(1,7) and n:boats.append((r,p,c,n))
        wins=[x for x in boats if x[1]==1]
        if not boats or len(wins)!=1:skipped+=1;continue
        winner,wc,wn=wins[0][0],wins[0][2],wins[0][3]
        tech=integer(winner.get("technique_number"));tech=tech if tech in TECH else None
        valid+=1
        for r,p,c,n in boats:
            x=prof[(n,str(r.get("name","")).strip(),c)];x["starts"]+=1;x["last"]=max(x["last"],key[0])
            try:
                st=float(r.get("result_start_timing",""))
                if 0<st<=1:x["sts"].append(st)
            except (TypeError,ValueError):pass
            if p==1:
                x["wins"]+=1
                if tech:x["methods"][tech]+=1
            elif p==2:x["seconds"]+=1
            elif p==3:x["thirds"]+=1
            if c==1 and p!=1:
                x["c1loss"]+=1
                if tech:x["c1methods"][tech]+=1
            elif p>1:x["otherloss"]+=1
    fields=["racer_number","name","actual_course","starts","wins","win_rate_percent","top3_rate_percent","seconds","thirds","winner_method_counts","course1_losses","course1_loss_method_counts","other_course_losses","average_result_st","st_samples","last_date","evidence_note","minimum_10_starts"]
    out=[]
    for (n,name,c),x in sorted(prof.items()):
        s=x["starts"];sts=x["sts"]
        out.append({"racer_number":n,"name":name,"actual_course":c,"starts":s,"wins":x["wins"],"win_rate_percent":round(100*x["wins"]/s,2),"top3_rate_percent":round(100*(x["wins"]+x["seconds"]+x["thirds"])/s,2),"seconds":x["seconds"],"thirds":x["thirds"],"winner_method_counts":json.dumps({TECH[k]:v for k,v in sorted(x["methods"].items())},ensure_ascii=False),"course1_losses":x["c1loss"],"course1_loss_method_counts":json.dumps({TECH[k]:v for k,v in sorted(x["c1methods"].items())},ensure_ascii=False),"other_course_losses":x["otherloss"],"average_result_st":round(sum(sts)/len(sts),4) if sts else "","st_samples":len(sts),"last_date":x["last"],"evidence_note":"結果記録のみ。攻め試行・失敗・映像動作は未観測","minimum_10_starts":s>=10})
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w",newline="",encoding="utf-8-sig") as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(out)
    meta={"research_only":True,"does_not_change_live_predictions":True,"result_records_only":True,"not_video_analysis":True,"not_attack_attempt_data":True,"valid_races":valid,"skipped_races":skipped,"history_rows":len(rows),"racer_course_profiles":len(out),"profiles_with_10_or_more_starts":sum(x["minimum_10_starts"] for x in out),"technique_mapping":{str(k):v for k,v in TECH.items()},"interpretation":"勝者の決まり手構成と1コース選手が敗れた際の勝者決まり手を記述。攻めの試行回数・失敗した攻め・映像動作は観測していない。","caveats":["実進入コースで集計し、枠番と混同しない","同着1着や必要項目欠損レースは除外","少数標本は安定したクセとみなさない","生産予想には使用しない"]}
    META.write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8")
    if valid<100 or not out:raise SystemExit("insufficient sample")
    print(json.dumps(meta,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
