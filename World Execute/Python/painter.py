"""Fixed-resolution neon stage. Keep cached text surfaces bounded."""
from functools import lru_cache
from pathlib import Path
import math
import os
import random

import pygame as pg

Color = tuple[int, int, int]
Point = tuple[float, float]
CYAN = (54, 227, 255)
PINK = (255, 69, 166)
GOLD = (255, 198, 83)
WHITE = (232, 249, 255)
BLUE = (65, 122, 255)
MINT = (99, 255, 200)
RED = (255, 64, 79)
VIOLET = (168, 107, 255)
DIM = (126, 158, 194)
SIZE = (1280, 720)


def shade(color: Color, factor: float) -> Color:
    return tuple(max(0, min(255, int(c * factor))) for c in color)


@lru_cache(maxsize=64)
def font(size: int, face: str = "mono") -> pg.font.Font:
    directory = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    name = {"mono": "consolab.ttf", "body": "seguisb.ttf", "title": "arialbd.ttf"}[face]
    if (directory / name).is_file():
        return pg.font.Font(directory / name, size)
    family = "dejavusansmono,liberationmono,menlo" if face == "mono" else "dejavusans,arial"
    return pg.font.SysFont(family, size, bold=True)


@lru_cache(maxsize=3500)
def stamp(text: str, size: int, color: Color, face: str) -> pg.Surface:
    return font(size, face).render(text, True, color)


class Painter:
    def __init__(self, screen: pg.Surface) -> None:
        self.screen = screen
        self.background = pg.Surface(SIZE)
        self.background.fill((4, 7, 18))
        rng = random.Random(127)
        self.stars = [(rng.randrange(1280), rng.randrange(720), rng.random())
                      for _ in range(280)]
        self.scan = pg.Surface(SIZE, pg.SRCALPHA)
        for y in range(0, 720, 3):
            pg.draw.line(self.scan, (0, 0, 10, 36), (0, y), (1280, y))
        self.bloom = pg.Surface(SIZE)
        self.small = pg.Surface((256, 144))

    def text(self, text: str, x: float, y: float, size: int, color: Color,
             center: bool = True, face: str = "mono") -> None:
        image = stamp(text, size, color, face)
        pos = round(x), round(y)
        self.screen.blit(image, image.get_rect(center=pos) if center else pos)

    def glyph(self, char: str, x: float, y: float, size: int, color: Color) -> None:
        image = stamp(char, size, color, "mono")
        self.screen.blit(image, (int(x)-image.get_width()//2, int(y)-image.get_height()//2))

    def line(self, color: Color, a: Point, b: Point, width: int = 1) -> None:
        pg.draw.line(self.screen, color, a, b, width)

    def dot(self, color: Color, x: float, y: float, radius: int = 2) -> None:
        pg.draw.circle(self.screen, color, (x, y), radius)

    def sky(self, t: float) -> None:
        self.screen.blit(self.background, (0, 0))
        for i, (x, y, z) in enumerate(self.stars):
            x = (x+(2+z*6)*t) % 1280
            intensity = .15 + .38*z + .14*math.sin(i+t*1.8)
            tint = CYAN if i % 4 else PINK
            self.dot(shade(tint, intensity), x, y, 1 if z < .94 else 2)
            if z > .96:
                self.glyph("+", x, y, 14, shade(WHITE, intensity))

    def finish(self, crt: bool, glitch: float, t: float) -> None:
        if crt:
            pg.transform.smoothscale(self.screen, (256, 144), self.small)
            pg.transform.smoothscale(self.small, SIZE, self.bloom)
            self.bloom.fill((125,125,125), special_flags=pg.BLEND_RGB_MULT)
            self.screen.blit(self.bloom, (0, 0), special_flags=pg.BLEND_RGB_ADD)
            self.screen.blit(self.scan, (0, 0))
        if glitch > 0:
            rng = random.Random(int(t*22))
            for _ in range(int(12*glitch)):
                y = rng.randrange(90, 530)
                h = rng.randint(2, 13)
                strip = self.screen.subsurface((0, y, 1280, h)).copy()
                self.screen.blit(strip, (rng.randrange(-45, 46), y))
