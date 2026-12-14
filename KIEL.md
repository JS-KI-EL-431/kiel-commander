# Kiel Commander

Kiel Commander is a modified version of **Nimble Commander** by Michael Kazakov
(https://github.com/mikekazakov/nimble-commander), distributed under the
GNU General Public License version 3 (see LICENSE.md).
Modifications © 2026 Jörg Sosna. Upstream copyright notices are kept unchanged.

## Building
Open `Source/NimbleCommander/NimbleCommander.xcodeproj`, select the scheme **Kiel Commander**
and the destination **My Mac**, then Run (⌘R). Settings live in
`~/Library/Application Support/Kiel Commander/` (separate from Nimble Commander).

## Changes (GPL-3.0 §5a notice)
### 2026-12-14 — M1: rebrand and Kiel themes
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
