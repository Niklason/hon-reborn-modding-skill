#!/usr/bin/env python3
"""honcheck.py - checks a HoN Reborn .honmod before anyone installs it (Niklason's mod tools, Nov 2026).

It simulates what the mod manager (HoNR_ModMan) does when you click Apply, using the real game files and every
other active mod, and then checks the result. The rules follow the manager's own apply engine
(honr_modman/core/apply_engine.py, sorting.py, conditions.py inside HoNR_ModMan.exe):
  copyfile  name, source (default = name), overwrite (yes/newer), condition
  editfile  name, condition; operations in order:
            find/search/seek (text, or position="start|begin|head|end|eof"), findup/searchup/seekup,
            insert (position before|after, required), add, replace, delete, findall;
            content = element text or source="file in the mod"
  order     requirement / applyafter / applybefore, then the settings order; a mod's own files apply
            after everything it depends on

Usage:
  python3 honcheck.py <mod.honmod or folder> [more mods] --cache gamecache.zip --mods <mods dir>
         [--settings startup_settings.json] [--globals game_lua_globals.txt] [--luals path] [--json out.json]
Exit code 0 = no errors (warnings allowed), 1 = errors.

Checks for the mods given on the command line:
  E  mod.xml missing or not valid XML; unknown/misspelled operation tags
  E  a file in the archive that no copyfile installs (the manager ignores it: it never reaches the game)
  E  copyfile name with capital letters (the game looks files up in lower case)
  E  .effect that includes one of the mod's own files (the game does not find it)
  E  copyfile source missing; copyfile over an existing file without overwrite="yes"
  E  editfile target missing; find text not found (also when only found BEFORE the previous find)
  E  insert without position; replace/delete/insert before any find
  E  requirement not installed / incompatible mod installed
  E  invalid XML in any xml-type file of the mod, or in a stock xml file after the edits
  E  Lua syntax errors (luac 5.1) in the mod's .lua files and in every stock .lua file after the edits
  W  Lua problems from lua-language-server: unknown global names (checked against the game's own globals),
     wrong argument counts, unreachable code, unbalanced assignments, ...
  W  file paths written in the mod (effects, textures, models, sounds, lua, packages) that exist nowhere
  W  effect values the engine does not know (particlesystem space other than inherit/unit/bone/entity/world,
     alwaysvisibleinfog)
  W  file name version, or a version written in the mod's code, differs from mod.xml version; find text matching more than once (first one is used)
"""
import io, json, os, re, shutil, subprocess, sys, tempfile, zipfile
import xml.etree.ElementTree as ET

XMLISH = ('.xml', '.effect', '.material', '.package', '.interface', '.mdf', '.entity', '.gamemechanics')
NOT_INSTALLED_OK = {'mod.xml', 'icon.png', 'changelog.txt', 'readme.txt', 'readme.md', 'license.txt'}
FIND_OPS = {'find', 'search', 'seek'}
FINDUP_OPS = {'findup', 'searchup', 'seekup'}
ALL_OPS = FIND_OPS | FINDUP_OPS | {'findall', 'insert', 'add', 'replace', 'delete'}
POS_START = {'start', 'begin', 'head'}
POS_END = {'end', 'eof', 'tail'}
SPACES = {'inherit', 'unit', 'bone', 'entity', 'world'}
REF_EXT = ('.effect', '.material', '.tga', '.dds', '.png', '.mdf', '.model', '.clip', '.wav', '.ogg', '.mp3',
           '.lua', '.package', '.interface', '.entity', '.ttf')
LUALS_CODES = {'undefined-global', 'redundant-parameter', 'missing-parameter', 'unreachable-code',
               'unbalanced-assignments', 'count-down-loop', 'newline-call', 'ambiguity-1', 'redundant-value',
               'err-nonstandard-symbol', 'duplicate-set-field', 'undefined-env-child', 'global-in-nil-env'}


def norm(p):
    return p.replace('\\', '/').lstrip('/').lower()


def decode(b):
    if b.startswith(b'\xef\xbb\xbf'):
        b = b[3:]
    try:
        return b.decode('utf-8')
    except UnicodeDecodeError:
        return b.decode('latin-1')


def nl(s):
    return s.replace('\r\n', '\n').replace('\r', '\n')


# ------------------------------------------------------------------------------------------- mod loading
class Mod:
    def __init__(self, path):
        self.path = path
        self.file = os.path.basename(path.rstrip('/'))
        self.files = {}          # archive path (as written) -> bytes
        if os.path.isdir(path):
            for root, _, fs in os.walk(path):
                for f in fs:
                    full = os.path.join(root, f)
                    rel = os.path.relpath(full, path).replace('\\', '/')
                    self.files[rel] = open(full, 'rb').read()
        else:
            with zipfile.ZipFile(path) as z:
                for n in z.namelist():
                    if not n.endswith('/'):
                        self.files[n] = z.read(n)
        self.lower = {norm(k): k for k in self.files}
        self.root = None
        self.xml_error = None
        raw = self.get('mod.xml')
        if raw is None:
            self.xml_error = 'mod.xml is missing'
        else:
            try:
                self.root = ET.fromstring(nl(decode(raw)))
            except ET.ParseError as e:
                self.xml_error = 'mod.xml is not valid XML: %s' % e
        r = self.root
        self.name = (r.get('name') if r is not None else None) or self.file
        self.version = (r.get('version') if r is not None else None) or ''
        self.author = (r.get('author') if r is not None else None) or ''
        self.reqs = [(e.get('name'), e.get('version')) for e in self.iter('requirement')]
        self.incs = [(e.get('name'), e.get('version')) for e in self.iter('incompatibility')]
        self.after = [e.get('name') for e in self.iter('applyafter')]
        self.before = [e.get('name') for e in self.iter('applybefore')]

    def iter(self, tag):
        if self.root is None:
            return []
        return [e for e in self.root if e.tag == tag]

    def get(self, path):
        k = self.lower.get(norm(path))
        return self.files.get(k) if k is not None else None


