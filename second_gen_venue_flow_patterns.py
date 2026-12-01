#!/usr/bin/env python3
"""Research-only venue-specific top-three course-sequence tendencies."""
import csv, json
from collections import Counter, defaultdict
from pathlib import Path

SOURCE=Path("data/second_gen_race_flow_tendencies.csv")
OUT=Path("data/second_gen_venue_flow_patterns.csv")
SUMMARY=Path("data/second_gen_venue_flow_patterns.json")

def valid_lane(v):
    v=str(v or "").strip()
    return v if v in {"1","2","3","4","5","6"} else ""

def main():
    if not SOURCE.exists(): raise SystemExit("Missing race-flow tendency data")
    with SOURCE.open(newline="",encoding="utf-8-sig") as f: rows=list(csv.DictReader(f))
    venue=defaultdict(Counter); venue_winner=defaultdict(Counter)
    venue_tech=defaultdict(Counter); venue_n=Counter()
    for r in rows:
        stadium=str(r.get("stadium_number","")).strip()
        a,b,c=(valid_lane(r.get(k)) for k in ("winner_course","second_course","third_course"))
        if not stadium or not a or not b or not c: continue
        seq=f"{a}-{b}-{c}"
        venue[stadium][seq]+=1
        venue_winner[(stadium,a)][seq]+=1
        venue_tech[(stadium,str(r.get("technique_code","")).strip() or "欠損")][seq]+=1
        venue_n[stadium]+=1
    out=[]
    def emit(kind,key,counter,minimum):
        n=sum(counter.values())
        for seq,count in counter.most_common():
            out.append({"group_type":kind,"group":key,"sequence":seq,"count":count,
                        "group_total":n,"within_group_percent":round(count*100/n,2),
                        "minimum_sample_met":n>=minimum})
    for st,c in sorted(venue.items(),key=lambda x:int(x[0])): emit("venue",st,c,20)
    for (st,w),c in sorted(venue_winner.items(),key=lambda x:(int(x[0][0]),int(x[0][1]))): emit("venue_x_winner_course",f"{st}|{w}",c,8)
    for (st,t),c in sorted(venue_tech.items(),key=lambda x:(int(x[0][0]),x[0][1])): emit("venue_x_raw_technique",f"{st}|{t}",c,8)
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=["group_type","group","sequence","count","group_total","within_group_percent","minimum_sample_met"])
        w.writeheader(); w.writerows(out)
    venue_summary={}
    for st,c in sorted(venue.items(),key=lambda x:int(x[0])):
        n=sum(c.values())
        venue_summary[st]={"races":n,"top_sequences":[
            {"sequence":s,"count":v,"percent":round(v*100/n,2)} for s,v in c.most_common(5)]}
    d={"research_only":True,"does_not_change_live_predictions":True,
       "retrospective_labels_only":True,"raw_technique_codes_unmapped":True,
       "source_rows":len(rows),"valid_races":sum(venue_n.values()),
       "venues_present":len(venue_summary),"venue_summary":venue_summary,
       "output_rows":len(out),"groups_meeting_minimum":sum(1 for x in out if x["minimum_sample_met"]),
       "minimum_samples":{"venue":20,"venue_x_winner_course":8,"venue_x_raw_technique":8},
       "caveats":["This dataset is a limited recent sample, not a long-run venue baseline.",
       "Course sequence and technique are post-race outcomes, not pre-race predictors.",
       "Raw technique codes are not translated without verified official mapping.",
       "Small groups are retained but flagged; no predictive claim or live model change is made."]}
    SUMMARY.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"valid_races":d["valid_races"],"venues":d["venues_present"],"output_rows":d["output_rows"],"minimum_groups":d["groups_meeting_minimum"]},ensure_ascii=False))
if __name__=="__main__": main()
