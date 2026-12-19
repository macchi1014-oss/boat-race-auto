#!/usr/bin/env python3
"""Research-only walk-forward test: replace the weakest of six tickets with one rescue-lane ticket."""
import csv, json, math, statistics
from collections import defaultdict
from itertools import permutations
from pathlib import Path

HISTORY=Path("data/racer_history.csv")
PRED=Path("data/second_gen_hierarchical_st_combo.csv")
OUT=Path("data/second_gen_rescue_ticket_walkforward.json")
CSV_OUT=Path("data/second_gen_rescue_ticket_walkforward.csv")
FEATURES={
 "boat_top_2_percent":("boat_top_2_percent","higher"),
 "motor_top_2_percent":("motor_top_2_percent","higher"),
 "national_win_rate":("national_win_rate","higher"),
 "local_win_rate":("local_win_rate","higher"),
 "average_start_timing":("average_start_timing","lower"),
}
RULES=[(x,) for x in FEATURES]+[
 ("boat_top_2_percent","motor_top_2_percent"),
 ("national_win_rate","local_win_rate"),
 ("boat_top_2_percent","national_win_rate"),
 ("motor_top_2_percent","average_start_timing"),
]
HIGH=10000
MIN_DATES=3
MIN_MISSES=30

def num(v):
 try:
  x=float(v); return x if math.isfinite(x) else None
 except (TypeError,ValueError): return None

def read(path):
 with path.open(newline="",encoding="utf-8-sig") as f: return list(csv.DictReader(f))

def key(r): return (r.get("date",""),str(r.get("stadium_number","")),str(r.get("race_number","")))

def rank_scores(entrants,names):
 feature_ranks=[]
 for name in names:
  field,direction=FEATURES[name]
  vals=[num(r.get(field)) for r in entrants]
  if any(v is None for v in vals): return None
  order=sorted(range(6),key=lambda i:((-vals[i]) if direction=="higher" else vals[i],int(entrants[i]["entry_number"])))
  ranks=[0]*6
  for rank,i in enumerate(order,1): ranks[i]=rank
  feature_ranks.append(ranks)
 return [statistics.mean([x[i] for x in feature_ranks]) for i in range(6)]

def build():
 hist=defaultdict(list)
 for r in read(HISTORY):
  if all(key(r)): hist[key(r)].append(r)
 pred={}
 for p in read(PRED):
  if p.get("variant")=="base_only": pred[key(p)]=p
 races=[]
 for k,entrants in hist.items():
  p=pred.get(k)
  if len(entrants)!=6 or p is None: continue
  winner_rows=[r for r in entrants if num(r.get("place_number"))==1]
  payout=num(p.get("payout_yen"))
  top4=[x.strip() for x in (p.get("top4_candidates") or "").split(";") if x.strip()]
  main=[x.strip() for x in (p.get("main_candidates") or "").split(";") if x.strip()]
  backup=[x.strip() for x in (p.get("backup_candidates") or "").split(";") if x.strip()]
  if len(winner_rows)!=1 or payout is None or len(top4)!=4 or len(set(top4))!=4 or len(main)!=3 or len(backup)!=3: continue
  lanes=[str(int(num(r["entry_number"]))) for r in entrants if num(r.get("entry_number")) is not None]
  if len(lanes)!=6 or len(set(lanes))!=6: continue
  winner=str(int(num(winner_rows[0]["entry_number"])))
  if winner not in lanes or len(set(main+backup))!=6: continue
  rules={}
  for rule in RULES:
   scores=rank_scores(entrants,rule)
   if scores is None: rules[rule]=None; continue
   ranked=sorted(zip(lanes,scores),key=lambda x:(x[1],int(x[0])))
   rules[rule]=next((lane for lane,_ in ranked if lane not in top4),None)
  races.append({"key":k,"date":k[0],"winner":winner,"payout":int(payout),"high":int(payout>=HIGH),
                "top4":top4,"lanes":lanes,"main":main,"backup":backup,"base_hit":int(winner in main+backup),"rules":rules})
 return sorted(races,key=lambda r:(r["date"],int(r["key"][1]),int(r["key"][2])))

def combo_score(combo,rank):
 a,b,c=combo.split("-")
 return 3*rank[a]+2*rank[b]+rank[c]

def add_rescue_ticket(race,rule):
 rescue=race["rules"].get(rule)
 if rescue is None: return None
 top4=race["top4"]
 rank={lane:i for i,lane in enumerate(top4)}
 rank[rescue]=4
 for lane in race["lanes"]:
  if lane not in rank: rank[lane]=5+int(lane not in race["lanes"][:0])
 # Stable tie-break for any remaining outsider lanes.
 outsider_order=[lane for lane in race["lanes"] if lane not in rank or lane != rescue and lane not in top4]
 for i,lane in enumerate([x for x in race["lanes"] if x not in top4 and x != rescue],5): rank[lane]=i
 # Preserve main three and the two strongest original backups; replace only the weakest backup.
 backups=sorted(race["backup"],key=lambda c:(combo_score(c,rank),c))
 kept=backups[:2]
 candidates=[]
 for a,b,c in permutations(top4+[rescue],3):
  combo=f"{a}-{b}-{c}"
  if rescue not in (a,b,c) or combo in race["main"] or combo in kept: continue
  candidates.append(combo)
 if not candidates: return None
 new_ticket=min(candidates,key=lambda c:(combo_score(c,rank),c))
 tickets=race["main"]+kept+[new_ticket]
 if len(set(tickets))!=6: raise ValueError("six-ticket uniqueness failure")
 return {"tickets":tickets,"rescue_ticket":new_ticket,"removed_backup":backups[2]}

