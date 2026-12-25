# HoN Reborn Modding

Teaches Claude how to build, fix and check `.honmod` mods for Heroes of Newerth Reborn. You describe the mod; Claude builds it, checks it against the real game files, puts it in your mods folder and reads the game's log after you test.

**Use it:** start a new chat in the Claude desktop app on the PC with the game and say "build me a HoN mod that …". Claude asks for your game folder and your Documents\Juvio folder (read-only) the first time.

**Install in the Claude Code terminal:** `/plugin install hon-reborn-modding --marketplace Niklason/hon-reborn-modding-skill`

**Included:** the skill and its checker tools (plain Python, run by Claude, not by you).

**Data:** the skill reads a small public version file on GitHub to see if there's an update. Nothing about you is sent.

Don't also save the single skill from the same repo, or Claude gets two copies. Full guide: https://github.com/Niklason/hon-reborn-modding-skill
