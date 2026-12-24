"""Hand-drawn pixel creatures for the WorldSearch music visualiser.

The host owns the scene, bloom and interface.  This module only paints the
central character, using deliberately chunky, low-resolution-looking marks.
"""

from __future__ import annotations

import math

import pygame

Color = tuple[int, int, int]


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _rect(s: pygame.Surface, color: Color, x: float, y: float, w: float, h: float) -> None:
    """Paint one intentionally pixelly tile, centered in the 1280x720 stage."""
    pygame.draw.rect(s, color, (round(x), round(y), max(1, round(w)), max(1, round(h))))


def _poly(s: pygame.Surface, color: Color, points: list[tuple[float, float]]) -> None:
    pygame.draw.polygon(s, color, [(round(x), round(y)) for x, y in points])


def _sparkles(s: pygame.Surface, t: float, level: float, hue: Color, radius: float = 175) -> None:
    """A deterministic orbit of tiny four-pixel stars; no persistent particles."""
    beat = 0.55 + level * 0.8
    for i in range(11):
        a = t * (0.45 + i * 0.018) + i * 1.713
        r = radius * (0.58 + ((i * 37) % 31) / 100) + math.sin(t * 2 + i) * 8
        x, y = 640 + math.cos(a) * r, 310 + math.sin(a * 1.21) * r * 0.78
        z = 2 + int((math.sin(t * 4 + i * 2) + 1.0) * beat * 1.8)
        _rect(s, hue, x - z, y, z * 2 + 1, 2)
        _rect(s, hue, x, y - z, 2, z * 2 + 1)


def _eyes(s: pygame.Surface, y: float, blink: float, blue: bool = True) -> None:
    """Big friendly pixel eyes shared by the kitten and puppy."""
    for x in (590, 670):
        _rect(s, (21, 20, 61), x - 22, y - 25, 44, 50)
        if blink < 0.16:
            _rect(s, (166, 240, 255), x - 19, y - 3, 38, 7)
            continue
        iris = (50, 196, 255) if blue else (251, 181, 72)
        _rect(s, iris, x - 17, y - 19, 34, 38)
        _rect(s, (26, 34, 94), x - 6, y - 16, 14, 32)
        _rect(s, (238, 255, 255), x - 11, y - 14, 10, 12)
        _rect(s, (238, 255, 255), x + 5, y + 7, 6, 7)


def _table(s: pygame.Surface, t: float, progress: float, level: float) -> None:
    bob = math.sin(t * 3.2) * (4 + level * 6)
    _sparkles(s, t, level, (106, 245, 224), 155)
    # Four sturdy wobbly legs, capped in fuchsia shadow pixels.
    for x, lean in ((523, -7), (709, 7)):
        _poly(s, (75, 38, 120), [(x, 361 + bob), (x + 30, 361 + bob), (x + 24 + lean, 503), (x - 4 + lean, 503)])
        _poly(s, (244, 77, 186), [(x + 7, 376 + bob), (x + 19, 376 + bob), (x + 15 + lean, 493), (x + 3 + lean, 493)])
        _rect(s, (255, 191, 84), x - 6 + lean, 500, 35, 11)
    _poly(s, (48, 30, 96), [(489, 326 + bob), (749, 326 + bob), (771, 357 + bob), (470, 357 + bob)])
    _poly(s, (114, 58, 178), [(492, 314 + bob), (744, 314 + bob), (759, 338 + bob), (479, 338 + bob)])
    for x in range(505, 737, 25):
        _rect(s, (206, 94, 229), x, 320 + bob, 15, 5)
    # Teacup, steam, and saucer sit on the tabletop.
    _rect(s, (255, 204, 110), 580, 289 + bob, 116, 13)
    _poly(s, (254, 130, 195), [(594, 244 + bob), (677, 244 + bob), (670, 292 + bob), (603, 292 + bob)])
    _rect(s, (255, 227, 177), 600, 249 + bob, 71, 9)
    _rect(s, (118, 54, 139), 610, 258 + bob, 48, 20)
    _rect(s, (254, 176, 213), 681, 252 + bob, 24, 30)
    _rect(s, (84, 37, 115), 687, 258 + bob, 12, 18)
    for i in range(3):
        x = 610 + i * 25 + math.sin(t * 1.8 + i) * 6
        _rect(s, (157, 255, 239), x, 211 - i * 10 + bob, 6, 20)