def fixed(name):
    return re.sub(r'[^a-z0-9]', '', (name or '').lower())


# ------------------------------------------------------------------------------------------- conditions
def eval_condition(cond, active_names):
    """'ModName' / 'ModName[v1.2-1.4]' with not, and, or, ( ). Version ranges are ignored here."""
    toks = re.findall(r"'[^']*'(?:\[[^\]]*\])?|\(|\)|\band\b|\bor\b|\bnot\b", cond, re.I)
    pos = [0]

    def peek():
        return toks[pos[0]].lower() if pos[0] < len(toks) else None

    def nxt():
        t = toks[pos[0]]; pos[0] += 1; return t

    def atom():
        t = peek()
        if t == 'not':
            nxt(); return not atom()
        if t == '(':
            nxt(); v = expr()
            if peek() == ')':
                nxt()
            return v
        tok = nxt()
        m = re.match(r"'([^']*)'", tok)
        return fixed(m.group(1)) in active_names if m else True

    def term():
        v = atom()
        while peek() == 'and':
            nxt(); v = atom() and v
        return v

    def expr():
        v = term()
        while peek() == 'or':
            nxt(); v = term() or v
        return v

    if not toks:
        return True
    return expr()


# ------------------------------------------------------------------------------------------- report
class Report:
    def __init__(self):
        self.items = []

    def add(self, level, mod, msg):
        self.items.append((level, mod, msg))

    def count(self, level, mod=None):
        return sum(1 for l, m, _ in self.items if l == level and (mod is None or m == mod))


# ------------------------------------------------------------------------------------------- apply simulation
class World:
    def __init__(self, cache):
        self.cache = zipfile.ZipFile(cache)
        self.names = {norm(n): n for n in decode(self.cache.read('names.txt')).split('\n') if n}
        self.sorted_names = sorted(self.names)
        self.cached = {norm(n[6:]): n for n in self.cache.namelist() if n.startswith('files/')}
        self.files = {}           # norm path -> text, after edits so far
        self.origin = {}          # norm path -> 'game' or mod file name that copied it
        self.touched = {}         # norm path -> set of mod files that changed it
        self.stock_text = {}      # norm path -> the stock text
        self.before = {}          # norm path -> text just before the checked mod changed it (the baseline)

    def exists(self, p):
        p = norm(p)
        return p in self.files or p in self.names

    def has_variant(self, stem):
        """stem_<anything>.dds exists: frames are split in pieces (x_tl.dds, x_c.dds ...) and normal maps get
        a suffix (normal_rxgb_nospec.dds); the engine finds those from the plain .tga name."""
        import bisect
        pre = norm(stem) + '_'
        i = bisect.bisect_left(self.sorted_names, pre)
        while i < len(self.sorted_names) and self.sorted_names[i].startswith(pre):
            if self.sorted_names[i].endswith('.dds'):
                return True
            i += 1
        return any(f.startswith(pre) for f in self.files)

    def text(self, p):
        p = norm(p)
        if p in self.files:
            return self.files[p]
        if p in self.cached:
            t = nl(decode(self.cache.read(self.cached[p])))
            self.files[p] = t
            self.stock_text[p] = t
            self.origin[p] = 'game'
            return t
        return None


def apply_mod(world, mod, rep, active_names, checked):
    lvl_err = 'E' if checked else 'X'      # problems in other mods are listed separately, they don't fail the check
    who = mod.file
    if mod.root is None:
        rep.add(lvl_err, who, mod.xml_error)
        return
    for el in mod.root:
        if el.get('condition') and not eval_condition(el.get('condition'), active_names):
            continue
        line = getattr(el, 'sourceline', None)
        if el.tag == 'copyfile':
            name = el.get('name')
            if not name:
                rep.add(lvl_err, who, 'copyfile without name')
                continue
            src = el.get('source') or name
            data = mod.get(src)
            # the game looks files up in lower case (no stock file has a capital): anything else is never found
            if name and name != name.lower():
                rep.add(lvl_err, who, 'copyfile %s: capital letters in the file name: the game looks files up in lower case and will not find it' % name)
            if data is None:
                rep.add(lvl_err, who, 'copyfile %s: source file "%s" is not in the mod' % (name, src))
                continue
            # the game did not find a mod's own .package included from a mod's .effect
            if name.lower().endswith('.effect'):
                raw = data if isinstance(data, bytes) else str(data).encode('utf-8', 'replace')
                for inc in re.findall(rb'<include\s+file="/?([^"]+)"', raw):
                    if mod.get(inc.decode('utf-8', 'replace')) is not None:
                        rep.add(lvl_err, who, 'copyfile %s: includes the mod\'s own file "%s": the game does not find it, put everything in the effect itself' % (name, inc.decode('utf-8', 'replace')))
            ow = (el.get('overwrite') or '').lower()
            # the manager only compares with files that earlier MODS put in its output (stock game files can be
            # replaced freely without overwrite and that applies fine)
            earlier = sorted(world.touched.get(norm(name), set()))
            if earlier and ow not in ('yes', 'true', '1', 'newer'):
                rep.add(lvl_err, who, 'copyfile %s: %s already put this file in, and overwrite="yes" is missing: '
                        'the manager stops with "file already exists"' % (name, ', '.join(earlier)))
            world.files[norm(name)] = nl(decode(data)) if norm(name).endswith(XMLISH + ('.lua', '.txt', '.cfg')) else data
            world.origin[norm(name)] = who
            world.touched.setdefault(norm(name), set()).add(who)
        elif el.tag == 'editfile':
            apply_edit(world, mod, el, rep, lvl_err, checked)
    return


