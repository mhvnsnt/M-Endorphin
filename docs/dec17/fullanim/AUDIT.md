# Full animation audit — Dec 17 17:52 CST owner verdict

Owner spec verbatim: "show the full animations of all the animations some of
them you're cutting them off or starting them in the middle or towards the
end and it's not showing the whole animation" + "you gotta do it like the
source animations bro you gotta show the full animation like the running knee
strike ... you gotta show the full animation from start to end" + standard:
full animation as shown in WWE 2K26 move list / move creator / moveset
editor preview — setup, move, sell, end pose/recovery exactly as preview
plays it. Match segment boundaries to that.
Second defect: Body Blow & Uppercut and School Boy still slide inward toward
attacker and phase through attacker instead of staying in place.

## Diagnosis 1 — cut off: wrong branch picked, plus fade
Guide conversion/renderer did NOT crop: guide t 0..last, renderer playT
0..gt1. Trimming was candidate selection: picks chose a branch ending
mid-fall/setup, not the preview-complete branch of the same motion:
- Running Knee Strike 6 picked DF23560E: 221f, defender pelvis end 0.44 m
  (mid-fall), attacker end joint vel 10.2 m/s. Complete branch DF26DC0E:
  239f, defender end 0.084 m down, settled.
- Low-Angle Crossbody picked AF6CAD6D: defender end 0.36 m, attacker end
  vel 6.7 m/s. Complete AF702E6D: 217f, defender down settled.
- Drag Lean on Ropes picked 2BE0F1BC: setup-only branch, both standing at
  end. Complete 2187BBA2: 308f, defender down.
- Kick Reversal picked 08DB847A: both standing end. Complete FFD2E47A:
  161f, defender down.
Renderer fade 0.18 s at both ends also visually cut start/end. Removed.
Hold start 0.8 s / end 1.4 s, source frame counter on screen (f/N = rendered).
All 10 complete branches already exact-rebuilt in the 868 (per-frame root
yaw); no heuristic.

## Diagnosis 2 — inward slide / phasing
Body Blow defender pelvis sep: 0.72 m (f100) -> 0.47 m (f110, pelvis Y 0.57)
-> 0.82 m: fall path dives inward; School Boy pelvis sep min 0.18 m during
pin roll. Procedural capsule radii (torso 0.20 m) vs source joint distance
~0.02-0.15 m = visible phasing; contact solver shoved offsets while down.
Fix generic in renderer: defender root XZ locks the moment pelvis Y < 0.45 m
(staying in place on the fall, owner word; sell continues around it),
anti-phase pelvis separation floor 0.42 m split between bodies when heights
overlap, contact XZ impulse zero while defender down (existing), camera
locked (existing). PEN max_after 0 in render log.

## Gate across 335 clean exact (gate_audit.py)
- Full-segment settled-end (end joint vel < 1.5 m/s both): 271/335 pass;
  64 end mid-motion = wrong/incomplete branch, must reselect complete branch
  before showing (same fix as this reel).
- Pelvis penetration > 0 in source guides: 155/335, max 0.42 m (pin/hold
  contact); renderer anti-phase floor prevents visual pass-through.
- Down moves 174; post-fall (pelvis<0.45) travel <= 0.10 m in source:
  89/174, median 0.10 m; renderer fall-lock makes rendered post-fall
  root travel 0 by construction.

## Deliverable
m-endorphin-full-animations-10.mp4 62.5 s ffprobe-verified, same 10 moves
complete branches, frame counts on screen: Oklahoma 326f, Body Blow 199f,
School Boy 149f, Leg Drop 191f, Crossbody 217f, Facebuster 228f, Running
Knee 239f, Neckbreaker 265f, Kick Reversal 161f, Drag 308f. Eye-checked
start/mid/end sheet: every move starts standing setup, ends defender down
(School Boy ends pin pose, only branch held, labelled by frame count).
Staged ~/workspace/m-endorphin-fullanim-dec17/. Repo landing pending routine
yes-check, not claimed landed.
