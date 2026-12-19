#!/usr/bin/env python3
"""Branch coverage before/after from census Dec 19 held counts.
Universe: 715 motion+name groups, 1,449 paired branches (census.json
dynamic_reactions). Defender-down branches per group distribution is held
data; after = held source defender-down sells + created families the
selector can reach across the match-state sweep (ground_branch_selector.
reachable_branches). Groups with 0 defender-down branches are excluded:
no ground hit in source, branching would change the move outcome."""
import json, os
from ground_branch_selector import reachable_branches

H = os.path.expanduser('~')
cen = json.load(open(H + '/workspace/m-endorphin-census-dec19/census.json'))
dist = {int(k): v for k, v in
        cen['dynamic_reactions']['defender_down_branches_per_group'].items()}
reach = {dd: reachable_branches(dd, dd) for dd in (1, 2, 3, 4, 5, 6)}
rows = []
for dd in sorted(dist):
    eff = 0 if dd == 0 else reach[dd]['effective_options']
    rows.append(dict(defender_down_source_branches=dd, groups=dist[dd],
                     effective_options_after=eff,
                     created_reachable=0 if dd == 0 else len(reach[dd]['created_reachable'])))
before_ge5 = sum(g for dd, g in dist.items() if dd >= 5)
after_ge5 = sum(r['groups'] for r in rows if r['effective_options_after'] >= 5)
out = dict(
    universe='715 motion+name groups / 1,449 paired branches (census Dec 19)',
    distribution=rows,
    before_groups_ge5_options=before_ge5,
    after_groups_ge5_options=after_ge5,
    newly_ge5=after_ge5 - before_ge5,
    excluded_no_defender_down=dist[0],
    poorest_1_branch_groups=dist[1],
    created_families_reachable=reach[1]['created_reachable'],
    note='Effective = reachable across match states/ring positions/surfaces, '
         'not all available in one state. Source sells count per held '
         'defender-down branch; created families count once each. '
         'Per-move proof exists for 3 moves; the rest is selector-reachability '
         'projection assuming a defender-down contact pose, not per-move proof.')
json.dump(out, open(os.path.dirname(os.path.abspath(__file__)) + '/census_coverage.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