def op_content(mod, op, rep, lvl, target):
    src = op.get('source')
    if src:
        d = mod.get(src)
        if d is None:
            rep.add(lvl, mod.file, 'editfile %s: <%s source="%s"> file not in the mod' % (target, op.tag, src))
            return ''
        return nl(decode(d))
    return nl(op.text or '')


def short(s, n=70):
    s = s.strip().replace('\n', '\\n')
    return s if len(s) <= n else s[:n] + '...'


def apply_edit(world, mod, el, rep, lvl, checked):
    who = mod.file
    name = el.get('name')
    if not name:
        rep.add(lvl, who, 'editfile without name')
        return
    t = world.text(name)
    if t is None:
        if world.exists(name):
            rep.add('W' if checked else 'X', who, 'editfile %s: exists in the game but is not in the cache: rebuild the '
                    'cache with --extra %s' % (name, name))
        else:
            rep.add(lvl, who, 'editfile %s: no such file in the game or any mod' % name)
        return
    if checked and norm(name) not in world.before:
        world.before[norm(name)] = t
    pos, ln, found = 0, 0, False
    chained = False          # this find follows a successful find: a short anchor (/>, <, ")") is meant to match the nearest one
    for op in el:
        tag = op.tag if isinstance(op.tag, str) else ''
        if tag not in ALL_OPS:
            rep.add(lvl, who, 'editfile %s: unknown operation <%s> (the manager skips or rejects it)' % (name, tag))
            continue
        txt = op_content(mod, op, rep, lvl, name)
        if tag not in FIND_OPS and tag not in FINDUP_OPS:
            chained = False
        if tag in FIND_OPS or tag in FINDUP_OPS:
            p = (op.get('position') or '').lower()
            # position moves the cursor; with text it is also where the search starts
            # (<findup position="end">text</findup> = last occurrence in the file)
            if p in POS_START:
                pos, ln, found = 0, 0, True
            elif p in POS_END:
                pos, ln, found = len(t), 0, True
            if p in POS_START | POS_END and not txt.strip():
                continue
            if not txt:
                rep.add(lvl, who, 'editfile %s: <%s> with no text and no position' % (name, tag))
                continue
            if tag in FIND_OPS:
                # the mod manager searches on from the END of the previous match, so finding the same text twice in a row fails
                i = t.find(txt, pos + ln if found else pos)
            else:
                i = t.rfind(txt, 0, pos + ln)
            if i < 0:
                if t.find(txt) >= 0:
                    rep.add(lvl, who, 'editfile %s: "%s" is only found %s the previous find (finds run in file '
                            'order)' % (name, short(txt), 'before' if tag in FIND_OPS else 'after'))
                else:
                    hint = ''
                    stock = world.stock_text.get(norm(name))
                    others = sorted(world.touched.get(norm(name), set()) - {who})
                    if stock is not None and stock.find(txt) >= 0 and others:
                        hint = ' (it IS in the stock file: an earlier mod changed it: %s)' % ', '.join(others)
                    elif world.origin.get(norm(name)) not in (None, 'game'):
                        hint = ' (the file comes from %s)' % world.origin[norm(name)]
                    rep.add(lvl, who, 'editfile %s: could not find "%s"%s' % (name, short(txt), hint))
                found = False
                chained = False
                continue
            if checked and t.count(txt) > 1 and not chained:
                rep.add('W', who, 'editfile %s: "%s" occurs %d times, the first one after the cursor is used'
                        % (name, short(txt, 50), t.count(txt)))
            pos, ln, found = i, len(txt), True
            chained = True
            continue
        elif tag == 'findall':
            rep.add('W' if checked else 'X', who, 'editfile %s: <findall> is handled specially by the manager, not '
                    'simulated here' % name)
        else:
            if not found:
                rep.add(lvl, who, 'editfile %s: <%s> without a successful find before it' % (name, tag))
                continue
            if tag == 'insert':
                p = (op.get('position') or '').lower()
                if p == 'before':
                    t = t[:pos] + txt + t[pos:]
                    pos += len(txt)
                elif p == 'after':
                    t = t[:pos + ln] + txt + t[pos + ln:]
                else:
                    rep.add(lvl, who, 'editfile %s: <insert> needs position="before" or "after"' % name)
            elif tag == 'add':
                t = t[:pos + ln] + txt + t[pos + ln:]
            elif tag == 'replace':
                t = t[:pos] + txt + t[pos + ln:]
                ln = len(txt)
            elif tag == 'delete':
                t = t[:pos] + t[pos + ln:]
                ln = 0
    world.files[norm(name)] = t
    world.touched.setdefault(norm(name), set()).add(who)


# ------------------------------------------------------------------------------------------- ordering
def order_mods(mods):
    """The manager's order (matches the applied_mods list it writes): mods sorted by display name, Z to A
    (lower case, spaces count), then one pass placing every mod whose requirements / applyafter mods are
    already placed and holding back the rest; held-back mods follow in the same order, repeating until done.
    applybefore X counts as X needing this mod first."""
    by = {fixed(m.name): m for m in mods}
    deps = {id(m): set() for m in mods}
    for m in mods:
        for n, _ in m.reqs:
            if fixed(n) in by:
                deps[id(m)].add(id(by[fixed(n)]))
        for n in m.after:
            if fixed(n) in by:
                deps[id(m)].add(id(by[fixed(n)]))
        for n in m.before:
            if fixed(n) in by:
                deps[id(by[fixed(n)])].add(id(m))
    todo = sorted(mods, key=lambda m: (m.name or m.file).lower(), reverse=True)
    out, done = [], set()
    while todo:
        held = []
        for m in todo:
            if deps[id(m)] <= done:
                out.append(m); done.add(id(m))
            else:
                held.append(m)
        if len(held) == len(todo):      # a cycle: take the first one anyway
            m = held.pop(0); out.append(m); done.add(id(m))
        todo = held
    return out


