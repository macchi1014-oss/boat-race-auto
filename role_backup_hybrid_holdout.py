#!/usr/bin/env python3
"""Research-only hybrid ticket test: five frozen role-specific tickets + one reserved baseline backup."""
import csv, json, random, statistics
from collections import defaultdict
from pathlib import Path

ROLE_CSV = Path("data/second_gen_role_specific_shadow.csv")
PICKS_CSV = Path("data/second_gen_hierarchical_st_combo.csv")
ROLE_EVAL = Path("data/second_gen_role_specific_shadow_evaluation.json")
OUT_CSV = Path("research/role_backup_hybrid_holdout.csv")
OUT_JSON = Path("research/role_backup_hybrid_holdout.json")
BASE_VARIANT = "base_only"
POLICIES = ("role_specific", "reserve_backup_1", "reserve_backup_2", "reserve_backup_3")

def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def key(r):
    return (r["date"], str(r["stadium_number"]), str(r["race_number"]))

def split(s):
    return [x.strip() for x in (s or "").split(";") if x.strip()]

def metrics(rows):
    n=len(rows)
    hits=sum(int(r["hit"]) for r in rows)
    ret=sum(int(r["return_yen"]) for r in rows)
    stake=n*600
    return {
        "races":n,"hit_races":hits,"hit_percent":round(100*hits/n,2) if n else 0,
        "return_yen":ret,"stake_yen":stake,"profit_yen":ret-stake,
        "roi_percent":round(100*ret/stake,2) if stake else 0
    }

def ticket_slot_metrics(rows):
    n=len(rows)
    hits=sum(int(r["hit"]) for r in rows)
    ret=sum(int(r["return_yen"]) for r in rows)
    stake=n*100
    return {
        "ticket_slots":n,"winning_ticket_slots":hits,
        "slot_hit_percent":round(100*hits/n,2) if n else 0,
        "return_yen":ret,"stake_yen":stake,"profit_yen":ret-stake,
        "roi_percent":round(100*ret/stake,2) if stake else 0
    }

def percentile(xs,p):
    xs=sorted(xs)
    if not xs: return None
    x=(len(xs)-1)*p
    lo=int(x); hi=min(lo+1,len(xs)-1)
    return xs[lo]+(xs[hi]-xs[lo])*(x-lo)

def paired_bootstrap(rows_by_policy, baseline_name, dates, reps=20000, seed=20261227):
    rng=random.Random(seed)
    output={}
    base_by_date={d:[r for r in rows_by_policy[baseline_name] if r["date"]==d] for d in dates}
    for policy in POLICIES:
        if policy=="role_specific": continue
        cand_by_date={d:[r for r in rows_by_policy[policy] if r["date"]==d] for d in dates}
        hit_deltas=[]; roi_deltas=[]
        for _ in range(reps):
            sampled=[rng.choice(dates) for _ in dates]
            b=[r for d in sampled for r in base_by_date[d]]
            c=[r for d in sampled for r in cand_by_date[d]]
            bm=metrics(b); cm=metrics(c)
            hit_deltas.append(cm["hit_percent"]-bm["hit_percent"])
            roi_deltas.append(cm["roi_percent"]-bm["roi_percent"])
        output[policy]={
            "date_cluster_resamples":reps,"date_clusters":len(dates),
            "hit_rate_delta_pp_95_ci":[round(percentile(hit_deltas,.025),2),round(percentile(hit_deltas,.975),2)],
            "roi_delta_pp_95_ci":[round(percentile(roi_deltas,.025),2),round(percentile(roi_deltas,.975),2)]
        }
    return output

