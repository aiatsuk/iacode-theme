#!/usr/bin/env python3
"""Build every editor theme from palette/ia-code.json — the single source of truth.

Usage:
  python3 scripts/build.py            # regenerate all targets + preview.html, then verify
  python3 scripts/build.py --check    # no writes: verify contrast floors + file drift
"""

from __future__ import annotations

import argparse
import colorsys
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PALETTE_PATH = ROOT / "palette" / "ia-code.json"
PREVIEW_PATH = ROOT / "preview.html"

TRANSPARENT = "#00000000"
VARIANTS = ("dark", "light")
DISPLAY = {"dark": "IA Code Dark", "light": "IA Code Light"}


# --- palette loading -------------------------------------------------------

def load_palette() -> dict:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))

    def lookup(path: str):
        node = raw
        for part in path.split("."):
            node = node[part]
        return node

    def resolve(node):
        if isinstance(node, dict):
            if "$value" in node:
                value = node["$value"]
                seen = set()
                while isinstance(value, str) and value.startswith("{"):
                    ref = value[1:-1]
                    if ref in seen:
                        raise ValueError(f"alias cycle at {ref}")
                    seen.add(ref)
                    target = lookup(ref)
                    value = target["$value"] if isinstance(target, dict) else target
                return value
            return {k: resolve(v) for k, v in node.items() if not k.startswith("$")}
        return node

    return resolve(raw)


# --- color math ------------------------------------------------------------

def _srgb_lin(channel: float) -> float:
    channel /= 255.0
    return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4


def luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return 0.2126 * _srgb_lin(r) + 0.7152 * _srgb_lin(g) + 0.0722 * _srgb_lin(b)


def contrast(a: str, b: str) -> float:
    la, lb = luminance(a), luminance(b)
    lo, hi = min(la, lb), max(la, lb)
    return (hi + 0.05) / (lo + 0.05)


# --- VS Code ---------------------------------------------------------------

