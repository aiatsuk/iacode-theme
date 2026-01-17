# IA Code Theme

Features both dark and light variants with carefully selected colors for distraction-free coding and writing.

**Available for:** Zed, Warp Terminal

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
