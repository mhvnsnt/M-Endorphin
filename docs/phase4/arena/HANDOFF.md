# Arena/Ring from actual pulled pieces — HANDOFF
Boss order 2026-12-15 20:48 CST. PARTIAL headline: full arena file + UFC octagon + crowd placement NOT held; proof built from held WWE 2K26 pieces only, no procedural ring.

## Ordered
Stop procedural Bannon ring; ring/arena from actual WWE/UFC/2K pieces pulled fully. Inventory, 3D game proof frame, measured ring parameters, upload-ready module.

## Delivered
- Inventory: 247 arena/ring/crowd pieces, 104MB, sha256 each — out/inventory.json
  - 219 WWE 2K26 reference extracts (60 arena + 160 audience approx), 1 WWE ring prop, 1 WWE 2K22 desk, 1 MMA octagon prop (unverified UFC), 23 KayKit props (placeholder only), 1 procedural bannon_ring REJECTED, 1 Cain Elias ring-attire model.
- Measured from actual 2K meshes (Blender, dummy Icosphere/GI excluded): out/parameters.json + out/measured.json + out/arena_measure.txt
  - ring_mat 5.9593x5.9593m, top z 1.0668m; LED corner posts span 6.101m height 2.469m; rope segment 5.0316m dia 0.0325m; LED apron side 5.56m; barricade span 12.43x17.36m h1.105m; titantron y31.9-34.1m; floor 70.4x115.4m.
  - wwe_wrestling_ring.glb 32.2m overscale vs 2K coords — not used. mma_octagon 9.93m h2.31m held.
- 3D game proof: proof/arena-2k26-clothesline-lariat.mp4 (112 frames @15fps, 7.5s, 960x540)
  Pieces in frame (all actual): floor, floor_mattress, ring_mat, led_corner_post, led_apron x4, rope x12 (3 heights x4 sides), barricade_modern_led_lod2, titantron, wwe2k22 announcer desk, ringbell, arena chair. Game camera + HUD bars + move label. 3D capsule bodies driven by guide data.
  Moves: Clothesline 14 (boss-confirmed correct) + Running Lariat, each full guide + 2s hold, defender stays down face-up.
  NOTE: Spear paired guides quarantined (Spear 4 collision fail; Spear 6/8 kept are single-actor, no defender) — Running Lariat substituted, labelled in video. Spear returns after per-frame J_Opponent re-extraction.
- Module: code/arena.html (three.js proof frame), code/arena_module.js (pieces/ring constants/fetch queue), code/inventory.py, code/measure.py, code/capture.mjs.
- Upload-ready: M-Endorphin docs/phase4/arena/{HANDOFF.md,parameters.json,inventory.json}, playable3d/arena/{arena.html,arena_module.js}, proof/arena-2k26-clothesline-lariat.mp4.

## Verified how
- Every piece loaded logged (capture.log ready list, 24 loads, 0 failures).
- Eye-checked frames f0002 (contact), f0050 (clothesline end, defender down), f0100 (lariat end, defender down face-up, attacker standing). Bodies inside ropes on mat, posts/apron/barricade correct scale.
- Audience models held (160) but NO placement data — Blender test showed floating T-pose, removed rather than shown wrong. Turnbuckle covers floated, removed; turnbuckle.glb held for placement fix.

## Shortfalls / fetch queue (23:00 run)
1. Bannon-game assets/models/2k26/arena/arena2k26_lod.glb (5.2MB full arena) — exact path.
2. UFC octagon game extract — held mma_octagon.glb provenance unverified.
3. Crowd seating/placement data for 160 held audience models; entrance stage/ramp placement; LED apron/barricade emissive textures (render white in proof).
4. Character models selectable in frame after retarget constraint fix (capsule bodies used; models twist per anatomy lane).

## Addendum 2026-12-16 — turnbuckles + camera (PARTIAL)
- Turnbuckle float diagnosed: pieces baked in arena coords at one corner (cover centre
  (-2.4316,-2.4293) Blender, dims 0.2492x0.2529x0.231; hardware centre (-2.6827,-2.6831),
  0.4266x0.4266x0.0902); old render added guessed (+-2.68,+-2.68) translation on top ->
  centres at |5.11|m floating, 24 covers instead of 12. Fix: rotate about ring origin
  0/90/180/270 + z=1.52/1.92/2.32 only. out/turnbuckle_placement.json (24 instances,
  three.js+Blender), code/measure_turnbuckle.py, proof/turnbuckle_hardcam.png + crop.
  CORRECTION: post centres +-2.9425, not +-3.05 (that is LED outer bbox).
- Camera: code/camera_system.js + camera_system.test.mjs (11/11 node tests). Hard cam
  +Z opposite titantron (-Z, z-31.9..-34.05), Bannon updateCamera params (fov50,
  dist clamp(5.5+sep*.55,6,10.5), hardZ 6.5+dist*.48, heights 4.5/3.8 over mat),
  exact fit-bounds framing all fighters (B6 fix, portrait by aspect math), ringside/
  closeup/replay, director cuts contact/knockdown/finisher/pin/submission/ropeRun/
  replay/entrance, rope-box cut-not-drift, J_Cam override slot.
- PARTIAL/fetch: cover colour/logo variants; arena2k26_lod in-situ check; J_Cam1/J_Cam2/
  J_Cam*_fov/J_Cam_Offset tracks (rest all-zero, extraction skips J_Cam*); director
  hold/priority/closeup-fov numbers tuned, no held source; camera not yet wired into
  arena.html/playable3d or proven in browser video.

## Arena systems completion 2026-12-16 (boss 10:05)
PARTIAL: J_Cam authored tracks, cover colour variants, full arena in-situ, Rapier vendored/harness, crowd/LED textures still fetch-queued. Capsule bodies (retarget fix pending).
- CAMERA code/camera_system.js: hard cam +Z opposite titantron (old proof cam was entrance side), ringside/closeup/replay, director cuts contact/knockdown/ropeRun, fit-bounds framing, rope-box cut-not-drift. Bannon updateCamera params + measured arena; director tuning labelled. Tests 11/11.
- TURNBUCKLES+PADS: held turnbuckle.glb+turnbuckle_cover.glb baked arena coords one corner; float bug was double-applied origin offset. Correct: rotate about origin + height 1.5168/1.9168/2.3168, 12+12. Post centres ±2.9425 corrected. out/turnbuckle_placement.json, render-proven.
- ROPE PHYSICS code/rope_physics.js: held BANNON_ROPES_RAPIER law/params (bannon-pack/bannon_gameplay.html L101460+, tension/link/density verbatim) as glue module; 12 ropes deflect/rebound/grab/break. Test: 0.325m deflect, rebound ratio 0.447, grab hold, break strain.
- MAT code/mat_physics.js: no held mat-dent system — derived/glue on measured mat; dent 0.102m @-4.65m/s, recovery, apron/post/steps boxes.
- PROOF proof/arena-systems-camera-ropes-mat.mp4 312f@30fps: Clothesline 14 hard->closeup cut, rope rebound hard wide, mat landing closeup; turnbuckles/pads visible all corners; eye-checked f0/f29/f89/f94/f149/f259. Rope bow + mat dent subtle at hard-cam distance — numbers in tests.
- Upload-ready: playable3d/arena/{arena_systems.html,camera_system.js,rope_physics.js,mat_physics.js}, docs/phase4/arena/{turnbuckle_placement.json,HANDOFF.md}, proof video.