def vscode_theme(variant: str, roles: dict) -> dict:
    ui, syn, ansi = roles["ui"], roles["syntax"], roles["ansi"]
    diff, state = roles["diff"], roles["state"]
    accent = ui["accent"]
    colors = {
        "focusBorder": accent,
        "foreground": ui["fg"],
        "descriptionForeground": ui["fgMuted"],
        "errorForeground": state["error"],
        "icon.foreground": ui["fg"],
        "window.activeBorder": TRANSPARENT,
        "window.inactiveBorder": TRANSPARENT,
        "textLink.foreground": accent,
        "textLink.activeForeground": ui["accentAlt"],
        "textPreformat.foreground": ui["fg"],
        "selection.background": accent + "30",
        "button.background": accent,
        "button.foreground": ui["onAccent"],
        "button.hoverBackground": ui["accentAlt"],
        "button.secondaryBackground": ui["surfaceSubtle"],
        "button.secondaryForeground": ui["fg"],
        "button.secondaryHoverBackground": ui["hover"],
        "dropdown.background": ui["surfaceElevated"],
        "dropdown.foreground": ui["fg"],
        "dropdown.border": ui["border"],
        "input.background": ui["surfaceElevated"],
        "input.foreground": ui["fg"],
        "input.placeholderForeground": ui["faint"],
        "input.border": ui["border"],
        "inputOption.activeBorder": accent,
        "inputValidation.errorBorder": state["error"],
        "inputValidation.infoBorder": state["info"],
        "inputValidation.warningBorder": state["warning"],
        "badge.background": accent,
        "badge.foreground": ui["onAccent"],
        "progressBar.background": accent,
        "titleBar.activeBackground": ui["bg"],
        "titleBar.activeForeground": ui["fg"],
        "titleBar.inactiveBackground": ui["bg"],
        "titleBar.inactiveForeground": ui["fgMuted"],
        "activityBar.background": ui["bg"],
        "activityBar.foreground": ui["fg"],
        "activityBar.inactiveForeground": ui["fgMuted"],
        "activityBarBadge.background": accent,
        "activityBarBadge.foreground": ui["onAccent"],
        "sideBar.background": ui["bg"],
        "sideBar.foreground": ui["fg"],
        "sideBar.border": ui["borderVariant"],
        "sideBarTitle.foreground": ui["fg"],
        "list.activeSelectionBackground": accent + "20",
        "list.activeSelectionForeground": ui["fg"],
        "list.hoverBackground": ui["hover"],
        "list.hoverForeground": ui["fg"],
        "list.inactiveSelectionBackground": ui["surfaceSubtle"],
        "list.inactiveSelectionForeground": ui["fg"],
        "list.highlightForeground": accent,
        "tree.indentGuidesStroke": ui["border"],
        "editorGroupHeader.tabsBackground": ui["bg"],
        "editorGroup.border": ui["borderVariant"],
        "tab.activeBackground": ui["surfaceElevated"],
        "tab.activeForeground": ui["fg"],
        "tab.border": ui["borderVariant"],
        "tab.activeBorder": accent,
        "tab.inactiveBackground": ui["bg"],
        "tab.inactiveForeground": ui["fgMuted"],
        "tab.unfocusedActiveBorder": ui["active"],
        "panel.background": ui["bg"],
        "panel.border": ui["borderVariant"],
        "panelTitle.activeBorder": accent,
        "panelTitle.activeForeground": ui["fg"],
        "panelTitle.inactiveForeground": ui["fgMuted"],
        "statusBar.background": ui["bg"],
        "statusBar.foreground": ui["fg"],
        "statusBar.border": ui["borderVariant"],
        "statusBar.debuggingBackground": state["conflict"],
        "statusBar.debuggingForeground": ui["onAccent"],
        "statusBar.noFolderBackground": ui["bg"],
        "breadcrumb.foreground": ui["fgMuted"],
        "breadcrumb.activeSelectionForeground": ui["fg"],
        "editor.background": ui["bg"],
        "editor.foreground": ui["fg"],
        "editorLineNumber.foreground": ui["lineNumber"],
        "editorLineNumber.activeForeground": ui["fg"],
        "editorCursor.foreground": accent,
        "editor.selectionBackground": accent + "30",
        "editor.inactiveSelectionBackground": accent + "20",
        "editor.selectionHighlightBackground": accent + "20",
        "editor.wordHighlightBackground": accent + "20",
        "editor.wordHighlightStrongBackground": accent + "30",
        "editor.findMatchBackground": accent + "40",
        "editor.findMatchHighlightBackground": accent + "20",
        "editor.hoverHighlightBackground": accent + "20",
        "editor.lineHighlightBackground": ui["surfaceSubtle"],
        "editor.rangeHighlightBackground": ui["hover"],
        "editorWhitespace.foreground": ui["border"],
        "editorIndentGuide.background1": ui["border"],
        "editorIndentGuide.activeBackground1": ui["disabled"],
        "editorRuler.foreground": ui["border"],
        "editorCodeLens.foreground": ui["fgMuted"],
        "editorBracketMatch.background": accent + "20",
        "editorBracketMatch.border": accent,
        "editorGutter.background": ui["bg"],
        "editorGutter.addedBackground": diff["added"],
        "editorGutter.modifiedBackground": diff["modified"],
        "editorGutter.deletedBackground": diff["removed"],
        "editorOverviewRuler.border": TRANSPARENT,
        "editorOverviewRuler.findMatchForeground": accent,
        "editorOverviewRuler.modifiedForeground": diff["modified"],
        "editorOverviewRuler.addedForeground": diff["added"],
        "editorOverviewRuler.deletedForeground": diff["removed"],
        "minimap.background": ui["bg"],
        "minimap.selectionHighlight": accent + "30",
        "peekView.border": accent,
        "peekViewEditor.background": ui["bg"],
        "peekViewEditor.matchHighlightBackground": accent + "20",
        "peekViewResult.background": ui["bg"],
        "peekViewResult.selectionBackground": ui["surfaceSubtle"],
        "peekViewTitle.background": ui["surfaceSubtle"],
        "peekViewTitleLabel.foreground": ui["fg"],
        "peekViewTitleDescription.foreground": ui["fgMuted"],
        "diffEditor.insertedTextBackground": diff["added"] + "20",
        "diffEditor.removedTextBackground": diff["removed"] + "20",
        "diffEditor.diagonalFill": ui["surfaceSubtle"],
        "terminal.background": ui["bg"],
        "terminal.foreground": ui["fg"],
        "terminalCursor.foreground": accent,
        "terminal.ansiBlack": ansi["black"],
        "terminal.ansiRed": ansi["red"],
        "terminal.ansiGreen": ansi["green"],
        "terminal.ansiYellow": ansi["yellow"],
        "terminal.ansiBlue": ansi["blue"],
        "terminal.ansiMagenta": ansi["magenta"],
        "terminal.ansiCyan": ansi["cyan"],
        "terminal.ansiWhite": ansi["white"],
        "terminal.ansiBrightBlack": ansi["brightBlack"],
        "terminal.ansiBrightRed": ansi["brightRed"],
        "terminal.ansiBrightGreen": ansi["brightGreen"],
        "terminal.ansiBrightYellow": ansi["brightYellow"],
        "terminal.ansiBrightBlue": ansi["brightBlue"],
        "terminal.ansiBrightMagenta": ansi["brightMagenta"],
        "terminal.ansiBrightCyan": ansi["brightCyan"],
        "terminal.ansiBrightWhite": ansi["brightWhite"],
        "notificationCenterHeader.background": ui["bg"],
        "notifications.background": ui["surfaceElevated"],
        "notifications.foreground": ui["fg"],
        "notifications.border": ui["border"],
    }
    token_colors = [
        {
            "name": "Comments",
            "scope": [
                "comment",
                "punctuation.definition.comment",
                "comment.block.documentation",
                "comment.documentation",
            ],
            "settings": {"foreground": syn["comment"], "fontStyle": "italic"},
        },
        {
            "name": "Keywords",
            "scope": ["keyword", "storage", "storage.modifier", "storage.type"],
            "settings": {"foreground": syn["keyword"]},
        },
        {
            "name": "Preprocessor",
            "scope": [
                "entity.name.function.preprocessor",
                "keyword.control.directive",
                "meta.preprocessor",
            ],
            "settings": {"foreground": syn["keyword"]},
        },
        {
            "name": "Variables",
            "scope": ["variable", "meta.definition.variable.name", "support.variable"],
            "settings": {"foreground": syn["variable"]},
        },
        {
            "name": "Special Variables",
            "scope": [
                "variable.language",
                "variable.parameter.function.language.special",
            ],
            "settings": {"foreground": syn["variableSpecial"]},
        },
        {
            "name": "Strings",
            "scope": ["string", "string.quoted", "string.template"],
            "settings": {"foreground": syn["string"]},
        },
        {
            "name": "String Escapes",
            "scope": [
                "constant.character.escape",
                "string.regexp constant.character.escape",
                "string.interpolated",
            ],
            "settings": {"foreground": syn["stringEscape"]},
        },
        {
            "name": "Regex",
            "scope": ["string.regexp", "constant.other.character-class.regexp"],
            "settings": {"foreground": syn["regex"]},
        },
        {
            "name": "Booleans",
            "scope": ["constant.language.boolean"],
            "settings": {"foreground": syn["boolean"]},
        },
        {
            "name": "Numbers",
            "scope": ["constant.numeric"],
            "settings": {"foreground": syn["number"]},
        },
        {
            "name": "Constants",
            "scope": ["constant", "support.constant", "variable.other.constant"],
            "settings": {"foreground": syn["constant"]},
        },
        {
            "name": "Functions",
            "scope": [
                "entity.name.function",
                "meta.function-call",
                "support.function",
                "entity.name.function.constructor",
            ],
            "settings": {"foreground": syn["function"]},
        },
        {
            "name": "Types",
            "scope": [
                "entity.name.type",
                "entity.name.class",
                "support.type",
                "storage.type.annotation",
            ],
            "settings": {"foreground": syn["type"]},
        },
        {
            "name": "Enums And Variants",
            "scope": [
                "entity.name.type.enum",
                "variable.other.enummember",
                "support.constant.property-value",
            ],
            "settings": {"foreground": syn["enumMember"]},
        },
        {
            "name": "Namespaces",
            "scope": [
                "entity.name.namespace",
                "entity.name.module",
                "support.namespace",
            ],
            "settings": {"foreground": syn["namespace"]},
        },
        {
            "name": "Properties And Attributes",
            "scope": [
                "variable.other.property",
                "meta.property-name",
                "meta.object-literal.key",
                "entity.other.attribute-name",
                "support.type.property-name",
            ],
            "settings": {"foreground": syn["property"]},
        },
        {
            "name": "Tags",
            "scope": ["entity.name.tag", "meta.tag.sgml", "punctuation.definition.tag"],
            "settings": {"foreground": syn["tag"]},
        },
        {
            "name": "Labels",
            "scope": ["entity.name.label"],
            "settings": {"foreground": syn["label"]},
        },
        {
            "name": "Markdown List Markers",
            "scope": ["markup.list punctuation.definition.list.begin"],
            "settings": {"foreground": syn["listMarker"]},
        },
        {
            "name": "Operators And Punctuation",
            "scope": ["keyword.operator", "punctuation", "meta.brace", "meta.delimiter"],
            "settings": {"foreground": syn["punctuation"]},
        },
        {
            "name": "Markdown Inline Code",
            "scope": [
                "markup.inline.raw.markdown",
                "markup.inline.raw.string.markdown",
                "markup.raw.inline.markdown",
            ],
            "settings": {"foreground": ui["fg"], "background": ui["surfaceSubtle"]},
        },
        {
            "name": "Markup Headings",
            "scope": ["markup.heading", "entity.name.section"],
            "settings": {"foreground": ui["fg"], "fontStyle": "bold"},
        },
        {
            "name": "Links",
            "scope": ["markup.underline.link", "string.other.link"],
            "settings": {"foreground": syn["link"], "fontStyle": "italic"},
        },
        {
            "name": "Embedded",
            "scope": ["meta.embedded", "source.embedded"],
            "settings": {"foreground": syn["embedded"]},
        },
    ]
    semantic = {
        "namespace": syn["namespace"],
        "type": syn["type"],
        "class": syn["type"],
        "enum": syn["enumMember"],
        "interface": syn["type"],
        "struct": syn["type"],
        "typeParameter": syn["type"],
        "parameter": syn["variable"],
        "variable": syn["variable"],
        "property": syn["property"],
        "enumMember": syn["enumMember"],
        "decorator": syn["property"],
        "event": syn["tag"],
        "function": syn["function"],
        "method": syn["function"],
        "macro": syn["keyword"],
        "keyword": syn["keyword"],
        "comment": {"foreground": syn["comment"], "italic": True},
        "string": syn["string"],
        "regexp": syn["regex"],
        "number": syn["number"],
        "operator": syn["operator"],
    }
    return {
        "$schema": "vscode://schemas/color-theme",
        "name": DISPLAY[variant],
        "type": variant,
        "semanticHighlighting": True,
        "colors": colors,
        "tokenColors": token_colors,
        "semanticTokenColors": semantic,
    }


