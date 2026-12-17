# M-Endorphin real-models proof — Dec 17, 2026

## Deliverable
- `m-endorphin-real-models-spear-clothesline.mp4` — 22.0s, 960x540, 16fps,
  h264, 17MB, sha256 eb1cfafb909e3b2d8a0b6bdc4b2ada2cbcea02f01ce7438c1426400442fe39c6
- `contact-sheet.jpg` — 16 eye-checked frames with HUD
  (sha256 ac553fa51062a68be65f61862010fb569666bc412c9d9338b203d214bdba5827)
- `render_realmodels.py` (Blender headless renderer), `overlay.py` (HUD/cards),
  `frames-raw/manifest.json` + `audit.json` (per-frame physics/foot data),
  `render.log`. NOT committed/pushed anywhere; coordinator integrates.

## What it is
Same beats as `playable3d/demo.html` / `proof/demo-real-guides.mp4`, rebuilt
on real models in the real arena:
1. Clothesline 14 (motion 42556), stiff attacker / loose defender
2. Spear 4 (motion 42596) Run A baseline 98kg/5.1m/s into 88kg, MID receiver
3. Spear 4 Run B heavy+fast 140kg/7.5m/s, 18deg entry, RAGDOLL receiver
4. Spear 4 Run C brace 65kg/2.8m/s into stiff 140kg, attacker deflects
5. Spear 4 Run D whiff, contact impulse 0, stumble + recover
Title/end cards + demo HUD (guide name/motion, stiffness, momentum factor,
carry/deflect, contact impulse, joint offsets) on every frame.

Models: BANNON_rigged.glb (attacker) + VIPER.glb (defender) from
`~/workspace/bannon/endo-wave2/` (the wave-2 copies), 58-bone Mixamo-named
rigs. Arena: arena2k26_lod.glb kept VISIBLE throughout (wave-2 hid it during
moves), built ring over it, camera-side ropes hidden (broadcast shoot-through).
Guide data: `m-endorphin-batch/playable3d/guides.js` + `guides_wave1.js`,
identical files to the mannequin demo. Physics formulas identical to
`scripts/render_demo.py` (spring-damper joint offsets, capsule contact,
momentum carry/deflect, brace blend, whiff placement), integrated in
<=1/60s substeps. Bone driving: minimal-twist rest-relative aim, bone heads
placed on guide joints (no hand-tooled poses anywhere).

## Eye-check (contact sheet + test tiles, viewed)
- Facing: no head/facing flips; both bodies track the source hip axis,
  attacker runs head-on into defender in A/B, deflects back in C, passes
  the stepped-out defender in D.
- Contact: clothesline arm connects, defender goes down flat, attacker
  stays standing. Spear A both end down together. B receiver folded/carried
  (def pelvis end x +0.80 vs A -0.32), ends flat, attacker standing.
  C defender stays up (pelvis end y 0.75), attacker bounced back
  (pelvis end x -0.57). D zero contact, defender untouched standing
  (pelvis y 0.91), attacker stumbles through and recovers standing.
  Same Spear 4 guide, four visibly different landings.
- Foot plant: min foot-joint height 0.061-0.065m across all beats
  (audit.json), no floor penetration; feet plant from source root motion,
  no added root translation except labelled carry/deflect.
- Contact impulse totals: clothesline 3.5, A 289.6, B 185.8, C 412.3,
  D 0.0 N·s (substep integration; demo audit at 30fps: 5.7/417/262/514/0 —
  same ordering, brace highest, whiff zero).

## Defects (honest)
- Grain: Cycles 1 sample at 640x360 upscaled to 960x540 + hqdn3d temporal
  denoise. Eevee cannot run headless here (no libEGL/Vulkan), and the VM was
  heavily contended by other crews' renders (load 10-32), so higher
  samples/resolution were not feasible this session. 16fps = guide-native
  rate (~15.6fps source frames) but choppier than the 30fps mannequin demo.
- Arena LOD reads dark gray; stage/curtain barely readable behind the ring,
  mat paler than authored under the key light. Models dark, VIPER's
  head/face indistinct at this exposure.
- Peak-contact frames show some limb thinness/stretch (spear B fold, brace
  arm): bone heads are forced to guide joints on a 58-bone Mixamo rig whose
  proportions differ from the 2K source skeleton; fingers/toes unposed
  (inherit hand/foot). This is NOT the rig2k 175-joint skeleton — no such
  model file was found in the local Bannon clones (assets/mocap+moves only;
  proof-lane served-cache has arena LOD + referee/commentators, no wrestler
  rig2k GLB). Wiring guide joints to rig2k in the Bannon-game base remains
  the integration gap, plus in-game (not Blender) playback.
- Two failed renders were caught by eye-check and fixed before delivery:
  physics at render dt tore the skin (substep fix), arbitrary twist
  reference candy-wrappered limbs (minimal-twist rest-relative aim fix).

## Regenerate
```
ENGINE=CYCLES SAMPLES=1 RESX=640 RESY=360 FPS=16 \
  ~/workspace/tools/blender-5.3.1-linux-x64/blender -b --factory-startup \
  -noaudio --python render_realmodels.py
ffmpeg -framerate 16 -start_number 0 -i frames-raw/f%04d.jpg \
  -vf hqdn3d=4:3:6:4 -q:v 3 -start_number 0 frames-dn/f%04d.jpg
cp frames-raw/manifest.json frames-dn/ && python3 overlay.py
ffmpeg -framerate 16 -start_number 0 -i frames/f%04d.jpg -c:v libx264 \
  -pix_fmt yuv420p -crf 19 m-endorphin-real-models-spear-clothesline.mp4
```
