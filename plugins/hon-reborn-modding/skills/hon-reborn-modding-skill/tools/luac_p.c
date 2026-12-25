/*
 * luac_p.c - parse-only Lua 5.1 syntax checker, a stand-in for "luac -p".
 *
 * The Lua 5.1 source on GitHub (github.com/lua/lua, tags v5.1.x) has the core files but no luac.c,
 * so "luac" can't be built from it. This file does the one thing honcheck needs: load (parse) each
 * file without running it, print any syntax error and exit 1.
 *
 * Build (copy this file into the folder with the Lua 5.1 core files; lua.c, ltests.c and this
 * file are left out of the list, this file is named once at the front):
 *   gcc -O2 -o luac_p luac_p.c $(ls l*.c | grep -v -E '^(lua|luac_p|ltests)\.c$') -lm
 * Use:
 *   ./luac_p -p file.lua [more.lua ...]      (the -p is accepted and ignored, like luac -p)
 * honcheck finds it as tools/luac_p, or pass --luac <path>.
 */
#include <stdio.h>
#include <string.h>
#include "lua.h"
#include "lauxlib.h"
#include "lualib.h"

int main(int argc, char **argv) {
    lua_State *L = luaL_newstate();
    int i, bad = 0, files = 0;
    if (!L) { fprintf(stderr, "luac_p: cannot create Lua state\n"); return 2; }
    for (i = 1; i < argc; i++) {
        if (strcmp(argv[i], "-p") == 0) continue;
        files++;
        if (luaL_loadfile(L, argv[i]) != 0) {
            fprintf(stderr, "luac_p: %s\n", lua_tostring(L, -1));
            bad = 1;
        }
        lua_settop(L, 0);
    }
    lua_close(L);
    if (!files) { fprintf(stderr, "usage: luac_p -p file.lua [...]\n"); return 2; }
    return bad;
}
