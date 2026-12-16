# Hand-tooled audit — playable3d (M-Endorphin phase 4, lane E)

Date: 2026-12-15. Audited: `~/workspace/m-endorphin/playable3d/index.html`
(777 lines) + `guides.js`, repo main 34813d8 per task. Repo not edited;
this audit is in staging `~/workspace/m-endorphin-phase4/catalogue/`.

## Owner corrections (verbatim, as given to this lane)

> Owner correction Dec 15 2026 17:07 CST: he could tell clothesline, Swanton, strikes in the playable3d video were hand-tooled animations, not actual WWE 2K animations. STOP hand-tooling animations. Use ALL WWE 2K animations first, get them ALL working, labelled, organized, every single one. Replace every hand-tooled move in playable3d with real guide data or label honestly not-yet-real; never present hand-tooled as the move. Dynamic variations only after base animations all working.

> OWNER CORRECTION Dec 15 2026 17:08 CST: stop writing notes of honest limits instead of doing the work; laziness called honesty. Every limit is a job: fetch it, wire it, fix it, prove it same session. If catalogue index seems missing, hunt disk/repos thoroughly before declaring it missing. Reports lead done/proven. Disk Errno 122 possible despite 48G free — sweep verified-landed duplicates if hit. Post verbatim.

Verdict, plainly: the owner is right, and the code says so itself.
`index.html:69-72` comment: Spear + 938 reversal are real guides;
"Other moves: prototype pose targets + physics outcomes."
`README.md` "Honest limits" says the same. Every other move in the
video is a hand-written pose function (`runPose`, `guardPose`,
`punchPose`, `clothesPose`, `grapplePose`, `divePoseF`, `pushupPose`,
`sellPose`, lines 136-167) driven by pose motors + scripted impulses.
**2 of 18 move/state animations are real guide data. 16 are
hand-tooled or physics-only.** Replacement targets below are all
file-given names/motion ids found in the on-disk indexes this session
(see FULL_CATALOGUE.md); nothing is invented.

## Every playable3d move/state, classified

