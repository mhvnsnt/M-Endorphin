<!-- Ready to insert into docs/DYNAMIC_MOVE_LAYER.md in mhvnsnt/M-Endorphin.
     Suggested placement: new section after §3 (How the physics body follows
     the guide), cross-referenced from §3.1 muscle model, §4 variation,
     §5 interrupts, §6 feeds, §8 tuning/tests. Append/insert as-is. -->

## 3A. The stiffness spectrum (named core system, owner 2026-12-15 11:19 CST)

Owner direction, in substance: bodies in the source games are not one
stiffness. There are times where it is **stiff and dynamic** and times
where it is **ragdoll and dynamic**, and that sliding between the two
is visible in their code when it is pulled in decoded/decrypted/
extracted and wired up — WWE 2K, FiveM, GTA 5, UFC-class mainly, plus
Human Fall Flat, Gang Beasts, and maybe MDickie. This section names
that behaviour as a core system of the Dynamic Move Layer. It extends
the muscle model (§3.1) and the per-phase `strength_profile` (§2): the
strength profile says how hard a body follows the guide *by plan*;
the stiffness spectrum says how that hardness *slides live* under
force, grabs, damage and input.

**No hand-tooled moves standard unchanged:** stiffness only changes
how hard the live body follows the guide. IK targets, contact points,
paired alignment (`J_Opponent` in 2K data) and timing still come from
real mocap-authored move data, checked side by side against the
source files. A stiffness change never invents targeting.

### 3A.1 The three states (a spectrum, not a switch)

Stiffness is a continuous per-joint value, summarised per body. The
three named states are regions of that spectrum, used for design,
tuning and on-screen proof labels. Bodies slide between them over
time — per joint first (a neck can let go while legs still drive),
whole-body when the event is whole-body (knockout, bail).

| State | Plain meaning | Guide relationship | Reads on screen as |
|---|---|---|---|
| **Stiff-authored** | Muscle follows the mocap IK guide hard; contact deforms it only slightly and briefly | Guide owns the joints; tracking error small (cm / few degrees) | The retail move, alive in detail: spear drive, lift peak, clinch lock, strike extension |
| **Dynamic-active** | Guide followed with give; contact, weight and steering bend, slow or redirect it | Guide is intent; body negotiates; guide clock bends (§3.4) | Glancing-hit stagger, laboured lift, sprawl struggle, grip fighting, selling while still trying |
| **Ragdoll** | Guide released for those joints/body; behaviours (brace, protect, writhe, get-up) or bail take over | No move guide; behaviour guides only, at low strength, or none | Knockout fall, bail-out tumble, dead-weight sell, thrown body in flight, crumple |

Rules:

- **Slide, never snap.** State changes ramp over a transition time
  (below), except knockout/bail release, which is fast but still
  ramped (a body letting go, not a puppet cut). Snapping stiffness is
  a visual glitch of the same class as a grip teleport (§10).
- **Per joint, then per body.** Each joint carries its own stiffness
  multiplier; the body's named state is the weighted summary (spine/
  hips/neck weighted heaviest). A clothesline can be stiff-authored
  in the attacker's arm/shoulder/spine while the defender's neck and
  spine go dynamic-active, then ragdoll, in the same half second.
- **Behaviours are the ragdoll state's guide.** Ragdoll does not mean
  limp-and-forgotten: brace/protect/writhe/get-up behaviour guides
  (§6.3) run at low strength under it, scaled by consciousness/
  damage, exactly as a dropped defender protects their head (§6.2).
  Pure limp is reserved for knockout/dead-weight sells.
- **Recovery is a slide back up.** Getting up, shaking off a stagger,
  re-gripping: stiffness ramps ragdoll → dynamic-active →
  stiff-authored as balance and intent return. The get-up race (§5,
  recovery) is this ramp made visible.

### 3A.2 What drives the slide

| Driver | Measured from | Slide it causes |
|---|---|---|
| **Impact force** | Contact impulse at hit (closing speed × mass, §3.4), per body part | Hit part + chain (neck/spine/hips) drops toward dynamic-active; past knockout threshold, whole body → ragdoll. Light contact only dents stiff-authored briefly |
| **Grabs / grips** | Grip formed/held/broken (§3.3), grip quality, pull force vs. limit | Gripped joints stiffen around the grip (held limb, clinch); grip tearing loose drops that chain to dynamic-active; both hands gripping (HFF-style) stiffens arms/shoulders for positioning |
| **Fatigue / damage** | Stamina, accumulated damage, sell state (§4) | Baseline stiffness and torque caps scale down: fresh = stiff-authored reachable, gassed/rocked = dynamic-active ceiling, knocked out = ragdoll floor. Same move late in a match visibly costs more |
| **Player input (bail)** | Bail button (GTA grammar: run, jump, tap B), release, counter input | Bail = deliberate whole-body release to ragdoll + fall behaviours, momentum kept. Counter = defender stiffness spike toward the counter guide (§5). Release = grips open, stiffness falls to balance/recovery level |
| **Move phase** | Guide phases (§2): approach, contact, lift/carry, peak, impact, recovery | Planned baseline per phase from `strength_profile`: stiffest at contact/lift/peak for attacker, loosest at impact for defender, rising in recovery. Drivers above bend the baseline live |

