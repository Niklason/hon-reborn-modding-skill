# Checker tools (optional, highly recommended)

**You never run these yourself. Your Claude does.** The skill tells Claude when and how to use them. All Claude needs is the folder access you already gave it during setup (your game folder and Documents\Juvio). The commands further down are for Claude, and for anyone curious.

Plain Python 3 scripts, no .exe. Read them before you use them. They only **read** the game files, your mods and the game's log. The only file they write is a small `gamecache.zip` next to them. Nothing here runs inside the game, downloads anything or sends anything anywhere.

> **Python is needed for these tools.** They're Python 3 scripts, so something has to run Python:
> - **Usually nothing to do:** Claude runs them on its own side (its workspace, or the Linux shell the Claude desktop app uses for your folders), which normally has Python already.
> - **If Claude says Python isn't available:** install Python 3 from [python.org/downloads](https://www.python.org/downloads/), tick **Add python.exe to PATH** in the installer, then run `pip install zstandard` once. Python 3.14 or newer has zstd built in and skips that step.
> - **Without Python** the skill still works: Claude then does the checks by hand, which catches less.

You don't need to run these yourself: ask Claude "get the checker tools" and it fetches them into `<game>\hon-modding\tools\`, proves they work with the selftest, and runs them on every build from then on.

| File | What it does |
|---|---|
| `make_gamecache.py` | Builds a small `gamecache.zip` from the ~9 GB game archive: every game file name, plus the stock files your mods edit, the stock UI's widget and signal names. Takes about a second. Rebuild after every game update. |
| `honcheck.py` | Checks a `.honmod` **before** you install it. It simulates what the mod manager does when you click Apply (same apply order, same rules, with the real game files and all your ticked mods), then checks the result. |
| `logerrors.py` | Lists the Lua errors in `console.log`: new ones separate from known stock ones. |
| `selftest.py` | Runs 30 tests (a good test mod plus broken versions of it) and proves every honcheck rule actually fires. Run it once after download and after any change to the checker. |
| `luac_p.c` | A tiny parse-only Lua 5.1 syntax checker (stand-in for `luac -p`) to build from Lua's official 5.1 source, which has no `luac.c`. Only needed when the shell can't install `luac5.1`. |
| `game_lua_globals.txt` | The Lua functions and tables the game has in a match. Lets the Lua check spot misspelled game functions. |