def _eggplant(s: pygame.Surface, t: float, progress: float, level: float) -> None:
    sway = math.sin(t * 2.1) * (8 + 12 * level)
    _sparkles(s, t, level, (248, 98, 213), 165)
    # Diagonal body made from broad, stepped pixel bands.
    body = [(555 + sway, 167), (626 + sway, 150), (710 + sway, 198), (732 + sway, 287), (704 + sway, 397), (641 + sway, 462), (563 + sway, 446), (522 + sway, 366), (523 + sway, 258)]
    _poly(s, (55, 23, 94), body)
    inner = [(568 + sway, 189), (625 + sway, 171), (687 + sway, 209), (707 + sway, 283), (681 + sway, 378), (632 + sway, 433), (579 + sway, 420), (545 + sway, 355), (545 + sway, 263)]
    _poly(s, (149, 57, 205), inner)
    for i in range(7):
        _rect(s, (191, 77, 227), 556 + sway + i * 17, 230 + i * 27, 30, 12)
    _poly(s, (53, 207, 145), [(578 + sway, 185), (595 + sway, 136), (623 + sway, 177), (650 + sway, 133), (670 + sway, 193), (637 + sway, 207)])
    _rect(s, (134, 255, 189), 596 + sway, 156, 17, 13)
    _rect(s, (249, 159, 239), 561 + sway, 235, 16, 90)
    _rect(s, (255, 205, 250), 581 + sway, 215, 12, 24)
    _rect(s, (255, 187, 78), 652 + sway, 366, 16, 16)


def _cat(s: pygame.Surface, t: float, progress: float, level: float) -> None:
    bob = math.sin(t * 3) * (5 + level * 5)
    blink = (math.sin(t * 1.7) + 1) / 2
    _sparkles(s, t, level, (107, 224, 255), 180)
    # Curled tail behind the kitten.
    tail = 690 + math.sin(t * 2.5) * 12
    _poly(s, (36, 79, 153), [(tail, 395 + bob), (757, 382 + bob), (773, 319 + bob), (748, 301 + bob), (733, 319 + bob), (742, 363 + bob), (684, 370 + bob)])
    _poly(s, (76, 168, 235), [(tail, 384 + bob), (744, 374 + bob), (758, 322 + bob), (748, 319 + bob), (730, 382 + bob)])
    _poly(s, (47, 85, 165), [(529, 254 + bob), (549, 165 + bob), (602, 216 + bob), (678, 211 + bob), (722, 163 + bob), (735, 269 + bob), (724, 398 + bob), (671, 444 + bob), (570, 433 + bob), (525, 378 + bob)])
    _poly(s, (92, 181, 239), [(544, 275 + bob), (558, 197 + bob), (603, 236 + bob), (678, 231 + bob), (711, 193 + bob), (718, 283 + bob), (707, 383 + bob), (664, 424 + bob), (583, 416 + bob), (543, 367 + bob)])
    _poly(s, (247, 117, 202), [(559, 204 + bob), (567, 187 + bob), (585, 216 + bob)])
    _poly(s, (247, 117, 202), [(695, 216 + bob), (712, 185 + bob), (712, 225 + bob)])
    _eyes(s, 302 + bob, blink, True)
    _rect(s, (255, 169, 207), 628, 343 + bob, 18, 12)
    _rect(s, (40, 58, 139), 623, 357 + bob, 28, 6)
    for y in (355, 369):
        _rect(s, (216, 252, 255), 548, y + bob, 49, 3)
        _rect(s, (216, 252, 255), 681, y + bob, 49, 3)
    _rect(s, (190, 245, 255), 579, 385 + bob, 29, 18)
    _rect(s, (190, 245, 255), 655, 385 + bob, 29, 18)