# ------------------------------------------------------------------------------------------- content checks
def xml_ok(text):
    try:
        ET.fromstring(text)
        return None
    except ET.ParseError as e:
        return str(e)


def luac_check(text, luac):
    if not luac:
        return None
    with tempfile.NamedTemporaryFile('w', suffix='.lua', delete=False, encoding='utf-8') as f:
        f.write(text)
        p = f.name
    try:
        r = subprocess.run([luac, '-p', p], capture_output=True, text=True)
        return None if r.returncode == 0 else (r.stderr.strip().replace(p, '<file>') or 'syntax error')
    finally:
        os.unlink(p)


def strip_comments(text):
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    text = re.sub(r'--\[\[.*?\]\]', '', text, flags=re.S)
    return re.sub(r'(?m)^\s*--.*$', '', text)


def ref_paths(text, base_dir):
    """Literal file paths with a known extension -> {written path: set of candidate normalized paths}.
    Skips templated paths (#cvar#, %, {}, $, *). A path counts as found if any candidate exists:
    from the root, or relative to the file that mentions it (effects/models use relative paths)."""
    out = {}
    pat = r'''["'=\s>(]((?:\.\./|\./|/)?[\w\-./ ]*?[\w\-]+(%s))(?=["'<\s;,)\]]|$)''' % '|'.join(
        re.escape(x) for x in REF_EXT)
    for m in re.finditer(pat, strip_comments(text), re.I | re.M):
        p = m.group(1).strip()
        if not p or any(c in p for c in '#%{}$*') or ' ' in p:
            continue
        cands = {norm(p)}
        if base_dir and not p.startswith('/'):
            cands.add(norm(os.path.normpath(os.path.join(base_dir, p)).replace('\\', '/')))
        out.setdefault(p, set()).update(cands)
    return out


def check_effects(name, text, rep, who):
    for m in re.finditer(r'<particlesystem\b[^>]*\bspace\s*=\s*"([^"]+)"', text):
        if m.group(1).lower() not in SPACES:
            rep.add('W', who, '%s: particlesystem space="%s" is not a value the engine knows (%s)'
                    % (name, m.group(1), '/'.join(sorted(SPACES))))
    if 'alwaysvisibleinfog' in text.lower():
        rep.add('W', who, '%s: alwaysvisibleinfog is not read by the engine (no effect)' % name)


def run_luals(files, luals, globals_list, rep, who_of):
    """files: {display name: text}. Returns nothing, adds warnings."""
    if not luals or not files:
        return
    tmp = tempfile.mkdtemp(prefix='honcheck_ls_')
    try:
        src = os.path.join(tmp, 'src')
        for disp, text in files.items():
            p = os.path.join(src, disp)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'w', encoding='utf-8').write(text)
        cfg = {'runtime.version': 'Lua 5.1', 'diagnostics.disable': ['lowercase-global'],
               'diagnostics.globals': sorted(set(globals_list) | {'object'}), 'workspace.checkThirdParty': False}
        json.dump(cfg, open(os.path.join(src, '.luarc.json'), 'w'))
        out = os.path.join(tmp, 'out.json')
        try:    # 2 Dec 2026: a lua-language-server that cannot start must not crash the whole check
            subprocess.run([luals, '--check=' + src, '--checklevel=Warning', '--check_format=json',
                            '--check_out_path=' + out, '--logpath=' + os.path.join(tmp, 'log')],
                           capture_output=True, text=True, timeout=600)
        except (OSError, subprocess.TimeoutExpired):
            return
        if not os.path.exists(out):
            return
        data = json.load(open(out))
        if not isinstance(data, dict):      # nothing found: lua-language-server writes []
            return
        found = {}
        for uri, diags in data.items():
            found[uri.split('/src/', 1)[-1]] = [d for d in diags if d.get('code') in LUALS_CODES]
        # an edited stock file only reports what the stock file itself did not already have
        from collections import Counter
        for disp, diags in list(found.items()):
            if disp.startswith('edited/'):
                base = Counter((d['code'], d['message']) for d in found.get('stock/' + disp[7:], []))
                keep = []
                for d in diags:
                    k = (d['code'], d['message'])
                    if base[k] > 0:
                        base[k] -= 1
                    else:
                        keep.append(d)
                found[disp] = keep
        for disp, diags in found.items():
            if disp.startswith('stock/'):
                continue
            for d in diags:
                lvl = 'I' if d['code'] == 'duplicate-set-field' else 'W'
                rep.add(lvl, who_of.get(disp, '?'), '%s:%d %s (%s)' % (disp, d['range']['start']['line'] + 1,
                        d['message'].split('\n')[0], d['code']))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ------------------------------------------------------------------------------------------- signal and widget names
LUA_WIDGET = re.compile(r'''(?:GetWidget|GetWidgetMem|GetWidgetNoMem)\s*\(\s*(['"])([^'"\n]+)\1(\s*\.\.)?''')
LUA_WATCH = re.compile(r'''RegisterWatch(?:Lua)?\s*\(\s*(['"])([^'"\n]+)\1(\s*\.\.)?''')
LUA_FIRE = re.compile(r'''\bTrigger\s*\(\s*(['"])([^'"\n]+)\1''')
XML_WATCH = re.compile(r'\bwatch\d*\s*=\s*"([^"]+)"')
XML_NAME = re.compile(r'<\w+\b[^>]*?\bname\s*=\s*"([^"]+)"')