# --- Zed -------------------------------------------------------------------

def zed_variant(variant: str, roles: dict) -> dict:
    ui, syn, ansi = roles["ui"], roles["syntax"], roles["ansi"]
    diff, state = roles["diff"], roles["state"]
    accent = ui["accent"]

    def status(color: str) -> dict:
        return {"": color, ".background": color + "20", ".border": color + "60"}

    style = {
        "background": ui["bg"],
        "border": ui["border"],
        "border.variant": ui["borderVariant"],
        "border.focused": accent,
        "border.selected": accent,
        "border.transparent": TRANSPARENT,
        "border.disabled": ui["border"],
        "elevated_surface.background": ui["surfaceElevated"],
        "surface.background": ui["bg"],
        "element.background": ui["surfaceSubtle"],
        "element.hover": ui["hover"],
        "element.active": ui["active"],
        "element.selected": accent + "20",
        "element.disabled": ui["surfaceSubtle"],
        "drop_target.background": accent + "30",
        "ghost_element.background": TRANSPARENT,
        "ghost_element.hover": ui["hover"],
        "ghost_element.active": ui["active"],
        "ghost_element.selected": accent + "20",
        "ghost_element.disabled": ui["surfaceSubtle"] + "80",
        "text": ui["fg"],
        "text.muted": ui["fgMuted"],
        "text.placeholder": ui["faint"],
        "text.disabled": ui["disabled"],
        "text.accent": accent,
        "icon": ui["fg"],
        "icon.muted": ui["fgMuted"],
        "icon.disabled": ui["disabled"],
        "icon.placeholder": ui["disabled"],
        "icon.accent": accent,
        "status_bar.background": ui["bg"],
        "title_bar.background": ui["bg"],
        "title_bar.inactive_background": ui["bg"],
        "toolbar.background": ui["bg"],
        "tab_bar.background": ui["bg"],
        "tab.active_background": ui["surfaceElevated"],
        "tab.inactive_background": ui["bg"],
        "search.match_background": accent + "40",
        "panel.background": ui["bg"],
        "panel.focused_border": accent,
        "pane.focused_border": accent,
        "scrollbar.thumb.background": ui["disabled"] + "80",
        "scrollbar.thumb.hover_background": ui["lineNumber"] + "80",
        "scrollbar.thumb.border": TRANSPARENT,
        "scrollbar.track.background": TRANSPARENT,
        "scrollbar.track.border": TRANSPARENT,
        "editor.foreground": ui["fg"],
        "editor.background": ui["bg"],
        "editor.gutter.background": ui["bg"],
        "editor.subheader.background": ui["surfaceSubtle"],
        "editor.active_line.background": ui["surfaceSubtle"],
        "editor.highlighted_line.background": ui["hover"],
        "editor.line_number": ui["lineNumber"],
        "editor.active_line_number": ui["fg"],
        "editor.invisible": ui["border"],
        "editor.wrap_guide": ui["border"],
        "editor.active_wrap_guide": ui["disabled"],
        "editor.document_highlight.read_background": accent + "20",
        "editor.document_highlight.write_background": accent + "30",
        "terminal.background": ui["bg"],
        "terminal.foreground": ui["fg"],
        "terminal.bright_foreground": ui["fgBright"],
        "terminal.dim_foreground": ui["fgMuted"],
        "terminal.ansi.black": ansi["black"],
        "terminal.ansi.red": ansi["red"],
        "terminal.ansi.green": ansi["green"],
        "terminal.ansi.yellow": ansi["yellow"],
        "terminal.ansi.blue": ansi["blue"],
        "terminal.ansi.magenta": ansi["magenta"],
        "terminal.ansi.cyan": ansi["cyan"],
        "terminal.ansi.white": ansi["white"],
        "terminal.ansi.bright_black": ansi["brightBlack"],
        "terminal.ansi.bright_red": ansi["brightRed"],
        "terminal.ansi.bright_green": ansi["brightGreen"],
        "terminal.ansi.bright_yellow": ansi["brightYellow"],
        "terminal.ansi.bright_blue": ansi["brightBlue"],
        "terminal.ansi.bright_magenta": ansi["brightMagenta"],
        "terminal.ansi.bright_cyan": ansi["brightCyan"],
        "terminal.ansi.bright_white": ansi["brightWhite"],
        "link_text.hover": ui["accentAlt"],
    }
    for key, color in (
        ("conflict", state["conflict"]),
        ("created", diff["added"]),
        ("deleted", diff["removed"]),
        ("error", state["error"]),
        ("hidden", ui["disabled"]),
        ("hint", state["hint"]),
        ("ignored", ui["faint"]),
        ("info", state["info"]),
        ("modified", diff["modified"]),
        ("predictive", ui["faint"]),
        ("renamed", state["hint"]),
        ("success", state["success"]),
        ("unreachable", ui["disabled"]),
        ("warning", state["warning"]),
    ):
        for suffix, value in status(color).items():
            style[key + suffix] = value
    style["players"] = [
        {"cursor": c, "background": c + "20", "selection": c + "30"}
        for c in (
            accent,
            diff["added"],
            diff["modified"],
            state["error"],
            syn["keyword"],
            state["hint"],
            state["conflict"],
            ui["fg"],
        )
    ]
    style["syntax"] = {
        "attribute": {"color": syn["attribute"]},
        "boolean": {"color": syn["boolean"]},
        "comment": {"color": syn["comment"], "font_style": "italic"},
        "comment.doc": {"color": syn["comment"], "font_style": "italic"},
        "constant": {"color": syn["constant"]},
        "constructor": {"color": syn["function"]},
        "embedded": {"color": syn["embedded"]},
        "emphasis": {"font_style": "italic"},
        "emphasis.strong": {"font_weight": 700},
        "enum": {"color": syn["enumMember"]},
        "function": {"color": syn["function"]},
        "hint": {"color": ui["fgMuted"], "font_style": "italic"},
        "keyword": {"color": syn["keyword"]},
        "label": {"color": syn["label"]},
        "link_text": {"color": syn["link"]},
        "link_uri": {"color": syn["link"], "font_style": "italic"},
        "namespace": {"color": syn["namespace"]},
        "number": {"color": syn["number"]},
        "operator": {"color": syn["operator"]},
        "predictive": {"color": ui["faint"], "font_style": "italic"},
        "preproc": {"color": syn["keyword"]},
        "primary": {"color": ui["fg"]},
        "property": {"color": syn["property"]},
        "punctuation": {"color": syn["punctuation"]},
        "punctuation.list_marker": {"color": syn["listMarker"]},
        "punctuation.special": {"color": syn["stringEscape"]},
        "string": {"color": syn["string"]},
        "string.escape": {"color": syn["stringEscape"]},
        "string.regex": {"color": syn["regex"]},
        "string.special": {"color": syn["stringEscape"]},
        "string.special.symbol": {"color": syn["string"]},
        "tag": {"color": syn["tag"]},
        "text.literal": {"color": syn["literal"]},
        "title": {"color": ui["fg"], "font_weight": 700},
        "type": {"color": syn["type"]},
        "variable": {"color": syn["variable"]},
        "variable.special": {"color": syn["variableSpecial"]},
        "variant": {"color": syn["enumMember"]},
    }
    return {"name": DISPLAY[variant], "appearance": variant, "style": style}


