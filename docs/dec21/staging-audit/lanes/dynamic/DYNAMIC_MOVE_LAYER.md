# Dynamic Move Layer — M-Endorphin

Date: 2026-12-15
Lane: G (design only; no code in this lane)
Repo home when landed: `mhvnsnt/M-Endorphin`

## 0. What this is, in plain words

A normal game move is a canned animation: press the button, the same
recorded motion plays start to finish, the two characters are locked
together, and nothing can change it in the middle. It looks identical
every time because it *is* identical every time.

The Dynamic Move Layer does the opposite. It takes the real retail move
animation — from WWE 2K, from GTA / FiveM combat, from every move bank
we already hold decoded — and uses it as a **guide**, not a recording.
The guide says: where the hands should aim, where contact should
happen, how the two bodies should line up, when the lift peaks, when
impact lands. A live physics body with muscles then *tries* to follow
that guide in real time. Contact, momentum, weight, the ropes, the
mat, the other player's steering, a counter, a stumble — all of that
pushes back against the guide. The move can bend, slow, stop, break,
reverse, or turn into a different move at any point. The same move
done five times looks five different ways. Done on purpose the exact
same way, it still comes out alive, because physics never repeats
exactly.

That is the whole idea: **exact retail targeting, real physics on
top, never canned.**

Benchmark, stated honestly: the feel target is the physics/animation
class of GTA 6 / UFC 6 level games. That is a quality benchmark only.
We do not hold those games' internals and never claim we do. What we
build from is material we actually hold or can pull: decoded retail
files, the four GitHub Endorphin-like projects (OpenDMS, ReEndorphin,
PhySim, PhoriaSandbox), and the known public behaviour of Euphoria-style
systems (a simulated body, muscles, and a motor-control layer reacting
to forces instead of playing a clip).

M-Endorphin is a mod Chimera: built **on top of** the actual
retail/commercial systems and decoded files — GTA/Euphoria behaviours
and bail, WWE 2K move mechanics, Human Fall Flat grabbing — combined
with the four GitHub projects into one stronger system. It is not a
from-scratch rebuild that studies those games and copies the idea.
The retail material is the base; the dynamic layer is what we add on
top of it.

---

## 1. The core split: guide vs. body

Every dynamic move has two halves that never merge:

1. **The guide** (data, extracted from the real animation). A timed
   set of targets: joint angles, hand/foot positions, contact points,
   root (hip) path, alignment between the two actors, and the windows
   where things are allowed to change. The guide has no physics. It
   cannot collide. It is intent.
2. **The body** (live simulation). One physics body per actor: rigid
   segments for bones, joints with real anatomical limits, a mass for
   every segment, and a muscle at every joint. The body collides with
   the mat, ropes, apron, weapons, other bodies, everything.

Each physics step (fixed timestep, e.g. 120 Hz simulation under a
60 Hz render), every muscle compares where its joint *is* with where
the guide says it *should be right now*, and pulls toward the guide
with a limited force. If nothing resists, the body tracks the guide
closely and the move reads exactly like the retail move — same
targeting, same shape, same timing. If something resists — the
defender plants their feet, a third wrestler shoves the attacker, the
lift is too heavy, the ropes are in the way — the body falls behind
the guide, deforms around the resistance, and the move becomes
something new. When resistance ends, muscles pull the body back
toward the guide if the move is still alive, or toward balance /
recovery if it is not.

This is the same family of technique as an "active ragdoll": a
ragdoll whose joints are powered toward a target pose instead of
going limp. Euphoria's Dynamic Motion Synthesis is the commercial
reference point: simulate body, muscles, and motor control, react to
forces, synthesise the motion live so the same scene plays out
differently every time. We apply that principle to *paired move
animation*, which is the part retail wrestling games lock down hardest.

### Why the guide must come from the real animation

Hand-authored targets guess at what a move looks like. The retail
clip already knows: the exact hand placement on the neck for a
chokeslam, the exact hip height at the top of a suplex, the exact
frame the defender's feet leave the mat, the exact spacing that keeps
two bodies from clipping. Extracting targets from the real clip keeps
that knowledge. Physics adds life on top of correct targeting instead
of replacing correct targeting with flailing. That distinction is the
difference between "dynamic" and "broken."

