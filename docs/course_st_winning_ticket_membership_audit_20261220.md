# Course-ST ticket membership and winning-combination audit (2026-12-20)

## Scope
Paired comparison of baseline and course_st_raw in 585 races with 3-5 available course-ST records. Six tickets are parsed from three main plus three backup combinations. A ticket is considered added/removed by exact combination membership, not by its displayed rank. This is a retrospective analysis, not a prospective holdout.

## Winning-combination membership

| Transition | Races |
|---|---:|
| Winning combination retained in both policies | 97 |
| Winning combination newly included by course-ST | 25 |
| Winning combination dropped by course-ST | 11 |
| Net change in winning-ticket coverage | +14 |

Of the 25 newly covered winners:
- 11 entered the three main tickets; 14 entered the three backup tickets.
- 12 had the baseline primary axis as the winning first-place boat; 13 were wins with a different first-place boat.
- In the same-primary-axis subgroup, 20 winning tickets were added and 8 were removed (net +12).
- In the changed-primary-axis subgroup, 5 were added and 3 removed (net +2).

Of the 11 winners dropped, 3 were based on the baseline primary axis and 8 had a different first-place boat.

## Position in the six-ticket list

Newly included winning combinations appeared at:
- Main ticket 1: 2
- Main ticket 2: 3
- Main ticket 3: 6
- Backup ticket 1: 0
- Backup ticket 2: 7
- Backup ticket 3: 3

This distribution suggests the benefit is not simply "more main tickets"; a meaningful share enters via backup tickets. Ticket ordering itself changes often, so rank movement must not be mistaken for a new combination.

## Interpretation

1. The course-ST policy increases six-ticket winner coverage by a net 14 races in this sample (25 additions minus 11 removals).
2. Most net improvement occurs without changing the primary top1 candidate: same-axis group +12 net winning combinations.
3. The 13 added winners with a different winning first-place boat show that some backup coverage is also involved, but 8 such winners were simultaneously lost; this is not robust first-axis recovery.
4. Since 11 winning combinations are removed, this is a trade-off rather than a uniformly safer ticket expansion.
5. Continue research-only. Do not change production logic. Next compare the specific racer/course-ST feature values behind added vs removed tickets, and require a frozen future-date holdout before any deployment decision.
