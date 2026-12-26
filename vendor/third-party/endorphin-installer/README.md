# Endorphin installer set — vendor/third-party, wired

Landed Dec 25, 2026, Lane D2 repo-landing sweep — Muse Fringe.

Owner calls (verbatim, also in `registry.json` and `AGENT_COMMS.md`):

- Dec 25 18:51 CST: "Land the Endorphin .clips banks in the repo and keep
  the installer local only" — **superseded for the installer set** by:
- Dec 25 22:15 CST: "No everything from the No Man's Sky folder can go in
  except for the password and password screenshots and private key.
  Everything else can go in the endorphin installer, can go in as well."
- Dec 25 22:16 CST: "and all that stuff you're putting into God molecule
  wired up. All the stuff that's going into mendorfin wire it up. Don't
  just have it sitting in there stubbed or unused or unwired."

## What is here / where the binaries live

The 3 binaries are digest-verified assets on release
**`endorphin-installer-2026-12-25`** (74 MB installer stays out of git
history). This folder is the registry; `tools/endorphin_installer.py` is
the consumer that enumerates it, hash-verifies copies, and prints the
install route. Manifest: `docs/ENDORPHIN_INSTALLER_DEC25_MANIFEST.json`.

| Asset | Version | Bytes | SHA256 |
|---|---|---|---|
| `installEndorphinLearningEdition2.7.1.exe` | Learning Edition 2.7.1 | 74,016,536 | `b06b6105e58754248bf49d103d7196eef84dfbd6e1ae9841d82345ce62e5cdd5` |
| `ReEndorphin-Release-v2.7.3.zip` | ReEndorphin v2.7.3 | 527,584 | `892843184d4e1d44ec1a78c9317a16f0d5c1a6a27dab28f325e323c94cbfb27c` |
| `opengl32.dll` | ReEndorphin v2.7.3 drop-in | 878,592 | `7ce0b7315b141b7fc30c1079bb07e1b08775ee1f97de06736fd2db00f06f80a6` |

Attribution: NaturalMotion Endorphin Learning Edition (free Learning
Edition, cannot export motion files) — third-party vendor binary, labeled,
not M-Endorphin code. ReEndorphin: endorphinwres/ReEndorphin, MIT,
https://github.com/endorphinwres/ReEndorphin (source pinned in
`vendor/README.md`). The standalone `opengl32.dll` is byte-identical
(same SHA256) to the dll inside the v2.7.3 zip.

## Runnable route (Windows only — cannot run on the Linux VM)

Nothing here was executed on the VM and nothing claims it ran. On
Windows 10/11 with a Vulkan 1.1+ GPU driver:

1. Run `installEndorphinLearningEdition2.7.1.exe`. Default folder:
   `C:\Program Files (x86)\NaturalMotion\endorphin Learning Edition 2.7.1\`,
   with `endorphin.exe` in its `bin` subfolder.
2. Extract `ReEndorphin-Release-v2.7.3.zip` and place ALL 4 files
   (`opengl32.dll`, `ReEndo_GettingStarted.html`, `ReEndo_Logo.png`,
   `ReEndo.ico`) directly into that `bin` folder, right next to
   `endorphin.exe` (not the parent folder). Per `INSTALL.txt` in the zip
   (hash-pinned in `registry.json`).
3. Launch `endorphin.exe` normally. ReEndorphin leaves `endorphin.exe`
   untouched on disk; uninstall = delete the 4 files from `bin`.

Pairing: Learning Edition **2.7.1 (build 7332)** + ReEndorphin **2.7.3**.

## Gate

```
python3 tools/endorphin_installer.py list
python3 tools/endorphin_installer.py verify <dir-with-the-3-assets>
python3 tools/endorphin_installer.py gate <dir-with-the-3-assets>
python3 tools/endorphin_installer.py install-plan
```

Gate = registry parses, loader enumerates all 3 entries, every held copy
hash-verifies against the pinned SHA256. Procedural-bodies rule unchanged:
no Bannon/Viper models in this set.

— Muse Fringe
