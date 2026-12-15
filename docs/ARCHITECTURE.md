# M-Endorphin Architecture

How the actual retail/commercial systems and the four GitHub Endorphin-like projects combine into one mod Chimera system, what each part contributes, which vendored project each retail system plugs into, the wiring step for each, and how games consume the result. Plain language first, concrete detail throughout. Terms are explained where they first appear.

**Owner correction (Dec 15, 2026, 10:10 CST), applied throughout:** this is a mod project built on top of the actual decoded retail/commercial files, combining full retail/commercial systems with the four GitHub projects — not a from-scratch rebuild, not study-only. Verbatim text is in [../VISION.md](../VISION.md) and [../AGENT_COMMS.md](../AGENT_COMMS.md).

## The combination map

| Retail/commercial system | What it contributes | Plugs into | Adapter / wiring step |
|---|---|---|---|
| **GTA / Euphoria behaviour sets** (decoded behaviour, balance, brace, stagger, get-up and reaction data) | The behaviour vocabulary: how a body protects itself, stumbles, recovers, sells force | PhoriaSandbox (Delirium active-ragdoll runtime) first; OpenDMS studio for authoring/tuning the same behaviours | Convert decoded behaviour parameters into the shared behaviour model (states/triggers/sells below); drive PhoriaSandbox muscular keys/pose keys from them; prove each behaviour on video against the retail reference |
| **GTA bail-out / ragdoll** (run-jump-tap-B bail, tumbling, landing) | The bail grammar and momentum inheritance the whole move system starts from | PhoriaSandbox runtime + PhySim grabbing; OpenDMS for bail-scene authoring and BVH/GLB bake | Wire bail state, spin input and landing resolution (MOVE_CREATION_SYSTEM 1.2/1.8) onto the Euphoria-style active ragdoll; GTA mod adapter consumes it back in the host game |
| **WWE 2K engine / mechanics / move systems** (decoded move staging, grapple states, sell timing, ring/rope/apron interaction, move categories) | How moves are staged so they read, grapple/positioning states, what the audience recognises as each named move | OpenDMS studio (recipe authoring, export) + Godot runtime (PhySim/Phoria) for live execution; Bannon/Top Rope adapter | Map decoded 2K move staging/grapple data onto move recipes (entry state, grips, constraints, release, impact); recipes execute live in Godot/browser and bake to BVH/GLB for clip slots |
| **Human Fall Flat grabbing / positioning** (two-hand grip, climb/pull/push through grips) | The control scheme: each hand grips, positioning through differential pull | PhySim runtime grabbing first; PhoriaSandbox bodies as the grabbed system; OpenDMS grip authoring | Wire grip points, hold strength and slip (MOVE_CREATION_SYSTEM 1.4) onto PhySim's runtime grab/throw and Phoria bodies; two-hand positioning drives lifts/throws |
| **Endorphin itself** (Learning Edition 2.7.1 running via ReEndorphin) | The original DMS tool behaviour: behaviour layering on a timeline, scene setup, character editing | ReEndorphin (vendored) as the running tool; OpenDMS as the export-capable studio beside it | Run real Endorphin scenes through ReEndorphin; recreate/extend the same setups in OpenDMS where export is needed; keep behaviour parameters consistent across both |

### Source order

1. **Owner's held material first.** See HELD_MATERIAL below; inventory lane E lands `docs/HELD_MATERIAL_INVENTORY.md`. Check held repos/drives before fetching.
2. **Decoded modding-community material and top decoders, as fetch jobs with named sources** — for example: ProWrestlingMods and Smacktalks WWE 2K modding material/tools (CakeView and current 2K decoders/extractors), GTA modding sources (GTA5-Mods, OpenIV/CodeWalker-style decoded data, FiveM resources), Human Fall Flat workshop/mod material. Each fetch job names its source, pulls the top-level decoded/extracted version, lands it organised in the repo with manifest/hash, and wires it into the combination — never a note that something is missing.

### HELD_MATERIAL

Placeholder — inventory lane E running separately. Summary of `docs/HELD_MATERIAL_INVENTORY.md` goes here when it lands: held GTA/Euphoria, WWE 2K and Human Fall Flat material, location, format/state, and which row of the combination map each piece feeds.

## The four parts, honestly assessed

### OpenDMS (renderJAB/OpenDMS, MIT) — the studio

