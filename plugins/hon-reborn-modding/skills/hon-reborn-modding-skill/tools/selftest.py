#!/usr/bin/env python3
"""selftest.py - proves every honcheck rule actually fires (a check that was never seen to fail is not a check).
Builds a good test mod, checks that it PASSES, then breaks it one way at a time and checks that the matching
message appears. Usage: python3 selftest.py --cache gamecache.zip --globals game_lua_globals.txt [--mods dir]
"""
import os, shutil, subprocess, sys, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
STOCK_LUA = 'ui/scripts/game/minimap.lua'      # stock Lua file (build the cache with --extra, see README)
STOCK_XML = 'ui/hd_ui/sections/purchase_popout.package'
STOCK_MDF = 'buildings/legion/main/model.mdf'     # stock model file (build the cache with --extra, see README)
MDF_EDIT = '''	<editfile name="%s">
		<find><![CDATA[<spawnevent cmd="StartEffect effects/body.effect 0"/>]]></find>
		<insert position="after"><![CDATA[
			<spawnevent cmd="StartEffect /items/honchecktest/ring.effect"/>]]></insert>
	</editfile>
</modification>''' % STOCK_MDF

GOOD_XML = '''<?xml version="1.0" encoding="UTF-8"?>
<modification application="Heroes of Newerth Reborn" appversion="*" mmversion="*" name="HoncheckTest" version="1.0"
	author="Tester">
	<copyfile name="ui/scripts/game/honchecktest.lua" source="test.lua" />
	<copyfile name="items/honchecktest/ring.effect" source="ring.effect" />
	<editfile name="%(xml)s">
		<find><![CDATA[</package>]]></find>
		<insert position="before"><![CDATA[	<lua file="/ui/scripts/game/honchecktest.lua" />
]]></insert>
	</editfile>
	<editfile name="%(lua)s">
		<find position="end" />
		<insert position="after"><![CDATA[
HoncheckTestLoaded = true
]]></insert>
	</editfile>
</modification>
''' % {'xml': STOCK_XML, 'lua': STOCK_LUA}

GOOD_LUA = '''local function Add(a, b) return a + b end
HoncheckTest = { sum = Add(1, 2) }
local ok = pcall(println, 'honcheck test ' .. tostring(HoncheckTest.sum))
'''
GOOD_EFFECT = '''<?xml version="1.0" encoding="UTF-8"?>
<effect name="" deferred="true">
	<definitions>
		<particlesystem name="pp" space="world" scale="1">
			<simpleemitter count="1" particlelife="1000">
				<particle>
					<groundsprite material="/shared/materials/ward_cast_indicator_inner.material" size="100" />
				</particle>
			</simpleemitter>
		</particlesystem>
	</definitions>
	<thread>
		<spawnparticlesystem instance="instance0" particlesystem="pp" />
		<waitfordeath instance="instance0" />
	</thread>
</effect>
'''


def build(path, xml=GOOD_XML, files=None):
    fs = {'mod.xml': xml, 'test.lua': GOOD_LUA, 'ring.effect': GOOD_EFFECT}
    fs.update(files or {})
    with zipfile.ZipFile(path, 'w') as z:
        for k, v in fs.items():
            if v is not None:
                z.writestr(k, v)


