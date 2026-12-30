#!/usr/bin/env python3
"""Research-only forward test of venue-conditioned course priors.

Course is treated as a real feature here (unlike the legacy scorer). Venue x
assigned-course win rates are estimated from earlier whole dates only, with
shrinkage to the global course prior. Training predictions use expanding
out-of-fold priors to prevent a race contributing to its own feature.
"""
import csv, json, math, statistics, random
from collections import defaultdict
from pathlib import Path

DATA=Path("data")
HISTORY=DATA/"racer_history.csv"
RESULTS=DATA/"race_results.csv"
OUT=DATA/"venue_course_prior_forward_validation.json"
ALPHA=20.0
WEIGHTS=[round(i/10,1) for i in range(11)]

def num(v):
    try:
        x=float(v)
        return x if math.isfinite(x) else None
    except (TypeError,ValueError):
        return None

def read(path):
    with path.open(newline="",encoding="utf-8-sig") as f:return list(csv.DictReader(f))

def rank_values(values, higher):
    ordered=sorted(values.items(),key=lambda kv:kv[1],reverse=higher)
    ranks={};i=0
    while i<len(ordered):
        j=i+1
        while j<len(ordered) and ordered[j][1]==ordered[i][1]:j+=1
        avg=((i+1)+j)/2
        for lane,_ in ordered[i:j]:ranks[lane]=avg
        i=j
    return ranks

def make_race(key,rows,result):
    if len(rows)!=6:return None
    lanes=[str(int(num(r.get("entry_number")))) if num(r.get("entry_number")) else "" for r in rows]
    if set(lanes)!={str(i) for i in range(1,7)}:return None
    by_lane={str(int(num(r["entry_number"]))):r for r in rows}
    courses={}
    for lane,r in by_lane.items():
        c=num(r.get("snapshot_course_number"))
        if c is None or not c.is_integer() or not 1<=c<=6:return None
        courses[lane]=int(c)
    if set(courses.values())!=set(range(1,7)):return None
    # All six entrant rows must refer to the same immutable snapshot and
    # essentially the same positive minutes-to-deadline value.
    captured={str(r.get("snapshot_captured_at") or "").strip() for r in by_lane.values()}
    left=[num(r.get("snapshot_minutes_before_deadline")) for r in by_lane.values()]
    if len(captured)!=1 or not next(iter(captured)) or any(v is None or v<=0 for v in left):return None
    if max(left)-min(left)>0.05:return None
    nat={lane:num(r.get("national_win_rate")) for lane,r in by_lane.items()}
    loc={lane:num(r.get("local_win_rate")) for lane,r in by_lane.items()}
    if any(v is None for v in [*nat.values(),*loc.values()]):return None
    baseline={lane:statistics.mean([rank_values(nat,True)[lane],rank_values(loc,True)[lane]]) for lane in by_lane}
    return {"key":key,"date":key[0],"venue":key[1],"lanes":list(by_lane),
      "courses":courses,"baseline":baseline,
      "minutes_left":statistics.mean(left),
      "snapshot_captured_at":next(iter(captured)),
      "winner":result.get("winning_combination",""),
      "payout":num(result.get("payout_yen"))}

def update_stats(stats,race):
    winner=race["winner"].split("-")[0] if race["winner"] else None
    if not winner:return
    c=race["courses"].get(winner)
    if c is None:return
    stats["global_n"][c]+=1
    stats["global_w"][c]+=1
    stats["venue_n"][(race["venue"],c)]+=1
    stats["venue_w"][(race["venue"],c)]+=1
    # Every race has one observation per assigned course; only winning course
    # receives a win. Non-winning assigned courses also add exposure.
    for lane,course in race["courses"].items():
        if lane!=winner:
            stats["global_n"][course]+=1
            stats["venue_n"][(race["venue"],course)]+=1

def empty_stats():
    return {"global_n":defaultdict(int),"global_w":defaultdict(int),
            "venue_n":defaultdict(int),"venue_w":defaultdict(int)}

