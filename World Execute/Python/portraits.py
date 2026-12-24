"""Neon ASCII character portraits for the World Execute visualizer.

The drawing is deliberately made out of individual terminal glyphs so it holds
up both as a large character illustration and as a music-reactive code screen.
"""

from __future__ import annotations

import math
from typing import Final

import pygame

from painter import BLUE, CYAN, GOLD, MINT, PINK, RED, VIOLET, WHITE, Painter


W, H = 1280, 720
ART_CX: Final = 490


def _mix(a: tuple[int, int, int], factor: float) -> tuple[int, int, int]:
    """Return one of a small fixed set of shades (keeps Painter's cache warm)."""
    # Painter caches rendered glyphs by RGB value.  Quantising all animated
    # brightness avoids turning a long song into thousands of cache entries.
    step = max(0, min(6, round(factor * 4)))
    return tuple(min(255, channel * step // 4) for channel in a)  # type: ignore[return-value]


def _g(p: Painter, char: str, x: float, y: float, size: int, color: tuple[int, int, int]) -> None:
    p.glyph(char, int(x), int(y), size, color)


def _starfield(p: Painter, t: float, level: float, accent: tuple[int, int, int]) -> None:
    """A deterministic, low-density terminal starfield behind all portraits."""
    for i in range(56):
        x = 82 + ((i * 149 + 37) % 1110)
        y = 96 + ((i * 83 + 13) % 410)
        flicker = math.sin(t * (1.6 + (i % 5) * .19) + i * 2.17)
        if flicker > .18:
            char = "*" if flicker > .72 else "."
            color = _mix(accent if i % 4 == 0 else CYAN, .55 + .35 * (flicker + 1) / 2)
            _g(p, char, x, y, 12 + (i % 3) * 2, color)
    for ring in range(3):
        r = 138 + ring * 41 + math.sin(t * 1.1 + ring) * 5
        pygame.draw.circle(p.screen, _mix(accent, .20 + level * .13), (ART_CX, 310), int(r), 1)


def _sparkles(p: Painter, cx: float, cy: float, t: float, level: float, colors: tuple[tuple[int, int, int], ...]) -> None:
    for i in range(18):
        a = i * .73 + t * (.48 + (i % 3) * .09)
        r = 132 + (i % 4) * 28 + 14 * math.sin(t * 2.4 + i)
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * .62
        char = "+" if (i + int(t * 3)) % 3 else "*"
        _g(p, char, x, y, 14 + int(level * 6), colors[i % len(colors)])


def _stats(p: Painter, key: str, t: float, level: float, color: tuple[int, int, int]) -> None:
    """Right-side, deliberately cardless diagnostic text."""
    profiles = {
        "eggplant": ("EGGPLANT", "Solanum melongena", "Nutrients"),
        "tomato": ("TOMATO", "Solanum lycopersicum", "Antioxidants"),
        "cat": ("TABBY CAT", "Felis catus", "Purr"),
    }
    name, species, gift = profiles[key]
    x = 849
    p.text("// world.getThing()", x, 178, 16, CYAN, center=False)
    p.text(name, x, 206, 25, color, center=False)
    p.text("Species  " + species, x, 244, 15, WHITE, center=False)
    p.text("Gives    " + gift, x, 269, 15, WHITE, center=False)
    p.text(f"AUDIO    {int(level * 100):02d}%  [{'|' * max(1, int(level * 9))}{'.' * (9 - max(1, int(level * 9)))}]", x, 310, 15, MINT, center=False)
    p.text("OWNER    me", x, 336, 15, GOLD, center=False)
    p.text("TARGET   you", x, 362, 15, _mix(color, .9), center=False)
    p.line(_mix(color, .65), (x, 388), (1165, 388), 1)
    p.text("[ TRANSFER ACTIVE ]", x, 413, 14, CYAN, center=False)


def _eggplant(p: Painter, t: float, progress: float, level: float) -> None:
    bob = math.sin(t * 2.2) * (5 + level * 6)
    cx, cy = ART_CX, 315 + bob
    _starfield(p, t, level, VIOLET)
    _sparkles(p, cx, cy, t, level, (VIOLET, PINK, MINT))
    # Long glossy fruit silhouette: punctuation makes a distinctly ASCII skin.
    rows = [
        "                 //",
        "              __//",
        "            _/WWWW\\_",
        "           /WW%WW%WW>",
        "          +##%%#%%%+",
        "         +#@#%%%%%%+",
        "       +##@#%%%%%%+",
        "    ++##@@#%%%%%%+",
        "  ++##@@##%%%%%%+",
        " +##@@##%%%%%%%+",
        "+##@@##%%%%%%::+",
        "+####%%%%%%:::+",
        "+#%%%%%%::::++",
        " ++%:::::+++",
        "   ++++++",
    ]
    for row, text in enumerate(rows):
        for col, char in enumerate(text):
            if char == " ":
                continue
            x, y = cx - 154 + col * 16, cy - 165 + row * 23
            if row < 4:
                color = MINT
                x += math.sin(t*3) * (4-row)*2
            elif char == "@":
                color = WHITE
            elif char == "#":
                color = CYAN
            elif char == "+":
                color = PINK
            else:
                color = VIOLET if char == "%" else BLUE
            _g(p, char, x, y, 25, color)
    _stats(p, "eggplant", t, level, VIOLET)


def _tomato(p: Painter, t: float, progress: float, level: float) -> None:
    bounce = abs(math.sin(t * 2.5)) * (7 + level * 8)
    cx, cy = ART_CX, 330 - bounce
    _starfield(p, t, level, RED)
    _sparkles(p, cx, cy, t + .4, level, (RED, GOLD, MINT))
    # Tomato body: broader than the eggplant, with a star-shaped leaf crown.
    leaf = ["      \\ | /      ", "   --- \\|/ ---   ", "      / | \\      "]
    for r, text in enumerate(leaf):
        for c, char in enumerate(text):
            if char != " ":
                _g(p, char, cx - 98 + c * 15, cy - 173 + r * 23, 25, MINT)
    rows = [
        "      .-~~~~~-.      ",
        "   .-#########-.   ",
        "  /#############\\  ",
        " /#####+++++#####\\ ",
        "|#####(o) (o)#####|",
        "|#######  ^  ######|",
        "|###### \\___/ #####|",
        "|###################|",
        " \\#######%%%%#####/ ",
        "  \\###############/  ",
        "   `-###########-'   ",
    ]
    for r, text in enumerate(rows):
        for c, char in enumerate(text):
            if char == " ":
                continue
            x, y = cx - 151 + c * 15, cy - 100 + r * 24
            if char in ".-/\\`":
                color = _mix(RED, .85)
            elif char in "+%":
                color = GOLD
            elif char in "o^_()":
                color = WHITE
            else:
                color = RED if c < 11 else _mix(RED, .70)
            _g(p, char, x, y, 24, color)
    shine = math.sin(t * 1.7) * 8
    for j in range(4):
        _g(p, "*" if j == 0 else ".", cx - 90 + shine, cy - 29 + j * 20, 18, WHITE)
    _g(p, "<3", cx + 128 + math.sin(t * 2) * 7, cy - 75, 17, PINK)
    _stats(p, "tomato", t, level, RED)


def _cat(p: Painter, t: float, progress: float, level: float) -> None:
    purr = math.sin(t * 8.0) * (2 + level * 3)
    cx, cy = ART_CX, 314 + purr
    _starfield(p, t, level, GOLD)
    _sparkles(p, cx, cy, t + .7, level, (GOLD, PINK, CYAN))
    # Tail is independently animated to give the calm portrait an obvious life.
    tail = [(cx + 150, cy + 103), (cx + 197, cy + 92 + math.sin(t * 2) * 18), (cx + 208, cy + 43 + math.cos(t * 2) * 23)]
    pygame.draw.lines(p.screen, _mix(GOLD, .8), False, [(int(x), int(y)) for x, y in tail], 7)
    for x, y in tail:
        _g(p, "~", x, y, 24, GOLD)
    rows = [
        "     /\\       /\\     ",
        "    /##\\_____/##\\    ",
        "   /#############\\   ",
        "  |###  (o) (o)  ###|  ",
        "  |####    ^    ####|  ",
        "  |###   \\___/   ###|  ",
        "  |##  ==  v  ==  ##|  ",
        "  |######/|||\\#####|  ",
        "   \\#####|||||####/   ",
        "    \\####|||||###/    ",
        "     `--/_____|--'     ",
        "       /  | |  \\       ",
    ]
    blink = math.sin(t * 1.45) > .91
    for r, text in enumerate(rows):
        for c, char in enumerate(text):
            if char == " ":
                continue
            x, y = cx - 152 + c * 15, cy - 160 + r * 24
            if r == 3 and char == "o" and blink:
                char, color = "-", PINK
            elif char in "/\\`_":
                color = _mix(GOLD, .88)
            elif char in "=v":
                color = PINK
            elif char in "|":
                color = _mix(GOLD, .65)
            elif char in "o^()":
                color = MINT if char == "o" else WHITE
            else:
                color = GOLD if c < 11 else _mix(GOLD, .72)
            _g(p, char, x, y, 24, color)
    # animated heart, ears' inner glow, and purring waveform.
    heart_y = cy - 93 + math.sin(t * 3) * 9
    _g(p, "♥", cx + 154, heart_y, 25, PINK)
    _g(p, "^", cx - 95, cy - 137, 18, PINK)
    _g(p, "^", cx + 95, cy - 137, 18, PINK)
    for i in range(7):
        wave = math.sin(t * 8 + i * .9) * (4 + level * 6)
        p.line(_mix(PINK, .85), (cx - 70 + i * 20, int(cy + 157 + wave)), (cx - 59 + i * 20, int(cy + 157 - wave)), 2)
    _stats(p, "cat", t, level, GOLD)


def draw(p: Painter, key: str, t: float, progress: float, level: float) -> None:
    """Draw one music-reactive portrait; unknown keys gracefully use the cat."""
    level = max(0.0, min(1.0, level))
    progress = max(0.0, min(1.0, progress))
    if key == "eggplant":
        _eggplant(p, t, progress, level)
    elif key == "tomato":
        _tomato(p, t, progress, level)
    else:
        _cat(p, t, progress, level)