class Names:
    """Known names; '{x}' parts of template names and trailing '..' in Lua count as wildcards."""
    def __init__(self, names):
        self.exact = set()
        self.patterns = []
        for n in names:
            if '{' in n:
                # "{name}" alone would match anything: a template name needs some fixed text to count
                if len(re.sub(r'\{[^}]*\}', '', n)) < 3:
                    continue
                self.patterns.append(re.compile('^' + re.sub(r'\\\{[^}]*\\\}', '.*', re.escape(n)) + '$', re.I))
            else:
                self.exact.add(n.lower())
        self.sorted = sorted(self.exact)

    def has(self, name, prefix=False):
        n = name.lower()
        if not prefix:
            return n in self.exact or any(p.match(name) for p in self.patterns)
        import bisect
        i = bisect.bisect_left(self.sorted, n)
        if i < len(self.sorted) and self.sorted[i].startswith(n):
            return True
        return any(p.pattern.lower().startswith('^' + re.escape(n).lower()) or p.match(name + 'x') for p in self.patterns)


OWN_VERSION = re.compile(r'''\b(?:\w+\.)?(?:VERSION|VER)\s*=\s*['"](\d+(?:\.\d+)+)['"]''')
LOADED_VERSION = re.compile(r'''['"][^'"\n]*\bloaded (\d+(?:\.\d+)+)''')


def code_sources(mod):
    """(label, text, kind) for the mod's own lua/xml files and the text it inserts into stock files."""
    out = []
    for f, data in mod.files.items():
        nf = norm(f)
        if nf == 'mod.xml':
            continue
        if nf.endswith('.lua'):
            out.append((f, nl(decode(data)), 'lua'))
        elif nf.endswith(XMLISH):
            out.append((f, nl(decode(data)), 'xml'))
    for e in mod.iter('editfile'):
        target = norm(e.get('name') or '')
        kind = 'lua' if target.endswith('.lua') else 'xml'
        for op in e:
            if op.tag in ('insert', 'add', 'replace') and op.text:
                out.append(('%s (inserted)' % e.get('name'), nl(op.text), kind))
    return out


def name_checks(checked, all_mods, world, game_triggers, rep):
    widgets, triggers = set(), set(game_triggers)
    for n in ('ui_widgets.txt', 'ui_triggers.txt'):
        if n in world.cache.namelist():
            (widgets if n == 'ui_widgets.txt' else triggers).update(
                l for l in decode(world.cache.read(n)).split('\n') if l)
    # everything any ticked mod declares or fires counts too
    for m in all_mods:
        triggers.update(e.get('name') for e in m.iter('trigger') if e.get('name'))   # <trigger name="X"/> in mod.xml
        if m.root is not None:     # names handed to binds in the mod's own Lua: 'TriggerToggle', 'X'
            raw = decode(m.get('mod.xml'))
            triggers.update(re.findall(r'''param\s*=\s*['"]([A-Za-z]\w+)['"]''', raw))
        for label, text, kind in code_sources(m):
            text = strip_comments(text)
            if kind == 'xml':
                widgets.update(XML_NAME.findall(text))
            for mm in LUA_FIRE.finditer(text):
                triggers.add(mm.group(2))
            if kind == 'xml':
                for mm in re.finditer(r'''\bTrigger\s*\(\s*(?:&apos;|'|\\')([^'&\\]+)''', text):
                    triggers.add(mm.group(1))
    W, T = Names(widgets), Names(triggers)
    for m in checked:
        seen = set()
        for label, text, kind in code_sources(m):
            text = strip_comments(text)
            hits = []
            for mm in LUA_WIDGET.finditer(text):
                hits.append(('widget', mm.group(2), bool(mm.group(3))))
            for mm in LUA_WATCH.finditer(text):
                hits.append(('signal', mm.group(2), bool(mm.group(3))))
            if kind == 'xml':
                for w in XML_WATCH.findall(text):
                    hits.append(('signal', w, False))
            for what, name, dyn in hits:
                if '{' in name or (what, name) in seen:
                    continue
                known = (W if what == 'widget' else T).has(name, prefix=dyn)
                if not known:
                    seen.add((what, name))
                    if what == 'widget':
                        rep.add('W', m.file, '%s: looks up widget "%s%s", which no UI file (game or ticked mod) '
                                'declares' % (label, name, '...' if dyn else ''))
                    else:
                        rep.add('W', m.file, '%s: listens to signal "%s%s", which the game never sends (not among '
                                'its %d known signal names)' % (label, name, '...' if dyn else '', len(T.exact)))


# ------------------------------------------------------------------------------------------- model files
MODEL_EVENTS = {'frameevent', 'startevent', 'endevent'}


def model_checks(checked, all_mods, world, rep):
    """Edited or copied .mdf files: events in the right place, and every #cvar# a model path reads is set
    somewhere in Lua (a cvar nobody sets turns the path into a file that doesn't exist)."""
    lits, prefixes = set(), set()
    for m in all_mods:
        for label, text, kind in code_sources(m):
            if kind != 'lua':
                continue
            for mm in re.finditer(r'''(['"])([A-Za-z_][\w]*)\1(\s*\.\.)?''', text):
                (prefixes if mm.group(3) else lits).add(mm.group(2).lower())
            lits.update(w.lower() for w in re.findall(r'[A-Za-z_]\w*', text))   # also table keys like pp_path = 'ok'
    for m in checked:
        done = set()
        for p, mods in world.touched.items():
            if m.file not in mods or not p.endswith('.mdf') or not isinstance(world.files.get(p), str):
                continue
            text = world.files[p]
            base = world.before.get(p, '')
            try:
                root = ET.fromstring(text)
            except ET.ParseError:
                continue        # already reported as invalid XML
            bad = []
            for el in root.iter():
                if el.tag == 'anim':
                    for sub in el:
                        if sub.tag == 'anim':
                            bad.append('an <anim> inside another <anim> (the "teapot" bug)')
            for el in root:
                if el.tag in MODEL_EVENTS:
                    bad.append('<%s> outside any <anim> (it never fires)' % el.tag)
            for b in sorted(set(bad)):
                rep.add('E', m.file, '%s: %s' % (p, b))
            new_vars = set(re.findall(r'#(\w+)#', text)) - set(re.findall(r'#(\w+)#', base))
            for v in sorted(new_vars):
                lv = v.lower()
                if lv in done:
                    continue
                done.add(lv)
                if lv in lits or any(lv.startswith(px) and len(px) >= 3 for px in prefixes):
                    continue
                rep.add('W', m.file, '%s: the model path reads cvar #%s#, which no Lua of any ticked mod sets or '
                        'names' % (p, v))


