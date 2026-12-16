# Owner order — Dec 15, 2026, 17:06 CST (phase 4 lane D brief)

## Substance, as handed to this lane

> After ALL base animations work with real physics, create dynamic
> variations not in 2K: any move from rope walk, any move from
> springboard, any move from dive. Also real physics from
> Endorphin / WWE 2K26 / UFC 6 class / Gang Beasts / Human Fall Flat /
> any closed/open source that helps.

## Note on transcription

This lane received the order through the coordinator brief, not as a
direct owner message in this session. The block above is the brief's
substance, transcribed faithfully; it is **not** claimed as a
character-for-character owner quote. The coordinator should replace /
confirm it with the owner's exact words from the main chat when landing,
per the verbatim-log law (everything the owner says documented verbatim,
nothing untracked). Nothing in the companion docs depends on wording
beyond the substance above.

## What the order settles

1. **Sequence is gated.** Dynamic variations come *after* all base
   animations work with real physics (Source Animation Law: every pulled
   animation must look like the source animation on both models, base-
   exact first, physics variation on top). Variations are not a shortcut
   around an unfinished base, and no variation work may regress the base
   (no-shortcut-regressions rule, Dec 15 14:50 CST).
2. **The variation space is named:** any move from a rope walk, any move
   from a springboard, any move from a dive. These are combinations 2K
   does not ship; they are created by carrying a real move guide onto a
   real airborne/rope launch state, not by hand-tooling new animations.
3. **Physics sources are open-ended:** Endorphin, WWE 2K26, UFC 6 class,
   Gang Beasts, Human Fall Flat, and any other closed or open source
   that helps. Held material first; missing material is a named fetch
   job, never a stopping point. File-given names only; unknown motions
   stay hash/motion-id identified until watched and labelled.
4. **Proof standard unchanged:** movement/physics/animation proof is
   video, checked by eye, conditions stated. Percentages move only on
   proof, denominators stated.

Companion docs in this staging folder: `DYNAMIC_VARIATION_SYSTEM.md`
(architecture), `PHYSICS_SOURCES.md` (what each source contributes,
held vs fetch, license), `BOARD_BENCHMARK.md` (board denominators,
proof that would move each item, honest benchmark rescore criteria).

## Owner correction — Dec 15, 2026, 17:08 CST (via coordinator brief)

> Stop writing notes of honest limits instead of doing the work;
> laziness called honesty. Every limit is a job to break through same
> session. Your design doc must be buildable spec with concrete next
> builds, not limit notes. Reports lead done/proven. Disk Errno 122
> possible — sweep verified-landed duplicates if hit. Post verbatim.

Same transcription note as above: substance via coordinator brief,
coordinator confirms exact owner words on landing.

Applied in this lane, same session:
- Disk Errno 122 hit on first write; verified-landed duplicate swept
  (`m-endorphin-phase2/vendor-stage/vendor/`, 371 MB, diff-verified
  duplicate/subset of landed repo `vendor/`, lane reports kept);
  write path restored and re-tested.
- Every limit named in the companion docs is written as a job: named
  build, named source/route, acceptance test. No limit is a stopping
  point.
- Report leads with done/proven.
