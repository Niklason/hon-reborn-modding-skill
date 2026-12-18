#!/usr/bin/env python3
"""logerrors.py - lists the script errors in the game's console.log (Niklason's mod tools, Nov 2026).

Run it after every install, once the game client has been started: a Lua error that wasn't there before
means the new install broke something at run time, which no file check can see (a mod once broke the
stock Bans panel that way and the only sign was "ban_list_shared.lua:73: attempt to index local 'banObj'").
Errors listed in KNOWN have been seen without any change of ours and are shown separately.
Usage: python3 logerrors.py <console.log>
"""
import re, sys
from collections import Counter

KNOWN = {
    '/ui/scripts/game/kill_log.lua:327: invalid Interface',      # stock, seen in every session
}
PAT = re.compile(r'(\.lua:\d+:|attempt to (index|call|compare|perform|concatenate)|stack traceback|\[string ")')


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    raw = open(sys.argv[1], 'rb').read()
    text = raw.decode('utf-16-le', 'ignore') if raw[:2] in (b'\xff\xfe',) or raw[1:2] == b'\x00' else raw.decode('utf-8', 'ignore')
    errs = Counter(l.strip() for l in text.splitlines() if PAT.search(l))
    new = {e: n for e, n in errs.items() if e not in KNOWN}
    old = {e: n for e, n in errs.items() if e in KNOWN}
    print('%d script error lines: %d NEW, %d known' % (sum(errs.values()), sum(new.values()), sum(old.values())))
    for e, n in sorted(new.items(), key=lambda x: -x[1]):
        print('  NEW   %3dx %s' % (n, e[:200]))
    for e, n in old.items():
        print('  known %3dx %s' % (n, e[:200]))
    sys.exit(1 if new else 0)


if __name__ == '__main__':
    main()