def course_scores(race,stats):
    total_n=sum(stats["global_n"].values())
    global_rate={c:(stats["global_w"][c]+1)/(stats["global_n"][c]+6) for c in range(1,7)}
    # Use the global course prior as the shrinkage target. Venue observations
    # are counts of race starts from that course, not independent entrants.
    probs={}
    for lane,c in race["courses"].items():
        n=stats["venue_n"][(race["venue"],c)]
        w=stats["venue_w"][(race["venue"],c)]
        probs[lane]=(w+ALPHA*global_rate[c])/(n+ALPHA)
    return rank_values(probs,True)

def tickets(scores):
    top=sorted(scores,key=lambda lane:(scores[lane],int(lane)))[:4]
    combos=[]
    import itertools
    for a,b,c in itertools.permutations(top,3):
        combos.append((scores[a]*3+scores[b]*2+scores[c],a,b,c))
    combos.sort(key=lambda x:(x[0],int(x[1]),int(x[2]),int(x[3])))
    main=combos[:3];axis=main[0][1]
    backup=[]
    for x in combos:
        if x[1]==axis:continue
        backup.append(x)
        if len(backup)==3:break
    return [f"{a}-{b}-{c}" for _,a,b,c in main+backup]

def predict(race,weight,stats):
    cr=course_scores(race,stats)
    combined={lane:(1-weight)*race["baseline"][lane]+weight*cr[lane] for lane in race["lanes"]}
    return tickets(combined),combined

def evaluate(races,weight,stats_by_key):
    n=hits=ret=top1=top2=top4=0
    for race in races:
        stats=stats_by_key[race["key"]]
        picks,scores=predict(race,weight,stats)
        if not race["winner"] or race["payout"] is None:continue
        n+=1
        hit=race["winner"] in picks
        hits+=int(hit)
        ret+=race["payout"] if hit else 0
        ordered=sorted(scores,key=lambda l:(scores[l],int(l)))
        winner=race["winner"].split("-")[0]
        rank=ordered.index(winner)+1
        top1+=int(rank==1);top2+=int(rank<=2);top4+=int(rank<=4)
    return {"races":n,"hits":hits,"hit_rate_percent":round(100*hits/n,3) if n else None,
      "return_yen":round(ret),"stake_yen":600*n,
      "roi_percent":round(100*ret/(600*n),3) if n else None,
      "top1_percent":round(100*top1/n,3) if n else None,
      "top2_percent":round(100*top2/n,3) if n else None,
      "top4_percent":round(100*top4/n,3) if n else None}

def selection_metrics(races,weight,stats_by_key):
    """Training-only stability guard; raw payouts remain untouched in evaluate()."""
    daily=defaultdict(lambda:{"n":0,"hits":0,"capped_return":0.0})
    for race in races:
        picks,_=predict(race,weight,stats_by_key[race["key"]])
        d=daily[race["date"]];d["n"]+=1
        hit=race["winner"] in picks
        d["hits"]+=int(hit)
        if hit:
            d["capped_return"]+=min(float(race["payout"]),10000.0)
    n=sum(v["n"] for v in daily.values())
    capped=sum(v["capped_return"] for v in daily.values())
    positive=sum(1 for v in daily.values()
                 if v["capped_return"] >= 600.0*v["n"])
    return {"capped_return_yen":round(capped),
      "capped_roi_percent":round(100*capped/(600*n),3) if n else None,
      "positive_roi_days":positive,"evaluated_days":len(daily),
      "daily_hit_rates_percent":[round(100*v["hits"]/v["n"],3)
                                  for _,v in sorted(daily.items())]}

