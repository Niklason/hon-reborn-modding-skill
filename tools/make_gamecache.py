#!/usr/bin/env python3
"""make_gamecache.py - builds the small game-file cache that honcheck.py needs (runs on the PC side).

The game archive (heroes of newerth/resources0.jz, ~9 GB, zip with zstd entries) is too big to copy around.
This script writes a small zip with:
  names.txt      every file name in the game archive (for "does this file exist" checks)
  stamp.txt      size + mtime of the game archive (to notice a game update)
  files/<path>   every stock file that an active mod edits (editfile targets), plus any --extra paths
  ui_widgets.txt every widget/template name declared in the stock UI (.package / .interface files)
  ui_triggers.txt every game signal (trigger) name the stock UI listens to or fires
Usage: python3 make_gamecache.py <game resources0.jz> <mods dir> <out.zip> [--extra path ...] [--mod file.honmod ...]
By Niklason's mod tools (Nov 2026).
"""
import os, re, struct, sys, zipfile, zlib

try:
    import zstandard
except ImportError:
    zstandard = None
try:
    from compression import zstd as _zstd     # built into Python 3.14+ (Windows: no extra package needed)
except ImportError:
    _zstd = None


def read_entry(zf, fh, info):
    """Read one member; handles zstd (method 93) which python's zipfile can't."""
    if info.compress_type in (0, 8):
        return zf.read(info.filename)
    fh.seek(info.header_offset)
    h = fh.read(30)
    nlen, xlen = struct.unpack('<HH', h[26:30])
    fh.seek(info.header_offset + 30 + nlen + xlen)
    data = fh.read(info.compress_size)
    if info.compress_type == 93:
        if zstandard:
            return zstandard.ZstdDecompressor().decompress(data, max_output_size=max(info.file_size, 1))
        if _zstd:
            return _zstd.decompress(data)
        raise RuntimeError('no zstd: install the zstandard package or use Python 3.14+')
    raise RuntimeError('unknown compression %d' % info.compress_type)


def edit_targets(honmod_path):
    out = set()
    try:
        with zipfile.ZipFile(honmod_path) as z:
            xml = z.read('mod.xml').decode('utf-8', 'replace')
    except Exception:
        return out
    for m in re.finditer(r'<editfile\b[^>]*\bname\s*=\s*"([^"]+)"', xml):
        out.add(m.group(1).replace('\\', '/').lstrip('/').lower())
    return out


def main():
    a = sys.argv[1:]
    if len(a) < 3:
        print(__doc__)
        sys.exit(2)
    game, mods_dir, out = a[0], a[1], a[2]
    extra, mods = set(), []
    i = 3
    while i < len(a):
        if a[i] == '--extra':
            extra.add(a[i + 1].replace('\\', '/').lstrip('/').lower()); i += 2
        elif a[i] == '--mod':
            mods.append(a[i + 1]); i += 2
        else:
            i += 1
    targets = set(extra)
    for f in os.listdir(mods_dir):
        if f.lower().endswith('.honmod'):
            targets |= edit_targets(os.path.join(mods_dir, f))
    for m in mods:
        targets |= edit_targets(m)
    st = os.stat(game)
    zf = zipfile.ZipFile(game)
    infos = {i.filename.lower(): i for i in zf.infolist()}
    got, missing = 0, []
    widgets, triggers = set(), set()
    with open(game, 'rb') as fh:
        for name, info in infos.items():
            if not name.startswith('ui/') or not name.endswith(('.package', '.interface', '.lua', '.xml')):
                continue
            try:
                txt = read_entry(zf, fh, info).decode('utf-8', 'replace')
            except Exception:
                continue
            if name.endswith(('.package', '.interface', '.xml')):
                widgets.update(re.findall(r'<(?:\w+)\b[^>]*?\bname\s*=\s*"([^"]+)"', txt))
                triggers.update(re.findall(r'\bwatch\d*\s*=\s*"([^"]+)"', txt))
            for m in re.finditer(r'(?:RegisterWatch(?:Lua)?|UnregisterWatch|Trigger)\s*\(\s*([\'"])([^\'"]+)\1', txt):
                triggers.add(m.group(2))
    with open(game, 'rb') as fh, zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as o:
        o.writestr('ui_widgets.txt', '\n'.join(sorted(widgets)))
        o.writestr('ui_triggers.txt', '\n'.join(sorted(triggers)))
        o.writestr('names.txt', '\n'.join(sorted(i.filename for i in zf.infolist())))
        o.writestr('stamp.txt', '%d %d' % (st.st_size, int(st.st_mtime)))
        for t in sorted(targets):
            info = infos.get(t)
            if not info:
                missing.append(t)
                continue
            o.writestr('files/' + info.filename, read_entry(zf, fh, info))
            got += 1
    print('cache: %d names, %d edited files, %d targets not in the game archive (made by mods), %d widget names, '
          '%d signal names' % (len(infos), got, len(missing), len(widgets), len(triggers)))


if __name__ == '__main__':
    main()