def _steak(s: pygame.Surface, t: float, progress: float, level: float) -> None:
    simmer = math.sin(t * 5) * (4 + 4 * level)
    _sparkles(s, t, level, (255, 185, 72), 178)
    # Plate, sauce, then a very chunky porterhouse silhouette.
    _poly(s, (72, 47, 123), [(499, 399), (540, 371), (723, 371), (775, 401), (740, 442), (541, 442)])
    _poly(s, (123, 88, 199), [(515, 399), (553, 380), (713, 380), (756, 403), (727, 426), (551, 426)])
    _poly(s, (113, 63, 50), [(527, 273 + simmer), (565, 218 + simmer), (677, 211 + simmer), (730, 251 + simmer), (731, 337 + simmer), (678, 384 + simmer), (577, 383 + simmer), (523, 336 + simmer)])
    _poly(s, (221, 88, 77), [(544, 279 + simmer), (575, 236 + simmer), (665, 231 + simmer), (710, 261 + simmer), (711, 325 + simmer), (667, 365 + simmer), (586, 363 + simmer), (543, 326 + simmer)])
    _poly(s, (255, 142, 101), [(574, 267 + simmer), (629, 246 + simmer), (679, 272 + simmer), (658, 315 + simmer), (601, 334 + simmer), (559, 309 + simmer)])
    # Mushroom sauce globs.
    for x, y, size in ((565, 343, 29), (626, 348, 35), (687, 336, 28), (596, 226, 22)):
        _rect(s, (244, 198, 119), x, y + simmer, size, 15)
        _rect(s, (255, 226, 148), x + 6, y - 6 + simmer, size - 12, 10)
        _rect(s, (135, 78, 73), x + 8, y + 13 + simmer, size - 16, 9)
    for i in range(4):
        _rect(s, (255, 226, 157), 555 + i * 42, 183 - i * 7 + math.sin(t * 2 + i) * 8, 7, 17)


def _human(s: pygame.Surface, t: float, progress: float, level: float) -> None:
    pulse = 1 + math.sin(t * 4.2) * 0.12 + level * 0.15
    _sparkles(s, t, level, (255, 152, 189), 190)
    # A warm little portrait and two welcoming, outstretched hands.
    _poly(s, (64, 35, 112), [(575, 390), (588, 292), (690, 292), (710, 390), (680, 440), (600, 440)])
    _poly(s, (246, 142, 109), [(590, 264), (599, 195), (651, 170), (696, 205), (700, 274), (667, 315), (615, 306)])
    _rect(s, (255, 187, 130), 604, 209, 76, 66)
    _rect(s, (72, 42, 105), 593, 194, 20, 58)
    _rect(s, (72, 42, 105), 675, 200, 20, 59)
    _rect(s, (56, 33, 87), 617, 232, 13, 11)
    _rect(s, (56, 33, 87), 661, 232, 13, 11)
    _rect(s, (255, 101, 153), 636, 263, 20, 8)
    # Arms burst out both sides in stair-step pixel segments.
    _poly(s, (234, 120, 111), [(598, 314), (569, 326), (529, 355), (486, 340), (471, 358), (526, 391), (594, 365)])
    _poly(s, (234, 120, 111), [(695, 314), (727, 326), (767, 355), (810, 340), (825, 358), (769, 391), (698, 365)])
    for x, flip in ((473, -1), (797, 1)):
        for j in range(4):
            _rect(s, (255, 190, 135), x + flip * j * 9, 335 - j * 13, 13, 40)
    # Bouncing heart between palms.
    cx, cy = 647, 350 - 15 * pulse
    _rect(s, (255, 92, 173), cx - 19 * pulse, cy - 9 * pulse, 18 * pulse, 18 * pulse)
    _rect(s, (255, 92, 173), cx + 2 * pulse, cy - 9 * pulse, 18 * pulse, 18 * pulse)
    _poly(s, (255, 92, 173), [(cx - 19 * pulse, cy + 4 * pulse), (cx + 20 * pulse, cy + 4 * pulse), (cx, cy + 30 * pulse)])
    _rect(s, (255, 220, 235), cx - 10 * pulse, cy - 5 * pulse, 7, 8)