def zed_theme(pal: dict) -> dict:
    return {
        "$schema": "https://zed.dev/schema/themes/v0.2.0.json",
        "name": "IA Code",
        "author": "Andrei Iatsuk <mail@iatsuk.com>",
        "themes": [zed_variant(v, pal["role"][v]) for v in VARIANTS],
    }


# --- Warp ------------------------------------------------------------------

ANSI_ORDER = ("black", "red", "green", "yellow", "blue", "magenta", "cyan", "white")


def warp_yaml(variant: str, roles: dict) -> str:
    ui, ansi = roles["ui"], roles["ansi"]
    details = "darker" if variant == "dark" else "lighter"
    lines = [
        "# Generated from palette/ia-code.json — run: python3 scripts/build.py",
        f'name: "{DISPLAY[variant]}"',
        f'accent: "{ui["accent"]}"',
        f'cursor: "{ui["accent"]}"',
        f'background: "{ui["bg"]}"',
        f'foreground: "{ui["fg"]}"',
        f'details: "{details}"',
        "terminal_colors:",
        "  bright:",
    ]
    for key in ANSI_ORDER:
        bright_key = "bright" + key.capitalize()
        lines.append(f'    {key}: "{ansi[bright_key]}"')
    lines.append("  normal:")
    for key in ANSI_ORDER:
        lines.append(f'    {key}: "{ansi[key]}"')
    lines.append("")
    return "\n".join(lines)