---

## 2. Guide data schema (per move)

One guide file per move. Plain JSON (or a packed binary with the same
fields for shipping). Every field below is extracted from, or
annotated against, real animation data. Names are file-given names
only: if the source file names a clip, the guide carries that name;
unknown motions stay unknown, identified by hash / motion id, with an
extra plain label added only after someone has actually watched the
motion. Never invent a name.

```jsonc
{
  "move_id": "hash-or-file-given-id",
  "source": {
    "game": "WWE 2K26 | GTA V/FiveM | other held source",
    "clip_attacker": "file-given clip name or hash",
    "clip_defender": "file-given clip name or hash, or null (solo move)",
    "table_ref": "CAMMoveData-style row id / FiveM anim dict + clip",
    "source_files": ["paths/hashes of the decoded files this came from"],
    "extraction": "tool + version + date, so it can be re-extracted"
  },
  "actors": ["attacker", "defender"],          // 1, 2, or more
  "duration_s": 2.40,                           // guide length at speed 1.0
  "loop": false,

  "phases": [                                   // see section 5
    { "name": "approach",  "t0": 0.00, "t1": 0.35 },
    { "name": "contact",   "t0": 0.35, "t1": 0.60 },
    { "name": "lift",      "t0": 0.60, "t1": 1.30 },
    { "name": "peak",      "t0": 1.30, "t1": 1.55 },
    { "name": "impact",    "t0": 1.55, "t1": 1.80 },
    { "name": "recovery",  "t0": 1.80, "t1": 2.40 }
  ],

  "alignment": {
    // Where the defender must be relative to the attacker for the
    // move to start clean, taken from the paired clips' root offsets.
    "relative_pos": [0.0, 0.0, 0.55],           // metres, attacker space
    "relative_yaw_deg": 0,
    "tolerance_pos_m": 0.35,                    // outside this: reach/step-in
    "tolerance_yaw_deg": 45,                    // outside this: turn or fail
    "facing": "front | back | side | ground | airborne"
  },

  "root_motion": {
    // Hip path for each actor, sampled from the clip. The guide
    // root is a target the physics root is pulled toward, never a
    // teleport.
    "attacker": [ { "t": 0.0, "pos": [0,0,0.98], "yaw": 0 }, "..." ],
    "defender": [ { "t": 0.0, "pos": [0,0.55,0.98], "yaw": 180 }, "..." ]
  },

  "ik_targets": {
    // IK = inverse kinematics: "put this hand/foot here", and the
    // limb bends to reach it. Curves sampled from the real clip,
    // in the actor's own space unless "space" says otherwise.
    "attacker": {
      "hand_r": { "space": "defender_body", "anchor": "neck_front",
                  "curve": [ { "t": 0.35, "pos": [0,0,0], "grip": 0.0 },
                             { "t": 0.60, "pos": [0,0,0], "grip": 1.0 } ] },
      "hand_l": { "...": "..." },
      "foot_l": { "space": "world", "curve": ["..."] },
      "foot_r": { "space": "world", "curve": ["..."] },
      "head_look": { "target": "defender_head", "curve": ["..."] }
    },
    "defender": { "hand_l": {}, "hand_r": {}, "foot_l": {}, "foot_r": {} }
  },

  "joint_targets": {
    // Full target pose per sample, so joints without an IK target
    // (spine, shoulders, elbows) still follow the retail shape.
    "sample_rate_hz": 30,
    "attacker": [ { "t": 0.0, "rotations": { "spine": [x,y,z,w], "...": [] } } ],
    "defender": [ { "t": 0.0, "rotations": { "...": "..." } } ]
  },

  "contacts": [
    // The grips and contact points that make the move a move.
    { "id": "grip_neck", "phase_on": "contact", "phase_off": "impact",
      "a": { "actor": "attacker", "part": "hand_r" },
      "b": { "actor": "defender", "part": "neck" },
      "type": "grip",                 // grip | push | hook | carry | pin
      "max_force_n": 900,             // grip breaks above this pull
      "breakable": true }
  ],

  "timing_windows": [
    // Moments the game logic listens to. Times are guide times;
    // physics can shift when (or whether) each one fires.
    { "name": "grab_lands",   "t": 0.60, "kind": "contact" },
    { "name": "counter_open", "t0": 0.60, "t1": 1.10, "kind": "counter" },
    { "name": "feet_off_mat", "t": 0.85, "kind": "state" },
    { "name": "impact",       "t": 1.62, "kind": "impact" },
    { "name": "release",      "t": 1.80, "kind": "contact_off" }
  ],

  "strength_profile": {
    // How hard the muscles fight for the guide, per phase.
    // 1.0 = full effort. Low = loose/selling. See section 3.
    "attacker": { "approach": 0.8, "contact": 1.0, "lift": 1.0,
                  "peak": 0.9, "impact": 0.7, "recovery": 0.6 },
    "defender": { "approach": 0.7, "contact": 0.5, "lift": 0.35,
                  "peak": 0.3, "impact": 0.25, "recovery": 0.5 },
    "per_joint_scale": { "spine": 1.2, "neck": 0.7, "wrist_r": 0.6 }
  },

  "variation": { "...": "see section 4" },
  "interrupts": [ "..." ],                      // see section 5
  "exit_states": ["standing", "grounded_face_up", "grounded_face_down",
                  "staggered", "ropes", "apron", "outside"]
}
```

