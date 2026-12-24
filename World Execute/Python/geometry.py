"""Kinetic neon ASCII geometry scenes for the World Execute visualizer.

The drawing code deliberately has no state: the supplied song clock is enough to
make every scene animate identically when seeking through a track.
"""

from __future__ import annotations

import math

import pygame

from painter import BLUE, CYAN, GOLD, MINT, PINK, RED, VIOLET, WHITE, Painter


W, H = 1280, 720
CX, CY = 640, 310
LEFT, RIGHT, TOP, BOTTOM = 70, 1210, 82, 538
TAU = math.tau


def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def _pulse(t: float, level: float, speed: float = 2.0) -> float:
    return 0.45 + 0.25 * math.sin(t * speed) + 0.30 * _clamp(level)


def _line(p: Painter, color: tuple[int, int, int], a: tuple[float, float], b: tuple[float, float], width: int = 1) -> None:
    p.line(color, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), width)


def _dot(p: Painter, color: tuple[int, int, int], x: float, y: float, radius: int = 2) -> None:
    p.dot(color, int(x), int(y), radius)


def _text(p: Painter, text: str, x: float, y: float, size: int, color: tuple[int, int, int], center: bool = True) -> None:
    p.text(text, int(x), int(y), size, color, center=center)


def _stars(p: Painter, t: float, level: float, count: int = 86) -> None:
    """A deterministic star field: no random state and thus safe for seeking."""
    for i in range(count):
        seed = i * 91.73
        x = LEFT + ((seed * 17.0 + t * (7 + i % 5) * 5.0) % (RIGHT - LEFT))
        y = TOP + ((seed * 29.0 + t * (3 + i % 7) * 2.0) % (BOTTOM - TOP))
        twinkle = math.sin(t * (2.1 + (i % 4)) + seed) * 0.5 + 0.5
        if twinkle > 0.57 - level * 0.18:
            color = CYAN if i % 3 else PINK
            p.glyph("·" if i % 7 else "+", int(x), int(y), 12 if i % 7 else 15, color)


def _frame(p: Painter, t: float, level: float, title: str, subtitle: str) -> None:
    _stars(p, t, level)
    # Broken technical frame, deliberately understated so it never reads as UI.
    for x0, x1, y in ((LEFT, LEFT + 94, TOP), (RIGHT - 94, RIGHT, TOP), (LEFT, LEFT + 94, BOTTOM), (RIGHT - 94, RIGHT, BOTTOM)):
        _line(p, BLUE, (x0, y), (x1, y))
    for y0, y1, x in ((TOP, TOP + 52, LEFT), (TOP, TOP + 52, RIGHT), (BOTTOM - 52, BOTTOM, LEFT), (BOTTOM - 52, BOTTOM, RIGHT)):
        _line(p, BLUE, (x, y0), (x, y1))
    _text(p, title, CX, 108, 20, WHITE)
    _text(p, subtitle, CX, 132, 12, MINT)
    p.glyph("[", 88, 108, 22, CYAN)
    p.glyph("]", 1192, 108, 22, PINK)


def _axes(p: Painter, origin: tuple[float, float], sx: float, sy: float, color: tuple[int, int, int] = BLUE) -> None:
    ox, oy = origin
    _line(p, color, (ox - sx, oy), (ox + sx, oy))
    _line(p, color, (ox, oy - sy), (ox, oy + sy))
    _line(p, color, (ox + sx, oy), (ox + sx - 7, oy - 4))
    _line(p, color, (ox + sx, oy), (ox + sx - 7, oy + 4))
    _line(p, color, (ox, oy - sy), (ox - 4, oy - sy + 7))
    _line(p, color, (ox, oy - sy), (ox + 4, oy - sy + 7))