# --- Codex Desktop ---------------------------------------------------------

def codex_line(variant: str, roles: dict) -> str:
    ui, syn, diff = roles["ui"], roles["syntax"], roles["diff"]
    payload = {
        "codeThemeId": "linear",
        "theme": {
            "accent": ui["accent"],
            "contrast": 60,
            "fonts": {"code": "Geist Mono Nerd Font", "ui": "Geist"},
            "ink": ui["fg"],
            "opaqueWindows": True,
            "semanticColors": {
                "diffAdded": diff["added"],
                "diffRemoved": diff["removed"],
                "skill": syn["keyword"],
            },
            "surface": ui["bg"],
        },
        "variant": variant,
    }
    return "codex-theme-v1:" + json.dumps(payload, separators=(",", ":")) + "\n"


# --- Ghostty ---------------------------------------------------------------

def blend(base: str, top: str, alpha: float) -> str:
    b, t = base.lstrip("#"), top.lstrip("#")
    mixed = "".join(
        f"{round(int(b[i:i + 2], 16) * (1 - alpha) + int(t[i:i + 2], 16) * alpha):02x}"
        for i in (0, 2, 4)
    )
    return "#" + mixed


def ghostty_conf(variant: str, roles: dict) -> str:
    ui, ansi = roles["ui"], roles["ansi"]
    order = ANSI_ORDER + tuple("bright" + k.capitalize() for k in ANSI_ORDER)
    lines = ["# Generated from palette/ia-code.json — run: python3 scripts/build.py"]
    for index, key in enumerate(order):
        lines.append(f"palette = {index}={ansi[key]}")
    selection = blend(ui["bg"], ui["accent"], 0x30 / 255)
    lines += [
        f"background = {ui['bg']}",
        f"foreground = {ui['fg']}",
        f"cursor-color = {ui['accent']}",
        f"cursor-text = {ui['onAccent']}",
        f"selection-background = {selection}",
        f"selection-foreground = {ui['fg']}",
        "",
    ]
    return "\n".join(lines)


