# Endorphin access — free Learning Edition pull and test

Date: 2026-12-15 (America/Chicago)
Program: NaturalMotion Endorphin, the animation program behind the YouTube
"Endorphin Wrestling" videos.

## What was pulled (free version only)

Only the free Learning Edition was downloaded. No paid full version, no
cracked copy, no keygen, and no serial/dongle/activation bypass was
downloaded or used. The proprietary installer was NOT uploaded to any
GitHub repo; it lives only in this folder on this machine.

### 1. Endorphin Learning Edition 2.7.1 installer

- File: `downloads/installEndorphinLearningEdition2.7.1.exe`
- Source: https://archive.org/details/NaturalmotionEndorphin2.7.1-LearningEdition
  (direct file: https://archive.org/download/NaturalmotionEndorphin2.7.1-LearningEdition/installEndorphinLearningEdition2.7.1.exe)
- Size: 74,016,536 bytes
- SHA256: `b06b6105e58754248bf49d103d7196eef84dfbd6e1ae9841d82345ce62e5cdd5`
- MD5: `037e41f7360c50c3dd12e56743c41d59` (matches the Archive.org metadata)
- SHA1: `e571fd64cfe68513168f2eebf165669b7301deac` (matches the Archive.org metadata)
- Archive.org item notes say: "Learning edition is intended for students
  and personal usage under an unlimited time trial", and the item was
  checked for malware by an Archive.org curator on 2018-07-31.

Verification that it really is the Learning Edition:

- It is an Inno Setup installer titled "NaturalMotion endorphin 2.7.1"
  (setup data version 5.1.2). Full contents list:
  `logs/installer-contents.txt` (386 entries).
- Inside it is `app/bin/LicenseAgreementLearningEdition.rtf` — the
  Learning Edition licence file.
- The main program inside, `app/bin/endorphin.exe`
  (9,256,960 bytes, SHA256
  `7a1274d9ed03e1e8065a1f79b1f54835a35da71fec49d13b095a5cb09efbd505`),
  reports CompanyName "NaturalMotion Ltd.", FileVersion 2.7.1,
  ProductVersion 2.7.1, and contains the window title
  "endorphin 2.7 Learning Edition - NaturalMotion".
- No file inside the installer is named crack, keygen, serial or
  dongle related. The extracted tree (`extracted/`, 390 files, 111 MB)
  was also name-checked clean.

### 2. ReEndorphin modern-Windows patch

- File: `downloads/ReEndorphin-Release-v2.7.3.zip`
- Source: https://github.com/endorphinwres/ReEndorphin
  (release v2.7.3, published 2026-12-14)
- Size: 527,584 bytes
- SHA256: `892843184d4e1d44ec1a78c9317a16f0d5c1a6a27dab28f325e323c94cbfb27c`
  (matches the digest published on the GitHub release)
- Zip contents (verified, no errors): `INSTALL.txt`, `opengl32.dll`,
  `ReEndo_GettingStarted.html`, `ReEndo_Logo.png`, `ReEndo.ico`.
  Extracted copy is in `reendorphin/`.
- This is a community MIT-licensed patch that makes Learning Edition
  2.7.1 (build 7332) run properly on Windows 10/11. It does not touch
  licensing or registration checks, and it does not modify
  `endorphin.exe` on disk.

## How to install on a Windows PC

1. Run `installEndorphinLearningEdition2.7.1.exe` and install normally.
   Default location:
   `C:\Program Files (x86)\NaturalMotion\endorphin Learning Edition 2.7.1\`
2. Extract `ReEndorphin-Release-v2.7.3.zip`.
3. Put its 4 files (`opengl32.dll`, `ReEndo_GettingStarted.html`,
   `ReEndo_Logo.png`, `ReEndo.ico`) directly into the Endorphin `bin`
   folder, right next to `endorphin.exe`:
   `C:\Program Files (x86)\NaturalMotion\endorphin Learning Edition 2.7.1\bin\`
4. Launch `endorphin.exe` normally. To remove the patch later, delete
   those 4 files from `bin`.
5. ReEndorphin needs Windows 10 or 11 and a Vulkan 1.1+ capable GPU
   driver (standard NVIDIA / AMD / Intel drivers).

## The limits, plainly

- The Learning Edition has the same behaviours as the full 2.7 (tackle,
  grab, fall, get up, and so on — the stuff the wrestling videos used),
  but **motion-file export is disabled**. It makes simulations and
  videos inside Endorphin; it does not export FBX/BVH animation files
  for Bannon or XXXSL.
- The full version could export, cost $9,495, and is no longer sold or
  supported (NaturalMotion ended support/sales by 2014 and removed the
  community site). Discontinued does not make the paid version free, so
  no cracked full copy was pulled.
- On first run the Learning Edition asks for an email address and a
  product key, and NaturalMotion's old system for issuing those keys is
  gone. No key was generated, looked up, or entered during this test.

## Run test on this machine

Result: **downloaded and verified, but it did not run on this Linux VM,
and the activation screen was never reached.** No product key was
generated, looked up, or entered. Exact sequence, 2026-12-15:

1. No existing Endorphin copy was found in `~/workspace` before
   downloading, and no Wine was installed (`which wine wine64` returned
   nothing).
2. System Wine 9.0 (Ubuntu noble, amd64) was installed, but it reported
   "it looks like wine32 is missing" — Endorphin is a 32-bit Windows
   program, so it needs Wine's 32-bit support. Enabling the i386
   architecture and updating package lists hung for over 8 minutes and
   then failed with mirror connection errors, so `wine32:i386` could
   not be installed that way.
3. Alternate route tried in the same session: portable Wine
   12.0-rc2 amd64 WoW64 build (Kron4ek/Wine-Builds,
   `wine-12.0-rc2-amd64-wow64.tar.xz`, 98,535,308 bytes, SHA256
   `f4b0b25f0814bbef17e272bca8bb689629540927802cfaef94675b9395233421`).
   Wine itself worked (`wine cmd /c echo hello-wine` printed correctly,
   and the Wine prefix initialised), but **every 32-bit program exited
   immediately**: the Endorphin installer (silent and GUI, exit code 6,
   nothing installed, no install log created), the extracted
   `endorphin.exe` ("ShellExecuteEx failed"), the bundled
   `vcredist_x86.exe` (exit code 6), and even Wine's own bundled 32-bit
   Notepad (started, then gone from the process list). So the failure
   is this VM/Wine combination not running 32-bit Windows programs at
   all, not something specific to Endorphin.
4. Screenshots were taken under a virtual display (Xvfb) at each
   attempt; all showed a blank desktop because the program never
   opened a window, so no useful screenshot exists. The blank captures
   were deleted; the logs are kept in `logs/`
   (`wine-install*.log`, `endorphin-run*.log`, `vcredist.log`,
   `notepad32.log`).
5. The portable Wine build and test prefix were deleted after the test
   to keep this folder lean; the exact build and hash above make it
   reproducible.

What this means plainly: the free Learning Edition files are here,
verified, and ready to install on a real Windows 10/11 PC with the
ReEndorphin patch (steps above). Whether first run then stops at the
email/product-key screen could not be observed on this machine,
because the program never got that far here. That screen is the known
risk on Windows, since NaturalMotion's key-issuing system is gone.

## Where everything lives

- `~/workspace/endorphin/downloads/` — the two downloaded files above
- `~/workspace/endorphin/reendorphin/` — extracted ReEndorphin patch
- `~/workspace/endorphin/extracted/` — installer contents extracted for
  verification and the run test (390 files, 111 MB)
- `~/workspace/endorphin/logs/` — download metadata, contents list, and
  test logs
- `~/workspace/endorphin/ENDORPHIN_ACCESS.md` — this file