Rules for the schema:

- **Sampled, not keyframed by hand.** Root motion, joint targets, and
  IK curves are sampled from the decoded clip at a fixed rate
  (30 Hz is plenty; the guide interpolates smoothly between samples).
  Hand annotation is only for phase boundaries, contact identity,
  windows, and strength — the meaning, not the motion.
- **Body-relative anchors.** A hand target that grips the defender is
  stored relative to the defender's body part, not in world space.
  That is what lets the grip stay correct when the defender is taller,
  heavier, off-balance, or being carried at an angle the clip never
  showed. World-space targets are only for feet planting on the mat
  and for fixed props.
- **Both actors, always.** A paired move guides the defender too.
  The defender's guide is the "sell": how a body being lifted, turned,
  and dropped tries to move. Defender strength is usually low during
  lift/peak (they are being moved) and rises in recovery (they get
  themselves up). A defender who fights raises their own strength —
  that is a counter, handled in section 5.
- **The guide clock is not wall-clock.** Guide time advances at a
  rate the physics can influence (section 3.4). If the lift stalls
  under load, guide time slows with it instead of marching on and
  tearing the bodies apart.

---

## 3. How the physics body follows the guide

### 3.1 Muscle model (per joint)

Each joint has a muscle: a spring-and-damper pull toward the guide's
target angle, with a hard force cap. In plain terms:

- **Stiffness** — how hard the joint pulls toward the target the
  further it is pushed away. High stiffness = tracks the guide
  tightly, resists shoves. Low = loose, floppy, sells hard.
- **Damping** — resistance to fast movement, so joints settle instead
  of oscillating like rubber.
- **Max torque** (turning force cap) — the muscle's real strength.
  Past the cap, the joint loses, no matter how far off target it is.
  This cap is what makes weight real: a lift that needs more force
  than the attacker's back and legs can produce simply does not
  complete, or completes slowly and ugly.
- **Fatigue scaling** — caps and stiffness scale down as the actor's
  stamina drains, and recover during rest. A fresh wrestler hits the
  guide crisply; a blown-up one labours, and the same move late in a
  match visibly costs more.

Torque is computed the standard way for powered ragdolls
(proportional-derivative control: pull proportional to angle error,
minus damping proportional to joint speed, clamped to the cap).
Joint limits are anatomical: knees and elbows hinge one way, neck
twist is capped, shoulders/hips are ball joints with swing/twist
limits. Limits come from the skeleton definition, shared by every
move — never per-move hacks, and never by stripping a model's bones:
the model's own skeleton stays intact, and a standard physics skeleton
is mapped alongside it for simulation and retargeting.