# ------------------------------------------------------------------------------------------- version diff
def version_diff(old, new, limit=14):
    """What changed between two builds of a mod. Files with the same change are grouped, so 240 identical hero
    edits show once. Lines are compared after trimming spaces; mod.xml editfile blocks are compared per target."""
    import difflib
    out = []

    def units(mod):
        u = {}
        for f, data in mod.files.items():
            if norm(f) == 'mod.xml':
                continue
            u['file ' + f] = data
        if mod.root is not None:
            raw = nl(decode(mod.get('mod.xml')))
            for m in re.finditer(r'<editfile\b[^>]*\bname\s*=\s*"([^"]+)".*?</editfile>', raw, re.S):
                u['edit ' + m.group(1)] = m.group(0).encode()
            head = re.sub(r'<editfile\b.*?</editfile>', '', raw, flags=re.S)
            u['mod.xml (outside editfiles)'] = head.encode()
        return u

    a, b = units(old), units(new)
    added = sorted(set(b) - set(a))
    removed = sorted(set(a) - set(b))
    groups = {}
    for k in sorted(set(a) & set(b)):
        if a[k] == b[k]:
            continue
        if not (k.startswith('edit ') or norm(k[5:]).endswith(XMLISH + ('.lua', '.txt', '.md', '.cfg'))
                or k.startswith('mod.xml')):
            groups.setdefault(('(binary file changed)',), []).append((k, ['(binary file changed)']))
            continue
        al = [l.strip() for l in nl(decode(a[k])).split('\n')]
        bl = [l.strip() for l in nl(decode(b[k])).split('\n')]
        d = [l for l in list(difflib.unified_diff(al, bl, lineterm='', n=0))[2:] if l[:1] in '+-']   # [2:]: headers
        d = [l for l in d if l not in ('+', '-')]
        if not d:
            continue
        # same change apart from numbers (colours, sizes, times) counts as the same change
        sig = tuple(re.sub(r'\d+(\.\d+)?|\.\d+', 'N', l) for l in d)
        groups.setdefault(sig, []).append((k, d))
    out.append('changes from %s %s to %s %s:' % (old.name, old.version, new.name, new.version))
    for k in added:
        out.append('  + added   %s' % k)
    for k in removed:
        out.append('  - removed %s' % k)
    nchanged = sum(len(v) for v in groups.values())
    out[0] += ' %d added, %d removed, %d changed' % (len(added), len(removed), nchanged)
    for sig, ks in sorted(groups.items(), key=lambda x: -len(x[1])):
        first, lines = ks[0] if isinstance(ks[0], tuple) else (ks[0], list(sig))
        out.append('  ~ changed %s%s' % (first, (' and %d more with the same change (numbers may differ)' % (len(ks) - 1))
                                         if len(ks) > 1 else ''))
        for l in lines[:limit]:
            out.append('      ' + l[:150])
        if len(lines) > limit:
            out.append('      ... %d more changed lines' % (len(lines) - limit))
    if len(out) == 1:
        out.append('  (no changes)')
    return '\n'.join(out)


# ------------------------------------------------------------------------------------------- reality check
def read_jz(path):
    """All members of a zip whose entries may be zstd (method 93, what the manager and the game use)."""
    import struct
    out = {}
    z = zipfile.ZipFile(path)
    with open(path, 'rb') as fh:
        for info in z.infolist():
            if info.filename.endswith('/'):
                continue
            if info.compress_type in (0, 8):
                out[info.filename] = z.read(info.filename)
                continue
            fh.seek(info.header_offset)
            h = fh.read(30)
            nlen, xlen = struct.unpack('<HH', h[26:30])
            fh.seek(info.header_offset + 30 + nlen + xlen)
            data = fh.read(info.compress_size)
            if info.compress_type == 93:
                import zstandard
                data = zstandard.ZstdDecompressor().decompress(data, max_output_size=max(info.file_size, 1))
            out[info.filename] = data
    return out


def compare_with_applied(world, applied_path, all_mods):
    """Simulated result of every ticked mod vs the manager's real output (extensions/resources0.jz)."""
    real = {norm(k): v for k, v in read_jz(applied_path).items() if not k.endswith('.metadata')}
    sim = {p: world.files[p] for p in world.touched}
    only_real = sorted(set(real) - set(sim))
    only_sim = sorted(set(sim) - set(real))
    same, diff = 0, []
    for p in sorted(set(real) & set(sim)):
        r, s = real[p], sim[p]
        if isinstance(s, str):
            rt = nl(decode(r))
            if rt == s or rt.rstrip() == s.rstrip():
                same += 1
                continue
            rl, sl = rt.split('\n'), s.split('\n')
            k = next((i for i in range(min(len(rl), len(sl))) if rl[i] != sl[i]), min(len(rl), len(sl)))
            diff.append((p, k + 1, (rl[k] if k < len(rl) else '<end>')[:110], (sl[k] if k < len(sl) else '<end>')[:110]))
        else:
            if r == s:
                same += 1
            else:
                diff.append((p, 0, '%d bytes' % len(r), '%d bytes' % len(s)))
    print('mods simulated: %d; files: %d in the real output, %d simulated' % (len(all_mods), len(real), len(sim)))
    print('identical: %d, different: %d, only in the real output: %d, only simulated: %d'
          % (same, len(diff), len(only_real), len(only_sim)))
    for p, line, r, s in diff[:40]:
        print('  DIFF %s line %d\n       real: %s\n       sim:  %s' % (p, line, r, s))
    for p in only_real[:20]:
        print('  ONLY REAL %s' % p)
    for p in only_sim[:20]:
        print('  ONLY SIM  %s' % p)
    return 0 if not (diff or only_real or only_sim) else 1