Precedence when drivers fight: knockout/bail release > impact drop >
counter spike > grip stiffening > phase baseline > fatigue ceiling
(fatigue caps how high any spike can go). Every slide is logged with
its driver in proof runs, so a state change on video can be traced to
the force/input that caused it — no mystery flopping.

### 3A.3 Concrete parameters

Normalised guide-follow strength `s` in [0, 1] per joint (the same
scale as `strength_profile`, §2) maps onto the muscle model (§3.1).
Values are starting tuning ranges to be proven on video (§8), not
claimed retail numbers; where a source game's decoded data gives real
numbers (e.g. held 2K22 ragdoll motor max force 100, tau 0.8 —
HELD_MATERIAL_INVENTORY), those seed the ranges and are recorded as
source values, checked side by side.

| Parameter | Stiff-authored | Dynamic-active | Ragdoll |
|---|---|---|---|
| Guide-follow strength `s` | 0.85–1.00 | 0.35–0.84 | 0.00–0.34 (behaviours only; 0 = limp) |
| Joint stiffness (PD gain, × joint base) | 0.9–1.3 | 0.35–0.9 | 0.0–0.2 |
| Damping ratio | 0.7–1.0 (settles, no rubber) | 0.4–0.7 | 0.1–0.3 (joint limits + contacts dominate) |
| Max torque (× actor strength cap) | 0.9–1.0 | 0.45–0.9 | 0.0–0.25 |
| Balance controller (§3.2) | Strong | Medium, loses to big forces | Off; behaviour guides only |
| Guide clock (§3.4) | 1.0 (catch-up to ~1.3 when free) | Bends 0.25–1.0 with tracking error | Guide clock stopped/released; move exits via interrupt table |
| Transition time into state | 0.15–0.40 s ramp up (recovery, counter spike 0.08–0.15 s) | 0.05–0.25 s (impact drop fast, fatigue slide slow) | Knockout/bail release 0.03–0.10 s; planned release 0.10–0.20 s |
| Grip force limit behaviour | Full limit (§3.3 clean grip) | Limit scales with `s`; poor grip tears here | Grips released or torn; hands may still catch support via grab behaviour |

Per-joint scaling on top (from `per_joint_scale`, §2): spine/hips
×1.1–1.3 (the drive chain stiffens first), neck ×0.6–0.8 (head snap
must read), wrists/ankles ×0.5–0.7 (hands/feet conform to grips and
mat), elbows/knees ×0.8–1.0. Fatigue multiplies the whole table:
`s_max = 1.0` fresh → `~0.65` gassed → `~0.35` rocked → `0` knocked
out, recovering during rest/recovery phases.

### 3A.4 Where each state applies: spear / clothesline / RKO

**Spear** (the proof move):
- Approach/run: attacker dynamic-active (locomotion guide, steering
  live); defender dynamic-active, brace rising if they see it coming.
- Contact/drive: attacker spine/hips/legs/neck **stiff-authored**
  (0.9–1.0) — the drive through the midsection holds its shape
  against the defender's mass; arms wrap at dynamic-active grip
  stiffness. Defender: impact drop — midsection/spine to
  dynamic-active on contact, whole body toward ragdoll as feet leave
  the mat, sell scaled by closing speed.
- Glancing hit: contact impulse off-centre → attacker shoulder/spine
  dented into dynamic-active, line bends, defender spins/staggers in
  dynamic-active instead of folding; both recover stiffness as
  balance returns. This is the visible "give" state.
- Miss/duck or knockout: attacker bail/momentum carries them past;
  defender untouched stays dynamic-active; a knocked-out defender (or
  bailing attacker) goes **full ragdoll** + fall behaviours. No guide
  is followed into the mat.

**Clothesline:**
- Run/approach: dynamic-active both; attacker striking arm winds to
  stiff-authored at extension (arm/shoulder/spine 0.9–1.0, wrist
  lower so the arm reads as a bar, not a board).
- Contact: defender neck/head chain drops first (impact driver),
  spine/hips follow into dynamic-active, legs may stay stiff a beat
  longer — that lag is the inside-out sell. Full-speed clean hit:
  defender → ragdoll through impact, behaviours on landing.