def main():
    results={ (r["date"],str(r["stadium_number"]),str(r["race_number"])):r for r in read(RESULTS)}
    grouped=defaultdict(list)
    for row in read(HISTORY):
        key=(row.get("date",""),str(row.get("stadium_number","")),str(row.get("race_number","")))
        grouped[key].append(row)
    races=[]
    for key,rows in grouped.items():
        if key[0]<"2026-12-02":continue
        race=make_race(key,rows,results.get(key,{}))
        if race and race["winner"] and race["payout"] is not None:races.append(race)
    races.sort(key=lambda r:(r["date"],int(r["venue"]),int(r["key"][2])))
    dates=sorted({r["date"] for r in races})
    split=max(1,min(len(dates)-1,int(len(dates)*.70)))
    train_dates=set(dates[:split]);test_dates=set(dates[split:])
    train=[r for r in races if r["date"] in train_dates]
    test=[r for r in races if r["date"] in test_dates]
    # Expanding OOF course-prior estimates for training races: every race on
    # a date sees only observations from earlier dates.
    train_stats={};stats=empty_stats()
    for date in sorted(train_dates):
        day=[r for r in train if r["date"]==date]
        for race in day:train_stats[race["key"]]=stats_copy(stats)
        for race in day:update_stats(stats,race)
    test_stats={};frozen=stats_copy(stats)
    for race in test:test_stats[race["key"]]=frozen
    # Select only on training dates. Keep the hit-rate-first objective, but
    # reject settings that reduce hit rate or robust (capped) recovery versus
    # the unchanged baseline. Capping each winning payout at 10,000 yen keeps
    # one exceptional dividend from dominating weight selection; raw ROI is
    # still reported separately and is never altered.
    leaderboard=[]
    for w in WEIGHTS:
        m=evaluate(train,w,train_stats)
        robust=selection_metrics(train,w,train_stats)
        leaderboard.append({"weight":w,"training":m,"selection_metrics":robust})
    base_row=next(x for x in leaderboard if x["weight"]==0.0)
    eligible=[x for x in leaderboard
      if x["training"]["hit_rate_percent"] is not None
      and x["training"]["hit_rate_percent"] >= base_row["training"]["hit_rate_percent"]
      and x["selection_metrics"]["capped_roi_percent"] >= base_row["selection_metrics"]["capped_roi_percent"]
      and x["selection_metrics"]["positive_roi_days"] >= base_row["selection_metrics"]["positive_roi_days"]]
    chosen=max(eligible or [base_row],key=lambda x:(
      x["training"]["hit_rate_percent"] or -1,
      x["selection_metrics"]["capped_roi_percent"],
      x["selection_metrics"]["positive_roi_days"],-x["weight"]))
    weight=chosen["weight"]
    baseline=evaluate(test,0.0,test_stats)
    hybrid=evaluate(test,weight,test_stats)
    course_only=evaluate(test,1.0,test_stats)
    lead_bands={}
    for name,lo,hi in [("0-1min",0,1),("1-3min",1,3),("3-5min",3,5),("5min_plus",5,float("inf"))]:
        cohort=[r for r in test if lo<=r["minutes_left"]<hi]
        lead_bands[name]={"races":len(cohort),"baseline":evaluate(cohort,0.0,test_stats),
          "hybrid":evaluate(cohort,weight,test_stats)}
    fresh=[r for r in test if r["minutes_left"]>=5]
    fresh_base=evaluate(fresh,0.0,test_stats)
    fresh_hybrid=evaluate(fresh,weight,test_stats)
    out={"status":"completed","research_only":True,"production_unchanged":True,
      "method":"venue x assigned-course historical win prior; Laplace/global smoothing; alpha=20; expanding-date OOF training features",
      "train_dates":[min(train_dates),max(train_dates),len(train_dates)],
      "test_dates":[min(test_dates),max(test_dates),len(test_dates)],
      "train_races":len(train),"test_races":len(test),
      "selected_weight":weight,"selection_objective":"training hit rate first, constrained not to fall below baseline; capped ROI and positive-ROI days must also meet baseline; per-hit payout cap 10000 yen used only for selection",
      "test_baseline":baseline,"test_course_only":course_only,"test_hybrid":hybrid,
      "test_hybrid_minus_baseline":{"hit_rate_pp":round(hybrid["hit_rate_percent"]-baseline["hit_rate_percent"],3),
        "roi_pp":round(hybrid["roi_percent"]-baseline["roi_percent"],3),
        "top1_pp":round(hybrid["top1_percent"]-baseline["top1_percent"],3)},
      "test_at_least_5min":{"races":len(fresh),"baseline":fresh_base,"hybrid":fresh_hybrid},
      "test_lead_time_bands":lead_bands,
      "test_paired_daily_robustness":paired_diagnostics(test,weight,test_stats),
      "training_leaderboard":leaderboard,"selected_weight_metrics":chosen["selection_metrics"],"selection_fallback_to_baseline":not bool(eligible),
      "caveats":["Course priors are trained only on earlier whole dates; training rows use expanding out-of-fold priors.",
      "Test holdout is untouched by weight selection.","Six-ticket hit rate/ROI are evaluated at fixed six tickets and 600 yen per race.",
      "Only races with six unique pre-deadline snapshot courses and settled payout are included.",
      "This is a historical candidate test, not proof of future profitability."]}
    OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(out,ensure_ascii=False,indent=2))

