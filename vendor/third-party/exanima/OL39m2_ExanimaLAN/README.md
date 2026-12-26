# ExanimaLAN 0.9.5.0 (v0.1.0 Alpha)
<img width="1024" height="768" alt="ExanimaLAN1#Test" src="https://github.com/user-attachments/assets/ad6809af-7f76-487f-9781-a98e718fa673" />

An unofficial, experimental Windows x64 proxy DLL (`winmm.dll`) that adds 2-player peer-to-peer LAN multiplayer to *Exanima* in **Practice / Arena** mode.

**Demo video:**
[![ExanimaLAN Demo](https://img.youtube.com/vi/eWNYxLReW6Q/maxresdefault.jpg)](https://www.youtube.com/watch?v=eWNYxLReW6Q)

> **Alpha Notice:** This is an early experimental release (**v0.1.0 alpha**). Expect occasional bugs and unfinished features during gameplay.
> **Scope & Limitations:**
> * Works **only** on *Exanima* **v0.9.5.0** (Steam or GOG builds).
> * Supports **Arena / Practice mode only** for up to **2 players**.
> * **Campaign / Story mode is not supported.**
> * Does **not** use the Steam API (works directly over LAN or virtual LAN).
> * Does **not** permanently modify game files, save files, or memory on disk; all hooks are applied in memory at runtime only.

## Disclaimer

This is an unofficial fan-made multiplayer mod. I am not the creator or developer of *Exanima*, and no original game binaries or assets are included in this distribution. All credit and rights to *Exanima* belong to its original developers, **Bare Mettle Entertainment**.

## Requirements

* **Operating System:** Windows 64-bit (Windows 10 / 11 x64)
* **Game Version:** *Exanima* **v0.9.5.0 only** (Steam or GOG), other versions are incompatible due to version-specific memory offsets
* **Network:** Local LAN or virtual LAN software such as **Radmin VPN** (UDP port `27777` allowed through Windows Firewall on the host PC)

## Contents

* `winmm.dll` (compiled proxy DLL) / `main.cpp`, `offs.h`, `winmm_fwd.h`, `mh/` (source distribution)
* `ip.txt`: Host/client role and IP configuration
* `gear.ini`: Pre-configured template for custom weapons, armor, and playable races/bodies
<img width="1920" height="1080" alt="ExanimaLANalpha2#" src="https://github.com/user-attachments/assets/80b74227-7947-432f-9174-d6eeb73ec725" />
* `items_dump.txt` : Full catalog of game items, weapons, and armor Hex IDs extracted from the game database
* `races_dump.txt` : Full catalog of character/creature body & race IDs extracted from the game
* `host_name.txt` / `client_name.txt` : Overhead player name configuration files

## Dependencies

The mod is built using MinHook for runtime hooking and standard Windows SDK components for networking and DLL forwarding. `dumpbin` was used offline during development to inspect `Exanima.exe`.

| Library / Tool | Version | Source / Method | Notes |
| :--- | :--- | :--- | :--- |
| MinHook | Included (`mh/`) | Static `.lib` + headers (Tsuda Kageyu) | BSD 2-Clause; x64 inline and Win32 API hooking |
| WinSock2 | Windows SDK | Linked via `ws2_32.lib` | Standard OS system library; non-blocking UDP |
| Win32 API | Windows SDK | `windows.h` / system `winmm.dll` | Export forwarding (`winmm_fwd.h`), `FindWindowA` hook, input |
| MSVC `dumpbin` | Visual Studio Build Tools | Offline CLI tool | Used with `/disasm` and `/rawdata` to derive offsets and VMTs |

## Build Notes

The mod is compiled as a 64-bit Windows Dynamic-Link Library named `winmm.dll` so *Exanima* loads it automatically on launch without an external injector, while forwarding standard `winmm.dll` exports via `winmm_fwd.h` to keep overlays working.

### Build Steps
1. Create a Visual Studio C++ DLL project targeting **Release | x64**.
2. Add `main.cpp`, `offs.h`, and `winmm_fwd.h` to the project.
3. Configure the include and library directories for MinHook (`mh/`).
4. Link `ws2_32.lib` and the x64 MinHook library in the linker settings.
5. Set the output target name to `winmm` (producing `winmm.dll`).
6. Place `winmm.dll` alongside `Exanima.exe`.

### Notes
* The build was performed with **Visual Studio** (version **18.12.12412.261**).

## How LAN and Player Sync Work

### LAN Transport (`ip.txt`)
Networking runs on a dedicated non-blocking WinSock2 UDP thread at roughly 60Hz (`Sleep(16)`), starting automatically once the game reaches the menu:

* **Host (`ip.txt` set to `host` or `0.0.0.0`):** Binds to `INADDR_ANY` on UDP port `27777` so it listens on all network adapters (local LAN and Radmin VPN). Once packets arrive from the client, the host locks onto the client's address and resets chunk/ACK state if the client reconnects.
* **Client (`ip.txt` set to the host's IPv4, or `ip:port`):** Immediately sends state packets and character data chunks to the host until acknowledged.

### Player Movement & Combat Transfer
* **Opponent Isolation & AI Control:** When a Practice/Arena match begins, the spawner hook locks onto the spawned opponent fighter (leaving Hub NPCs untouched) and suppresses native AI decision-making while keeping the shared torso/guard aiming routine active.
* **Motion & Combat Sync:** On every physics tick, the local player's movement target, speed, aim/torso direction vectors, combat flags, attack parameters, and swing progress are applied to the remote opponent.
* **Attacker-Authoritative Damage:** Local damage and local knockouts are blocked on your own character during a match; instead, cumulative yellow/red health loss dealt to the opponent on your screen (along with KO status) is sent over UDP and applied to the remote player.
* **Appearance & Custom Loadout Sync:** Character appearance, sliders, race/body, weapons, and equipped items are transferred in chunked UDP packets so each player sees the other's actual loadout and overhead name tag.

## Solved Issues

### 1. Dynamic Save-Table Item IDs & Separated Weapon Slots
* **Issue:** Early versions sent raw item IDs directly over UDP, which caused the remote fighter to spawn with random mismatched clothing or empty hands. Inspecting the game's spawner showed that item IDs starting with `0x80000000` or `0x40000000` are local per-save indices rather than global IDs, and primary/secondary weapons are stored in separate character fields outside the main `items[]` array.
* **Fix:** The mod extracts the raw binary record for each dynamic item from the local table, streams it in chunked UDP packets, allocates a valid slot in the remote player's table upon arrival, and assigns the two weapon slots and armor array separately.

### 2. Parry Crash (`NULL + 0xC`) and Stumble Physics Lockups
* **Issue:** Driving an AI-backed fighter remotely caused an immediate crash (`NULL + 0xC`) whenever the bot tried to parry because its weapon parry rigid bodies were uninitialized. Additionally, writing combat inputs while the fighter was stumbling (`st1 == 0x300`) froze its physics in mid-air.
* **Fix:** Before running combat actions, the mod ensures the active weapon pointer is valid and populates missing weapon parry bodies via the engine's internal helper, while blocking combat flag writes and attack calls during stumble/recovery states.

## Usage (Radmin VPN / Two PCs)

### 1. Setup Radmin VPN
1. Both players install and open **Radmin VPN**.
2. One player clicks **Create Network**, sets a name and password, and the second player clicks **Join Network** using the same details.
3. The **Host** copies their Radmin VPN IPv4 address and sends it to the Client.

### 2. Configure Files
Place `winmm.dll` and the included config/dump `.txt` files next to `Exanima.exe` on both PCs:

* **On the Host PC:**
  * Open `ip.txt` and make sure it contains `host`.
  * Put your display name in **`host_name.txt`** only (leave/ignore `client_name.txt`; only use the file matching your role).
  * Allow `Exanima.exe` (UDP port `27777`) through Windows Firewall.
* **On the Client PC:**
  * Open `ip.txt` and replace `host` with the Host's Radmin VPN IPv4.
  * Put your display name in **`client_name.txt`** only (only use the file matching your role).

### 3. Play
Launch *Exanima* on both PCs. Connection and character syncing happen automatically in the menus, just enter **Arena → Practice** and start a match.

### Hotkeys
* `F1` : Toggle remote AI freeze manually
* `F4` : Print local/remote vitals, weapon state, and character debug info to the console
* `F5` : Toggle local mirror mode (testing)
* `F6` : Toggle position sync (`false` by default)
* `F7` : Stop the network thread
* `F8` : Reload `gear.ini` and repack/re-send your character look

## Custom Gear, Bosses & Bodies (`gear.ini`)

You can customize your Arena/Practice weapons, armor, and character body from outside the game without affecting your permanent Arena saves (your original character data is backed up before spawning and restored right after):

1. Open the included **`gear.ini`** file (it comes ready to use, just edit it to your liking and set `enabled = 1`).
2. Browse the two included catalog files to pick Hex IDs:
   * **`items_dump.txt`** : Contains all game items, armor pieces, helmets, and weapons (including boss weapons).
   * **`races_dump.txt`** : Contains all 18 character/creature bodies and races (including skeletons, ogres, golems, and boss bodies).
3. In `gear.ini`:
   * Set `w0` (main hand) and `w1` (off-hand/shield) using Hex IDs (`-1` keeps your original weapon; `0` leaves the hand empty).
   * Set `race` using a number from `races_dump.txt` (`-1` or `0` keeps your original race).
   * Set individual armor lines (`helm`, `chest`, `mail`, `pants`, `boots`, etc.), or use the **`items = `** line to list multiple item IDs separated by commas (for example: `items = 0x1B6, 0x14D, 0x14E, 0x200`). If any armor item is specified, it replaces your match outfit cleanly without touching your saved Arena gear.
4. Save `gear.ini` and press `F8` in-game (or enter a new match) to apply and sync it to the other player.

> **Compatibility & Clipping Note:** All 1,422 entries in `items_dump.txt` have not been individually tested, though the main and most well-known weapons, armor sets, and boss gear tested so far work without crashing. Likewise, more than half of the 18 bodies/races in `races_dump.txt` (including playable bosses and creatures) have been tested and work without crashing, while the rest remain untested. Note that equipping human armor on large creatures or bosses will cause armor meshes to clip into the body, and small shields may partially clip inside oversized hands. This is purely visual and does not crash the game.

## Known Bugs / Current Issues

* **Health Bar Display Bug:** The HUD health bar does not visually show health reduction properly and can appear stretched across the screen, though actual damage tracking and knockouts still work underneath.
* **First-Match Appearance Desync:** On the very first Arena/Practice match after connecting, your opponent may spawn wearing your own character's look instead of your friend's look.
  * **Workaround:** Exit back to the main menu, press `F8` and check the console log to confirm your character repacked/sent, have your friend do the same on their PC, then enter the match again.
* **Phantom Combo Swings:** Occasionally, the remote bot representing the other player may execute an extra phantom follow-up combo swing on its own, right after a real attack finishes.

## Special Thanks

* **Zenix** : Special thanks to **Zenix** for testing the mod with me across multiplayer sessions and reporting the bugs and issues found during testing.
* **Bare Mettle Entertainment** : For developing *Exanima* and building its physics and combat systems.

## License

Copyright © 2026 **OL39m2**

This project's source code (`main.cpp` and `offs.h` and `winmm_fwd.h`) is licensed under the **GNU General Public License v3.0 (GPLv3)**. See the `LICENSE` file for full license terms.

### Third-Party Licenses & Compatibility
* **MinHook** (including portions of Hacker Disassembler Engine 64 C) is licensed under the **BSD 2-Clause License** (Copyright © 2009–2017 Tsuda Kageyu; HDE64 Copyright © 2008–2009 Vyacheslav Patkov). BSD 2-Clause is GPL-compatible and places no conflict with GPLv3 as long as the original copyright and license notices are retained.
* **Windows SDK / WinSock2 / system `winmm.dll`** are standard OS system libraries and are exempt under Section 1 of the GPLv3.
* ***Exanima*** binaries, data, and assets remain the proprietary property of **Bare Mettle Entertainment** and are not covered by the GPLv3 license or redistributed with this project.