# --- preview ---------------------------------------------------------------

CODE_SAMPLE = [
    [("comment", "// Build every theme from one palette")],
    [("keyword", "use"), ("variable", " palette"), ("punctuation", "::{"),
     ("type", "Theme"), ("punctuation", ", "), ("function", "load"), ("punctuation", "};")],
    [],
    [("keyword", "fn"), ("function", " build"), ("punctuation", "("),
     ("variable", "name"), ("punctuation", ": &"), ("type", "str"),
     ("punctuation", ") -> "), ("type", "Result"), ("punctuation", "<"),
     ("type", "Theme"), ("punctuation", "> {")],
    [("punctuation", "    "), ("keyword", "let"), ("variable", " source"),
     ("punctuation", " = "), ("function", "load"), ("punctuation", "("),
     ("string", "\"palette/ia-code.json\""), ("punctuation", ")?;")],
    [("punctuation", "    "), ("keyword", "if"), ("variable", " source"),
     ("punctuation", "."), ("property", "roles"), ("punctuation", " >= "),
     ("number", "7"), ("punctuation", " && "), ("boolean", "true"),
     ("punctuation", " {")],
    [("punctuation", "        "), ("function", "render"), ("punctuation", "("),
     ("variable", "name"), ("punctuation", ", "), ("constant", "ACCENT"),
     ("punctuation", ");")],
    [("punctuation", "    }")],
    [("punctuation", "    "), ("type", "Theme"), ("punctuation", "::"),
     ("function", "new"), ("punctuation", "("), ("variable", "source"),
     ("punctuation", ")")],
    [("punctuation", "}")],
]