### 3.2 Root and balance

The hip (root) is pulled toward the guide root path with its own
limited force, and a balance controller works to keep the body's
centre of mass over its feet when the phase calls for standing.
Balance strength follows the phase: strong in approach/recovery,
weak or off while airborne, carried, or selling a big impact.
Feet plant through IK targets plus ground friction; a planted foot
that gets dragged past its friction limit slips — which is how a
defender being hauled toward the ropes leaves scuffing, stumbling
steps instead of gliding.

### 3.3 Contacts and grips

When a contact window opens, the layer tries to form the contact for
real: is the attacker's hand actually at the defender's neck (within
a small tolerance), or did physics put it on the shoulder, the jaw,
thin air? The result is graded, not binary:

- **Clean grip** — hand on target: full grip force, move proceeds as
  guided.
- **Poor grip** — hand near but off target: grip forms where the hand
  actually is, with lower max force. The lift is shakier, the
  defender can slip out, the throw angle drifts.
- **Missed grip** — hand nowhere near: no contact forms. The move
  whiffs or degrades into a shove/clinch, per the move's interrupt
  table. No teleporting hands onto targets. Ever.

A formed grip is a physical constraint with a force limit, not a
weld. Pull harder than the limit — defender thrashes, attacker is
shoved, weight is too much — and the grip tears loose at the real
point of failure. Carry contacts (fireman's carry, shoulder carry)
support the defender's weight through the attacker's body, so the
attacker's legs and back feel the load through the muscle caps.

This is where Human Fall Flat-style grabbing feeds in: hands that
genuinely grab what they touch, hold with limited force, and can be
peeled off. HFF proves players read and love real grabbing; we put
that grab quality on retail-targeted hands.

### 3.4 Guide clock, momentum, and steering

- **Guide time bends.** The guide advances at speed 1.0 when the
  bodies track it well. Tracking error (how far the bodies are from
  the guide) slows the clock, down to a floor (e.g. 0.25x) under
  heavy load, and lets it catch up (up to ~1.3x) when free. A stalled
  lift looks stalled because it *is* stalled; the guide waits instead
  of ripping ahead. If tracking error stays extreme past a timeout,
  the move is declared broken and exits through its interrupt table
  (drop, collapse, slip-out) rather than fighting forever.
- **Momentum is real.** Entry speed carries in. A running clothesline
  hits with the attacker's actual velocity; a defender running into a
  lift adds their momentum to the throw; a spear that meets a planted,
  braced defender stops dead and both bodies pay for it. Impact
  damage/ sell intensity reads the real closing speed and mass, not a
  canned number.
- **Player steering bends the guide.** During approach, contact, and
  carry phases, the attacker's stick input rotates and shifts the
  guide's root path within limits (aim the throw toward the ropes,
  walk the carry toward the corner, turn a suplex into a throw over
  the top rope). The defender's stick does the same against the guide:
  shift weight, reach for the ropes, crawl toward a tag. Steering
  moves targets; muscles and contacts decide how much of that intent
  the bodies can actually achieve.

### 3.5 What "following" looks like when it works

Clean case: bodies track within a few centimetres / a few degrees of
the guide, move reads as the retail move, but with living detail —
weight shift, grip adjustment, breathing-scale sway, feet that plant
where the mat actually is. Dirty case: everything in sections 4–5.
Both cases are the system working. The only failure mode is the body
ignoring the guide (flail) or the guide ignoring the body (canned
playback with physics decoration). Tuning (section 8) exists to keep
us between those two cliffs.

---

## 4. Variation: why repeats differ

Variation is not random noise sprinkled on a clip. It is the physics
result of different inputs. The parameters below are measured at move
start and during the move; each one bends the outcome through the
muscles, contacts, and clock. No parameter teleports anything.

