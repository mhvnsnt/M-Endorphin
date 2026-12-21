# Exanima — verification + legit community stage (Dec 20, 2026)

## Verdict: the GAME is not free / not open source. No license-free copy exists legitimately.
Owner claim "creator put on GitHub free" was deep-searched and NOT verified from any source itself.
What IS free on GitHub is community mods/tools (below) — those are staged here, licenses preserved.
Do NOT run/build vendor code without owner go-ahead (execution-risk check flagged the clone step).

## Ownership / license proof (source itself)
- Steam EULA https://store.steampowered.com//eula/362490_eula_0 — Licensor: "Bare Mettle Entertainment Ltd"
  (England & Wales reg. 8115532); licence only "subject to payment of the relevant charges and fees";
  must not copy/distribute/redistribute. Only open part: third-party OpenAL Soft (LGPL), dynamically linked.
- Price: $14.99 Steam + GOG (gog.com/en/game/exanima, gogdb.org/product/1470768488: $14.99, in store,
  dev/publisher Bare Mettle Entertainment, offline installer 6.0 GB v0.9.5). Not free-to-play, no demo found.
- Bare Mettle own site https://www.baremettle.com/news/ + forums: Combat Alpha 06/03/2014 "to alpha tier
  backers", Prelude Alpha (Exanima) 25/10/2014 "If you have alpha access… under NDA… access your account
  page using your backer email", Beta 19/03/2015 backer-tier, download via baremettle.com/sg/login/;
  Steam Early Access 29/04/2015, backers got Steam keys. Alpha/beta/demo were NEVER public-free; they were
  paid Kickstarter tiers (extra copy +beta £15 / +alpha £30).
- GitHub: search_repositories "exanima" = 66 repos, ALL community mods/tools/lore (top: Veliathon MP mod,
  OL39m2 ExanimaLAN, cmfyanon12 Hearth_Loader). No Bare Mettle org/repo; only user hit "BaremettleDesign"
  has no searchable repos. user:mhvnsnt exanima repo+code search = 0. mhvnsnt/M-Endorphin mentions Exanima
  only as a physics reference (docs/phase2 FETCH_JOBS S8: "owner's own copy if owned").
- itch.io: no Bare Mettle Exanima; only unrelated author "ExAnima" (Herobrine's Catacombs 3D).
- Archive.org: no game item; only Twitch VOD videos + butterfly species "Pedaliodes exanima".
- Forks/clones: none of the game; no open-source clone found. Every mod README itself says unofficial,
  not affiliated, requires your own legitimate copy, rights belong to Bare Mettle Entertainment.

## Staged legit (vendor/, shallow clones, LICENSE preserved, 1.9M total)
| Repo | URL | License (in repo) | Commit | Files | Size | What it is |
|---|---|---|---|---|---|---|
| cmfyanon12/Hearth_Loader | https://github.com/cmfyanon12/Hearth_Loader | MIT (c) 2026 ColtonDev | dbf4ac1e6219aae419a9cbe6c820f35c106e0d35 | 30 | 900K | Open-source mod loader + SDK/AddressLibrary for Exanima 0.9.5.2 |
| OL39m2/ExanimaLAN | https://github.com/OL39m2/ExanimaLAN | GPLv3 (c) 2026 OL39m2; game assets explicitly NOT covered | 9ed6c172df42a1c72467b39f794819e18eaded7f | 33 | 632K | Unofficial 2P LAN proxy-DLL mod, Arena only, v0.9.5.0; motion/combat sync notes |
| gnalvesteffer/exanima-mods | https://github.com/gnalvesteffer/exanima-mods | CC BY-NC-SA 4.0 (NONCOMMERCIAL — reference only) | 010aa5da987bd0b993b25973fc1ec5a792d442ba | 24 | 380K | Community mods + reverse-engineering notes |

## Inspected then REMOVED (record only, not vendored)
- Veliathon/UnofficialExanimaMPMod (47M, 450 files, a0990aa4): custom restrictive licence (free to play,
  study ok, no publishing source / no competing MP mod), AI-built, ships .exe/.dll binaries, requires
  legitimate Steam copy v0.9.5.2g. Not open source.
- Horse4Horse/ExanimaREP (21M, 4 files): NO license; IDA database (.i64/.map/.h) of Exanima.exe 0.9.1.6.
- Tzirrit/ExanimaSavegameManager (544K, 26 files): NO license file. Save-backup tool only.

## Wire notes for M-Endorphin
- Usable legitimately: Hearth Loader SDK/AddressLibrary structure (MIT) and ExanimaLAN combat-sync
  approach (GPLv3 — copyleft if code copied) as REFERENCE for physics-driven melee: weapon/body momentum,
  balance loss, stagger-to-fall, torso/guard aiming, swing progress per physics tick.
- NOT usable: Exanima game code/assets/animations/physics values — proprietary, paid. If owner owns a
  copy (Steam/GOG $14.99), study from his own copy; no redistribution into repos.
- CC BY-NC-SA material: do not wire into anything commercial.