PROSE_SAMPLE = [
    ("punct", "### "), ("bold", "Финансовые спринты"), ("br", ""),
    ("fg", "При "), ("terracotta", "планировании"), ("fg", " мы "),
    ("mauve", "сразу"), ("fg", " "), ("steel", "отбрасываем"), ("fg", " "),
    ("amber", "постоянные"), ("fg", " "), ("terracotta", "траты"), ("fg", " "),
    ("moss", "и"), ("fg", " "), ("steel", "работаем"), ("fg", " с "),
    ("terracotta", "переменными"), ("fg", "."), ("br", ""),
    ("fg", "Formula: "), ("code", "SR = savings / income"), ("fg", " × 100 %."),
]


def preview_variant_html(variant: str, pal: dict) -> str:
    roles = pal["role"][variant]
    ui, syn = roles["ui"], roles["syntax"]
    colors = pal["color"][variant]
    bg = ui["bg"]
    swatches = []
    for family in ("terracotta", "amber", "steel", "mauve", "moss", "red", "cyan"):
        value = colors[family]
        swatches.append(
            f'<div class="sw"><span class="chip" style="background:{value}"></span>'
            f'<code>{family}</code><code>{value}</code>'
            f'<span class="ratio">{contrast(value, bg):.2f}:1</span></div>'
        )
    for gray in ("fg", "fgMuted", "punct", "lineNumber"):
        value = colors[gray]
        swatches.append(
            f'<div class="sw"><span class="chip" style="background:{value}"></span>'
            f'<code>{gray}</code><code>{value}</code>'
            f'<span class="ratio">{contrast(value, bg):.2f}:1</span></div>'
        )
    code_lines = []
    for line in CODE_SAMPLE:
        parts = "".join(
            f'<span style="color:{syn[token]}">{text}</span>' for token, text in line
        )
        code_lines.append(parts or "&nbsp;")
    code_html = "<br>".join(code_lines)
    prose_parts = []
    for kind, text in PROSE_SAMPLE:
        if kind == "br":
            prose_parts.append("<br>")
        elif kind == "bold":
            prose_parts.append(f'<b style="color:{ui["fg"]}">{text}</b>')
        elif kind == "code":
            prose_parts.append(
                f'<code style="background:{ui["surfaceSubtle"]};color:{ui["fg"]};'
                f'padding:1px 5px;border-radius:4px">{text}</code>'
            )
        elif kind == "punct":
            prose_parts.append(f'<span style="color:{colors["punct"]}">{text}</span>')
        elif kind == "fg":
            prose_parts.append(f'<span style="color:{ui["fg"]}">{text}</span>')
        else:
            prose_parts.append(f'<span style="color:{colors[kind]}">{text}</span>')
    prose_html = "".join(prose_parts)
    return f"""
  <section class="panel" style="background:{bg};color:{ui["fg"]}">
    <h2 style="color:{ui["fg"]}">{DISPLAY[variant]} <small style="color:{ui["fgMuted"]}">bg {bg}</small></h2>
    <div class="swatches">{"".join(swatches)}</div>
    <pre class="code" style="background:{bg};border:1px solid {ui["border"]}">{code_html}</pre>
    <p class="prose">{prose_html}</p>
  </section>"""


def preview_html(pal: dict) -> str:
    panels = "".join(preview_variant_html(v, pal) for v in VARIANTS)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>iA Code — palette preview</title>