def _dog(s: pygame.Surface, t: float, progress: float, level: float) -> None:
    bob = math.sin(t * 3.5) * (5 + level * 7)
    blink = (math.sin(t * 1.35 + 1) + 1) / 2
    _sparkles(s, t, level, (255, 191, 100), 183)
    # Wagging tail and floppy ears provide most of the motion.
    wag = math.sin(t * (6 + level * 6)) * 23
    _poly(s, (159, 84, 59), [(695, 385 + bob), (746, 367 + bob), (780, 390 + bob + wag), (770, 408 + bob + wag), (714, 398 + bob)])
    _poly(s, (255, 173, 91), [(703, 381 + bob), (746, 378 + bob), (770, 394 + bob + wag), (716, 392 + bob)])
    _poly(s, (135, 71, 68), [(532, 229 + bob), (502, 206 + bob), (498, 304 + bob), (545, 330 + bob), (559, 259 + bob)])
    _poly(s, (135, 71, 68), [(706, 229 + bob), (744, 205 + bob), (750, 305 + bob), (703, 330 + bob), (690, 259 + bob)])
    _poly(s, (179, 103, 69), [(535, 239 + bob), (559, 189 + bob), (685, 189 + bob), (718, 243 + bob), (709, 397 + bob), (668, 438 + bob), (576, 429 + bob), (529, 380 + bob)])
    _poly(s, (255, 181, 100), [(550, 251 + bob), (571, 207 + bob), (674, 207 + bob), (701, 252 + bob), (694, 378 + bob), (658, 418 + bob), (588, 410 + bob), (546, 368 + bob)])
    _eyes(s, 294 + bob, blink, False)
    _rect(s, (76, 47, 66), 627, 337 + bob, 26, 17)
    _rect(s, (255, 103, 158), 624, 364 + bob, 32, 18)
    _rect(s, (255, 213, 147), 571, 386 + bob, 31, 20)
    _rect(s, (255, 213, 147), 660, 386 + bob, 31, 20)


def _tomato(s: pygame.Surface, t: float, progress: float, level: float) -> None:
    bounce = abs(math.sin(t * 2.8)) * (8 + 12 * level)
    _sparkles(s, t, level, (255, 105, 155), 170)
    _poly(s, (92, 33, 81), [(544, 246 - bounce), (576, 200 - bounce), (659, 185 - bounce), (720, 224 - bounce), (739, 312 - bounce), (710, 394 - bounce), (649, 433 - bounce), (572, 411 - bounce), (526, 348 - bounce), (523, 286 - bounce)])
    _poly(s, (229, 61, 101), [(555, 258 - bounce), (582, 216 - bounce), (650, 202 - bounce), (705, 235 - bounce), (721, 307 - bounce), (695, 380 - bounce), (645, 415 - bounce), (582, 395 - bounce), (541, 338 - bounce), (540, 286 - bounce)])
    _poly(s, (255, 91, 100), [(575, 267 - bounce), (598, 229 - bounce), (632, 220 - bounce), (620, 382 - bounce), (580, 374 - bounce), (553, 326 - bounce)])
    _poly(s, (65, 202, 112), [(605, 213 - bounce), (615, 162 - bounce), (642, 204 - bounce), (674, 167 - bounce), (681, 218 - bounce), (722, 226 - bounce), (681, 244 - bounce), (647, 234 - bounce), (615, 249 - bounce), (575, 226 - bounce)])
    # Cheery face, with glints that keep its center legible over bloom.
    _rect(s, (65, 31, 76), 574, 291 - bounce, 20, 31)
    _rect(s, (65, 31, 76), 665, 291 - bounce, 20, 31)
    _rect(s, (255, 231, 201), 578, 294 - bounce, 8, 11)
    _rect(s, (255, 231, 201), 669, 294 - bounce, 8, 11)
    _rect(s, (96, 28, 78), 607, 348 - bounce, 50, 9)
    _rect(s, (255, 153, 173), 614, 340 - bounce, 35, 8)
    _rect(s, (255, 172, 126), 549, 332 - bounce, 18, 11)
    _rect(s, (255, 172, 126), 691, 332 - bounce, 18, 11)


def draw(s: pygame.Surface, key: str, t: float, progress: float, level: float) -> None:
    """Draw one central neon pixel illustration.

    ``t`` is absolute seconds, ``progress`` is the selected track's 0..1
    progress and ``level`` is its normalized audio energy.  Unknown keys use
    the tomato so the visualizer always has a friendly fallback.
    """
    progress = _clamp(progress, 0.0, 1.0)
    level = _clamp(level, 0.0, 1.0)
    # A tiny phase offset makes a paused / newly selected track feel distinct,
    # while keeping animation continuous when ``t`` advances.
    t += progress * 0.19
    painters = {
        "table": _table, "eggplant": _eggplant, "cat": _cat,
        "steak": _steak, "human": _human, "dog": _dog, "tomato": _tomato,
    }
    painters.get(key.lower(), _tomato)(s, t, progress, level)
