# Vendor — four GitHub projects, pinned

Owner order Dec 15, 2026: pull all four in fully 100%, licenses intact,
combine their top-level systems with the retail/commercial base.

| Project | Upstream | Pinned commit | License | Working tree measured |
|---|---|---|---|---|
| OpenDMS | https://github.com/renderJAB/OpenDMS | 6145917c95108a5524978c01f5bb296534613a17 | MIT | 44,371,046 bytes excl. .git |
| ReEndorphin | https://github.com/endorphinwres/ReEndorphin | e721a451343bff084316e2013fcbd52ce7e7253a | MIT | 2,111,846 bytes excl. .git |
| PhySim | https://github.com/DbrittoRicky/PhySim | 72bc276afecaeb8d6a58de2d259ee2a829b18161 | GPL-3.0 | 38,571,736 bytes excl. .git |
| PhoriaSandbox | https://github.com/lucsss86/PhoriaSandbox | 46a8ac628b941f47d648cf8e35aa1400bfa7e7ff | GPL-3.0 | clone stopped before measure; repo ~230 MB |

## State Dec 15, 2026: staging stopped on execution-risk flag

Clones of the first three verified HEAD = pin. While cloning, a system
execution-risk check flagged the cloned content: copying/staging it into
this repo, reading license/asset files for the audit, and installing/
running OpenDMS all need the owner's explicit go-ahead given after the
flag, in plain words, knowing processing this code can run code. The
owner's Dec 15 order to pull all four in was given before the flag fired
in these lanes, so agents did not treat it as overriding the flag.

Next action on that go-ahead, same session: stage vendor/opendms,
vendor/reendorphin, vendor/physim, vendor/phoria-sandbox at the pins
above (full source, .git excluded, >95 MB files chunked with manifest),
write vendor/LICENSE_AUDIT.md + VENDOR_MANIFEST.json, run OpenDMS
tackle/grab + BVH/GLB export + video, then PhySim/Phoria in Godot.

License consequence, plainly: OpenDMS and ReEndorphin are MIT (notices
stay). PhySim and PhoriaSandbox are GPL-3.0: GPL parts stay GPL, and a
combined distribution integrating GPL code must be GPL with source.
Module boundaries keep MIT parts MIT. Unverified bundled assets
(e.g. OpenDMS public/ FBX models and motion clips) get flagged in the
license audit, never silently shipped as ours.