| # | Move / state (input) | Class | Evidence in code | Replacement target (file-given, held status) |
|---|---|---|---|---|
| 1 | Spear connect (`guideAtk/guideDef`, L) | **REAL GUIDE** | `guides.js` spear4 = "Spear 4" motion 42596, clips 9136324C8228224D + 457A6A6449AEB78E, J_Opponent-aligned; `startGuide('spear4')` index.html:243-256 | Keep. Plain "Spear" motion 33965 is the eventual headline (fetch job, MotionArea_33901_34000.clips, bakedfile01/03 on Oracle) |
| 2 | Knee reversal vs spear (R) | **REAL GUIDE** | `guides.js` rev938 = motion 938 "Spear opp on Apron" opponent REVERSAL branch pair (259f, AF7622E55AE253BC → 4F392CDEDBD486EF), owner-identified | Keep, labelled reversal, never the spear |
| 3 | Spear charge/run-up (`spearRun`, L) | HAND-TOOLED | `blend(runPose, spearPose)` index.html:324, `spearPose()` :149 hand-written arms-fork pose | Real running locomotion clips (role-map `locomotion`, 13 local converted) + Spear 4 charge segment if paired (long segment 9132AC4C822508C4 role unknown — eye-check job) |
| 4 | Clothesline (I) | HAND-TOOLED | `clothesPose()` :155 = runPose(1.2) with right arm stuck out; hit = scripted `knockDown([4.2,2.6])` :333-336 | **Guide already extracted:** "Triple Clotheslines" motion 50723 pair 2F14D2D6B2C62A23 → 64C0EEBE4D812EF0 (527f, local anim26_24) — wire now, labelled triple/variant. Headline plain: "Clothesline 14" motion 42556 (strike_run, verified, 3 parsed clips 1A77237F614677D2/64E9656798A80668/64EC6B6798AA4671, MotionArea_42550_42850) — convert by hash from raw bank, eye-check, then headline. Also "Reach - Left Arm Clothesline 2" motion 4759 single guide extracted (9DEF765962FFEF25, local) = reach/miss segment |
| 5 | Swanton dive (O near ropes: `climb`+`dive`) | HAND-TOOLED | `divePoseF()` :159 arms-out pose + scripted backflip `pitch=-u*2π*.92` :347; climb = `grapplePose` :340 | "Swanton Bomb 2" motion 45141 / "Swanton Bomb 3" motion 45165 (dive, file-known, MotionArea_45100_45190.clips) — **fetch job**: extract that bank from bakedfile01/03 (Oracle /data/2k), decode, convert, guide-extract. Until landed: banner must read NOT-YET-REAL. Climb: role-map `turnbuckle_climb` 3 local converted clips |
| 6 | Generic dive (O mid-ring) | HAND-TOOLED | same `divePoseF`, diveH=1.5 :240 | Same Swanton fetch, or a verified dive from parsed bank (489 dive library moves; pick plain named, eye-check). Label not-yet-real until then |
| 7 | Strike (J) | HAND-TOOLED | `punchPose(u)` :153 sin-eased right-arm extension; hit = damage+impulse :304-312 | Plain: "Jab" motion 41007 (file-known, MotionArea_41000_41050.clips — fetch). Verified-now alternative: "Fury Punch" motion 50530 pair 3CFC77A1EB2105ED + F22663AADE56617E (139f, parsed bank MotionArea_50375_50990) — convert by hash, eye-check branch (hit vs miss/reversal segments in the 2 clips), wire labelled by its file name |
| 8 | Grapple lock-up (K, `grappleAtk/Def`) | HAND-TOOLED | `grapplePose(t)` :157 both arms forward + scripted shuffle :313-319 | "Waist Lock Grab & Lockup (2k22)" motion 100 (verified, 95 parsed clips, MotionArea_00028_00154) and/or role-map `tie_up` 51 local converted clips — guide-extract a same-frame pair, eye-check |
| 9 | Grapple throw (end of K) | HAND-TOOLED | No throw animation at all: `o.knockDown([3.6,2.2])` impulse + banner "GRAPPLE THROW!" :320-322 | A plain named grapple throw, e.g. "2K26 Belly To Belly Suplex" motion 50828 (verified, 4 clips) or "2K26 Belly-to-Belly Suplex 1" motion 50389 (verified) — convert pair by hash, eye-check, banner uses the file-given name, not generic "grapple throw" |
| 10 | Grapple reversal (R in window) | HAND-TOOLED | Scripted shove: attacker `stumble` + impulse :258-260 | Reversal-branch clips: motion 6538 "Reversal - Clothesline" class + reversals bank (2,353 parsed reversal clips in catalogue; 221 identified) — pick the grapple-reversal segment by eye, label file-given |
| 11 | Clothesline duck reversal (R) | HAND-TOOLED | Attacker stumbles, defender `sell` :265-266, no duck animation | "reversal - duck a line, sole kick" motion 6540 (file-known, MotionArea_06502_06801.clips — fetch with that bank) |
| 12 | Idle / guard (`stand`) | HAND-TOOLED | `guardPose(t)` :145 sin sway | Role-map `groggy_idle` 22 + `standing_other` 14 local converted clips; nonmove motions (292) hold the real idles |
| 13 | Walk / run (`stand` moving) | HAND-TOOLED | `runPose(phase)` :136 sin/cos limb swings — this is also the Top Rope walking complaint class | Role-map `locomotion` 13 local converted (idle/walk/jog/run in anim26_20_roles) — guide-extract single-actor, loop, root-motion matched |
| 14 | Jump (Space) | HAND-TOOLED | vy impulse + blend to `divePoseF` :221, :300 | Nonmove/reaction jump segment from parsed bank (eye-check job; unknown until looked at — do not name it before then) |
| 15 | Bail (B) | PHYSICS-ONLY (no animation) | Motors loose, ragdoll :222-223, :355 | Keep physics (that part is the game), but entry/exit use real reaction clips: role-map `hurt_*` 72, `knocked_down` 21 local |
| 16 | Down / KO (`down`, `ko`) | HAND-TOOLED | `blend(STAND, sellPose)` pitch 1.5 :360 | Role-map `knocked_down` 21 + `lying_idle` 14 local converted |
| 17 | Get-up (`getup`, incl. after spear) | HAND-TOOLED | `pushupPose(u)` blend :162, :365-368 — the "catch/push-up" after Spear 4 is hand-tooled even though the spear is real | Role-map `getup` 38 local converted clips |
| 18 | Sell / stumble / whiff (`sell`, `stumble`) | HAND-TOOLED | `sellPose()` :166; stumble = runPose+pushupPose blend :374 | Role-map `hurt_front/back/left/right` 72 + `stumble` 51 local converted; whiff branches from each move's own miss segment where the file names one |

Also hand-tooled, not moves: demo script, AI choices, camera, HUD —
fine, they are not animations presented as WWE 2K moves.

## Rules this audit imposes (from the owner corrections)

1. No hand-tooled pose may be presented under a WWE 2K move name.
   Until its real guide is wired, the banner/HUD label reads
   e.g. "CLOTHESLINE — NOT-YET-REAL (placeholder)" or the move is
   removed from the demo. Spear 4 + rev938 keep their real labels.
2. Headline = plain named move first (Clothesline 14, Jab, Swanton
   Bomb), variants labelled variants (Triple Clotheslines).
3. Every replacement passes the pull checklist: right segment/branch
   (hit/reversal/miss), pairing, facing, alignment, eye-checked
   side by side (video, both bodies) before it is called the move.
4. Dynamic variation rides on top only after the base animation is
   working base-exact on both models.

## Replacement order (fastest real first)

1. **Clothesline** — Triple Clotheslines guide already extracted +
   local; wire same session, labelled. Convert Clothesline 14 pair
   by hash for the plain headline.
2. **Locomotion/idle/get-up/sell/stumble/down/climb/tie-up** — 451
   role clips already local converted; guide-extract singles/pairs.
3. **Strike** — convert Fury Punch pair by hash; fetch Jab bank.
4. **Grapple + throw** — motion 100 lockup pair + Belly-to-Belly
   Suplex pair by hash.
5. **Swanton + duck reversal + plain Spear** — bank extraction fetch
   jobs (MotionArea_45100_45190, _06502_06801, _33901_34000) from
   bakedfile01/03; label not-yet-real until landed and eye-checked.
