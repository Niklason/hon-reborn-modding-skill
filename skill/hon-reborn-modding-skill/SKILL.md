---
name: hon-reborn-modding-skill
description: Use when building, fixing or debugging Heroes of Newerth Reborn .honmod mods (UI Lua, options, keybinds, effects, models).
---

# HoN Reborn modding skill

Skill version: **1.0.4**. Installed as: **single skill**. Lessons that each cost real test rounds. Read the "Modding notes" section at the end before writing engine-facing code.

## Updates (always the first step, in every new chat)
People don't check for updates themselves, so you do it. The first time this skill is used in a chat, before anything else, setup included:
1. Read `https://raw.githubusercontent.com/Niklason/hon-reborn-modding-skill/main/version.txt` (with the shell, `curl -fsSL`, or else the web fetch tool). It is a public text file; nothing about the person is sent. It holds:
   - `skill=` the newest version of this skill
   - `tools=` the version in which the checker tools last changed
   - `new=` what's new, in one line
2. **Compare `skill=` with the "Skill version" above** as version numbers, part by part (1.0.1 is newer than 1.0, 1.10 is newer than 1.9).
3. **Compare `tools=` with `tools_version` in `settings.json`,** if the tools are installed. No `tools_version` there means the tools are old.
4. **Something is newer: say so at the top of your first reply, not at the end,** in one or two lines: which version they have, which is out, and the `new=` line.
   - **Installed as "plugin"** (see the line above): don't offer a skill card, that would give them two copies. Tell them to open **Plugins** in Claude (older apps: Customize → Plugins), find the `hon-reborn-modding` marketplace, open its **⋮** menu and click **Check for updates**, then start a new chat. In the Claude Code terminal: `/plugin marketplace update hon-reborn-modding`. The checker tools come with it.
   - **Installed as "single skill":** fetch the whole new file from `https://raw.githubusercontent.com/Niklason/hon-reborn-modding-skill/main/skill/hon-reborn-modding-skill/SKILL.md` and offer it, complete and unchanged, as a skill they can save. It replaces this one.
   - **Tools:** ask whether to update them too. On a yes, get them again (see "Checker tools"), run the selftest and save the new `tools_version`.
   - Then carry on with what they asked for. If they skip the update, don't ask again in this chat; the next new chat reminds them.
5. **Nothing newer:** say nothing about it.
6. **The file can't be read:** say in one short line that the update check didn't work, and carry on.

## First use: "Before we start" (do this before anything else)
Look for the saved setup first: `<game folder>\hon-modding\settings.json`. If it exists and its folders are connected, skip to the rules. Otherwise start with this welcome, in the person's language, as one message with short headings. Don't ask anything yet.

**Before we start** (the welcome; keep every point, keep it scannable):
- **What this is:** a modding partner for HoN Reborn. You describe a mod; I build it, check it, put it in your mods folder, give you test steps and read the game's log after your test.
- **What's needed for it to work:**
  - The Claude desktop app on the PC with the game (folder access only works there).
  - Settings → Capabilities → **Code execution and file creation** turned on (called **Create and edit files** in newer apps).
  - Access to two folders, which I'll ask for next: your game folder and your Documents\Juvio folder (read-only).
  - HoN Reborn's mod manager, which you already use to tick mods and click Apply.