def run(mod, opts):
    cmd = [sys.executable, '-I', os.path.join(HERE, 'honcheck.py'), mod] + opts
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main():
    a = sys.argv[1:]
    o = dict(zip(a[::2], a[1::2]))
    for k, f in (('--cache', os.path.join(HERE, 'gamecache.zip')),
                 ('--globals', os.path.join(HERE, 'game_lua_globals.txt')),
                 ('--triggers', os.path.join(HERE, 'game_triggers.txt')),
                 ('--engine-names', os.path.join(HERE, 'client_names.txt'))):
        if k not in o and os.path.exists(f):
            o[k] = f
    opts = ['--cache', o['--cache'], '--globals', o.get('--globals', ''), '--triggers', o.get('--triggers', ''), '--engine-names', o.get('--engine-names', '')]
    if o.get('--mods'):
        opts += ['--mods', o['--mods']]
        if o.get('--settings'):
            opts += ['--settings', o['--settings']]
    tmp = tempfile.mkdtemp(prefix='honcheck_selftest_')
    # The Lua checks need luac 5.1 and lua-language-server (found the same way honcheck finds them).
    # Without them those cases can't fire, so they are SKIPPED, not failed.
    has_luac = bool(shutil.which('luac5.1') or shutil.which('luac') or
                    any(os.path.exists(os.path.join(HERE, c)) for c in ('luac_p', 'luac_p.exe')))
    bundled = os.path.join(HERE, 'luals', 'bin', 'lua-language-server')
    has_luals = bool(shutil.which('lua-language-server') or (os.name != 'nt' and os.path.exists(bundled)))
    needs = {'Lua syntax error in the mod': has_luac, 'Lua syntax error made by an edit': has_luac,
             'misspelled game function': has_luals, 'wrong argument count': has_luals}
    cases = [
        ('good mod passes', {}, None, 0, 'PASS'),
        ('file in the mod that no copyfile installs', {'files': {'extra/forgotten.effect': GOOD_EFFECT}}, None, 1,
         'no copyfile installs it'),
        ('find text that is not in the file', {'xml': GOOD_XML.replace('</package>]]></find>', 'NOT_THERE_123]]></find>')},
         None, 1, 'could not find "NOT_THERE_123"'),
        ('finds in the wrong order', {'xml': GOOD_XML.replace('<find position="end" />',
         '<find><![CDATA[function]]></find><find position="end" /><find><![CDATA[local]]></find>')}, None, 1,
         'only found before the previous find'),
        ('insert without position', {'xml': GOOD_XML.replace('<insert position="before">', '<insert>')}, None, 1,
         'needs position'),
        ('unknown operation tag', {'xml': GOOD_XML.replace('<insert position="after">', '<inster position="after">')
         .replace('</insert>\n\t</editfile>\n</modification>', '</inster>\n\t</editfile>\n</modification>')}, None, 1,
         'unknown operation <inster>'),
        ('copyfile source missing', {'files': {'ring.effect': None}}, None, 1, 'is not in the mod'),
        ('broken mod.xml', {'xml': GOOD_XML.replace('</modification>', '')}, None, 1, 'mod.xml is not valid XML'),
        ('Lua syntax error in the mod', {'files': {'test.lua': GOOD_LUA + '\nif then end\n'}}, None, 1,
         'Lua syntax error'),
        ('Lua syntax error made by an edit', {'xml': GOOD_XML.replace('HoncheckTestLoaded = true',
         'HoncheckTestLoaded = = true')}, None, 1, 'Lua syntax error after the edits'),
        ('invalid XML in an effect', {'files': {'ring.effect': GOOD_EFFECT.replace('</effect>', '')}}, None, 1,
         'not valid XML'),
        ('XML broken by an edit', {'xml': GOOD_XML.replace('<lua file="/ui/scripts/game/honchecktest.lua" />',
         '<lua file="/ui/scripts/game/honchecktest.lua">')}, None, 1, 'not valid XML after the edits'),
        ('unknown particlesystem space', {'files': {'ring.effect': GOOD_EFFECT.replace('space="world"',
         'space="global"')}}, None, 0, 'space="global"'),
        ('reference to a file that does not exist', {'files': {'ring.effect': GOOD_EFFECT.replace(
         'ward_cast_indicator_inner', 'no_such_material_123')}}, None, 0, 'no_such_material_123'),
        ('misspelled game function', {'files': {'test.lua': GOOD_LUA.replace('pcall(println', 'pcall(printlnn')}},
         None, 0, 'printlnn'),
        ('wrong argument count', {'files': {'test.lua': GOOD_LUA.replace('Add(1, 2)', 'Add(1, 2, 3)')}}, None, 0,
         'redundant-parameter'),
        ('missing requirement', {'xml': GOOD_XML.replace('<copyfile name="ui/scripts/game/honchecktest.lua"',
         '<requirement name="NoSuchModXYZ" version="1.0" />\n\t<copyfile name="ui/scripts/game/honchecktest.lua"')},
         None, 1, 'requires "NoSuchModXYZ"'),
        ('editfile on a file that does not exist', {'xml': GOOD_XML.replace(STOCK_XML, 'ui/no/such/file.package')},
         None, 1, 'no such file'),
        ('two copyfiles of the same file without overwrite', {'xml': GOOD_XML.replace(
         '<copyfile name="items/honchecktest/ring.effect" source="ring.effect" />',
         '<copyfile name="items/honchecktest/ring.effect" source="ring.effect" />\n\t'
         '<copyfile name="items/honchecktest/ring.effect" source="ring.effect" />')}, None, 1, 'already put this file in'),
        ('signal name the game never sends', {'files': {'test.lua': GOOD_LUA + "object:RegisterWatch('MatchClok', function() end)\n"}},
         None, 0, 'listens to signal "MatchClok"'),
        ('widget name nothing declares', {'files': {'test.lua': GOOD_LUA + "local w = object:GetWidget('no_such_widget_123')\n"}},
         None, 0, 'looks up widget "no_such_widget_123"'),
        ('known signal and widget pass', {'files': {'test.lua': GOOD_LUA + "object:RegisterWatch('MatchClock', function() end)\n"
         "local w = object:GetWidget('ability_frame_botcenter_instance_' .. 1)\n"}}, None, 0, '0 warnings'),
        ('model event outside any <anim>', {'xml': GOOD_XML.replace('</modification>', MDF_EDIT.replace(
         'spawnevent cmd="StartEffect /items', 'frameevent frame="1" cmd="StartEffect /items'))}, None, 1,
         'outside any <anim>'),
        ('model path reads a cvar nothing sets', {'xml': GOOD_XML.replace('</modification>', MDF_EDIT.replace(
         'ring.effect"/>]]>', 'ring_#hctest_nobody_sets#.effect"/>]]>'))}, None, 0, '#hctest_nobody_sets#'),
        ('model path cvar set by the mod passes', {'xml': GOOD_XML.replace('</modification>', MDF_EDIT.replace(
         'ring.effect"/>]]>', 'ring_#hctest_var#.effect"/>]]>')), 'files': {'test.lua': GOOD_LUA +
         "pcall(Set, 'hctest_var', '1')\n"}}, None, 0, '0 warnings'),
        ('capital letters in a file name', {'xml': GOOD_XML.replace('name="items/honchecktest/ring.effect"',
         'name="items/honchecktest/Ring.effect"')}, None, 1, 'capital letters in the file name'),
        ('effect that includes a file of the mod itself', {'xml': GOOD_XML.replace(
         '<copyfile name="items/honchecktest/ring.effect" source="ring.effect" />',
         '<copyfile name="items/honchecktest/ring.effect" source="ring.effect" />\n\t'
         '<copyfile name="items/honchecktest/base.package" source="items/honchecktest/base.package" />'),
         'files': {'items/honchecktest/base.package': '<?xml version="1.0" encoding="UTF-8"?>\n<package>\n</package>\n',
                   'ring.effect': GOOD_EFFECT.replace('<definitions>',
                   '<include file="/items/honchecktest/base.package" />\n\t<definitions>', 1)}}, None, 1,
         "includes the mod's own file"),
        ('the same find twice in a row', {'xml': GOOD_XML.replace('</package>]]></find>',
         '</package>]]></find>\n\t\t<find><![CDATA[</package>]]></find>')}, None, 1,
         'only found before the previous find'),
        ('version in the code differs from mod.xml', {'files': {'test.lua': GOOD_LUA + "local HT = {}\nHT.VERSION = '0.9'\n"}},
         None, 0, 'the code says version 0.9'),
    ]
    bad = 0
    skipped = []
    for title, kw, _, want_rc, want in cases:
        if not needs.get(title, True):
            skipped.append(title)
            print('skip  %s (needs %s)' % (title, 'luac 5.1' if 'syntax' in title else 'lua-language-server'))
            continue
        p = os.path.join(tmp, 'HoncheckTest_v1.0.honmod')
        build(p, **kw)
        rc, out = run(p, opts)
        ok = (rc == want_rc) and (want in out)
        bad += 0 if ok else 1
        print('%s  %s' % ('ok  ' if ok else 'MISS', title))
        if not ok:
            print('      wanted exit %d and "%s"; got exit %d:' % (want_rc, want, rc))
            print('      ' + out.replace('\n', '\n      ')[:1500])
    # the version diff shows a removed attribute (a real mistake that once slipped through)
    old = os.path.join(tmp, 'Old_v1.0.honmod'); new = os.path.join(tmp, 'HoncheckTest_v1.0.honmod')
    build(old, files={'ring.effect': GOOD_EFFECT.replace('deferred="true"', 'deferred="true" persistent="1"')})
    build(new)
    rc, out = run(new, opts + ['--previous', old])
    ok = '-<effect name="" deferred="true" persistent="1">' in out and '+<effect name="" deferred="true">' in out
    bad += 0 if ok else 1
    print('%s  version diff shows a removed persistent="1"' % ('ok  ' if ok else 'MISS'))
    if not ok:
        print('      ' + out[:800].replace('\n', '\n      '))
    total = len(cases) + 1 - len(skipped)
    print('\n%d of %d self-tests passed' % (total - bad, total))
    if skipped:
        print('%d skipped: Lua checks need %s. Everything else is checked; Lua is then only checked where those tools exist.'
              % (len(skipped), ' and '.join(x for x, has in (('luac 5.1', has_luac), ('lua-language-server', has_luals)) if not has)))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
