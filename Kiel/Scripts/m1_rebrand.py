#!/usr/bin/env python3
"""Kiel Commander M1: rebrand + Kiel themes. Idempotency guard: aborts if already applied.
Usage: m1_apply.py <repo-root>
Edits files in place (open 'w'), never unlinks, so it works in folders where deletion is blocked."""
import os, re, sys, json

R = os.path.abspath(sys.argv[1])
NC = R + '/Source/NimbleCommander'
APP = NC + '/NimbleCommander'
DATE = '2026-12-14'
NOTICE = f'// Modified for Kiel Commander by Jörg Sosna, {DATE} (see KIEL.md).\n'
log = []

def rd(p):
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()

def wr(p, s):
    with open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(s)

def rep(s, old, new, expect=None, where=''):
    n = s.count(old)
    if n == 0 or (expect is not None and n != expect):
        sys.exit(f'ABORT {where}: expected {expect if expect is not None else ">=1"} x {old[:70]!r}, found {n}')
    log.append(f'{where}: {n}x {old[:50]!r}')
    return s.replace(old, new)

def edit(rel, fn):
    p = R + '/' + rel
    s = rd(p)
    s2 = fn(s, rel)
    if s2 != s:
        wr(p, s2)

def add_notice(s, rel):
    if 'Modified for Kiel Commander' in s:
        return s
    first, rest = s.split('\n', 1)
    if not first.startswith('// Copyright'):
        sys.exit(f'ABORT {rel}: unexpected first line {first!r}')
    return first + '\n' + NOTICE + rest

# ---------- guard ----------
if os.path.exists(R + '/KIEL.md'):
    sys.exit('ABORT: KIEL.md exists - M1 already applied?')

# ---------- A. Xcode project: Unsigned target -> Kiel Commander ----------
PBX = 'Source/NimbleCommander/NimbleCommander.xcodeproj/project.pbxproj'
def pbx(s, rel):
    for cid, name in (('CFA53A6B1D433E2A00C562A7', 'Debug'), ('CFA53A6C1D433E2A00C562A7', 'Release')):
        head = f'\t\t{cid} /* {name} */ = {{'
        a = s.index(head)
        b = s.index('\n\t\t};', a)
        blk = s[a:b]
        blk = rep(blk, 'PRODUCT_BUNDLE_IDENTIFIER = info.filesmanager.Files;',
                  'PRODUCT_BUNDLE_IDENTIFIER = cc.qxoo.KielCommander;', 1, f'{rel}[{name}]')
        blk = rep(blk, 'PRODUCT_NAME = "$(TARGET_NAME)";', 'PRODUCT_NAME = "Kiel Commander";', 1, f'{rel}[{name}]')
        blk = rep(blk, 'INFOPLIST_FILE = "NimbleCommander/Resources/NimbleCommander-NonMAS-Info.plist";',
                  'INFOPLIST_FILE = "NimbleCommander/Resources/KielCommander-Info.plist";', 1, f'{rel}[{name}]')
        blk = rep(blk, '\t\t\t\t\t"__NC_VERSION_NONMAS__=1",\n',
                  '\t\t\t\t\t"__NC_VERSION_NONMAS__=1",\n\t\t\t\t\t"__KIEL_COMMANDER__=1",\n', 1, f'{rel}[{name}]')
        s = s[:a] + blk + s[b:]
    s = rep(s, 'NimbleCommander-Unsigned.app', 'Kiel Commander.app', 4, rel)
    return s
edit(PBX, pbx)

# ---------- B. Schemes ----------
SCH = 'Source/NimbleCommander/NimbleCommander.xcodeproj/xcshareddata/xcschemes/'
def sch(s, rel):
    return rep(s, 'BuildableName = "NimbleCommander-Unsigned.app"', 'BuildableName = "Kiel Commander.app"', None, rel)
edit(SCH + 'NimbleCommander-Unsigned.xcscheme', sch)
wr(R + '/' + SCH + 'Kiel Commander.xcscheme', rd(R + '/' + SCH + 'NimbleCommander-Unsigned.xcscheme'))
log.append('new scheme: Kiel Commander.xcscheme')

# ---------- C. Info.plist for Kiel (new file, NonMAS plist stays untouched) ----------
src = rd(APP + '/Resources/NimbleCommander-NonMAS-Info.plist')
src = rep(src, 'Nimble Commander', 'Kiel Commander', None, 'Kiel-Info')
src = rep(src, '<string>Copyright © 2013-2026 Michael Kazakov.\nAll rights reserved.</string>',
          '<string>Kiel Commander is a modified version of Nimble Commander (GPL-3.0).\n'
          'Nimble Commander © 2013-2026 Michael Kazakov. Modifications © 2026 Jörg Sosna.</string>', 1, 'Kiel-Info')
