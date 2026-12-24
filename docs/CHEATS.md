# Optional cheats

There are two places to find cheats. Everything starts disabled.

**In-game menu** (press Start + Select while playing):
- Cheats: max Zenie, infinite HP/EP, max EXP, infinite fusion time, all Dragon
  Balls, and a Walk Anywhere test tool;
- Cheats > Characters: all story characters at save pads, and Gohan's unused
  Great Saiyaman form with an option that restores Super Saiyan;
- Difficulty: EXP and Zenie x2/x4, damage taken x2 or x0.5, and a slow XP curve;
- Game: fast text (x3).

The menu also has an Editor for live values.

**Mods page (launcher): Progress Cheats.** Three optional presets:
- character stats: STR, POW and END set to 255, SPD set to 90;
- inventory items;
- exhibit items.

You can inspect the items in the original menus. Both directions of Story
Items scrolling use native code. The upstream package's experience and
all-characters presets are not shipped here:
- the in-game menu already has Max EXP;
- its story-characters preset leaves the fusions on their timer.

Turning a cheat off stops its repeated writes. It does not undo changes
already made to a native save, so use a separate save when trying cheats.

All of these use the engine's CodeBreaker Advance interpreter; they never
change the original ROM file. The code constants come from the
[USA CodeBreaker list](https://almarsguides.com/retro/walkthroughs/gba/games/dragonballzbuusfury/codebreaker/)
and work on every accepted dump (USA, No-Intro and the Spanish translation).