<style>
  body {{ margin: 0; padding: 24px; background: #101010; font-family: -apple-system, "SF Pro Text", sans-serif; }}
  .wrap {{ display: flex; gap: 24px; flex-wrap: wrap; }}
  .panel {{ flex: 1 1 480px; border-radius: 12px; padding: 20px 24px 28px; }}
  h2 {{ margin: 0 0 16px; font-size: 18px; }}
  h2 small {{ font-weight: normal; font-size: 12px; }}
  .swatches {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4px 16px; margin-bottom: 18px; }}
  .sw {{ display: flex; align-items: center; gap: 8px; font-size: 12px; }}
  .sw .chip {{ width: 14px; height: 14px; border-radius: 4px; flex: none; }}
  .sw code {{ font-family: "SF Mono", Menlo, monospace; }}
  .sw code:first-of-type {{ width: 84px; }}
  .sw .ratio {{ margin-left: auto; opacity: 0.7; font-family: Menlo, monospace; }}
  .code {{ font-family: "SF Mono", Menlo, monospace; font-size: 12.5px; line-height: 1.65; padding: 14px 16px; border-radius: 8px; overflow-x: auto; }}
  .prose {{ font-family: "SF Mono", Menlo, monospace; font-size: 13px; line-height: 1.8; }}
</style>
</head>
<body>
<div class="wrap">{panels}
</div>
</body>
</html>
"""


# --- targets ---------------------------------------------------------------

def dump_json(data: dict) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def generate_targets(pal: dict) -> dict[Path, str]:
    targets: dict[Path, str] = {}
    for variant in VARIANTS:
        roles = pal["role"][variant]
        targets[ROOT / "themes" / "vscode" / f"ia-code-{variant}-color-theme.json"] = (
            dump_json(vscode_theme(variant, roles))
        )
        targets[ROOT / "themes" / "warp" / f"ia-code-{variant}.yaml"] = warp_yaml(
            variant, roles
        )
        targets[ROOT / "themes" / "codex-desktop" / f"iacode-{variant}.txt"] = (
            codex_line(variant, roles)
        )
        targets[ROOT / "themes" / "ghostty" / f"ia-code-{variant}"] = ghostty_conf(
            variant, roles
        )
    targets[ROOT / "themes" / "ia-code.json"] = dump_json(zed_theme(pal))
    return targets


# --- checks ----------------------------------------------------------------

SYNTAX_KEYS = (
    "comment", "punctuation", "keyword", "string", "stringEscape", "regex",
    "number", "boolean", "constant", "function", "namespace", "type",
    "property", "tag", "label", "link", "listMarker", "variable", "literal",
)
ANSI_TEXT = ("red", "green", "yellow", "blue", "magenta", "cyan")
ANSI_BRIGHT = tuple("bright" + k.capitalize() for k in ANSI_TEXT)


def run_checks(pal: dict) -> list[str]:
    failures: list[str] = []
    print("Contrast floors (WCAG relative luminance):")
    for variant in VARIANTS:
        roles = pal["role"][variant]
        ui = roles["ui"]
        bg = ui["bg"]
        checks = []
        for key in SYNTAX_KEYS:
            checks.append((f"syntax.{key}", roles["syntax"][key], bg, 4.5))
        checks.append(("inlineCode fg/surfaceSubtle", ui["fg"], ui["surfaceSubtle"], 4.5))
        for key in ANSI_TEXT:
            checks.append((f"ansi.{key}", roles["ansi"][key], bg, 4.5))
        for key in ANSI_BRIGHT:
            checks.append((f"ansi.{key}", roles["ansi"][key], bg, 3.0))
        checks.extend([
            ("ui.lineNumber", ui["lineNumber"], bg, 3.0),
            ("ui.faint", ui["faint"], bg, 3.0),
            ("ui.accent", ui["accent"], bg, 3.0),
            ("ui.accentAlt", ui["accentAlt"], bg, 3.0),
            ("ui.onAccent/accent", ui["onAccent"], ui["accent"], 4.5),
        ])
        worst = min(contrast(fg, against) / floor for _, fg, against, floor in checks)
        for name, fg, against, floor in checks:
            ratio = contrast(fg, against)
            if ratio < floor:
                failures.append(f"{variant}: {name} {fg} = {ratio:.2f}:1 < {floor}:1")
        print(f"  {variant}: {len(checks)} pairs, worst margin ×{worst:.2f}")
    for line in failures:
        print("  FAIL", line)
    if not failures:
        print("  all floors hold")
    return failures


def run_drift(pal: dict) -> list[str]:
    drift: list[str] = []
    print("Generated-file drift:")
    for path, content in sorted(generate_targets(pal).items()):
        rel = path.relative_to(ROOT)
        if not path.exists():
            drift.append(f"{rel}: missing")
            print(f"  MISSING {rel}")
        elif path.read_text(encoding="utf-8") != content:
            drift.append(f"{rel}: differs from generated output")
            print(f"  DRIFT   {rel}")
        else:
            print(f"  ok      {rel}")
    return drift


# --- main ------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true",
        help="verify contrast floors and file drift without writing",
    )
    args = parser.parse_args()
    pal = load_palette()

    if args.check:
        failures = run_checks(pal) + run_drift(pal)
        return 1 if failures else 0

    for path, content in sorted(generate_targets(pal).items()):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print("wrote", path.relative_to(ROOT))
    PREVIEW_PATH.write_text(preview_html(pal), encoding="utf-8")
    print("wrote", PREVIEW_PATH.relative_to(ROOT))
    return 1 if run_checks(pal) else 0


if __name__ == "__main__":
    sys.exit(main())
