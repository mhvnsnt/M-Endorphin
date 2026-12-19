# Kip-up = resilient no-sell, not automatic (Dec 19, 2026)

Owner Dec 19 05:08 CST: "the kip-up get up is not like a knock down thing
that you should do because that's a get up that's like a no sell that's like
a resilient reaction which we can code those but that shouldn't be a
automatic like thing that happens you know like the other reactions we're
coding that shouldn't be automatic."

## Fix
- `kip_up` removed from automatic ground-hit scoring entirely (absent from
  `_scores`, assert gate in `select`: kip in automatic scores = crash).
  Freshness/damage/mat no longer earn it.
- Separate `RESILIENT_NO_SELL` class. `resilient_check()` fires ONLY when:
  `resilient_flag` true AND explicit source (`no_sell_input` OR
  `comeback_state` OR `resilient_trait`) AND mat AND stamina >= 0.45 AND
  damage <= 0.55 AND seeded draw < probability.
- Probability labelled: p = 0.15 + 0.55*resilience + 0.20 comeback +
  0.15 input + 0.10 trait - 0.45*damage, clamped 0.05..0.95. Reason string
  lists every condition + p + draw. Blocked reason named when flag on but
  state/source/draw refuses; normal sell then plays.
- Defaults all off: existing callers get zero kip-ups.

## Audit of other get-up branches (no-sell misclass?)
| branch | ends | class |
|---|---|---|
| kip_up | standing immediately, ignores knockdown | RESILIENT NO-SELL (only one) |
| bounce_sit_up | seated, sell continues, needs hard hit+live surface | automatic physical |
| roll_through | rolling, needs real horizontal momentum | automatic physical |
| roll_to_apron | out of ring, momentum+ropes | automatic physical |
| seated_clutch / side_sprawl / flat_sprawl / ragdoll_loose / prone_crawl / source_sell | down | automatic |

## Gate proof
- Exhaustive sweep 3,240 states x seeds, flag off: kip chosen **0**.
- Resilient example (resilience .8 + input, fresh): trigger rate 704/1000
  at p=0.71.
- Coverage honesty: automatic created pool 9 -> 8 families; reachable
  effective options drop by 1 (1-branch move 10 -> 9 in selector sweep).
  Prior "485 groups >=10" included automatic kip; restate as >=9 automatic
  + resilient kip when triggered.
- Video: Front Slam 3 same core x4 — fresh no-flag sells seated
  (bounce-sit), wrecked ragdoll, resilient-triggered kip (p labelled),
  flag+input but too hurt blocked -> flat sprawl. Facing gate PASS all 4,
  eye-checked contact sheet: only resilient beat ends standing.
