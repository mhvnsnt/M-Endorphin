# Ground-hit branch expansion — audit (Dec 19, 2026)

System doc: SYSTEM.md. Selector: ground_branch_selector.py. Proof builder:
build_proof.py. Census: census_coverage.py / census_coverage.json.
Machine audit: audit.json. Repo NOT pushed (coordinator lands);
mhvnsnt/M-Endorphin main e2d532c untouched.

## Coverage before/after
715 motion+name groups / 1,449 paired. Defender-down source branches:
0:230, 1:337, 2:85, 3:35, 4:16, 5:11, 6:1.
- Before: 12 groups with >=5 ground-hit options.
- After: 485 groups >=10 effective (source sells + 9 created families
  reachable across match-state sweep); 473 newly >=5.
- 337 one-branch moves go 1 -> 10 and get the highest created weight.
- 230 no-defender-down groups excluded. Effective = across states, not
  one state; per-move proof 3 moves, rest is reachability projection.

## Proof beats (3 moves x 5, all gates PASS)
RICH Front Slam 3 (50679, 4 branches/3 def-down, contact f203, v_down 4.79):
source sell / roll-through / bounce-sit-up / ragdoll loose / kip-up.
POOR Batista Bomb 1 (50429, 1/1, contact f423, v_down 4.69):
source sell / flat sprawl / side sprawl clutch / prone crawl to ropes /
seated clutch.
POOR Powerbomb 4 (50871, 2/2, contact f235, v_down 4.85):
source sell / roll-through / roll to apron / ragdoll loose / bounce-sit-up.

- Facing gate PASS 15/15 (face0 6.7-14.3deg, between 175-180deg).
- Setup gate PASS 15/15 (sep0 1.03-1.26 m, both standing, core
  contact_min 0.058-0.065 m).
- Down-orbit PASS 15/15 (bearing change 0.3-55.2deg incl. attacker source
  motion, inward slide <=0.055 m; travel rolling-coupled / friction /
  directed crawl, 0.07-1.42 m by branch).
- Source core max diff 0.0 through contact all 15; attacker source
  throughout (last pose held where branch outlasts clip).
- Created branches min joint y 0.045 m, segment-length dev ~0. Source sells
  carry source clip's own segment variation 0.03-0.06 m and mat dip
  -0.012..-0.020 m, named.
- End states eye-checked on contact sheet: flat sprawl star, side clutch,
  prone crawl dragging to ropes, seated clutch, roll-through to prone,
  bounce seated, ragdoll sprawled, roll-to-apron prone at edge, kip-up
  landing on feet. Defects found in first render (crawl ending standing,
  kip floating plank, Powerbomb roll floating) were fixed by leg-unfold /
  counter-rotation / knee straightening and re-rendered before encode.

## Video
~/workspace/your_files/m-endorphin-ground-branch-expansion.mp4
(ffprobe: h264 1280x720 30fps, 2558 frames, 85.3 s, 13.5 MB; core 3x labelled,
ground-hit realtime, state+reason+get-up labelled on screen per beat.)

## Limits
Spring-DOF branch motion on procedural bodies, not full ragdoll solver.
Proof state values are branch conditions on identical source core; live
match-state wiring is game-side. Surface values are labelled estimates;
no retail trigger/stamina values held. Census after-count is selector
reachability, not 485 proven moves; a/d audit still owed upstream.
