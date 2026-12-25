#!/usr/bin/env python3
"""Rebuild the plugin copy and the zip from skill/ and tools/. Run before every push.

  python3 .github/build_plugin.py          rebuild
  python3 .github/build_plugin.py --check  only check that everything matches (exit 1 = rebuild needed)

Edit skill/ and tools/ only. plugins/ and the zip are made from them.
Release: raise "Skill version" in SKILL.md and skill= in version.txt (and tools= if tools/ changed).
"""
import io, json, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / 'skill/hon-reborn-modding-skill/SKILL.md'
PLUGIN = ROOT / 'plugins/hon-reborn-modding'
OUT = PLUGIN / 'skills/hon-reborn-modding-skill'
ZIP = ROOT / 'hon-reborn-modding-skill.zip'

text = SKILL.read_text(encoding='utf-8')
version = re.search(r'Skill version: \*\*([0-9.]+)\*\*', text).group(1)
info = dict(l.split('=', 1) for l in (ROOT / 'version.txt').read_text(encoding='utf-8').strip().splitlines())
if info['skill'] != version:
    sys.exit(f"version.txt says skill={info['skill']} but SKILL.md says {version}")
single, plugin = 'Installed as: **single skill**', 'Installed as: **plugin**'
if text.count(single) != 1:
    sys.exit(f'SKILL.md must contain "{single}" exactly once')
semver = '.'.join((version.split('.') + ['0', '0'])[:3])

manifest = {
    'name': 'hon-reborn-modding',
    'displayName': 'HoN Reborn Modding',
    'version': semver,
    'description': 'Build, fix and check Heroes of Newerth Reborn .honmod mods with Claude. Checker tools included.',
    'author': {'name': 'Niklason', 'url': 'https://github.com/Niklason'},
    'repository': 'https://github.com/Niklason/hon-reborn-modding-skill',
    'license': 'MIT',
}
want = {
    PLUGIN / '.claude-plugin/plugin.json': (json.dumps(manifest, indent=2) + '\n').encode(),
    PLUGIN / 'LICENSE': (ROOT / 'LICENSE').read_bytes(),
    OUT / 'SKILL.md': text.replace(single, plugin).encode('utf-8'),
}
for f in sorted((ROOT / 'tools').iterdir()):
    if f.is_file():
        want[OUT / 'tools' / f.name] = f.read_bytes()

have = {p for p in PLUGIN.rglob('*') if p.is_file()} - {PLUGIN / 'README.md'}
bad = [str(p.relative_to(ROOT)) for p, b in want.items() if not p.exists() or p.read_bytes() != b]
bad += [f'{p.relative_to(ROOT)} (should not be there)' for p in have - set(want)]
try:
    zip_ok = zipfile.ZipFile(ZIP).read('hon-reborn-modding-skill/SKILL.md') == text.encode('utf-8')
except (OSError, KeyError, zipfile.BadZipFile):
    zip_ok = False
if not zip_ok:
    bad.append(ZIP.name)

if '--check' in sys.argv:
    print('\n'.join(bad) if bad else f'All copies match (skill {version}, tools {info["tools"]}).')
    sys.exit(bool(bad))
for p, b in want.items():
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b)
if not zip_ok:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('hon-reborn-modding-skill/SKILL.md', text)
    ZIP.write_bytes(buf.getvalue())
print(f'Built plugin {semver} and {ZIP.name}: {len(bad)} file(s) updated.')
