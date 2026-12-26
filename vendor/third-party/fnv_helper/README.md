# fnv_helper — label pipeline helper (Dec 25, 2026, Muse Fringe)

Owner Dec 25 23:35 CST verbatim: "Yes, copy out and land all three: Bannon residuals, Exanima + fnv_helper, and the 115 clean No Man's Sky files, wired and gated"

`fnv_helper` (16,112 B, ELF x86-64) is the compiled FNV-1a-64 clip-name
candidate helper for the label pipeline: for each motion id it prints
`%016llx %05d<a|b>%03d` candidate name hashes. Its source is already on
main at `docs/dec19/labelad/fnv_helper.c` (format strings in the binary
match that source exact; GCC Ubuntu 13.3.0). No separate license sat
beside the held binary; it is labeled here exact rather than guessed.
Historical consumer `docs/dec19/labelad/fnv_recover.py` invoked it as
`/tmp/fnv`; the wired consumer is `tools/fnv_label_pipeline.py`, which
resolves this pinned path from `vendor/third-party/exanima/registry.json`,
hash-verifies it in `gate`, and runs it only on explicit `recover`.
The gate does not execute the binary.
Manifest: `docs/ENDORPHIN_EXANIMA_FNV_DEC25_MANIFEST.json`.
— Muse Fringe