A real-time, browser-native Dynamic Motion Synthesis studio: Three.js for rendering, WebAssembly for physics. Its defining strength is **four switchable physics engines** — Rapier 3D (Rust, continuous collision detection, joint motors), NVIDIA PhysX 5 (articulation links, the AAA/VFX standard), Jolt (high-throughput, multithreaded), and DeepMind MuJoCo (contact-rich, exact joint torques, the biomechanics standard). The same stunt scene can be run under different solvers and compared. It has timeline authoring in the style of a digital content creation (DCC) tool, and a production export pipeline: **1:1 metre-calibrated BVH** (hierarchical 19-bone humanoid motion, true world scale, no 100x import surprises in Blender/Maya/Unreal) and **skinned-armature GLB** (a real editable skeleton with glTF skin data, not disconnected boxes).

Weakness for our purposes: it is a browser studio, not a game runtime. It authors and exports; it does not live inside XXXSL's Godot matches.

### PhySim (DbrittoRicky/PhySim, GPL-3.0) — the Godot sandbox/editor

A Godot 4.x physics simulation environment inspired by Endorphin, focused on **interactive runtime editing**: grab and move rigid bodies directly in 3D at runtime with flick/throw velocity, edit physics properties of primitives live, ragdolls with **per-bone runtime control**, spawnable fluid volumes (density, buoyancy, drag), and ONNX machine-learning model inference inside Godot via a GDExtension. Its stated long-term goal is AI-assisted optimisation of simulation cost. Procedural animation and soft bodies are planned, not present — we do not claim them.

Weakness: it is a sandbox, not a behaviour engine. It can grab a body and edit a bone; it does not yet decide how a body balances, protects itself, or sells a hit.

### PhoriaSandbox (lucsss86/PhoriaSandbox, GPL-3.0) — the active ragdoll

A lightweight Godot 4 sandbox for PC and Android powered by **Open Delirium++**, a modified native Delirium SDK reconstructing Euphoria-style Dynamic Motion Synthesis. The key ideas it already implements: **active ragdolls** (bodies that try to hold poses and recover, not limp puppets), an **Animator** workflow — make a pose, add a key, let physics take over; add a **muscular key** and the body tries to reach it while gravity and contact still apply — **pose keys and "Physics Here" intervals** on a timeline, and **recorded physics playback** where edits keep earlier recorded frames and re-simulate only the affected suffix. It states plainly that it is not the original proprietary Euphoria source and does not claim perfect GTA IV/RDR2 parity.

Weakness: a sandbox game, mobile-conscious, active development; not yet a wrestling move system, and its native extension means build/platform care is needed.

### ReEndorphin (endorphinwres/ReEndorphin, MIT) — the real Endorphin, running

A drop-in 32-bit Vulkan viewport renderer and in-memory performance patch (`opengl32.dll`) for the real **NaturalMotion Endorphin Learning Edition 2.7.1 (build 7332)** on modern Windows. It leaves `endorphin.exe` untouched on disk, skips the dead 2007 update check that froze startup for ~20 seconds, and never touches licensing or registration checks. Installing or uninstalling is copying or deleting files next to the executable.

With ReEndorphin, the **real Endorphin runs** on modern Windows: behaviour layering on a timeline, scene setup, character editing, forces, constraints and behaviour events in the actual tool. That running system is part of the combination — scenes and behaviour setups from real Endorphin sit alongside OpenDMS (which adds the export pipeline the Learning Edition lacks) so the combined studio covers both.

## Spine recommendation

**OpenDMS is the authoring/export spine. PhySim + PhoriaSandbox are the Godot runtime. ReEndorphin runs the real Endorphin in the combination. The retail/commercial systems plug into those per the combination map, joined by the shared behaviour model.**

Reasoning, point by point:

