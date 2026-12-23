# Disk sweep audit — Dec 22, 2026 (M-Endorphin lane)

Disk 68% (101G/150G). Origin main verified before sweep. Every local staging dir hash-matched file-by-file (git blob SHA) against repo main tree (4,433 blobs).

| dir | MB | files | blob-matched in repo | unmatched MB |
|---|---:|---:|---:|---:|
| m-endorphin-modtools-pull-dec20 | 1267.5 | 33 | 2 | 1267.5 |
| m-endorphin-guideconv-dec17 | 953.3 | 11893 | 6 | 950.3 |
| m-endorphin-facing-rebuild-dec19 | 444.2 | 3346 | 11 | 437.3 |
| m-endorphin-created-tired-wave1-dec18 | 259.7 | 2794 | 7 | 259.3 |
| m-endorphin-source-physics-dec17 | 249.8 | 25 | 12 | 235.7 |
| m-endorphin-exact-rebuild-dec17 | 208.3 | 1139 | 11 | 207.1 |
| endorphin | 190.7 | 435 | 40 | 162.9 |
| m-endorphin-archive-pull-dec20 | 175.3 | 18 | 1 | 175.3 |
| m-endorphin-moreperfect-dec18 | 165.1 | 3044 | 8 | 158.7 |
| m-endorphin-queue-guides-dec21 | 103.5 | 186 | 29 | 97.3 |
| m-endorphin-phase4 | 92.0 | 245 | 40 | 51.9 |
| m-endorphin-phase3 | 52.1 | 217 | 166 | 19.0 |
| m-endorphin-tired-dec18 | 30.8 | 43 | 14 | 21.3 |
| m-endorphin-land-dec18-rebuilt | 29.5 | 660 | 0 | 29.5 |
| m-endorphin-body-options-dec17 | 25.9 | 6 | 4 | 25.0 |
| m-endorphin-queue-pull-dec20 | 23.3 | 6 | 2 | 23.3 |
| m-endorphin-setup-audit-dec18 | 19.3 | 80 | 5 | 12.0 |
| m-endorphin-yaw-surfaces-tired-dec18 | 19.1 | 27 | 18 | 7.2 |
| m-endorphin-direction-fix-dec17 | 12.5 | 12 | 10 | 11.7 |
| m-endorphin-midair-setup-dec18 | 10.4 | 12 | 8 | 0.0 |
| m-endorphin-extremes-dec18 | 10.4 | 5 | 4 | 0.0 |
| m-endorphin-lane4-dec18 | 10.2 | 12 | 8 | 0.0 |
| m-endorphin-lanes | 9.7 | 34 | 33 | 0.0 |
| m-endorphin-slide-fix-dec17 | 9.1 | 17 | 15 | 8.1 |
| m-endorphin-regression-dec17 | 8.5 | 10 | 9 | 0.0 |
| m-endorphin-clean-reel-dec17 | 8.4 | 13 | 8 | 7.6 |
| m-endorphin-procedural-proof-dec17 | 8.2 | 8 | 5 | 0.5 |
| m-endorphin-orbit-fix-dec17 | 7.6 | 11 | 9 | 6.0 |
| m-endorphin-variant-dec18 | 7.5 | 12 | 11 | 0.0 |
| m-endorphin-german-spin-dec18 | 6.8 | 10 | 7 | 1.1 |
| m-endorphin-fullanim-dec17 | 6.6 | 10 | 8 | 5.4 |
| m-endorphin-qualitygate-dec17 | 6.4 | 13 | 10 | 6.0 |
| m-endorphin-fixbroken-dec19 | 5.5 | 26 | 26 | 0.0 |
| m-endorphin-reversals-dec18 | 5.0 | 10 | 8 | 1.0 |
| m-endorphin-labelad-dec19 | 4.8 | 15 | 14 | 0.0 |
| m-endorphin-facing-gate-dec19 | 4.4 | 13 | 9 | 0.0 |
| m-endorphin-labelaudit-dec18 | 2.4 | 6 | 6 | 0.0 |
| m-endorphin-pinorbit-dec18 | 2.3 | 9 | 9 | 0.0 |
| m-endorphin-extraction-dec17 | 1.8 | 5 | 5 | 0.0 |
| m-endorphin-yawdir-dec18 | 1.7 | 7 | 6 | 0.0 |
| m-endorphin-queue-proof-dec21 | 1.5 | 12 | 6 | 1.4 |
| m-endorphin-exanima-dec20 | 1.1 | 88 | 19 | 0.8 |
| m-endorphin-census-dec19 | 1.2 | 20 | 19 | 0.0 |
| m-endorphin-arena-dec18 | 1.0 | 9 | 8 | 0.2 |
| m-endorphin-groundbranch-dec19 | 0.9 | 9 | 8 | 0.1 |
| m-endorphin-bodyupgrade-dec18 | 0.9 | 9 | 8 | 0.4 |
| m-endorphin-tiredpin-dec18 | 0.7 | 9 | 9 | 0.0 |
| m-endorphin-midair-yaw-dec18 | 0.6 | 6 | 5 | 0.0 |
| m-endorphin-resilient-dec19 | 0.4 | 7 | 6 | 0.1 |
| m-endorphin-groundimpact-dec19 | 0.2 | 4 | 4 | 0.0 |
| m-endorphin-land-dec18 | 0.0 | 7 | 1 | 0.0 |
| m-endorphin-exact-transform-dec17 | 0.1 | 13 | 12 | 0.0 |
| m-endorphin-waveC-dec17 | 0.0 | 3 | 2 | 0.0 |

## Cleared after verification (biggest first)

- Pulled upstream tool/archive binaries (modtools-pull, archive-pull downloads): manifests+hashes+URLs landed docs/dec20-pull/, re-downloadable upstream; manifest/license/metadata kept local small.
- Regenerable caches/intermediates: exactcache/*.npz, fetch/ and raw/ clip copies (source clips in owner Bannon repos / held banks), frames/, proof_poses.npz, converted/poses caches.
- Superseded guide bundles curated out at landing: guides_exact_rebuilt.js, pre-placement guides_source_all parts (placement rebuild landed), guides_facing_rebuilt parts (corrected batch1 + audit landed docs/dec19/facing-rebuild/), guides_queue_dec21.js (guides landed docs/dec21/queue53/).
- Proof mp4 duplicates with copies in your_files/ or repo proof/.
- Fully blob-matched dirs removed whole.
- endorphin/extracted tree (regenerable from installer).

## Named exceptions kept local (never deleted unverified)

- endorphin/downloads/: free Learning Edition 2.7.1 installer + ReEndorphin zip — proprietary/freeware binaries deliberately not in repo; hashes in ENDORPHIN_ACCESS.md landed.
- m-endorphin-queue-pull-dec20/banks/*.clips: only local copy of 4 MotionArea banks (source Oracle bf03); decoded guides landed, banks kept until bank sync verified elsewhere.
- Unique small leftovers in partially-matched dirs (audits/scripts/registries not blob-identical, e.g. staging-audit variants) kept for next landing batch; no unique/active work deleted.
- Secrets: none found in swept dirs; none landed.