src = rep(src, '\t<key>SUFeedURL</key>\n\t<string>https://magnumbytes.com/downloads/releases/sparkle-nimble-commander.xml</string>\n', '', 1, 'Kiel-Info')
src = re.sub(r'\t<key>SUPublicEDKey</key>\n\t<string>[^<]*</string>\n', '', src)
assert 'SUPublicEDKey' not in src and 'magnumbytes' not in src
wr(APP + '/Resources/KielCommander-Info.plist', src)
log.append('new file: KielCommander-Info.plist (no Sparkle feed)')

# ---------- D. Visible strings ----------
def infoplist_xcstrings(s, rel):
    s = s.replace('"NimbleCommander-Unsigned"', '"Kiel Commander"')     # Xcode-generated during first build
    s = s.replace('"state" : "needs_review"', '"state" : "translated"')
    s = rep(s, 'Nimble Commander', 'Kiel Commander', None, rel)
    return rep(s, 'Copyright © 2013-2026 Michael Kazakov.\\nAll rights reserved.',
               'Kiel Commander is a modified version of Nimble Commander (GPL-3.0).\\n'
               'Nimble Commander © 2013-2026 Michael Kazakov. Modifications © 2026 Jörg Sosna.', 1, rel)
edit('Source/NimbleCommander/NimbleCommander/Resources/InfoPlist.xcstrings', infoplist_xcstrings)

def nc2kc(s, rel):
    return rep(s, 'Nimble Commander', 'Kiel Commander', None, rel)
for rel in ['Bootstrap/Base.lproj/MainMenu.xib', 'Bootstrap/mul.lproj/MainMenu.xcstrings',
            'Resources/Localizable.xcstrings', 'Preferences/Preferences.xcstrings']:
    edit('Source/NimbleCommander/NimbleCommander/' + rel, nc2kc)
for rel in ['States/FilePanels/PanelAux.mm', 'Preferences/PreferencesWindowGeneralTab.mm']:
    edit('Source/NimbleCommander/NimbleCommander/' + rel, lambda s, r: add_notice(nc2kc(s, r), r))

# ---------- E. No Sparkle updater in Kiel Commander ----------
def appdelegate(s, rel):
    s = rep(s, 'Nimble Commander', 'Kiel Commander', None, rel)
    s = rep(s, '        // setup Sparkle updater stuff\n',
            '#ifndef __KIEL_COMMANDER__ // Kiel Commander: no auto-updates from the Nimble Commander feed\n'
            '        // setup Sparkle updater stuff\n', 1, rel)
    s = rep(s, '        [[NSApp.mainMenu itemAtIndex:0].submenu insertItem:item atIndex:1];\n',
            '        [[NSApp.mainMenu itemAtIndex:0].submenu insertItem:item atIndex:1];\n#endif\n', 1, rel)
    return add_notice(s, rel)
edit('Source/NimbleCommander/NimbleCommander/Bootstrap/AppDelegate.mm', appdelegate)

# ---------- F. Default config: Kiel Light / Kiel Dark themes ----------
def find_obj_end(s, start):
    """s[start] == '{'; return index just after the matching '}' (skips strings and comments)."""
    i, depth, n = start, 0, len(s)
    while i < n:
        c = s[i]
        if c == '"':
            i += 1
            while s[i] != '"':
                i += 2 if s[i] == '\\' else 1
        elif s.startswith('//', i):
            i = s.index('\n', i)
        elif s.startswith('/*', i):
            i = s.index('*/', i) + 1
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise ValueError('unbalanced')

def theme_block(s, name):
    k = s.index(f'"themeName": "{name}"')
    a = s.rindex('{', 0, k)
    return a, find_obj_end(s, a)

RULES = {
    'light': ('#D9480F', '#FFE8CC', '#999999', '#DDDDDD'),
    'dark':  ('#FF922B', '#FFFFFF', '#5C5C5C', '#999999'),
}
def kiel_theme(blk, base, appearance):
    blk = rep(blk, f'"themeName": "{base}"', f'"themeName": "Kiel {base}"', 1, f'theme {base}')
    blk = rep(blk, '"filePanelsListRowVerticalPadding": "0"', '"filePanelsListRowVerticalPadding": "4"', 1, f'theme {base}')
    blk = rep(blk, '"filePanelsBriefRowVerticalPadding": "0"', '"filePanelsBriefRowVerticalPadding": "4"', 1, f'theme {base}')
    blk = rep(blk, '"filePanelsTabsFont": "@systemFont, 11"', '"filePanelsTabsFont": "@systemFont, 12"', 1, f'theme {base}')
    blk = rep(blk, '"filePanelsListHeaderFont": "@systemFont, 11"', '"filePanelsListHeaderFont": "@systemFont, 12"', 1, f'theme {base}')
    c_reg, c_foc, l_reg, l_foc = RULES[appearance]
    ind = ' ' * 53
    rules = ''.join(
        f'{{\n{ind}"name": "{n}",\n{ind}"regular": "{r}",\n{ind}"focused": "{f}",\n'
        f'{ind}"filter": {{\n{ind}"mask": "{m}"\n{ind}}}\n{ind}}},\n{ind}'
        for n, r, f, m in (('sync-conflict', c_reg, c_foc, '*.sync-conflict-*'),
                           ('office-lock', l_reg, l_foc, '~$*')))
    h = blk.index('"name": "hidden"')
    o = blk.rindex('{', 0, h)
    return blk[:o] + rules + blk[o:]

