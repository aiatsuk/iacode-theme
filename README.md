# IA Code Theme

Distraction-free dark and light themes inspired by iA Writer. Calm, earthy accents on a neutral base — built for long reading sessions in code, prose, and terminals.

**Available for:** Zed, VS Code, Cursor, Warp Terminal, Ghostty, Codex Desktop

## Palette

The single source of truth is [`palette/ia-code.json`](palette/ia-code.json) — a
[W3C Design Tokens](https://tr.designtokens.org/format/) file with primitive colors and
semantic roles. Every editor theme is generated from it:

```bash
python3 scripts/build.py          # regenerate all targets + preview.html
python3 scripts/build.py --check  # verify contrast floors + file drift
```

Never edit files under `themes/` by hand — change the palette and rebuild.
Open `preview.html` for a side-by-side look at both variants.

### Accent families

Dark values are measured from the iA Writer reference (its part-of-speech colors:
nouns = terracotta, adjectives = amber, verbs = steel, adverbs = mauve,
conjunctions = moss). Light values are the same families darkened to hold contrast.
A role always maps to the same family in both variants.

| Family     | Dark      | Light     | Used for                                |
| ---------- | --------- | --------- | --------------------------------------- |
| terracotta | `#ce896c` | `#ab573a` | functions, namespaces, enums, booleans  |
| amber      | `#ba9658` | `#8f6831` | numbers, properties, attributes, regex  |
| steel      | `#829ebf` | `#4f70a1` | types, classes, interfaces              |
| mauve      | `#b48fb0` | `#945c90` | keywords, macros, special variables     |
| moss       | `#89a474` | `#5b7844` | strings, constants, diff added          |
| red        | `#cf7f7d` | `#bb4a47` | errors, tags, labels, diff removed      |
| cyan       | `#06c1ff` | `#00779f` | accent, links, escapes, cursor          |

Base: dark `#1a1a1a` / `#cccccc`, light `#f5f6f6` / `#424242`.

Contrast is enforced by `--check`: syntax and ANSI text ≥ 4.5:1, bright ANSI and UI
hints ≥ 3:1 against the editor background (WCAG AA).

The palette is editor-agnostic — the same token file can feed apps, sites, or new
targets: add a generator to `scripts/build.py`.

## Installation

### Zed

#### From Zed Extensions (Coming Soon)

1. Open Zed
2. Open the Extensions panel (`Cmd+Shift+X`)
3. Search for "iA Code Theme"
4. Click Install

#### Manual Installation (Development)

1. Clone this repository
2. Open Zed
3. Run `zed: install dev extension` from the command palette
4. Select the cloned directory

### VS Code / Cursor

Cursor uses the same extension format as VS Code, so the same package works in both editors.

#### From Marketplace (Coming Soon)

1. Open Extensions (`Cmd+Shift+X`)
2. Search for `IA Code Theme`
3. Click Install
4. Run `Preferences: Color Theme`
5. Select `IA Code Dark` or `IA Code Light`

#### Manual Installation (Development)

1. Package the extension as a `.vsix`:

```bash
npx @vscode/vsce package
```

2. Install the generated `.vsix`:

```bash
code --install-extension ia-code-theme-0.3.0.vsix
cursor --install-extension ia-code-theme-0.3.0.vsix
```

3. Run `Preferences: Color Theme`
4. Select `IA Code Dark` or `IA Code Light`

### Warp Terminal

1. Copy the theme files to Warp themes directory:

```bash
# macOS
cp themes/warp/*.yaml ~/.warp/themes/

# Linux
cp themes/warp/*.yaml ~/.local/share/warp-terminal/themes/

# Windows
cp themes/warp/*.yaml $env:APPDATA\warp\Warp\data\themes\
```

2. Open Warp Settings → Appearance → Themes
3. Select "IA Code Dark" or "IA Code Light"

### Ghostty

1. Copy the theme files to the Ghostty themes directory:

```bash
mkdir -p ~/.config/ghostty/themes
cp themes/ghostty/ia-code-* ~/.config/ghostty/themes/
```

2. Set the theme in `~/.config/ghostty/config` (auto light/dark switching):

```
theme = dark:ia-code-dark,light:ia-code-light
```

or pin one variant: `theme = ia-code-dark`. Reload the Ghostty config.

### Codex Desktop

Import a prepared theme string from `themes/codex-desktop/`:

- `themes/codex-desktop/iacode-dark.txt`
- `themes/codex-desktop/iacode-light.txt`

The `codeThemeId` stays on the built-in `linear` preset, so the Codex editor syntax
theme remains a known preset while the UI colors follow the iA Code palette.