1. **Authoring needs a studio, and only OpenDMS is one.** Move recipes (see MOVE_CREATION_SYSTEM.md) are tuned by watching bodies collide, adjusting grip strength, stiffness and timing, and re-running. A browser studio with timeline authoring, four solvers to cross-check against, and one-click BVH/GLB export is the fastest tuning loop we have, and it runs anywhere with no install. Bannon already lives in Three.js, so the studio and that game share a rendering and skeleton vocabulary.
2. **XXXSL needs the simulation inside Godot, and only PhySim/Phoria are Godot.** A browser studio cannot simulate a league match. PhoriaSandbox brings the active-ragdoll behaviour model (muscular keys, pose keys, physics intervals, recorded playback); PhySim brings runtime grabbing, per-bone editing and in-engine authoring tooling. Together they are the in-game half: bodies that balance, grab, react and can be edited live while the game runs.
3. **Neither half alone covers both games.** OpenDMS-only leaves XXXSL exporting clips for everything (back to canned animation, the thing the owner ordered us past). Godot-only leaves Bannon/Top Rope with no authoring studio and no export pipeline, and loses the four-solver cross-check that keeps our physics honest. The spine is therefore deliberately two-headed, joined by a shared behaviour model (below) so a recipe authored in the studio means the same thing in the Godot runtime.
4. **ReEndorphin + real Endorphin is the behaviour ground truth in the combination**, paired with OpenDMS for export. The Learning Edition cannot export motion files, which is exactly why OpenDMS is the export spine beside it — the combination covers what each part lacks.
5. **Solver choice stays open where it matters.** In the studio, Rapier is the default authoring solver (fast, joint motors, continuous collision detection for fast limbs), Jolt is the cross-check and the likely browser-runtime solver, MuJoCo is the biomechanics reference when a joint torque question needs a precise answer, PhysX is the articulation comparison. In Godot, the runtime uses Godot's physics with Jolt where available (the direction Godot 4 has standardised on), consistent with PhySim/PhoriaSandbox being Godot 4 projects. Recipes are defined in solver-neutral terms (masses, limits, stiffness, grip forces) so a recipe is portable; exact solver quirks are tuned per backend and recorded.

## The shared behaviour model

This is the combination layer — the part that makes the retail systems and the four projects one system. Its states, triggers and sells are populated from the decoded GTA/Euphoria behaviour data, WWE 2K move staging, and Human Fall Flat grabbing, per the combination map above. A **behaviour** is a small, named, reusable rule that drives a simulated body: it reads the body's state, and applies joint-motor targets, forces, grips or state changes. Behaviours layer and blend by priority, the way Endorphin's adaptive behaviours did, but defined once in solver-neutral data so the studio, the Godot runtime and the adapters all interpret them identically.

### Body representation

- A humanoid is a tree of rigid bodies (pelvis, torso segments, head, upper/lower arms, hands, upper/lower legs, feet) joined by joints with anatomical angular limits. Mass is distributed anatomically (hips heaviest, hands lightest); total mass and proportions are per-character parameters, so weight classes are physical.
- Each joint has a **motor**: it can be limp (no torque), hold a pose (spring toward a target angle with a stiffness and damping), or drive toward a target with limited strength. "Muscle" in this document always means that motor. Stiffness is the difference between a braced wrestler and a ragdoll, and it is a tuning knob per joint, per behaviour.
- The visual mesh is skinned to the simulated skeleton. The simulation is the truth; the mesh follows. (The inverse — mesh animation with physics decoration — is the canned-clip world we are leaving.)

### States

Every character is always in exactly one primary state, which sets which behaviours are active:

| State | Meaning | Typical behaviours |
|---|---|---|
| `LOCOMOTION` | Grounded, controlled: idle, walk, run, sprint, turn | Balance, foot placement, lean into acceleration, arm swing |
| `AIRBORNE_CONTROLLED` | Jumped, not yet bailed: the player still steers | Air lean, limb positioning, landing preparation |
| `BAILED` | Tap-B bail: a real tumbling body with inherited momentum | Protective tuck/brace, grab attempts, orientation awareness |
| `GRABBING` | One or both hands gripped to a body or object | Grip hold, pull/push through the grip, positioning |
| `GRABBED` | Held by another body | Struggle, weight shift, escape attempts, sell of strain |
| `CARRIED` | Lifted off the ground by another body (shoulders, inverted, throat) | Struggle or limp sell, depending on damage/stamina |
| `IMPACT` | The short window where a major contact resolves | Impact sell, protective reactions, damage application |
| `DOWN` | On the mat/ground, recovering | Roll, clutch, breathing sell, get-up preparation |
| `GETTING_UP` | Transition back to locomotion | Push-up/kip-up/roll-to-feet behaviours by stamina |
| `STUNNED` | Standing but defenceless (the classic wobble) | Weak balance, arms loose, slow reactions |

State transitions are triggered by physics events (feet leave ground, grip made/broken, impact force over threshold, balance lost) and player input (jump, bail, grab, release) — never by a clip finishing, because there are no clips in the live system.

### Triggers