def config(s, rel):
    la, lb = theme_block(s, 'Light')
    da, db = theme_block(s, 'Dark')
    ca, cb = theme_block(s, 'Classic')
    kl = kiel_theme(s[la:lb], 'Light', 'light')
    kd = kiel_theme(s[da:db], 'Dark', 'dark')
    ind = ' ' * 22
    s = s[:cb] + ',\n' + ind + kl + ',\n' + ind + kd + s[cb:]
    s = rep(s, '"theme": "Modern",', '"theme": "Kiel Light",', 1, rel)
    s = rep(s, '"light": "Light",', '"light": "Kiel Light",', 1, rel)
    s = rep(s, '"dark": "Dark"\n', '"dark": "Kiel Dark"\n', 1, rel)
    return s
edit('Source/NimbleCommander/NimbleCommander/Resources/Config.json', config)

# ---------- G. Credits, README, KIEL.md ----------
def credits(s, rel):
    anchor = '{\\field{\\*\\fldinst{HYPERLINK "http://magnumbytes.com/"}}'
    kiel = ('{\\field{\\*\\fldinst{HYPERLINK "https://github.com/JS-KI-EL-431/kiel-commander"}}'
            '{\\fldrslt \\f0\\b\\fs24 \\cf0 Kiel Commander}}\\\n'
            '\\f1\\b0 A modified version of Nimble Commander by J\\\'f6rg Sosna (2026), GPL-3.0.\\\n\\\n')
    return rep(s, anchor, kiel + anchor, 1, rel)
edit('Source/NimbleCommander/NimbleCommander/Resources/Base.lproj/Credits.rtf', credits)

def readme(s, rel):
    return ('# Kiel Commander\n\n'
            'A personal fork of [Nimble Commander](https://github.com/mikekazakov/nimble-commander) '
            'with a sidebar, a roomier layout and file-workflow features. '
            'Modified by Jörg Sosna, see [KIEL.md](KIEL.md). Licensed under GPL-3.0 like the original.\n\n'
            '---\n\n') + s
edit('README.md', readme)

wr(R + '/KIEL.md', f'''# Kiel Commander

Kiel Commander is a modified version of **Nimble Commander** by Michael Kazakov
(https://github.com/mikekazakov/nimble-commander), distributed under the
GNU General Public License version 3 (see LICENSE.md).
Modifications © 2026 Jörg Sosna. Upstream copyright notices are kept unchanged.

## Building
Open `Source/NimbleCommander/NimbleCommander.xcodeproj`, select the scheme **Kiel Commander**
and the destination **My Mac**, then Run (⌘R). Settings live in
`~/Library/Application Support/Kiel Commander/` (separate from Nimble Commander).

## Changes (GPL-3.0 §5a notice)
### {DATE} — M1: rebrand and Kiel themes
- Target `NimbleCommander-Unsigned` now builds **Kiel Commander.app**
  (bundle ID `cc.qxoo.KielCommander`, Info.plist `Resources/KielCommander-Info.plist`,
  preprocessor flag `__KIEL_COMMANDER__`); new shared scheme "Kiel Commander".
- Sparkle auto-update disabled for Kiel Commander (no upstream update feed).
- User-visible name changed in MainMenu.xib, *.xcstrings, Credits.rtf, PanelAux.mm,
  PreferencesWindowGeneralTab.mm, AppDelegate.mm.
- Config.json: new default themes "Kiel Light" / "Kiel Dark" (row padding 4, 12 pt tabs and
  list headers, highlighting for Syncthing conflict files `*.sync-conflict-*` and Office lock
  files `~$*`), used for automatic light/dark switching.
- `Kiel/Tools/kiel-index.sh`: folder index export (CSV with SHA-256), used as an external tool.

## Upstream updates
    git fetch upstream && git merge upstream/main
''')
log.append('new file: KIEL.md')
print('\n'.join(log))
print('OK')