Recommended, for the Lua checks: `luac` 5.1 and [lua-language-server](https://github.com/LuaLS/lua-language-server/releases) (Linux x64 build, unpacked into `tools/luals/`, is found automatically). Almost every HoN mod's logic is Lua, and one Lua mistake breaks the whole script or makes a feature silently do nothing. These two catch that before you start the game: `luac` finds syntax errors (a missing `end`, a stray `=`), lua-language-server finds misspelled game functions, wrong argument counts and dead code. Claude offers to fetch them from their official sources; without them everything else still works, but Lua mistakes are only found in the game.

Needs: Python 3 with `zstandard` (`pip install zstandard`) or Python 3.14+ (zstd built in). The checker's last line says which Lua tools it found.

## Commands (Claude runs these, you don't need to)
1. Build the cache. The `--extra` files are the ones the selftest uses (one `--extra` per file); `--mod` adds stock files a NEW mod edits:
   ```
   python3 make_gamecache.py "<game>/heroes of newerth/resources0.jz" "<game>/extensions/mods" gamecache.zip --extra ui/scripts/game/minimap.lua --extra buildings/legion/main/model.mdf --extra ui/hd_ui/sections/purchase_popout.package --mod New_v1.0.honmod
   ```
1b. Lua syntax checker, only if `luac5.1` can't be installed with the shell's package manager. Lua's official 5.1 source has no `luac.c`, so build the stand-in instead:
   ```
   git clone --depth 1 --branch v5.1.1 https://github.com/lua/lua lua51
   cp luac_p.c lua51/ && cd lua51
   gcc -O2 -o luac_p luac_p.c $(ls l*.c | grep -v -E '^(lua|luac_p|ltests)\.c$') -lm
   cp luac_p ../
   ```
   No `gcc` in that shell? Build it anywhere Linux x64 with `-static` added and copy the binary in. honcheck and the selftest find `tools/luac_p` by themselves.
2. Prove the checker works (once, and after changes to it):
   ```
   python3 selftest.py
   ```
   Expect `30 of 30 self-tests passed`. Without `luac 5.1` / `lua-language-server` the 4 Lua tests are **skipped** (`26 of 26 self-tests passed, 4 skipped`): the tools still work, only the Lua checks are off.
3. Check a mod:
   ```
   python3 honcheck.py New_v1.0.honmod --mods "<game>/extensions/mods" --settings "<game>/startup_settings.json"
   ```
   - The cache and the globals list are found next to the script.
   - Your ticked mods are read from `startup_settings.json`. An older version of the mod being checked is left out.
   - Exit code 0 = no errors. Warnings and notes don't fail it.
   - `--previous Old_v0.9.honmod` prints what changed since the last build, grouped, so one removed attribute can't hide among 240 identical edits.
   - `--compare "<game>/extensions/resources0.jz"` (no mod given) simulates every ticked mod and compares the result file by file with what the mod manager really wrote. If they match, the simulation is exact.
4. After installing and starting the client:
   ```
   python3 logerrors.py "<Documents>/Juvio/extensions/console.log"
   ```

## What honcheck checks
Errors:
- `mod.xml` missing or not valid XML; unknown operation tags in an `editfile`
- a file in the mod that no `copyfile` installs (it never reaches the game)
- a `copyfile` name with capital letters (the game looks files up in lower case and never finds it); an `.effect` that includes one of the mod's own files (not found either)
- `copyfile` source missing; a file an earlier **mod** already put in, without `overwrite="yes"` (replacing a stock game file without overwrite is fine)
- `editfile` on a file that doesn't exist; find text not found, also when it's only found *before* the end of the previous find (finds run top to bottom, so the same text twice in a row fails); `insert` without position; `replace`/`insert`/`delete` before any successful find
- a `requirement` that isn't ticked; an `incompatibility` that is
- invalid XML in the mod, or in a stock xml file after the edits (only if it was valid before)
- Lua syntax errors in the mod, or in an edited stock `.lua` file
- models: `<frameevent>`/`<startevent>`/`<endevent>` outside any `<anim>` (never fires), `<anim>` inside `<anim>` (the "heroes turned into teapots" bug)

Warnings:
- Lua problems from lua-language-server (unknown globals checked against the game's own, wrong argument counts, unreachable code). For edited stock files only NEW problems are listed.
- file paths in the mod that exist nowhere (game, this mod or any ticked mod), allowing the engine's own swaps: `.tga`/`.png` → `.dds`, `.wav`/`.mp3`/`.ogg` → `.fsb`/`.ogg`, split frames (`x_tl.dds`, `x_c.dds`, ...), normal maps (`normal_rxgb_nospec.dds`)
- effect values the engine doesn't know (`space` other than world/entity/bone/unit/inherit, `alwaysvisibleinfog`)
- signals a mod listens to that neither the game nor any ticked mod ever sends (a misspelled trigger fails silently); `GetWidget` names nothing declares
- models: a `#cvar#` in a model path that nothing sets
- file name version, or a version written in the mod's own code, different from mod.xml version; a find that matches more than once

## The mod manager rules it follows
- `copyfile`: `name`, `source` (default = name), `overwrite` (`yes`/`newer`), `condition`
- `editfile` operations in order: `find`/`search`/`seek` (text, or `position="start|end"`; with both, the search starts there), `findup`/`searchup`/`seekup` (backwards), `insert` (`position` before/after, required), `add`, `replace`, `delete`, `findall`; content is the element text or `source="file in the mod"`
- order: ticked mods sorted by display name Z to A (lower case, spaces count), then repeated passes that place each mod once everything it requires or applies after is placed; `applybefore X` means X needs this mod first