A **trigger** is a condition the system watches every simulation step: contact force above a threshold on a named body part, grip point within reach, relative speed between two bodies, height above ground, balance margin crossed, stamina/damage crossing a line. When a trigger fires it can start/stop a behaviour, change state, apply damage, or open a counter window. Move recipes are largely trigger definitions: "when the forearm contacts the neck above X relative speed, the opponent enters IMPACT with a head-snap sell" is the clothesline's trigger, stated as physics, not as a timeline marker.

### Grabs

A **grab** is a constraint between a hand and a grip point. Grip points are named locations on bodies and the world: wrist, forearm, neck/throat, head/hair, waistband, ankle, knee, shoulder, plus ropes, apron edge, table edge, ladder rung. Each grip point has a strength rating and allowed pull directions. A grab has:

- **Reach and approach**: the hand must physically arrive; a whiffed grab is a real whiff.
- **Hold strength vs load**: the constraint can bear force up to a limit set by grip strength, stamina and angle. Exceed it and the grip slips or breaks — this is how escapes and failed lifts happen honestly.
- **Two-hand positioning**: with both hands gripped (Human Fall Flat style), the player controls the held body's orientation through differential pull: lift one side, twist, drag. This is the core control scheme for lifts and throws.
- **Release**: deliberate (input), forced (strength exceeded, impact, damage), or timed by recipe. Release timing is a skill: let go of the RKO head-grab early and he stumbles; hold on and your falling weight drives his face down.

### Constraints (body-to-body contact)