- **Highly recommended extras:**
  - **Checker tools** (free, plain Python, from this skill's GitHub repo). These are scripts **I run, not you**: you never run anything yourself, I only need the folder access from setup. They need Python 3, which I usually have on my side already. They simulate the mod manager's Apply with all your ticked mods and catch broken finds, missing files, misspelled names and model mistakes **before** you test, and sort the game's own log noise from real new errors. Just say "get the checker tools" and I'll set them up.
  - **lua-lsp plugin** (made by Anthropic, in Claude's plugin directory): catches Lua typos and wrong arguments before you test.
  - **GitHub** (optional, can be set up later): free hosting for your released mods, so players get automatic updates through the mod manager.
- **What works well, and what doesn't:** strong at new UI, HUD helpers, lobby helpers, saved data, fixing mods after patches and visual swaps with the game's own art. Weaker at pixel-perfect layout (I can't see your screen) and sounds. Not tried yet: avatars/skins with new art, map changes. Won't work: gameplay changes (they run on the server), mods other players must also install, anything using hidden information.
- **Recommended model:** this skill was built and tested with **Claude Opus 5.5** at **High** effort. Lighter models or lower effort can work for small mods but make more mistakes in game files.
- **Updates:** I check for a newer version of this skill and its tools at the start of every new chat, by reading a public file on GitHub (nothing about you is sent), and offer it when there is one.
- **How testing works:** after every build you get numbered steps (close the client, open the mod manager, tick the new file, click Apply, start the client). During or after a game, just say "check the log" and I read it live.
- **Safety:** no cheats, no game exe/DLL patching, nothing that uses information the game hides from players; other people's mods are only changed if you ask; files are never deleted, old builds are moved to `old versions`.

Then do the setup:
1. Ask the person three things:
   - Their **author name** for mods.
   - Where the game is installed: the folder that holds `heroes of newerth`. The game's installer default is `C:\Users\<name>\AppData\Local\Juvio` (AppData is hidden in Explorer, so many people don't know it's there); some people choose their own folder.
   - Where their **Documents\Juvio** folder is (default `C:\Users\<name>\Documents\Juvio`).
   - Which **mod manager** they use. The rules here are written for HoNR_ModMan (it lives in the game folder and creates `extensions\`). Another manager or launcher may keep mods and its merged result elsewhere: find out where before building, and adapt every `extensions\...` path below.
   If the folder tools can already see the defaults, check them first and just ask "is this it?". Otherwise give the default paths so they can paste them.
2. Ask for access to **exactly these two folders and nothing else**. Never ask for a whole drive, the user folder or the home folder. Request the Documents\Juvio folder **read-only**. Tell them in one line each why:
   - **Game folder (read + write):** read the game files so edits match the live game exactly; put finished mods in `extensions\mods` and move old builds to `extensions\mods\old versions`; read what the mod manager actually applied; check a new mod against all their ticked mods.
   - **Documents\Juvio (read-only):** read `console.log` after each test so they don't need screenshots, plus the mods' saved data (`luadata`), keybinds and settings.
3. **Checker tools (highly recommended):** offer to set them up now (see "Checker tools"). If they say later, remind them once when their first mod is built, then not again.
4. **lua-lsp:** if the plugin isn't active in this session, recommend it once in one line. Don't repeat it after that.
5. **GitHub (recommended, can be skipped).** Explain in a few lines: putting released mods on GitHub is free, gives players automatic updates through the mod manager, and is a backup. Then ask whether to set it up now or later:
   - **Now:** they need a free GitHub account (they create it and sign in themselves; Claude never types passwords) and one public repo for their mods, e.g. `<name>-hon-mods`. Ask for the account name and repo name, walk them through the "Connecting" steps under "Publishing to GitHub", then test the automatic upload route once (see "Publishing to GitHub").
   - **Later:** fine. Tell them they can say "put <mod> on GitHub" any time a mod is ready.
6. Create the folder `<game folder>\hon-modding` and save `settings.json` there: `{"author": "...", "game": "...", "documents": "...", "tools": "installed" or "later", "tools_version": "...", "github": {"user": "...", "repo": "...", "upload": "..."} or "later", "private": [], "github_hinted": []}`. Never ask again unless a path stops working.

If no folder tools exist in this session (plain chat), say once that the full workflow needs the Claude desktop app with folders connected, then help as a guide only.

## Checker tools
Optional, highly recommended. Repo: https://github.com/Niklason/hon-reborn-modding-skill (folder `tools/`).

**Getting them** (when the person asks, e.g. "get the checker tools"):
1. **Installed as "plugin":** the files are already in the `tools` folder next to this SKILL.md; copy them into `<game>\hon-modding\tools\`. **Otherwise, or if that folder can't be read,** download every file in the repo's `tools/` folder (`honcheck.py`, `make_gamecache.py`, `logerrors.py`, `selftest.py`, `luac_p.c`, `game_lua_globals.txt`, `README.md`) into the same place. Get them only from that repo, nowhere else. Never download or run an .exe.
2. **Python 3 is required.** Find where it runs: the shell on their computer if it has `python3` with `zstandard` (install it with pip if missing), otherwise Claude's own workspace with the needed files brought over. If neither has Python, tell them plainly that the tools need it and how to get it: install Python 3 from python.org/downloads, tick **Add python.exe to PATH**, then `pip install zstandard` (not needed on Python 3.14+). Never ask them to run other commands unless they want to.
3. Build the cache with the selftest's extra files, then run `selftest.py`. Call the tools installed only when every test that ran passed (`N of N self-tests passed`, no `MISS`). Save `"tools": "installed"` in settings.json, and `"tools_version"` = the `tools=` value from the repo's `version.txt`.
   - **Lua tests skipped** (e.g. `26 of 26 ... 4 skipped`) means `luac 5.1` and/or `lua-language-server` aren't in that shell. The tools are installed, but their Lua checks are off, and that matters: almost every HoN mod's logic is Lua, and one Lua mistake breaks the whole script or makes a feature silently do nothing, which otherwise only shows up after a full test round in the game. `luac` catches syntax errors (a missing `end`, a typo like `= =`); `lua-language-server` catches misspelled game functions, wrong argument counts and dead code. So recommend adding them, in a couple of lines with that reason, and ask first (official sources only, never an .exe):
     - **lua-language-server:** the Linux x64 release from github.com/LuaLS/lua-language-server/releases, unpacked into `tools\luals\` (honcheck finds `tools/luals/bin/lua-language-server` by itself).
     - **luac 5.1:** the shell's package manager (`lua5.1`, gives `luac5.1`) if it works there. Otherwise build the parse-only checker that ships in `tools\luac_p.c`: get the Lua 5.1 core files from Lua's official repo (github.com/lua/lua, tag `v5.1.1`; it has no `luac.c`, which is why `luac_p.c` exists), copy `luac_p.c` into that folder and build `tools\luac_p` with the command at the top of `luac_p.c` (needs `gcc`; if the shell has none, build it in Claude's own Linux workspace with `-static` added and copy the binary into `tools\`). honcheck and the selftest find `tools\luac_p` by themselves.
     - Then run the selftest again: with both it should say `30 of 30`.
   - If they skip that, do the Lua checks another way each build: `luac5.1 -p` and lua-lsp wherever they are available (for example Claude's own workspace).
4. Exact commands are in `tools/README.md`.

**Using them** (once installed). Claude runs every tool itself; never ask the person to run a script or command. They only need to have given the folder access:
- If the tools were downloaded before skill version 1.0.3, download them again: the old checker could pass a mod that the mod manager then rejects (two finds in a row for the same text). Run the selftest afterwards.
- Before every build is handed over: rebuild the cache if the game updated or the mod edits new stock files (`--mod`), then run `honcheck.py` with their mods folder and `startup_settings.json`. Exit 0 = no errors. Fix every error and read every warning. Use `--previous <last build>` and show the person what changed.
- If a mod "applied" but behaves as if it didn't: `honcheck.py --compare <game>\extensions\resources0.jz` shows whether the simulation matches what the mod manager wrote.
- After a test: `logerrors.py` on console.log, and only treat the NEW errors as the mod's.
- If a check ever looks wrong, prove it with `selftest.py` before trusting or changing it. A check that has never been seen to fail is not a check.
- Without the tools, do the same checks by hand (Workflow step 4) and say once that the tools would catch more.

## Live troubleshooting
- **console.log is written while the game runs.** When the person says "check the log" (mid-game, in practice, in a replay), read it right away; they don't need to close anything. It is wiped at the next client start, so read it before they restart.
- **Tag every log line** a mod prints: `println('[ModName] what happened: ' .. tostring(value))`. Then filter the log for that tag and the mod's `.lua:<line>:` errors, and ignore the game's own noise.
- **"Did it even apply?" comes first.** Before touching code: is the mod ticked (`startup_settings.json`), are its files in `<game>\extensions\resources0.jz`, and does the mod manager's log in `<game>\logs\` show errors for it?
- **Don't know what the game sends? Ask the game.** Build a separate log-only probe mod that prints exactly the values in question, have the person play once, read the answer from the log. Never put probe code in the feature mod.
- **New vs known errors:** some stock errors appear in every session (e.g. `kill_log.lua:327: invalid Interface`). Compare with a log from before the mod was installed before blaming the mod.
- **When the test result is unclear,** ask for the one thing that settles it (which game mode, what they clicked, when it happened) instead of guessing, then add a log line for it in the next build.
- **Clean up:** temporary log lines and probe mods come out once the feature is confirmed working.

## Prove it before fixing it (no shortcuts)
Fixes built on "probably" cost the person a test round each. For every bug, and for every new thing that depends on how the game behaves:
1. **Read the log of the match they mean first:** what did the mod do, what did the game load, what failed.
2. **Find the rule in the game's own files** (how the stock UI scripts, layouts and effects do the same thing) and follow it to the end, not just until a theory fits.
3. **Check that the log agrees with the cause:** which team, which file, which moment. A cause the log contradicts is wrong.
4. **Change one thing at a time.** With two changes in one build nobody knows which one worked.
5. **If files and log can't settle it, don't ship a guess as a fix.** Make a log-only probe mod that answers the question, and say that's what it is.
6. **Say what is proven, and by what,** and what only the person's own eyes can confirm. Never call something fixed before it was seen working in the game.

## Setting expectations
When a request falls in one of these, say so up front in one or two lines, then help:
- **Strong:** new UI (windows, panels, buttons, hover cards, menu-bar icons, chat helpers, Mod Options pages, keybinds), HUD helpers (timers, labels, health-bar markers, range rings), lobby and hero-select helpers, data saved between games, fixing mods broken by a patch, porting old HoN mods, visual swaps that re-use the game's own effects, models, textures and shaders.
- **Weaker, more test rounds:** exact layout (ask for screenshots), sounds (a sound cut short on first play is unsolved), anything only testable against enemies (no bots: needs real matches).
- **Not tried yet:** avatars/skins with new art (re-using or recolouring the game's own textures is the safe start; new 3D models or drawn art must come from the person), map changes. Say it's untested and build a small proof first.
- **Won't work:** gameplay/balance changes via entity files (server-side, they only seem to work in practice games), anything other players must also install, anything using hidden information or touching the game's exe/DLLs.

## Safety rules (always)
- **No cheats.** No memory reading, no editing or patching `juvio.exe` or the game's DLLs, no injected code. Mods only change the game's data files through the mod manager.
- **Only use what a player can see anyway.** If some data reaches the UI that the game hides from players (for example anything about enemies in fog), a mod must not use it.
- **Other people's mods:** reading them is fine. Never change one unless the person asks. Credit the original author: `author="<original>, fixed by <name>"`.
- **Never delete files.** Move old builds to `extensions\mods\old versions\<ModName>\`.

## Where things are
Defaults: game `C:\Users\<name>\AppData\Local\Juvio`, documents `C:\Users\<name>\Documents\Juvio`. Always use the paths saved in `settings.json`. Everything under `<game>\extensions\` and `<game>\startup_settings.json` belongs to the HoNR_ModMan mod manager, not to the game itself; with another manager, find its equivalents first.
- Game data: `<game>\heroes of newerth\resources0.jz`. It's a zip (~9 GB), and many entries are zstd (compress type 93). Plain zip readers can't open those entries: read the entry's local header, then decompress it with zstd.
- Mods: `<game>\extensions\mods\*.honmod`. The mod manager writes the merged result to `<game>\extensions\resources0.jz`. Check there whether a mod was applied at all.
- The mod manager keeps on/off per **file name** in `<game>\startup_settings.json` (`mods_state`; `applied_mods` = the last apply). **A new version under a new file name starts unticked.**
- Logs: `<Documents\Juvio>\extensions\console.log` (UTF-16LE, overwritten at every client start, so read it before they restart). `println(...)` from mod Lua lands there; Lua errors look like `/ui/scripts/...lua:LINE: message`.
- Also there: `startup.cfg` (UTF-16, `SetSave` lines), `bindings/shared.json` (keybinds), `luadata/*.ldb` (saved mod data).

## Hard rules
1. **Hook into `.package` files, never `.interface` files.** Interface edits are not picked up. In-game: insert before `</package>` in `ui/hd_ui/sections/purchase_popout.package`. Main menu: `ui/fe3/sections/matchmaking.package`. Never put a `<lua file>` in `ui/fe3/main.interface` or at the top of `ui/fe3/triggers.package`.
2. **New files need `<copyfile>`.** A file in the .honmod zip without a copyfile line never reaches the game.
3. **Finds must match the live file exactly once**, and the finds inside one `<editfile>` must be in file order. The mod manager searches on from the END of the previous match: never find the same text twice in a row, continue with the next anchor. Pull the real file from the game first and write the patch against it. Prefer `<insert position="before|after">` over big `<replace>` blocks.
4. **Options go through OptLib** (`ui/scripts/shared/options_manager.lua`), never `game_options.json` (editing it breaks the whole mod):
   - Defaults: insert after `local function Init()` with `if not Cvar.GetCvar(x) then SetSave(x, v, type) end`.
   - UI: insert after `-- SAME_TAB_MOD_OPTIONS_INSERT_AFTER_THIS` a table `{ title = '...', options = { ... } }`.
   - Styles: `options_checkbox`, `options_slider` (minvalue/maxvalue/step/defaultvalue), `options_dropdown` (template `options_dropdown_item`, values `{ {['v'] = 'Label'} }`), `options_keybind`.
   - Add `<requirement name="OptLib" version="1.2-*" />`.
5. **Keybinds:** declare `<trigger name="X" />` in a package, watch it on your own widget, create the default once in options Init with `Cmd(string.format('GameBind %s %s %s %s %s %s %s %s', name, 'TriggerToggle', 'X', 'BUTTON', 'game', 'CTRL+X', 'INVALID', 'false'))` ('false' keeps the player's own later choice), and add an `options_keybind` row so it can be rebound.
6. **Register watches on a hidden 0x0 panel of your own**, not on the interface, so you don't clobber the game's handlers. The interface variable is `object` (stock scripts do `local interface = object`).
7. **No curly braces in package/template attributes.** Template placeholders eat them. Put logic in a .lua file.
8. **Version bumps:** only change `version=` on `<modification>`, never the `<?xml version="1.0"?>` header ("missing or corrupted mod.xml").
9. **Text sizes come from the game's styles** (`ui/hd_ui/styles.package`), never from a mockup: h2 = dyn_bold_13, h3 = dyn_bold_12, h4 = dyn_bold_11, text_base = dyn_10, text_label = dyn_9. Use what the neighbouring stock labels use, or smaller.
10. **Only client-side things work in real games:** UI Lua, effects, models, textures, shaders. Edits to entity files (abilities, items) only seem to work in practice games, because those run the server on your own PC.
11. **Chat lines** via `Cmd('LocalChat ' .. text)`: no square brackets (read as a formula: EXPR_ERROR).
12. **Saving data:** `Database.New('Name.ldb')`, change the table, then `:Flush()`.
13. **File names in lower case.** The game lower-cases every path before it looks a file up, so a file shipped as `Ring.effect` is never found. This also goes for values put into `#cvar#` paths.
14. **Every `.effect` in a mod is one complete file.** An `<include>` of the mod's own `.package` inside an effect is not found by the game.
15. **One version everywhere:** mod.xml, the file name and any version written in the mod's own code (`VERSION = '...'`, "loaded 1.2"), or the log names the wrong build.

## Finds that survive game patches
Most mods break on a patch because a find is too long: the game reformats a line or drops one attribute and the text no longer matches. Anchor on the smallest thing that stays.
- **Layout files (`.package`, `.interface`):** anchor on one unique attribute, usually the widget's `name="..."`, then step to where the edit goes. `<findup>` searches backwards.
  - insert before a widget: `<find>name="X"</find><findup><![CDATA[<]]></findup><insert position="before">`
  - insert after a self-closing widget: `<find>name="X"</find><find><![CDATA[/>]]></find><insert position="after">`
  - add an attribute: `<find>name="X"</find><findup><![CDATA[<panel]]></findup><insert position="after"> attr="..."`
  - change one attribute: `<find>name="X"</find><find>noclick="1"</find><replace>...`
  - no name on the widget: use a unique attribute value, a comment or a named neighbour, then step from there.
- **Lua:** anchor on the function name only (`function Thing:DoIt(`, then `)`), never the whole parameter list or a long statement.
- **Model files (`.mdf`) are the exception:** keep the exact `<anim ...>` tag. A find that adapts and lands wrong there breaks the hero's model, so a model edit should fail instead.
- **Hide or change things by the game's own list or container** when the stock UI has one, not by a fixed list of names that grows with every patch. Check how big that container is first: a rule applied to the whole menu hits everything.
- Keep every mod self-contained. Moving fragile code into another mod only makes that one break instead.

## Workflow
0. The update check has been done in this chat (see "Updates"). If not, do it now.
1. Check whether a mod for this already exists in their mods folder before building a new one.
2. Pull the real game files, write the patch against them.
3. Header: `application="Heroes of Newerth Reborn" appversion="*" mmversion="*"`, author from `settings.json`.
4. Check before handing over:
   - mod.xml and every XML file parse.
   - Every file in the mod has a `<copyfile>` line.
   - Every find matches the live game file exactly once, in file order, also with the person's other ticked mods applied before it (read `startup_settings.json` for which are ticked).
   - Every `.lua` file compiles (`luac5.1 -p`); Lua inserted into stock files is checked wrapped in a function.
   - With lua-lsp (or lua-language-server) available: run it on every `.lua` file of the mod, Lua 5.1, and fix real problems (unknown names that aren't game functions, wrong argument counts, unreachable code). Game functions it doesn't know are expected: check those names against the stock UI scripts instead.
   - Compare with the previous build and list what changed, so nothing unintended slips in.
   - With the checker tools installed: run `honcheck.py` too (see "Checker tools"); it does all of the above and more.
5. Versions: `x.y.z` = test build (may be broken), `x.y` = confirmed working. Only bump the minor version once the person confirms it works. First public release = 1.0.
6. Install: put the new file in `extensions\mods`, move the old build to `old versions`.
7. Test steps, numbered, every time:
   1. Close the game client.
   2. Open the mod manager.
   3. Tick the new file (new files start unticked).
   4. Click the mod manager's **Apply**.
   5. Start the client and test.
8. After the test, read console.log yourself (see "Live troubleshooting"; with the tools, `logerrors.py`) before guessing.
9. When something crashes with no clear cause, split the change into two test builds.
10. Need to find out what the engine sends? Make a separate log-only probe mod, never probe code inside the feature mod. Remove temporary log lines once a feature is confirmed.
11. When something breaks, find out why and write the lesson in `<game>\hon-modding\my-notes.md` (create it if missing). Read that file too before building: it holds what this person's own tests taught.

## After a game patch
When the person says the game was patched, or mods broke after an update:
1. Rebuild the cache with `make_gamecache.py`, then run `honcheck.py` on every ticked mod: that shows what broke. Do it from outside the game, without waiting for a test.
2. **Read the official patch notes against each mod.** Numbers a mod copied from the game (cooldowns, damage, prices) still apply without an error, but are now wrong. Look up every hero and item the notes name in the mods' code. When copying numbers from an ability, read its `<modifier>` blocks too: upgrades often have their own values.
3. Shorten the finds that broke instead of pasting in the new long line (see "Finds that survive game patches").
4. One new test build per broken mod, each through honcheck, then ONE list of test steps for all of them. Other people's mods: list what broke, change them only if asked.
5. After the first start, run `logerrors.py` on console.log for errors no file check can see.

## Publishing to GitHub
**Connecting (walk the person through it if not done; full guide in the repo's GITHUB.md):**
1. github.com: free account (they sign in themselves), **New repository**, Public, tick **Add a README file**, **Create repository**.
2. Claude: **Customize → Connectors → GitHub Integration → Connect**.
3. Same panel: **Install on GitHub** next to **Claude GitHub App** → their account → **Only select repositories** → the mods repo → Install/Save. Without this step Claude can only read the repo, not upload.
4. Same panel: **Check repository status** → pick the repo → all three checks done.
Usually no plugin is needed. Backup if uploads still fail: the official **github** plugin (by GitHub) from Claude's plugin directory; they sign in to GitHub when it asks, then start a new chat.

**How Claude uploads:**
1. **Automatic** (save `upload: "auto"`): if this session has a tool that adds a GitHub repo to the session with push/write access, call it for `<user>/<repo>` with push access, clone the repo into the workspace, copy the release files in (bring them from the game folder to the workspace if they only exist on the person's computer), commit with a message like `<ModName> <version>`, and push to `main`. Never force-push, never rewrite history, never touch files outside the mod's own folder and the top README.
2. **If there is no such tool but the official GitHub plugin's tools are present:** use them to create or update the files in the repo (one commit per release, same files and message as above).
3. **If upload access is refused:** relay the reason in plain words and point to the connecting step it names (usually step 3, then the plugin backup). Don't retry the same call; offer the manual route meanwhile.
4. **Manual** (save `upload: "manual"`): prepare the exact folder in `<game>\hon-modding\github\<repo>\` and give the steps: on github.com open the repo, **Add file → Upload files**, drag in the mod's folder, **Commit changes**.
5. **Verify after every upload:** fetch `https://raw.githubusercontent.com/<user>/<repo>/main/<ModName>/version.txt` and check it shows the new version (GitHub can take a minute to update it). Say clearly if it doesn't.

**Repo layout:** one folder per mod: `<ModName>/<ModName>.honmod` plus `<ModName>/version.txt` (only the version number, e.g. `1.0`), and a short `README.md` at the top listing the mods.

**Release build mod.xml:**
```
weblink="https://github.com/<user>/<repo>"
updatecheckurl="https://raw.githubusercontent.com/<user>/<repo>/main/<ModName>/version.txt"
updatedownloadurl="https://raw.githubusercontent.com/<user>/<repo>/main/<ModName>/<ModName>.honmod"
```

**Rules:**
- **File names on GitHub never change** once released (`<ModName>/<ModName>.honmod`): the mod manager's updater breaks otherwise. The version lives in mod.xml and version.txt, not in that file name.
- **Test builds leave `updatecheckurl` and `updatedownloadurl` empty,** so the mod manager doesn't replace the test build with the released one.
- **First public release is 1.0.** Remove test-build changelog entries before it; keep changelog entries from 1.0 on.
- **Local and GitHub must match:** version.txt = mod.xml version, and the newest build always has the highest version.
- **Before every upload, list exactly which files go up and ask.** Never upload a mod on the `private` list (ask once per new mod whether it's private), never game files, never `.exe` files, never anything with passwords or tokens.

**Reminders:** if a mod is confirmed working (an `x.y` version, or the person says it's done or nearly done) and it isn't on GitHub yet, mention it once in one line at the end of the reply, e.g. "<Mod> looks ready: want it on GitHub?". Then add the mod to `github_hinted` and don't bring it up again for that mod unless they ask, or a new confirmed version comes out that differs from the GitHub one. Never nag; one line, never a question that blocks the work.

## Modding notes
Lessons from building .honmod mods for HoN Reborn with Claude. Every rule here cost at least one failed test round.
Tags: **[CONFIRMED]** seen in a real game or read in the game files; **[INFERRED]** best explanation, not proven.

### Game data facts
- `BaseHealth0` = Legion base, `BaseHealth1` = Hellbourne base. The dying base's last update is about 0.5 %, never 0: treat under 5 % as destroyed.
- Slots 0-4 = Legion, 5-9 = Hellbourne (`AlliesAndEnemies*`, `ScoreboardPlayer*`). `Team` trigger: 1 = Legion, 2 = Hellbourne.
- `ScoreboardPlayer*` names fire once at game load, often before `MatchmakingFoundMatch` / `EndGame(false)`. Never wipe names on reset; `AlliesAndEnemiesPlayerInfo` is the more reliable name source.
- `MatchmakingFoundMatch` gives a nil match id. `PostMatchSummary` (main menu) carries the real id after the game.
- The in-game UI loads once per session: reset per-game state at the start of each game (`MatchmakingFoundMatch` or `EndGame(false)`), not at load.
- Match time: `MatchClock` (seconds, negative before the horn) is better than `MatchTime` (ms).
- Not every Lua library exists: `os` is nil in the game's Lua.
- Hero data: `GetHeroesList()` gives `name` (Hero_X), `displayName`, `heroIcon`, `attribute`, ratings, `productId`.

### Where a mod's Lua may load
- **Safe:** a `<lua file>` plus a hidden panel with `onloadlua`, inserted before `</package>` in `ui/fe3/sections/matchmaking.package` (menu) or `ui/hd_ui/sections/purchase_popout.package` (game).
- **Never:** a `<lua file>` in `ui/fe3/main.interface` (never ran) or at the top of `ui/fe3/triggers.package` (ran, but the stock Bans panel then broke).
- Each UI script runs in its own environment that falls back to the real globals. To replace a global for everyone, assign it in `getfenv(0)`.
- **Watches are per interface.** The health bars over units live in their own interface: watches, `onframe` and `Sleep` on widgets inside them never fired. Put a clock in your own `.package` with a hidden watcher panel (included from purchase_popout.package) watching `MatchClock`; that code may set widgets in the health bars.
- **Never `Sleep` or recolour the game's own health bar widgets:** builds that did crashed the game. On health bars only use `SetVisible` / `SetWidth` / `SetColor` on your own template widgets.

### UI lessons
- **Textures are stored upside down.** A `.dds` read from resources0.jz must be flipped top to bottom to look like it does in game.
- **A zero-size panel inside a `float` row still breaks the row.** Put hidden helpers somewhere without layout.
- **A panel added after a `float` sibling inherits its x.** Line it up from Lua with `SetAbsoluteX(...)` if needed.
- **Built-in dropdowns draw on top of other panels** whatever their order in the file. Fix overlaps by positioning, not draw order. [INFERRED]
- Main-menu full-screen panels end 6.0h above the bottom of the screen (the bottom bar is 6.0h tall).
- Fonts: `dyn_*` fonts scale with the screen; dyn_bold_13 is already big at 1440p. Label colour codes like `^389` (three digits 0-9) colour parts of a label; set the label colour to white so they show true.
- **Text next to a line needs room:** keep text at least 0.6h off any line or edge you add.
- Mockups: the game's fonts (`core/fonts/*.ttf`) and textures can be pulled from resources0.jz. Mockups built from the game's own art look like they belong; PC fonts at pixel sizes say nothing about dyn_* sizes.
- Make it colourblind-safe: colours that also differ in brightness, and no red/green pairs that carry meaning.
- Useful calls: range ring like on hover `widget:UICmd("ShowRangeIndicator('<def>', '<level>')")` / `HideRangeIndicator()`; fading text with label `FadeIn(ms)`, `Sleep(ms, fn)`, `FadeOut(ms)`; `GetScreenWidth()` / `GetScreenHeight()`; `IsInputCursorInsideWidget(widget)`.

### Effects and models
- Particle system `space` accepts `world`, `entity`, `bone`, `unit`, `inherit`. Anything else (`global` included) is silently read as `world`. [CONFIRMED]
- `alwaysvisibleinfog` on an effect does nothing (the engine never reads it). [CONFIRMED]
- A model event can only run these commands: `EventUITrigger`, `PlayAnimation`, `PlaySound`, `PlaySoundLinear`, `PlaySoundLooping`, `PlaySoundLoopingLinear`, `PlaySoundStationary`, `PlaySoundStationaryLinear`, `PrecacheSound`, `StartEffect`, `StartModelPanelEffect`, `StopEffect`, `StopSound`. Console commands like `Set` or `Trigger` do nothing there. [CONFIRMED]
- `<frameevent>` outside an `<anim>`, or an `<anim>` inside another `<anim>`, never fires (the old "heroes turned into teapots" bug). Check for both before shipping.
- **Sounds are `.fsb` files since patch 0.13.8** (19 Dec 2026), but are still referenced by their old `.wav`/`.ogg` names; the game swaps them itself. A mod's `.ogg` can't replace a stock sound that exists as `.fsb`. [CONFIRMED]
- Sounds cut off on first play: preloading with `<lua file=... references="/path/sound.ogg">` was tried and did not reliably fix it. Unsolved.

### Mod manager
- On/off is stored per file name in `startup_settings.json`; a new file name starts unticked.
- Check what really got applied by listing `extensions/resources0.jz`.
- Several mods can edit the same file as long as their finds don't overlap.
- **Wait until Apply is completely done before starting the game.** The manager removes the old merged file before it writes the new one, so a game started too early runs with no mods at all, and console.log shows no error for it. The more files a mod has, the longer Apply takes: keep the count low.
- HoNR_ModMan compares only the first three numbers of a version (1.2.3.4 = 1.2.3.5 to its updater), refuses mod updates over 25 MB, and since 2.0.2 refuses a mod without `application="Heroes of Newerth Reborn"` in mod.xml. [CONFIRMED]
- An open manager window writes its own copy of `startup_settings.json` when it closes. Never change that file while the manager is open.
- `.ldb` files (`Documents/Juvio/extensions/luadata`): the game writes them again when it closes, so only edit them while the game is closed, and keep a backup.
- LDB format: byte 1 = table (u32 count, then key/value pairs), 2 = string (u32 length + UTF-8), 3 = double, 4 = bool. Little endian.

### Lua checking
- `luac5.1 -p` checks syntax only. `lua-language-server --check=<folder> --checklevel=Warning --check_format=json` finds misspelled globals, wrong argument counts and unreachable code.
- It can't check code inserted into stock files through mod.xml (those are fragments).

### Process lessons
- **Test on the real data** the mod reads, with a real scenario, and check coverage (how many items get a value), not only that the code runs on made-up data.
- **Test every phase,** not just the start: before and after the player's own action, and when the situation changes under the mod.
- **Check how the game itself shows a state** (whose turn it is, what is selected) and use the same value. Similar-looking values often mean something else.
- **Automatic actions must never undo a player's choice.** Act once, only change when that choice becomes impossible, never touch what the player chose by hand.
- **Act on a trigger at once.** Any wait loses races; handle data that isn't ready with quick retries afterwards, and check that the action went through.
- **Before building on a data source, check what it actually returned** in console.log, and look at how the stock UI gets the same data.
- **Never let a single max/min of data drive a decision.** Use percentiles and require repeats.
- **Nothing a render starts may trigger the same render again** in an endless loop. If it can fail, wait before retrying.
- **Store only what the user changed,** never a full copy of the defaults (otherwise newer defaults never reach them).
- **Filters that stack can leave nothing.** Lists the player relies on should show the best N, not only the "good" ones.
- **A number labelled as a chance must really be one** (two sides adding up to 100 %).
- **Never show a guess as a fact** when the game itself can confirm it. If it can't be confirmed, show nothing or mark it as an estimate.
- **A list that arrives late may confirm an event, never start one.** After a unit comes back into view its data catches up in pieces, and those changes are not things that just happened.
- **Rare cases can have no data at all.** Have a wider fallback instead of showing nothing.
- **Never gate work on a saved "done" flag when the data it made isn't saved too.** Menu scripts reload after a match: globals can survive while file locals start empty.
- **When wrapping a stock function, check that it isn't your own wrapper already,** or a reload wraps it twice.
- **An added column or label must take its room from something that has room,** or the whole row gets wider than its frame.
- **Test with long player names** and shrink or cut the text to fit.
- **A mock returns what you hope the game returns.** Before building on a game function nobody has used yet, log its real answer once.
- **Read only fields that exist.** Asking a trigger object for a field it doesn't have prints a complaint to the log every time, thousands of lines in a match.
- **Before a build gets a confirmed `x.y` version,** search it for `println`, debug switches and "TEMP", and update the description if the mod now does something else.
- **Before changing a timing or a number, look up why it was chosen.** Otherwise an old bug comes back.
- When a fix feels like a workaround, find the real cause.
- Say clearly when something was never confirmed in a real game.
