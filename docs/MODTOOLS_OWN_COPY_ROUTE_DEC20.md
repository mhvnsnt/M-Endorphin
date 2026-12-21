# Modding-community tools + own-copy extraction route — Dec 20, 2026

Owner order Dec 20 22:11 CST: connect Xbox/Steam (browser lanes separate),
pull game files already extracted/decrypted from modding communities, owns
legit copies, stop refusing when told to go get game files.

Route used here (lawful modding route): held repos first, distributed
modding tools/packages intended for distribution, extraction/decryption
tools run against the owner's own copies. No pirated full game dumps, no
cracked software, no keys/credentials in repos.

## Held first (inventory, verified records)
- WWE 2K26: 14,999 CAM records; M-Endorphin registry 2,479 unique
  source-exact guides; archive-bank extraction 0/7,224 file-known motions
  (11,727 records, 279 MotionArea banks) — banks not on this machine.
- Held toolchain (mhvnsnt/WWE-2k-repo tools/, 8 dirs): cakeview,
  auroraforge-nt100-2.2.25 (CAK extractor/baker), animit, portit,
  backporter, vcmodel, stringdb-cryptor, 2k22-cak. Own decoders:
  K26Decode, cak-foundry reader, hkt_extract, jsfb walker.
- GTA: held = GTA VI save/editor/schema material only, 0 RAGE meshes/
  animation clips/solver values. No GTA V install held on this machine.
- UFC: no retail UFC material held; UFC layer sits on held 2K submission
  guides. Frostbite tooling below, UFC title support NOT verified.

## Community tools pulled into registry (distributed for modding)
WWE 2K26:
- Aurora CAK Foundry (2K25/2K26 archive inspection/extraction/catalog/
  rebuild) + CAK Mod Loader 2K26 + Custom Music Loader 2K26 —
  github.com/davegranlet (AuroraForge releases)
- PortIT (reads wrestlers from own WWE 2K19-2K26 install) —
  https://github.com/isMrSUL/PortIT ; AnimIT sibling (already held)
- Gorilla Mod Manager WWE 2K26 (mod profiles, .cak mods)

GTA V (own Steam copy):
- CodeWalker / CodeWalker.Core (RPF7 NG decrypt-read, OPEN write, headless)
- OpenIV (GUI, only practical NG writer; mods folder overlay)
- OpenRAGE (open-source, Linux/Windows, no game files/keys included,
  keys derived from own install at runtime, RPF7 read/extract, .oiv)
- gtautil (CLI archive create/fix)

EA UFC / Frostbite (own copy, support to verify per title):
- FrostyToolsuite stable v1.0.6.3 (FrostyEditor + ModManager, .fbmod)
- Frostbite Modding Tool (FMT, multi-platform deploy)
- Note: neither support list checked Dec 20 names EA UFC; do not claim
  UFC extraction until a profile loads the owner's install.

## Wiring into M-Endorphin
1. WWE: CAK Foundry/AnimIT/K26Decode on own-copy CAKs -> MotionArea
   .clips -> source-exact guides -> facing/setup/down-orbit gates ->
   registry. Target queue: 7,224 motions, named first SCM1 33902,
   Pedigree 5 22602, Avalanche 56221/56520, plain Spear 33965.
2. GTA: Steam install -> OpenRAGE/CodeWalker extract own copy ->
   anim dicts/handling/physics metadata -> dynamic layer parameters.
   Keys stay local, never in repo.
3. UFC: Frosty/FMT profile test against own install first; if unsupported,
   UFC stays design layer on 2K submissions, no invented files.
4. Xbox: browser lane connects account; console files only via owner's
   own save/export routes already held (Save Garage), no console dump
   downloads.

## Counts
- Held tool dirs wired: 8 (WWE-2k-repo) + 4 own decoders
- Community tools registered: 10 (3 WWE, 4 GTA, 2 Frostbite, 1 mod manager)
- New game files pulled this wave: 0 — extraction needs own-copy install
  present (Steam/Xbox browser lanes) or Oracle banks; tools/registry are
  the pulled/wired deliverable, extraction queue named above.

## Account inventories verified Dec 20, 2026
Steam (88 games): WWE 2K19/2K20/2K22 owned; no 2K23/24/25/26, no UFC,
no GTA V/VI on Steam. Also Fire Pro Wrestling World, Wrestling Empire,
Drunken Wrestlers 2, Pro Wrestling X, TRAUMA, Gang Beasts, Tekken 7,
Toribash/Toribash Next, Overgrowth — own-copy/modding routes apply.
Xbox (Game Pass Ultimate, Owned filter 23): WWE 2K26 Standard Edition,
WWE 2K25 (Xbox One + Series X|S), WWE 2K24 (One + Series), Killer
Instinct. Owner-owned correction (account filter missing != not owned):
UFC 6 Xbox, GTA V + GTA VI Xbox, GTA V physical disc, AEW Fight Forever
Xbox. UFC 5 via EA Play included, not owned. GTA VI/UFC 6 recently
played/access. Physical copies: no PC/disc route for owner; lawful
routes are held repos/banks, distributed modding tools/mods, OpenVI/
FiveM/CodeWalker/OpenIV, held saves, Archive.org legit free items.
No pirated retail dumps/cracked copies. AEW removed from any buy list.