def _cube_point_cloud(p: Painter, t: float, level: float, center: tuple[float, float], scale: float) -> None:
    """Wire cube plus a lattice of projected 3D points."""
    ca, sa = math.cos(t * 0.72), math.sin(t * 0.72)
    cb, sb = math.cos(t * 0.43 + 0.55), math.sin(t * 0.43 + 0.55)

    def project(x: float, y: float, z: float) -> tuple[float, float]:
        rx = x * ca - z * sa
        rz = x * sa + z * ca
        ry = y * cb - rz * sb
        depth = 3.4 + y * sb + rz * cb
        return center[0] + rx * scale * 2.3 / depth, center[1] - ry * scale * 2.3 / depth

    corners = [project(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    for i, a in enumerate(corners):
        for j, b in enumerate(corners):
            if j > i and bin(i ^ j).count("1") == 1:
                _line(p, CYAN if (i + j) % 2 else PINK, a, b, 1)
    for ix in range(-4, 5):
        for iy in range(-4, 5):
            for iz in range(-4, 5):
                if (ix * 7 + iy * 3 + iz) % 3:
                    continue
                x, y = project(ix / 4, iy / 4, iz / 4)
                col = GOLD if (ix + iy + iz) % 4 == 0 else WHITE
                _dot(p, col, x, y, 1 + int(level > .65 and (ix + iz) % 5 == 0))


def _points(p: Painter, t: float, progress: float, level: float) -> None:
    _frame(p, t, level, "POINT CLOUD // VECTOR FIELD", "P(x, y, z)  ·  ROTATION MATRIX ACTIVE")
    _cube_point_cloud(p, t, level, (640, 320), 115 + level * 10)
    for i in range(12):
        a = t * 0.9 + i * TAU / 12
        r = 246 + math.sin(t * 2 + i) * 12
        x, y = CX + math.cos(a) * r, CY + math.sin(a) * r * .62
        p.glyph("+", int(x), int(y), 18, GOLD if i % 2 else PINK)
    _text(p, "v(t) = Rx(t) Ry(t) v", 640, 505, 16, MINT)


def _circle(p: Painter, t: float, progress: float, level: float) -> None:
    _frame(p, t, level, "UNIT CIRCLE // PHASE SPACE", "cos(t) + i sin(t) = exp(it)")
    r = 145 + level * 12
    _axes(p, (CX, 318), 285, 169)
    # dotted circle gives the intended ASCII/radar texture
    for i in range(96):
        a = i * TAU / 96
        x, y = CX + math.cos(a) * r, 318 + math.sin(a) * r
        p.glyph("·", x, y, 13, CYAN if i % 4 else PINK)
    theta = t * 2.1
    px, py = CX + math.cos(theta) * r, 318 - math.sin(theta) * r
    _line(p, GOLD, (CX, 318), (px, py), 2)
    _line(p, PINK, (px, py), (px, 318))
    _line(p, CYAN, (px, py), (CX, py))
    for k in range(3):
        _dot(p, WHITE if k == 0 else GOLD, px, py, 9 - k * 3)
    _text(p, "θ = %.2f°" % (theta * 180 / math.pi % 360), 640, 516, 15, WHITE)
    _text(p, "cos θ", px, 338, 13, PINK)
    _text(p, "sin θ", 595, py - 10, 13, CYAN)


def _sine(p: Painter, t: float, progress: float, level: float) -> None:
    _frame(p, t, level, "WAVEFORM // HARMONIC ANALYSIS", "y = A sin(ωt + φ)  ·  LIVE TANGENT")
    ox, oy = 168, 320
    _axes(p, (ox, oy), 940, 165)
    amp = 108 + level * 28
    phase = t * 2.25
    previous: tuple[float, float] | None = None
    for x in range(110, 1171, 5):
        u = (x - ox) / 96 + phase
        y = oy - math.sin(u) * amp
        if previous:
            _line(p, CYAN if y < oy else PINK, previous, (x, y), 2)
        if x % 30 == 0:
            p.glyph("·", x, y, 13, WHITE)
        previous = (x, y)
    tx = 240 + progress * 800
    u = (tx - ox) / 96 + phase
    ty = oy - math.sin(u) * amp
    slope = -math.cos(u) * amp / 96
    _line(p, GOLD, (tx - 90, ty - slope * 90), (tx + 90, ty + slope * 90), 2)
    _dot(p, PINK, tx, ty, 7)
    _text(p, "dy/dx", tx + 78, max(157,ty + slope * 78 - 16), 13, GOLD)
    _text(p, "x", 1128, 336, 18, WHITE)


def _current(p: Painter, t: float, progress: float, level: float) -> None:
    _frame(p, t, level, "ELECTRIC CURRENT // SYNTHESIS", "I(t) = dq/dt  ·  SIGNAL FLOW")
    # circuit rails
    rails = (228, 402)
    for y in rails:
        _line(p, BLUE, (150, y), (1130, y), 2)
    for i in range(22):
        x = 165 + i * 44
        a = t * 2.8 + i * .48
        y = 315 + math.sin(a) * 78
        _dot(p, GOLD if i % 3 else WHITE, x, y, 3)
        if i:
            px = 165 + (i - 1) * 44
            py = 315 + math.sin(t * 2.8 + (i - 1) * .48) * 78
            _line(p, CYAN, (px, py), (x, y), 2)
    for i in range(9):
        x = 175 + ((t * 205 + i * 132) % 930)
        p.glyph(">", x, 228, 18, PINK)
        p.glyph(">", 1130 - (x - 175), 402, 18, CYAN)
    pygame.draw.rect(p.screen, VIOLET, pygame.Rect(580, 273, 120, 86), 1, border_radius=7)
    _text(p, "~ AC" if progress < .5 else "= DC", 640, 305, 20, WHITE)
    _text(p, "VOLTAGE", 640, 333, 12, MINT)
    _text(p, "AC  ~  >>>  =  DC", 640, 490, 15, GOLD)


def _orbit(p: Painter, t: float, progress: float, level: float) -> None:
    _frame(p, t, level, "ORBITAL MECHANICS // GRAVITY WELL", "F = G m1 m2 / r^2  ·  ESCAPE VELOCITY")
    center = (640, 314)
    # perspective orbital ellipses
    for n in range(5):
        rx, ry = 96 + n * 78, 42 + n * 31
        points = []
        tilt = .19 * math.sin(t * .22 + n)
        for i in range(80):
            a = i * TAU / 79
            points.append((center[0] + math.cos(a) * rx, center[1] + math.sin(a) * ry + math.cos(a) * tilt * 42))
        for a, b in zip(points, points[1:]):
            _line(p, CYAN if n % 2 else VIOLET, a, b)
    for k in range(4):
        _dot(p, GOLD if k == 0 else PINK, center[0], center[1], 19 - k * 4)
    for n in range(5):
        a = t * (1.5 - n * .16) + n * 1.73
        rx, ry = 96 + n * 78, 42 + n * 31
        x = center[0] + math.cos(a) * rx
        y = center[1] + math.sin(a) * ry + math.cos(a) * (.19 * math.sin(t * .22 + n)) * 42
        p.glyph("@" if n == 1 else "o", x, y, 18 if n == 1 else 16, WHITE if n == 1 else MINT)
        _line(p, PINK, (x, y), (center[0] + (x - center[0]) * .86, center[1] + (y - center[1]) * .86))
    _text(p, "g = 9.81 m/s^2", 640, 502, 15, GOLD)


def _algebra(p: Painter, t: float, progress: float, level: float) -> None:
    _frame(p, t, level, "ALGEBRA OF THE HEART", "EVERY VECTOR RETURNS TO YOU")
    # Parametric heart x=16sin³u, y=13cosu−5cos2u−2cos3u−cos4u.
    points: list[tuple[float, float]] = []
    beat = 1.0 + .08 * math.sin(t * 3.0) + level * .10
    for i in range(180):
        u = i * TAU / 179
        x = 16 * math.sin(u) ** 3
        y = 13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)
        points.append((CX + x * 10.8 * beat, 285 - y * 8.7 * beat))
    for i, (a, b) in enumerate(zip(points, points[1:])):
        _line(p, PINK if i % 5 else WHITE, a, b, 2)
        if i % 9 == 0:
            p.glyph("·", a[0], a[1], 13, GOLD)
    for r in (176, 201, 228):
        for i in range(16):
            a = i * TAU / 16 + t * .25 * (1 if r % 2 else -1)
            p.glyph("+", CX + math.cos(a) * r, CY + math.sin(a) * r * .65, 14, VIOLET if i % 2 else CYAN)
    _text(p, "x = 16 sin^3(t)", 640, 478, 17, WHITE)
    _text(p, "y = 13cos(t) - 5cos(2t) - 2cos(3t) - cos(4t)", 640, 505, 14, MINT)


def draw(p: Painter, key: str, t: float, progress: float, level: float) -> None:
    """Draw one full-scale geometric visual scene inside the lyric-safe stage."""
    progress, level = _clamp(progress), _clamp(level)
    scenes = {
        "points": _points,
        "circle": _circle,
        "sine": _sine,
        "current": _current,
        "orbit": _orbit,
        "algebra": _algebra,
    }
    scene = scenes.get(key, _points)
    scene(p, t, progress, level)