def paired_diagnostics(races,weight,stats_by_key):
    daily=defaultdict(lambda:{"n":0,"base_hits":0,"hybrid_hits":0,
      "base_return":0.0,"hybrid_return":0.0,"hybrid_only":0,"base_only":0})
    for race in races:
        base,_=predict(race,0.0,stats_by_key[race["key"]])
        hybrid,_=predict(race,weight,stats_by_key[race["key"]])
        y=race["winner"];p=race["payout"]
        d=daily[race["date"]];d["n"]+=1
        bh=int(y in base);hh=int(y in hybrid)
        d["base_hits"]+=bh;d["hybrid_hits"]+=hh
        d["base_return"]+=p if bh else 0
        d["hybrid_return"]+=p if hh else 0
        d["hybrid_only"]+=int(hh and not bh);d["base_only"]+=int(bh and not hh)
    dates=sorted(daily)
    def aggregate(selected):
        n=sum(daily[x]["n"] for x in selected)
        bh=sum(daily[x]["base_hits"] for x in selected)
        hh=sum(daily[x]["hybrid_hits"] for x in selected)
        br=sum(daily[x]["base_return"] for x in selected)
        hr=sum(daily[x]["hybrid_return"] for x in selected)
        stake=600*n
        return {"races":n,"baseline_hit_rate":100*bh/n if n else 0,
          "hybrid_hit_rate":100*hh/n if n else 0,
          "hit_rate_difference_pp":100*(hh-bh)/n if n else 0,
          "baseline_roi":100*br/stake if stake else 0,
          "hybrid_roi":100*hr/stake if stake else 0,
          "roi_difference_pp":100*(hr-br)/stake if stake else 0}
    rng=random.Random(20261226);boot=[]
    for _ in range(5000):
        sample=[rng.choice(dates) for _ in dates]
        boot.append(aggregate(sample))
    def interval(field):
        vals=sorted(x[field] for x in boot)
        return [round(vals[int(.025*(len(vals)-1))],3),
                round(vals[int(.975*(len(vals)-1))],3)]
    total=aggregate(dates)
    return {"daily":{d:{**daily[d],
      "baseline_hit_rate_percent":round(100*daily[d]["base_hits"]/daily[d]["n"],3),
      "hybrid_hit_rate_percent":round(100*daily[d]["hybrid_hits"]/daily[d]["n"],3),
      "baseline_roi_percent":round(100*daily[d]["base_return"]/(600*daily[d]["n"]),3),
      "hybrid_roi_percent":round(100*daily[d]["hybrid_return"]/(600*daily[d]["n"]),3)} for d in dates},
      "paired_total":{"hybrid_only_hits":sum(daily[d]["hybrid_only"] for d in dates),
       "baseline_only_hits":sum(daily[d]["base_only"] for d in dates),
       **total},
      "date_block_bootstrap_95pct":{"hit_rate_difference_pp":interval("hit_rate_difference_pp"),
       "roi_difference_pp":interval("roi_difference_pp")},
      "bootstrap_replicates":len(boot),"bootstrap_unit":"whole test calendar date"}

def stats_copy(s):
    return {k:defaultdict(int,v) for k,v in s.items()}

if __name__=="__main__":main()