def main():
    role_cfg=json.loads(ROLE_EVAL.read_text(encoding="utf-8"))
    selected=role_cfg["selected_on_training_only"]
    w1,w2,w3=[float(x) for x in selected.split("|")]
    role_rows=[r for r in read_csv(ROLE_CSV)
               if (float(r["w1"]),float(r["w2"]),float(r["w3"]))==(w1,w2,w3)]
    picks={}
    for r in read_csv(PICKS_CSV):
        if r.get("variant")==BASE_VARIANT:
            k=key(r)
            if k in picks: raise SystemExit(f"Duplicate baseline row {k}")
            picks[k]=r

    joined=[]
    for r in role_rows:
        k=key(r)
        p=picks.get(k)
        if p is None: continue
        role=split(r["tickets"])
        main=split(p["main_candidates"]); backup=split(p["backup_candidates"])
        if len(role)!=6 or len(set(role))!=6 or len(main)!=3 or len(backup)!=3:
            continue
        if len(set(main+backup))!=6:
            raise SystemExit(f"Baseline tickets not six unique: {k}")
        actual=r["actual"]; payout=int(float(r["payout_yen"]))
        portfolios={"role_specific":role}
        for i in range(3):
            reserved=backup[i]
            chosen=role[:5]
            if reserved not in chosen:
                chosen=chosen+[reserved]
            else:
                # The reserved baseline ticket is already among the five role picks;
                # fill the sixth slot with the sixth role-ranked ticket.
                chosen=chosen+[next(t for t in role[5:] if t not in chosen)]
            if len(chosen)!=6 or len(set(chosen))!=6:
                raise SystemExit(f"Hybrid portfolio invalid at {k}, backup {i+1}")
            portfolios[f"reserve_backup_{i+1}"]=chosen
        portfolios["baseline"]=main+backup
        for policy,tickets in portfolios.items():
            if len(tickets)!=6 or len(set(tickets))!=6:
                raise SystemExit(f"{policy} invalid ticket count at {k}")
            hit=int(actual in tickets)
            joined.append({
                "date":k[0],"stadium_number":k[1],"race_number":k[2],
                "policy":policy,"actual":actual,"payout_yen":payout,
                "tickets":";".join(tickets),"hit":hit,
                "return_yen":payout if hit else 0,
                "reserved_backup": (backup[int(policy[-1])-1] if policy.startswith("reserve_backup_") else ""),
            })

    by_policy=defaultdict(list)
    for r in joined: by_policy[r["policy"]].append(r)
    # Strictly identical paired cohort across baseline and all candidates.
    key_sets={p:{(r["date"],r["stadium_number"],r["race_number"]) for r in rs}
              for p,rs in by_policy.items()}
    if set(key_sets)!={"baseline",*POLICIES} or len({frozenset(v) for v in key_sets.values()})!=1:
        raise SystemExit(f"Policy cohorts differ: { {k:len(v) for k,v in key_sets.items()} }")
    race_dates=sorted({r["date"] for r in by_policy["baseline"]})
    split_at=max(1,min(len(race_dates)-1,int(len(race_dates)*.70)))
    train_dates=set(race_dates[:split_at]); holdout_dates=set(race_dates[split_at:])
    holdout={p:[r for r in rs if r["date"] in holdout_dates] for p,rs in by_policy.items()}
    summaries={p:metrics(rs) for p,rs in holdout.items()}
    paired={}
    for p in POLICIES:
        c={key(r):r for r in holdout[p]}
        b={key(r):r for r in holdout["baseline"]}
        paired[p]={
            "candidate_only_hits":sum(c[k]["hit"]==1 and b[k]["hit"]==0 for k in c),
            "baseline_only_hits":sum(c[k]["hit"]==0 and b[k]["hit"]==1 for k in c),
            "both_hit":sum(c[k]["hit"]==1 and b[k]["hit"]==1 for k in c),
            "neither_hit":sum(c[k]["hit"]==0 and b[k]["hit"]==0 for k in c),
            "return_delta_yen":sum(c[k]["return_yen"]-b[k]["return_yen"] for k in c)
        }
    bands={}
    for band,fn in [("actual_payout_10000_plus",lambda x:x>=10000),("actual_payout_under_10000",lambda x:x<10000)]:
        bands[band]={}
        for p,rs in holdout.items():
            subset=[r for r in rs if fn(r["payout_yen"])]
            bands[band][p]=metrics(subset)
    # Main/backup hit decomposition: role top3, hybrid top3 and bottom3.
    split_groups={}
    for p in ("role_specific",*POLICIES[1:]):
        mains=[]; backups=[]
        for r in holdout[p]:
            ts=split(r["tickets"])
            for t in ts[:3]:
                mains.append({**r,"hit":int(t==r["actual"]),"return_yen":r["payout_yen"] if t==r["actual"] else 0})
            for t in ts[3:]:
                backups.append({**r,"hit":int(t==r["actual"]),"return_yen":r["payout_yen"] if t==r["actual"] else 0})
        split_groups[p]={"first_three_ticket_slots":ticket_slot_metrics(mains),"last_three_ticket_slots":ticket_slot_metrics(backups)}
    rows_by_policy={p:holdout[p] for p in ("baseline",*POLICIES)}
    bootstrap=paired_bootstrap(rows_by_policy,"baseline",sorted(holdout_dates))
    fields=list(joined[0])
    OUT_CSV.parent.mkdir(parents=True,exist_ok=True)
    with OUT_CSV.open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(joined)
    result={
        "research_only":True,"does_not_change_live_predictions":True,
        "source_role_weights_selected_on_training_only":selected,
        "cohort_races":len(key_sets["baseline"]),"date_count":len(race_dates),
        "training_dates":sorted(train_dates),"holdout_dates":sorted(holdout_dates),
        "holdout_races":len(holdout["baseline"]),
        "portfolio_rule":"Five highest-ranked frozen role-specific tickets plus one of the three baseline backup tickets; if the reserved ticket is already in the first five, retain the role-specific sixth ticket. Six unique tickets, ¥100 each.",
        "holdout_metrics":summaries,"paired_vs_baseline":paired,
        "actual_payout_band_metrics":bands,"slot_group_metrics":split_groups,
        "date_cluster_bootstrap_vs_baseline":bootstrap,
        "note":"Payout bands are defined by actual results and are diagnostic only. The three reserve choices are compared side-by-side; do not select a winner from this same holdout."
    }
    OUT_JSON.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=="__main__": main()