# ------------------------------------------------------------------------------------------- main
def main():
    args = sys.argv[1:]
    opts, targets = {}, []
    i = 0
    while i < len(args):
        if args[i].startswith('--'):
            opts[args[i][2:]] = args[i + 1]; i += 2
        else:
            targets.append(args[i]); i += 1
    # defaults: the files that live next to the tools
    here = os.path.dirname(os.path.abspath(__file__))
    for key, path in (('cache', os.path.join(here, 'gamecache.zip')),
                      ('globals', os.path.join(here, 'game_lua_globals.txt')),
                      ('triggers', os.path.join(here, '..', 'game_triggers.txt')),
                      ('engine-names', os.path.join(here, '..', 'client_names.txt'))):
        if key not in opts and os.path.exists(path):
            opts[key] = path
    if (not targets and 'compare' not in opts) or 'cache' not in opts:
        print(__doc__); sys.exit(2)
    luac = opts.get('luac') or shutil.which('luac5.1') or shutil.which('luac')
    if not luac:   # parse-only checker built from tools/luac_p.c (see tools/README.md)
        for cand in ('luac_p', 'luac_p.exe'):
            cp = os.path.join(os.path.dirname(os.path.abspath(__file__)), cand)
            if os.path.exists(cp):
                luac = cp
                break
    luals = opts.get('luals') or shutil.which('lua-language-server')
    if not luals and os.name != 'nt':   # optional local copy in tools/luals (Linux x64 build of lua-language-server)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'luals', 'bin', 'lua-language-server')
        if os.path.isfile(here) and os.access(here, os.X_OK):
            luals = here
    globals_list = []
    if opts.get('globals') and os.path.exists(opts['globals']):
        globals_list = [l.strip() for l in open(opts['globals']) if l.strip()]

    rep = Report()
    checked = [Mod(t) for t in targets]
    checked_names = {fixed(m.name) for m in checked}

    # the other active mods (enabled ones per the manager's settings, else every .honmod in the folder)
    others = []
    if opts.get('mods'):
        enabled = None
        if opts.get('settings') and os.path.exists(opts['settings']):
            try:
                st = json.load(open(opts['settings'], encoding='utf-8-sig'))
                enabled = [k for k, v in st.get('mods_state', {}).items() if v]
            except Exception as e:
                rep.add('W', '-', 'could not read the settings file (%s): using every mod in the folder' % e)
        files = sorted(f for f in os.listdir(opts['mods']) if f.lower().endswith('.honmod'))
        if enabled is not None:
            files = [f for f in enabled if f in files]
        for f in files:
            m = Mod(os.path.join(opts['mods'], f))
            if fixed(m.name) in checked_names:
                continue        # an older version of a mod being checked
            others.append(m)

    all_mods = order_mods(others + checked)
    active = {fixed(m.name) for m in all_mods}
    world = World(opts['cache'])
    is_checked = {id(m) for m in checked}

    # requirements / incompatibilities
    for m in checked:
        for n, v in m.reqs:
            if fixed(n) not in active:
                rep.add('E', m.file, 'requires "%s" (%s), which is not installed/ticked' % (n, v or 'any version'))
        for n, v in m.incs:
            if fixed(n) in active:
                rep.add('E', m.file, 'is incompatible with "%s", which is installed' % n)

    for m in all_mods:
        apply_mod(world, m, rep, active, id(m) in is_checked)

    if opts.get('compare'):
        sys.exit(compare_with_applied(world, opts['compare'], all_mods))

    lua_for_ls, who_of = {}, {}
    for m in checked:
        who = m.file
        # version in the file name
        fv = re.search(r'_v(\d[\w.]*)\.honmod$', m.file, re.I)
        if fv and m.version and fv.group(1).replace('_', '.') != m.version:
            rep.add('W', who, 'file name says version %s, mod.xml says %s' % (fv.group(1), m.version))
        # the version written in the mod's own code (X.VERSION = '1.2', var VER = '1.2', 'loaded 1.2') must be mod.xml's, or the log
        # names the wrong build
        for f, data in m.files.items():
            if not norm(f).endswith(('.lua', '.js')) or not m.version:
                continue
            text = nl(decode(data))
            for mm in list(OWN_VERSION.finditer(text)) + list(LOADED_VERSION.finditer(text)):
                if mm.group(1) != m.version:
                    rep.add('W', who, '%s line %d: the code says version %s, mod.xml says %s' % (
                        f, text.count('\n', 0, mm.start()) + 1, mm.group(1), m.version))
        # files never installed
        installed = {norm(e.get('source') or e.get('name') or '') for e in m.iter('copyfile')}
        used_src = set()
        for e in m.iter('editfile'):
            for op in e:
                if op.get('source'):
                    used_src.add(norm(op.get('source')))
        for f in m.files:
            nf = norm(f)
            if os.path.basename(nf) in NOT_INSTALLED_OK or nf in installed or nf in used_src:
                continue
            rep.add('E', who, '%s is in the mod but no copyfile installs it: it never reaches the game' % f)
        # content of the mod's own files
        for f, data in m.files.items():
            nf = norm(f)
            if nf == 'mod.xml':
                continue
            if nf.endswith(XMLISH):
                text = nl(decode(data))
                err = xml_ok(text)
                if err:
                    rep.add('E', who, '%s: not valid XML: %s' % (f, err))
                if nf.endswith('.effect'):
                    check_effects(f, text, rep, who)
            elif nf.endswith('.lua'):
                text = nl(decode(data))
                err = luac_check(text, luac)
                if err:
                    rep.add('E', who, '%s: Lua syntax error: %s' % (f, err))
                disp = '%s/%s' % (re.sub(r'\W', '_', m.file), f)
                lua_for_ls[disp] = text
                who_of[disp] = who
        # edited files: valid afterwards?
        for p, mods_touching in world.touched.items():
            if who not in mods_touching or p not in world.before:
                continue
            base_text = world.before[p]
            text = world.files[p]
            if isinstance(text, bytes):
                continue
            if p.endswith(XMLISH) and not xml_ok(base_text):
                err = xml_ok(text)
                if err:
                    rep.add('E', who, '%s: not valid XML after the edits: %s' % (p, err))
            if p.endswith('.lua'):
                if not luac_check(base_text, luac):
                    err = luac_check(text, luac)
                    if err:
                        rep.add('E', who, '%s: Lua syntax error after the edits: %s' % (p, err))
                disp = 'edited/%s' % p
                lua_for_ls[disp] = text
                who_of[disp] = who
                lua_for_ls['stock/%s' % p] = base_text
                who_of['stock/%s' % p] = '-stock-'
            if p.endswith('.effect'):
                check_effects(p + ' (edited)', text, rep, who)
        # references
        mod_paths = {norm(e.get('name') or '') for e in m.iter('copyfile')}
        sources = []
        for f, data in m.files.items():
            if norm(f).endswith(XMLISH + ('.lua',)) and norm(f) != 'mod.xml':
                tgt = None
                for e in m.iter('copyfile'):
                    if norm(e.get('source') or e.get('name') or '') == norm(f):
                        tgt = e.get('name')
                sources.append((tgt or f, nl(decode(data))))
        for e in m.iter('editfile'):
            for op in e:
                if op.text and op.tag in ('insert', 'add', 'replace'):
                    sources.append((e.get('name'), op.text))
        missing = {}
        stock_refs = {}
        for fname, text in sources:
            base = os.path.dirname(norm(fname))
            stock = world.before.get(norm(fname or '')) or world.stock_text.get(norm(fname or '')) or ''
            is_code = norm(fname or '').endswith(('.lua', '.package', '.interface'))
            for r, cands in ref_paths(text, base).items():
                if is_code and '/' not in r:
                    continue        # a bare file name in code is usually glued to a folder at run time
                alts = set()
                for c in cands:
                    stem, ext = os.path.splitext(c)
                    alts.add(c)
                    # the engine loads .dds for a .tga/.png path and .ogg for a .wav/.mp3 path; since the 0.13.8 patch
                    # sounds are .fsb files, still referenced by their old names
                    if ext in ('.tga', '.png'):
                        alts.add(stem + '.dds')
                    if ext in ('.wav', '.mp3', '.ogg'):
                        alts.add(stem + '.ogg')
                        alts.add(stem + '.fsb')
                if any(c in mod_paths or world.exists(c) for c in alts):
                    continue
                if any(os.path.splitext(c)[1] in ('.tga', '.png') and world.has_variant(os.path.splitext(c)[0])
                       for c in cands):
                    continue
                if r in stock:          # the game's own file already says this: not the mod's doing
                    continue
                missing.setdefault(r, set()).add(fname)
        for r, fs in sorted(missing.items()):
            rep.add('W', who, 'refers to %s, which exists nowhere (in %s)' % (r, ', '.join(sorted(fs))[:120]))

    run_luals(lua_for_ls, luals, globals_list, rep, who_of)
    game_triggers = []
    for key in ('triggers', 'engine-names'):
        if opts.get(key) and os.path.exists(opts[key]):
            game_triggers += [l.strip() for l in open(opts[key]) if l.strip()]
    name_checks(checked, all_mods, world, game_triggers, rep)
    model_checks(checked, all_mods, world, rep)

    # ---------------------------------------------------------------- output
    if opts.get('previous'):
        print(version_diff(Mod(opts['previous']), checked[0]))
        print()
    order_line = ' > '.join(m.file for m in all_mods)
    print('apply order used: ' + order_line)
    print()
    fails = 0
    for m in checked:
        e, w, inf = rep.count('E', m.file), rep.count('W', m.file), rep.count('I', m.file)
        fails += e
        print('%s  %s %s: %d errors, %d warnings%s' % ('FAIL' if e else 'PASS', m.name, m.version, e, w,
              (', %d notes' % inf) if inf else ''))
        for lvl in ('E', 'W', 'I'):
            msgs = [msg for l, who, msg in rep.items if who == m.file and l == lvl]
            shown = msgs if lvl != 'I' else msgs[:5]
            for msg in shown:
                print('  %s %s' % ({'E': 'ERROR', 'W': 'warn ', 'I': 'note '}[lvl], msg))
            if len(msgs) > len(shown):
                print('  note  ... and %d more notes like these' % (len(msgs) - len(shown)))
        print()
    other = [(w, msg) for l, w, msg in rep.items if l == 'X']
    if other:
        print('Problems in OTHER active mods (not failing this check, but the manager may stop on them too):')
        for w, msg in other:
            print('  %s: %s' % (w, msg))
    tools = []
    tools.append('luac: %s' % (luac or 'MISSING (no Lua syntax check)'))
    tools.append('lua-language-server: %s' % (luals or 'MISSING (no Lua diagnostics)'))
    tools.append('game globals: %d' % len(globals_list))
    tools.append('game signals: %d' % len(game_triggers))
    print('tools: ' + ', '.join(tools))
    if opts.get('json'):
        json.dump([{'level': l, 'mod': w, 'msg': m} for l, w, m in rep.items], open(opts['json'], 'w'), indent=1)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
