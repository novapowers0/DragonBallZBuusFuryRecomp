[![Dragon Ball Z: Buu's Fury Recomp](docs/logo.png)](docs/logo.png)

[![Support the project on Ko-fi](https://img.shields.io/badge/Ko--fi-Support%20the%20project-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/novapowers)

# Dragon Ball Z: Buu's Fury Recomp

**English** · [Español](README.es.md)

A native Windows recompilation of *Dragon Ball Z: Buu's Fury* (Game Boy Advance)
built on the [gbarecomp](https://github.com/mstan/gbarecomp) runtime. The game's
original ARM code is statically recompiled and linked into a standalone
executable with its own launcher and mod system. It is a real port, not an
emulator.

[![Version](https://img.shields.io/badge/version-v0.1.0-blue?style=flat-square)](../../releases)
[![Platform](https://img.shields.io/badge/Platform-Windows%20x64-0078D6?style=flat-square)](../../releases)
[![License](https://img.shields.io/badge/license-PolyForm%20Noncommercial%201.0.0-lightgrey?style=flat-square)](LICENSE)
[![Stars](https://img.shields.io/github/stars/novapowers0/DragonBallZBuusFuryRecomp?style=flat-square&color=yellow)](https://github.com/novapowers0/DragonBallZBuusFuryRecomp)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-Support%20me-FF5E5B?style=flat-square&logo=ko-fi&logoColor=white)](https://ko-fi.com/novapowers)
[![Built with](https://img.shields.io/badge/built%20with-gbarecomp-8A2BE2?style=flat-square)](https://github.com/mstan/gbarecomp)

| | |
|---|---|
| **Players** | 1 (single-player) |
| **Platform** | Windows x64 |
| **Engine** | Game Boy Advance (gbarecomp) |
| **Genre** | Action RPG |
| **Version** | v0.1.0 (preview) |

Copyright (c) 2026 **NovaPowers**. Released under the PolyForm Noncommercial
License 1.0.0 (see [`LICENSE`](LICENSE)).

**[⬇ Latest build](../../releases)** · [What's new](#whats-new) ·
[Quick start](#quick-start) · [Widescreen mod](#widescreen-mod) ·
[Building from source](#building-from-source)

---

## What's new (v0.1.0 · NovaPowers Edition)

This version catches up with the original project
([mstan/DragonBallZBuusFuryRecomp](https://github.com/mstan/DragonBallZBuusFuryRecomp)
v0.0.12, 5 Dec 2026) and its engine, keeping everything this fork adds. The
version jumps to 0.1.0 so it is never confused with the original project's
own 0.0.x numbers.

**From the original project**
- **New GPU renderer and engine core** (gbarecomp / recomp-ui of December
  2026). A graphics card with OpenGL ES 3 support is now required.
- **Health bar fix**: the status strip stays in one piece in the areas where
  the game moves it to other sprite slots (Chapter 3 roads).
- **Sprite transparency** fixed in the widescreen margins.
- **Audio quality setting honoured**: the launcher's sample-rate choice now
  reaches the game (48 kHz by default).
- **Gameplay diagnostics**: a short rolling record of inputs and game state
  that you can attach to a bug report. On by default; turn it off in **Mods**.
- **New optional mod "Progress Cheats"** (off by default): max stats, all
  inventory items, all exhibits. Its "max experience" and "all characters"
  entries were left out: the in-game Cheats menu already has Max EXP and a
  safer story-characters preset that keeps fusions on their timer.
- **Widescreen is on by default** for new profiles (the faithful 240x160 view
  is one click away in **Mods**).

**Fixed in this fork during the update**
- The **Spanish translation** and the **No-Intro dump** run fully compiled on
  the new engine (out of the box it only trusted the exact USA image for the
  game's RAM code and fell back to slow interpretation).
- **Save states from v0.0.7 and v0.0.8 still load** (F1-F9 and autosave).

**Kept from this fork**: fast text, Select auto-advance, L turbo, L+R music
player, menus and HUD to the edges, title-page art (opt-in), in-game Cheats
menu with multipliers and Editor, Start+Select menu, fusion and Senzu fixes,
EN/ES launcher, 100 % static coverage.

## Highlights

- **Adaptive widescreen** (optional mod): reveals real authored world in the
  margins as the window widens, without stretching the image or touching the
  camera.
- **Autosave with recovery**: takes a snapshot every 30 s and resumes the game
  after an unexpected close.
- **In-game tools**: save states, fast-forward and rewind.
- **In-game cheats**: CodeBreaker Advance presets (money, HP/EP, EXP, fusion
  time, Dragon Balls) plus gain/loss multipliers, all off by default.
- **Save editor**: read and change live values (money, HP/EP and their maxima,
  EXP, Attack and Dragon Balls).
- **In-game menu with Start + Select**: opens the tools, cheats and editor
  without leaving the game.
- **Fast boot**: skips the BIOS intro (reversible).
- **Five screen colour profiles**: Raw, Unlit, Frontlit, Backlit and Classic.
- **EN/ES launcher** with Spanish box art when the translation is detected.
- **Fixed audio** (the original mixer's constant crackle) and multiplayer audio
  at the mixer's real rate.

## What this fork adds

| Change | Detail |
|---|---|
| **Fast boot** | Skips the BIOS intro by default (presentation only; the real BIOS still runs for IRQ/SWI). Reversible with `--no-bios-skip-intro`. |
| **Faster boot** | The startup logos run under Assist Tools fast-forward until the title screen, so the frame sequence is untouched. `GBARECOMP_TURBO_BOOT` overrides the frame count. |
| **Faithful boot state** | The BIOS handoff now leaves `DISPCNT` forced-blank (`0x0080`) and `POSTFLG=1`, and the PPU starts on mGBA's skipBios phase (`set_scanline_phase`), matching the real BIOS and the oracle. |
| **Autosave + recovery** | Periodic snapshot next to the ROM; if the process dies without a clean exit, the next launch resumes. A clean exit does not resume. |
| **In-menu tools** | States (F1–F9 / Shift+F1–F9), fast-forward and 8 s rewind, toggled from the in-game menu. |
| **Fixed audio** | The engine mixes at 32,768 Hz but was played back as if it were 65,536; the buffer was always empty and it sounded "poppy". Now it is clean. Optional one-pole smoothing: `GBARECOMP_AUDIO_SMOOTH=1`. |
| **Overworld crash fix** | A bridge runaway in the starting area was resolved by widening static coverage. |
| **Wider static coverage** | The starting overworld validates **FULLY STATIC** (0 misses, 0 interpreted). |
| **Three equivalent dumps** | GoodTools/RA (`f1c4…`), No-Intro (`e657…`) and the Spanish translation (`ee667…`); one generated image serves them all. |
| **EN/ES launcher** | Language selector when the Spanish dump is present, region label "USA + Mod SPA" and Spanish box art. |
| **Cheats (in-game)** | Generic **CodeBreaker Advance** engine with its own menu, this cart's presets and a *Walk Anywhere* test tool; grouped into sections, all off by default. |
| **Cheat multipliers** | Watch a live value and scale every guest change: EXP ×2/×4, Zenie ×2/×4, damage taken ×2/×0.5 and a slow XP curve. Gains, losses and divisors are configured independently, and each preset seeds itself when enabled. |
| **Save editor** | **Editor** section in the in-game menu: reads and writes live RAM values (money, HP/EP, EXP, Attack, Dragon Balls). |
| **Start + Select** | Host shortcut that opens the in-game menu (tools, cheats, editor) without leaking into the game; A + B + Start + Select still soft-resets. Shown in the launcher. |
| **Multiplayer audio** | The link-cable mode assumed a fixed 65,536 Hz; it now publishes the mixer's real rate, just like single-player. |
| **Synced fork** | Up to date with `mstan/DragonBallZBuusFuryRecomp`, including its portable ZIP writer (`/` entry names for Linux/Steam Deck). |

## Status

**Experimental** preview. The USA version boots, plays its attract sequence and
reaches gameplay; strict validation covers attract, gameplay and traversal with
no interpreted instructions and no dispatch misses. The whole game has not been
tested exhaustively, so **back up your saves**.

## Quick start

1. Download the Windows ZIP from the **Releases** tab and extract it.
2. Run `DragonBallZBuusFuryRecomp.exe`.
3. In the launcher, pick your ROM (USA, No-Intro or the Spanish translation) and
   the retail GBA BIOS.
4. Adjust display, audio, controls and mods, then press **Play**.

If the Spanish translation is present, an **EN/ES** selector appears next to
*Mods*. The launcher remembers valid files; tick **Skip launcher on boot** to go
straight to the game on later launches.

## Widescreen mod

**Buu's Fury Adaptive Widescreen** is optional and **on by default** for new profiles. As the
window widens, the logical view grows from 240×160 up to 480×160, revealing real
authored world in the margins (it is neither a stretch nor a crop), with field
chunk streaming and expanded actor visibility. The faithful **240×160 image
stays identical** with the mod off. Turn it on or off on the launcher's **Mods** page.

## Controls and shortcuts

| GBA control | Keyboard |
|---|---|
| D-Pad | Arrow keys |
| A / B | X / Z |
| Start | Enter |
| Select | Right Shift |
| L / R | C / V |

- **Shift+F1–F9**: save state · **F1–F9**: load state.
- **Fast-forward** and **rewind**: from the in-game tools menu.
- **Start + Select**: opens the in-game menu (tools, cheats and editor).
- **Autosave**: automatic every 30 s while playing in a window.

Controls are changed in the launcher.

## Building from source

Windows requirements: CMake, Ninja, MSYS2 MinGW64 and SDL2.

```powershell
git clone --recurse-submodules `
  https://github.com/novapowers0/DragonBallZBuusFuryRecomp.git
cd DragonBallZBuusFuryRecomp

python gbarecomp/tools/consumer_build.py --project-root . `
  --rom roms/dragon_ball_z_buus_fury_usa.gba --bios path/to/gba_bios.bin `
  --build-dir build --profile quick
```

Generation requires the supported ROM revision and a retail GBA BIOS; their
identities and local paths are in [`baserom.md`](baserom.md) and
[`game.toml`](game.toml). ROM-derived code, copyrighted inputs, saves and build
output stay **local and are never uploaded**.

> **Spanish box art**: the release exe embeds it. In a source checkout,
> `gbarecomp/src/runtime/cover_embedded.h` is not distributed (copyrighted art);
> the launcher still builds without it.

## Verification

`tools/regression_check.ps1` enables the widescreen mod, runs the game headless
at 480 px and at 240 px from the same states, and checks that the central strip
of the wide image matches the native one (the enhancement must be an exact
superset). It also requires the frame to actually widen. v0.1.0 was checked the
same way through the engine's unattended capture: **88 frames from 5 scenarios**
(the player's own states plus two late-game West City saves, walked with
scripted input) at **0.0000 %**, all fully static, at both widths.

## Legal

Unofficial, non-commercial research and preservation project. Not affiliated
with or endorsed by Nintendo, Atari, Webfoot Technologies, Shueisha, Toei
Animation or any Dragon Ball rights holder. Dragon Ball and the related names,
characters, art and game data are trademarks or copyright of their respective
owners.

**No** ROM, Nintendo GBA BIOS, save or extracted game data is distributed. The
launcher box art is included for identification purposes. See
[`baserom.md`](baserom.md) for the checksums and how to supply your own legal
files.

## Support the project

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/novapowers)

If you enjoy my open-source work on static recompilation and software
preservation, consider supporting it. The game and all of its content stay free;
supporting is completely optional.

## License

The original code of this project is distributed under the
[PolyForm Noncommercial License 1.0.0](LICENSE) (mstan's authorship for the
original project; this fork keeps it). NovaPowers' contributions are released
under that same license.

## Credits

- **Matthew Stanley (mstan)** — `gbarecomp` recompiler, `recomp-ui` launcher and
  the original project structure.
- **R.A.I.D. — Retro AI Development** — static-recompilation community.
- **NovaPowers** — this fork: crash fix, wider coverage, three-dump support,
  EN/ES launcher, audio fix, faithful boot, fast boot, autosave, in-game tools,
  cheats and multipliers, save editor and the Adaptive Widescreen mod update.

---

Part of the **R.A.I.D. — Retro AI Development** community.