| Parameter | Measured from | Effect on the move |
|---|---|---|
| Entry speed | Attacker velocity at contact | Faster entry = harder impact, deeper carry-through, more overshoot on throws; slow entry = muscled, grinding version |
| Entry angle | Attacker facing vs. defender facing at contact | Off-angle contact = off-centre grip, twisted lift, defender lands rotated, possible slip-out |
| Grab quality | Hand distance from anchor when grip forms | Clean / poor / missed grip (3.3): force limit, shake, break chance |
| Weight difference | Defender mass vs. attacker strength caps | Heavy defender: slower lift, guide clock drags, attacker knees/back bend, may fail or convert to a drop; light defender: snappier, higher peak |
| Strength / stats | Per-actor muscle caps | Same move, different wrestler: powerhouse version vs. technician version, automatically |
| Fatigue | Stamina at move start, drains during | Lower caps and stiffness: laboured lift, sloppy peak, slower recovery, grip tears easier |
| Defender sell state | Defender health/stun, prior damage | Fresh defender braces and fights (higher defender strength); rocked defender goes loose (low strength), ragdolls through impact, slower get-up |
| Surface | Mat / apron / floor / ramp / table / weapons | Friction and give: apron edge catches feet, floor impact is harder and deader, table breaks and eats the fall |
| Ropes & environment | Rope contact during any phase | Ropes stretch and push back, can save a falling defender, tangle a carry, rebound a throw into a different landing |
| Position in ring | Distance to ropes/corner/steps | Steering room, rope-break chances, corner converts (buckle impact instead of mat impact) |
| Third parties | Any other body touching either actor | Shoves, saves, double-teams, a referee in the way — all just forces; the move absorbs or breaks accordingly |
| Timing of inputs | When counter/steer buttons land | Early vs. late counter produces different escapes (section 5) |

Two rules keep variation honest:

1. **Same inputs, near-same move.** If a player deliberately sets up
   the identical situation, the move should come out recognisably the
   same — just alive in the details. Variation comes from the
   situation, not from a dice roll. (Tiny per-joint muscle noise,
   breathing-scale, is allowed for life; it must never change the
   outcome of the move.)
2. **Variation must read.** A difference nobody can see on video is
   not variation. Section 8's test is visual: five repeats, visibly
   different, all still clearly the same move.

---

## 5. Interrupt, stop, change: windows per phase