def metrics(rows,field):
 n=len(rows)
 hits=[r for r in rows if r[field]]
 high=[r for r in hits if r["high"]]
 stake=n*600
 returned=sum(r["payout"] for r in hits)
 return {"races":n,"hits":len(hits),"hit_rate_percent":round(100*len(hits)/n,2) if n else None,
         "high_payout_hits_10000_plus":len(high),"stake_yen":stake,"return_yen":returned,
         "profit_yen":returned-stake,"roi_percent":round(100*returned/stake,2) if stake else None}

def main():
 races=build()
 dates=sorted({r["date"] for r in races})
 folds=[]; oos=[]; freq=defaultdict(int)
 for i in range(MIN_DATES,len(dates)):
  prior=[r for r in races if r["date"] in set(dates[:i])]
  test=[r for r in races if r["date"]==dates[i]]
  misses=[r for r in prior if not r["base_hit"]]
  if len(misses)<MIN_MISSES or not test: continue
  scored=[]
  for rule in RULES:
   eligible=[r for r in misses if r["rules"].get(rule) is not None]
   rescued=sum(r["rules"][rule]==r["winner"] for r in eligible)
   rate=rescued/len(eligible) if eligible else -1
   scored.append((rate,rescued,len(eligible),-len(rule),rule))
  chosen=max(scored)[-1]
  day=[]
  for r in test:
   proposal=add_rescue_ticket(r,chosen)
   item={**r,"baseline_hit":r["base_hit"],"rescue_hit":int(r["winner"] in (proposal["tickets"] if proposal is not None else r["main"]+r["backup"])),
         "proposal":proposal}
   day.append(item); oos.append(item)
  folds.append({"test_date":dates[i],"train_end":dates[i-1],"train_misses":len(misses),
                "selected_rule":list(chosen),"test_baseline":metrics(day,"baseline_hit"),
                "test_rescue":metrics(day,"rescue_hit"),
                "rescue_tickets_available":sum(x["proposal"] is not None for x in day)})
  freq["+".join(chosen)]+=1
 if not folds: raise SystemExit("No eligible walk-forward folds")
 result={"research_only":True,"production_model_changed":False,"strict_expanding_window_prior_dates_only":True,
 "same_day_results_excluded_from_rule_selection":True,"six_tickets_fixed":True,
 "method":"Select rescue feature rule using prior-date missed-winner recovery rate. On each test date, keep main three and two strongest existing backups, replace the weakest backup with the highest-ranked unique trifecta containing the selected outsider. Compare paired six-ticket hit rate, high-payout hits and ROI.",
 "paired_races":len(oos),"fold_count":len(folds),"selected_rule_frequency":dict(freq),
 "baseline":metrics(oos,"baseline_hit"),"rescue_ticket_policy":metrics(oos,"rescue_hit"),
 "folds":folds,"caveats":["Exploratory rule selection may overfit prior dates.","Only six-ticket simulated results; no future profitability guarantee.",
 "A rescue ticket can change trifecta order as well as include an outsider.","Production predictions and main.py are unchanged."]}
 OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 with CSV_OUT.open("w",newline="",encoding="utf-8-sig") as f:
  fields=["test_date","train_end","selected_rule","test_races","baseline_hits","rescue_hits","baseline_roi","rescue_roi","baseline_high_hits","rescue_high_hits","rescue_tickets_available"]
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
  for x in folds:
   w.writerow({"test_date":x["test_date"],"train_end":x["train_end"],"selected_rule":"+".join(x["selected_rule"]),
   "test_races":x["test_baseline"]["races"],"baseline_hits":x["test_baseline"]["hits"],"rescue_hits":x["test_rescue"]["hits"],
   "baseline_roi":x["test_baseline"]["roi_percent"],"rescue_roi":x["test_rescue"]["roi_percent"],
   "baseline_high_hits":x["test_baseline"]["high_payout_hits_10000_plus"],"rescue_high_hits":x["test_rescue"]["high_payout_hits_10000_plus"],
   "rescue_tickets_available":x["rescue_tickets_available"]})
 print(json.dumps({"paired_races":result["paired_races"],"fold_count":result["fold_count"],"baseline":result["baseline"],
 "rescue_ticket_policy":result["rescue_ticket_policy"],"selected_rule_frequency":result["selected_rule_frequency"]},ensure_ascii=False))

if __name__=="__main__": main()