Beyond grabs, bodies constrain each other by contact: shoulders under a carried opponent, a forearm across a throat, legs scissored, a back against the ropes. The system treats these as ordinary physics contacts with friction — no special "paired animation" lock. Where a move needs a sustained relationship (fireman's carry, tombstone hold), it is achieved by grips plus contact plus the carrier's balance behaviour, and it can fail if any of those fail. That fragility is intentional and tunable: grip strength and balance assistance are knobs, set so a move is reliable when set up well and falls apart when set up badly.

### Sells (reactions)

A **sell** is the receiving body's behaviour answer to force: head snap, stagger, fold at the waist, collapse, roll through, clutch the struck part, stay down breathing. Sells are not clips; they are parameterised reactions driven by where the force landed, how big it was, the receiver's state, stamina and damage. The same clothesline produces a stagger at low speed, a flip at full sprint, and a collapse if he was already stunned — from one rule set, not three clips. Sell tuning is what makes physics read as wrestling instead of a physics demo, and it is shared by every adapter.

### Damage, stamina, and readability layer

Damage and stamina are numbers the behaviour model reads to scale stiffness, grip strength, balance recovery and get-up speed. They never override physics; they bias it. A fresh wrestler braces and counters; a beaten one is limp in the carry and slow to rise. This layer is also where game rules live (pin counts, rope breaks, disqualifications) — rules observe the simulation, they do not puppet it.

## Physics backends

| Backend | Where | Used for |
|---|---|---|
| Rapier (WASM) | OpenDMS studio; candidate browser runtime | Default authoring solver; joint motors, continuous collision detection for fast-moving limbs |
| Jolt (WASM in studio; native in Godot) | OpenDMS studio; PhySim/Phoria Godot runtime | High-throughput cross-check in studio; primary in-game solver direction for XXXSL |
| MuJoCo (WASM) | OpenDMS studio | Biomechanics reference: exact joint torques and contact behaviour when tuning a recipe's plausibility |
| PhysX 5 (WASM) | OpenDMS studio | Articulation comparison; AAA-standard behaviour reference |
| Godot physics (Jolt) | PhySim, PhoriaSandbox, XXXSL | Live in-game simulation, runtime editing, active ragdolls |

Recipe data (masses, joint limits, stiffness curves, grip strengths, trigger thresholds) is stored once, solver-neutral, in our format under `prototype/`. Each backend has a thin translation layer. Where solvers disagree noticeably on a recipe, that disagreement is recorded in the recipe file — it is tuning information, not a surprise to rediscover per game.

## Export pipeline (baked clips)

Live simulation is the goal; baked clips are a delivery format for places that cannot or should not simulate:

1. Author and tune the recipe in OpenDMS (or record a live Godot simulation via PhoriaSandbox-style recorded playback).
2. Run the simulation; record every bone's transform per frame.
3. Export **BVH** (1:1 metre scale, 19-bone humanoid hierarchy) for Blender/Maya/Unreal-style pipelines and retargeting, and/or **GLB** (skinned armature with glTF skin data) for Three.js/Godot/web delivery.
4. Land the export in `exports/` with a manifest: recipe name, solver, parameters, character mass/proportions, frame rate, hash. An export without its recipe and parameters is a canned clip of unknown origin — exactly what this project exists to replace — so the manifest is mandatory.
5. Verify by opening the export in a second tool and by video. Export proven means imported and moving correctly somewhere other than the tool that made it.

## Adapters: what each game consumes

| Adapter | Consumes live behaviours? | Consumes baked clips? | Notes |
|---|---|---|---|
| **XXXSL (Godot)** | Yes — primary | For hub/idle variety where simulation cost is not worth it | PhySim/Phoria lineage in-engine. Matches, falls, grabs, sells all live. Per-model bodies: mass/proportions per girl, fitted gear follows the simulated skeleton. |
| **Bannon / Top Rope (Three.js)** | Yes, where browser budget allows (Rapier/Jolt WASM, OpenDMS lineage) | Yes — guaranteed-readable move slots, entrances, cutscene beats | Hybrid by design. Live bail/grab/reaction for gameplay feel; baked exports from the same recipes where a clip slot must be exact. HUD and labelled controls stay on; text dumps stay off (standing owner rule). |
| **GTA mod target** | Yes | Rarely | The bail grammar is native here: run, jump, tap-B bail, grab, combat reactions as a mod layer over the host game's character. Built on the decoded GTA/Euphoria systems per the combination map. |
| **WWE mod target** | Yes — the move-creation system itself | For any slot the host format forces to be a clip | Recipes, grips, constraints and sells as the move engine. Baked exports fill clip-shaped holes without changing the design. |

Every adapter implements the same small contract: spawn a body with given mass/proportions, feed it inputs (locomotion, jump, bail, grab, release), read its state and events (impacts, grips made/broken, downs), and render the skinned mesh from the simulated skeleton. If an adapter cannot do one of those, that limitation is written in its adapter doc, not discovered by players.

## Modules and licenses (factual)

```
M-Endorphin (combined distribution: GPL-3.0 if it integrates GPL code, see below)
│
├── vendor/OpenDMS/          MIT        ── studio + export spine
├── vendor/ReEndorphin/      MIT        ── runs the real Endorphin in the combination
├── vendor/PhySim/           GPL-3.0    ── Godot sandbox/editor lineage
├── vendor/PhoriaSandbox/    GPL-3.0    ── Godot active-ragdoll lineage
│
├── retail-systems/          decoded retail/commercial systems (GTA/Euphoria, WWE 2K, Human Fall Flat) by source
├── prototype/               combination/wiring layer: shared behaviour model + move recipes
│     ├── behaviour-model/   states, triggers, grabs, constraints, sells (data + spec)
│     ├── recipes/           the eight named moves as physics setups
│     └── adapters/          per-game contract implementations
│
├── exports/                 baked BVH/GLB + manifests (output, not code)
└── proof/                   video proof
```

The license picture, stated factually once:

- **MIT stays MIT.** OpenDMS and ReEndorphin code keep MIT terms with notices intact. MIT code may be used inside GPL work; the reverse is not true.
- **GPL stays GPL.** PhySim and PhoriaSandbox code, and anything distributed that integrates it, is GPL-3.0 with source available. Copying GPL code into an MIT folder does not make it MIT; it makes the distribution non-compliant.
- **Boundaries are architectural.** The shared behaviour model is data and specification first (states, thresholds, recipe parameters), implemented per runtime. Data files describing a recipe do not integrate GPL code; a Godot runtime that links PhySim/Phoria code does, and ships as GPL. The browser studio path (OpenDMS lineage) can ship MIT-clean. Each adapter declares which side of the line it is on.
- **Retail/commercial material is organised by source** under `retail-systems/` with manifests, so what came from where is always known. AGENT_COMMS.md records landings.

## What this architecture deliberately does not do

- It does not promise solver-identical results across backends. Physics solvers differ; recipes are tuned to read correctly on each target backend, and differences are recorded.
- It does not put machine learning in the critical path. PhySim's ONNX loading and AI-optimisation goal are noted as future cost-saving options, not foundations. The move system must work with honest simulation first.
- It does not hide failure. Slipped grips, whiffed grabs, collapsed lifts and ugly landings are simulated outcomes with sells and recovery behaviours, not error states. Tuning decides how often they happen; the architecture guarantees they can.