Every move declares, per phase, what can interrupt it and what the
interrupt produces. Interrupts are physical events first (a force, a
broken grip, a counter input raising defender strength) and state
changes second. Nothing snaps to a canned "counter animation": a
counter is the defender's muscles suddenly fighting for a *different*
guide (the counter move's guide, or a balance/escape guide), and
physics decides who wins.

| Phase | What can happen | What it produces |
|---|---|---|
| **Approach** | Defender steps aside / ducks; attacker steered off line; third party blocks | Whiff past the defender (momentum carries attacker into ropes/corner), glancing contact, or re-aimed approach; no lock-on teleport |
| **Contact / grab** | Defender shoves off, breaks grip early, counters into own grip; attacker grip misses | Clinch struggle (both gripping, neither in control), shove-off stagger, role reversal into defender's move guide, or clean move start |
| **Lift / carry** | Defender thrashes (strength spike), shifts weight (steer), grabs ropes; attacker fatigues or is shoved; weight too much | Stalled lift, set-down, slip-out behind (defender lands on feet — classic counter position), drop to mat, carry walked to a new spot, collapse under load |
| **Peak** | Defender twists mid-air, attacker loses grip at top, ropes/platform involved | Rotated landing, defender lands on feet, both crash, throw converts to toss-out (over ropes, off apron) |
| **Impact** | Surface gives/breaks, defender tucks/rolls (sell state), attacker follows through or bails | Roll-through to standing, dead-weight splat, table break, attacker momentum carries them past/over, pin position if bodies settle that way |
| **Recovery** | Either actor gets up fast/slow, rolls away, grabs ropes, opponent follows up | Scramble: get-up race is physical (muscles vs. fatigue vs. damage), follow-up move can start from wherever bodies actually are |

Counter windows: each move's timing windows declare when a counter
input is live (usually contact through lift, sometimes peak). A
counter input does three things, in order: (1) defender strength
profile spikes toward the counter guide, (2) defender grips that the
counter needs try to form for real, (3) attacker grip force limits
are tested by the resulting forces. If the defender is fresh and the
grip was poor, the counter wins and the move reverses. If the
defender is rocked and the grip is clean, the counter is a weak
struggle inside a move that completes anyway — and looks like exactly
that. Timing matters because leverage matters: countering at first
contact (feet planted, low load) is physically easier than countering
at peak (airborne, full load), so early/late counters differ without
any scripted branches.

Stopping: a move can also simply be stopped — attacker releases
(player choice or grip failure), defender dead-weights, a referee /
rope break forces release. Release is physical: grips open, bodies
keep their momentum, balance controllers catch them or don't.

---

## 6. What feeds the layer

### 6.1 WWE 2K move bank (the main guide library)

The held 2K material — thousands of move animations with their move
tables (CAMMoveData-style data: move identity, category, position,
paired attacker/defender clips) — is the primary guide source.
Wrestling moves are exactly the paired, contact-heavy, lift-and-throw
material this layer exists for. 2K's own mechanics knowledge comes
with the data: which positions a move starts from (standing front,
back, ground, corner, ropes, carry), reversal categories, and move
families. We keep file-given names and ids; unknown clips stay
hash-identified until watched and labelled.

### 6.2 GTA / FiveM combat, movement, physics

GTA V / FiveM material feeds three things:

- **Combat guides:** melee strikes, takedowns, grapples, ground
  attacks. FiveM animation dictionaries organise clips by activity
  (e.g. melee dictionaries with streamed core/variation clips, takedown
  and victim clips paired by name); that organisation is a ready-made
  index for guide extraction, and the paired attacker/victim naming
  maps straight onto our attacker/defender schema.
- **Movement:** walk/run/sprint, strafing, turning, climbing,
  vaulting, swimming, vehicle entry/exit — guides for locomotion
  under physics, so a shove during a run stumbles the run instead of
  blending to a canned stumble.
- **Bail and behaviours:** the Euphoria-style behaviour set — brace
  for a fall, protect the head, clutch an injured limb, grab a
  railing, stagger to recover balance, bail out of a moving vehicle /
  mid-air bail. These become *behaviour guides*: standing orders the
  muscles follow when no move guide owns the body, and interrupt
  targets when a move breaks. A defender dropped from a lift does not
  ragdoll limp; the fall behaviour guide takes over — arms out, head
  tucked — with strength scaled by how rocked they are.

### 6.3 Euphoria behaviours (the reaction layer)

Euphoria's lesson, from public descriptions of Dynamic Motion
Synthesis: simulate body + muscles + motor control, sense the forces,
react — protect the head, roll with a punch, brace, regain balance —
so reactions are computed, not played, and differ every time. Our
behaviour set follows that model: balance, brace, head-protect,
limb-clutch, grab-for-support, get-up, roll-with-impact. Each
behaviour is a small guide (targets + strength profile) with trigger
conditions (falling, struck, staggered, grounded). Behaviours layer
under move guides: a move guide owns the joints it needs; behaviours
fill the rest (free arm windmilling during a carry, head turning
toward the mat during a fall).

### 6.4 Human Fall Flat grabs

HFF grabbing feeds the contact system (3.3): hands that grab what
they touch, hold with limited force, climb, hang, and get peeled off.
Applied here: grip quality, rope grabs during a fall, hanging from
the apron, clutching a weapon, a defender grabbing the attacker's
leg mid-lift. Grabbing is a physical capability of hands, not a
per-move script.

### 6.5 The four GitHub projects

OpenDMS, ReEndorphin, PhySim, PhoriaSandbox are the open building
blocks to combine with the retail material: authoring/export
(OpenDMS: BVH/GLB export, grab/tackle behaviours), physics character
control, behaviour editing, sandbox testing. Each gets inventoried
for what it actually does well; the best system for each job wins;
gaps are filled by the retail-data-driven layer in this document, not
by hand-waving. (Inventory and merge order live in their own lanes;
this doc only fixes how they plug into the dynamic layer — section 7.)

### 6.6 Held material first

Per the owner's standing direction: somewhere across all his games
and repos, part or a lot of this material should already be held,
decoded/decrypted/extracted. Pipeline order is always: (1) search
held repos/material, (2) pull what is missing from the
internet/modding communities, top-level decoded/extracted versions,
(3) extract guides. Never report a missing clip as a stopping point;
it is a fetch job with a named source.

---

## 7. Data pipeline and runtime adapters

### 7.1 Pipeline: decoded files → guide data

1. **Inventory.** List held animation material per game: clip files,
   move tables (CAMMoveData-style), FiveM anim dictionaries, paired
   attacker/defender relationships. Record file-given names, hashes,
   and what is unknown. Unknown stays unknown until watched.
2. **Decode/extract.** Anything still packed gets decoded/extracted/
   decrypted with top-level industry-standard tools, current versions.
   Output: plain clip data (joint rotations over time, root motion)
   plus table rows.
3. **Sample.** For each clip (or clip pair): sample joint rotations,
   root path, and hand/foot/head world positions at 30 Hz. Convert
   hand/foot targets that touch the other actor into body-relative
   anchors (nearest body part + offset). Detect likely contact spans
   automatically (hand stays within X cm of a defender body part for
   Y frames) and propose them; a human confirms contact identity.
4. **Annotate.** Phase boundaries, timing windows, strength profile,
   interrupt table, exit states. Start from per-category templates
   (strike, grapple, lift-throw, ground, aerial, carry, submission)
   so annotating move #500 is minutes, not hours. Templates carry
   sensible defaults; per-move edits only where the move differs.
5. **Validate.** Replay the guide on physics bodies in the sandbox
   with no interference: the result must read as the retail move
   (video check, section 8). Guides that cannot track cleanly get
   fixed at the data level (anchors, strength, clock limits), never
   by loosening physics until everything is soup.
6. **Land.** Guide files land in the M-Endorphin repo with source
   hashes and extraction provenance, verified, same session. Nothing
   sits in downloads/temp.

### 7.2 Runtime adapters (one core, many homes)

The core is engine-neutral: guide data + muscle model + contact
system + behaviour set, stepping at fixed timestep, reading actor
state (mass, strength, fatigue, sell state) and input (steer,
counter, release), outputting joint torques / target poses and move
events (grab landed, grip broke, impact with measured force, exit
state). Adapters translate that to each home:

| Home | Adapter job |
|---|---|
| **OpenDMS** | Authoring and export: build/tune behaviours and guides, export BVH/GLB for inspection and for engines that want baked proof; grab/tackle behaviours as reference implementation |
| **Godot (XXXSL)** | Physics bodies via Godot's rigid-body/joint system (or a bundled physics library if joint motors prove too weak — decide by test, not preference); guide player + muscle controller as a reusable node; per-girl mass/strength from her build |
| **Three.js (Bannon)** | Same core in JS/TS with the project's physics engine; guide data loaded as JSON; must hold 120 Hz sim for 2–4 actors on modest hardware — profile early |
| **GTA / FiveM mod** | Guides extracted from FiveM anim dicts drive physics peds where the mod environment allows; where native peds cannot be fully physics-driven, use the layer for targeting/contact logic and behaviour triggers on top of native animation, and state that limit plainly |
| **WWE mod** | Guide library from the 2K move bank; dynamic layer as the move system for mod builds that run our runtime; retail-game modding limits stated plainly where the retail engine cannot host live physics bodies |

Adapter rule: if a home cannot do real physics bodies, we say so and
ship the closest honest version (guide-driven targeting + behaviour
triggers), never a canned clip dressed up as dynamic.

---

## 8. Tuning and test criteria

### 8.1 Tuning knobs (in the order you reach for them)

1. **Strength profile per phase** — first knob for "too stiff / too
   loose." Defender lift strength is the single most sensitive number
   in the system.
2. **Muscle caps vs. mass** — decides whether weight feels real.
   Tune with the heaviest/lightest roster pair, not average bodies.
3. **Guide clock limits** — how much a stalled move slows; too tight
   tears bodies apart, too loose makes moves mushy and long.
4. **Grip force limits and tolerance** — clean vs. poor vs. missed
   thresholds; decides how often moves degrade.
5. **Balance strength** — stumble vs. statue. Tune on shoves and
   rope rebounds before tuning inside moves.
6. **Damping** — last knob; fixes oscillation/jitter without changing
   feel. Jitter is a bug, never a style.

### 8.2 Proof standard (video, always)

Movement/physics proof is video, never still frames. Every claim
below is shown, checked by eye before sending, with the move named
and the conditions stated on the record.

**The five-repeat test (core acceptance test).** Same move, five
times, deliberately varied conditions (entry speed, angle, fatigue,
weight pairing, near ropes): all five visibly different, all five
clearly the same move, none broken (no clipping through bodies/mat,
no floating, no grip teleports, feet grounded where they should be).

**Interrupt test.** One run interrupted mid-lift by a third-party
shove; one run countered at contact; one run countered late at peak.
Each must produce its section-5 outcome physically, with no snap to
a canned clip.

**Clean-tracking test.** One run, no interference, fresh actors,
centre ring: must read as the retail move — same targeting, same
shape — proving the guide extraction is exact.

**Weight test.** Same lift, lightest vs. heaviest defender: visible
difference in speed, bend, and effort; heaviest may fail or convert,
and that failure must look like effort, not a glitch.

**Repeatability test.** Same setup twice on purpose: near-identical
outcome, alive in detail. Proves variation is situational, not dice.

A move category is "dynamic" only when its test set passes on video.
Percentages move only on that proof.

---

## 9. Implementation order

1. **Skeleton + muscle core.** Standard physics skeleton mapped
   alongside model skeletons (never stripping model bones), joint
   limits, muscle model, balance controller. Proof: body stands,
   walks a guide, recovers from a shove, braces a fall — video.
2. **Guide format + extractor.** Schema above; sampler for held
   clips; one category template (lift-throw). Proof: one 2K move
   extracted end-to-end, clean-tracking test passes.
3. **Contacts/grips.** Grip grading, force limits, breakage, carry
   load. Proof: poor-grip and missed-grip runs degrade honestly.
4. **Guide clock + steering.** Tracking-error clock, attacker/defender
   steering. Proof: stalled lift, carry walked to the corner, throw
   aimed at the ropes.
5. **Interrupts + counters.** Phase tables, counter strength spike,
   reversal into counter guide. Proof: interrupt test set.
6. **Behaviours.** Balance, brace, head-protect, clutch, grab-support,
   get-up, bail. Proof: dropped defender protects head and scrambles
   up; mid-air bail.
7. **Variation wiring.** Fatigue, sell state, surface, ropes as live
   inputs. Proof: five-repeat test.
8. **Bulk guide extraction.** Move bank by category, templates
   first, validation per category. GTA/FiveM combat + movement
   guides in parallel where held material allows.
9. **Adapters.** Godot (XXXSL) and Three.js (Bannon) first (our own
   games, full physics control), OpenDMS authoring/export alongside,
   GTA/FiveM and WWE mod adapters with their limits stated plainly.
10. **Tuning pass per category** against section 8, video proof per
    category, percentages only on proof.

Each step lands in the repo the session it finishes, with its proof
video and a plain-language note of what works, what does not, and
what is next — ranked, with reasons.

---

## 10. Non-negotiables

- Retail animation is the guide; physics is the body. Never canned
  playback with physics decoration; never guide-free flailing.
- Exact IK targeting and contact points come from the real clip
  data. No guessed targeting where held data exists; missing data is
  a fetch job, not an excuse.
- File-given names only. Unknown motions stay hash-identified until
  watched and labelled.
- No hand teleports, no body teleports, no grip welds. If it did not
  physically happen, it did not happen.
- Model skeletons are never stripped; the physics skeleton maps
  alongside.
- GTA 6 / UFC 6 class is a feel benchmark only. Their internals are
  not known or held, and are never claimed.
- Proof is video, checked by eye, conditions stated. Percentages
  move only on proof.