- Glancing/ducked: arm passes or clips; attacker momentum + arm
  stiffness carry them through, balance controller (dynamic-active)
  catches the stumble; defender dynamic-active stagger or clean duck
  under, counter window open (§5).

**RKO:**
- Jump/grab: attacker airborne dynamic-active (no balance, momentum
  real), grabbing arm stiffens around the head grip as it forms
  (grip driver); defender neck chain pulled from stiff brace into
  dynamic-active by the grip force.
- Drive down: attacker spine/hips stiff-authored for the fall line,
  body weight doing the work through the grip; defender spine →
  dynamic-active → ragdoll at mat impact, head/neck behaviour
  (protect/tuck) scaled by damage.
- Grip missed/poor: no weld (§3.3) — attacker ragdolls to their own
  back (bail behaviours), defender staggers dynamic-active; the
  failure is the physics, not a whiff clip.

### 3A.5 Source mapping: what each game teaches the spectrum

Read from actual decoded files/code where legitimately held/fetched
(FETCH_JOBS source-expansion jobs); observable behaviour + published
research where internals are not held. Nothing below claims unheld
internals.

| Source | Stiff end | Dynamic middle | Ragdoll end | What M-Endorphin takes |
|---|---|---|---|---|
| **WWE 2K** (held deep: 14,999 records, ~32k clips, `J_Opponent` alignment, decoded Havok ragdoll) | Paired moves: attacker/defender locked to mocap guides, exact alignment — the stiff-authored reference | Sells, staggers, reversal struggles inside/around paired staging | Ragdoll sells on big impacts; decoded body/joint-limit/motor data seeds parameters | The guide library itself + stiff-end targeting + ragdoll body numbers; stiffness slide is what we add on top of its canned staging |
| **GTA 5 / Euphoria** (not held; fetch jobs) | Locomotion/combat animation under motor control; braced, purposeful movement | Active behaviours: brace, stagger, protect, clutch, regain balance under force | Bail-out and knockout ragdoll, behaviours fading with consciousness | The behaviour layer under ragdoll + bail grammar + impact-driven state drops |
| **FiveM resources** (15 ranked, FIVEM_RESOURCES.md; owner's match code on game disk) | Paired/shared anims, attach-to-bone carries, hostage holds | Tackle-into-ragdoll handoffs, crouch/prone/crawl clipsets, `SetIkTarget` bone targeting | Knockout → ragdoll resources, ragdoll toggles/natives | Staging/sync/interrupt plumbing + native-level state handoff timings for the GTA/FiveM adapter |
| **UFC-class** (no EA UFC material held; UFC_LAYER.md) | Stiff transitions: clinch locks, position graph nodes held by contact + balance | Dynamic hit reactions, denial/reversal struggles, stamina/damage changing movement | Knockout falls, dead-weight ground states | Transition stiffness + denial windows + fatigue/damage ceilings on the spectrum; grapple advantage as stiffness advantage |
| **Human Fall Flat** (not held; fetch job) | Two-hand grip lock: arms/shoulders stiffen for climb/positioning | Soft-body give: body sags, swings and bends around grips; grip strength vs. load | Limp falls, peeled-off grips, tumble | Grab stiffness: grip-formed stiffening, load-based slip/tear, positioning through differential pull |
| **Gang Beasts** (not in held records; fetch job) | Brief purposeful drive: punches, headbutts, grip holds | Floppy active ragdoll as the default middle: bodies always negotiating | Knockout states: timed limp ragdoll, then stiffness ramps back on wake | The middle as a home state + grip strength + knockout/wake stiffness ramp timing |
| **MDickie / Wrestling Empire** (not in held records; fetch job — "maybe" per owner) | Simple physics grappling: holds and throws from contact + leverage | Loose-limbed struggle, bodies folding around holds | Ragdoll falls and sells with minimal authored staging | Proof that simple physics grappling reads as wrestling; low-stiffness grapple reference, checked against held material first |

### 3A.6 Tuning + test additions (extends §8)

- First knob for "too stiff / too floppy" is now named: the phase
  baseline + driver gains of this section, before raw muscle caps.
- **Stiffness proof test:** same spear, three labelled runs — stiff
  drive through contact, dynamic give on glancing hit, full ragdoll
  bail on miss/knockout — state labels on screen driven by the actual
  per-body `s` values (not hand-typed captions), checked by eye.
- A state change with no logged driver (impact/grip/fatigue/input/
  phase) is a bug, same class as jitter (§8.1).
- Percentages for the stiffness system move only on that video proof,
  denominators stated.
