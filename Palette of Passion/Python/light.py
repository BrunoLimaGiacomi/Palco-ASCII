"""Low-resolution phosphor sky, pixel type, and the audio spectrum."""
from functools import lru_cache
from math import sin, cos, tau
import os
from pathlib import Path
from random import Random

import numpy as np
import pygame as pg

SIZE = 1280, 720
RGB = tuple[int, int, int]
AQUA = (53, 244, 239)
MINT = (158, 255, 197)
ICE = (227, 248, 255)
BERRY = (255, 61, 155)
ROSE = (255, 139, 184)
PEACH = (255, 157, 93)
GOLD = (255, 225, 120)
LILAC = (182, 135, 255)
IRIS = (116, 75, 245)
SKY = (54, 143, 252)
DARK = (8, 6, 30)
MUTED = (159, 164, 210)
PALETTE = (AQUA, MINT, ICE, BERRY, ROSE, PEACH, GOLD, LILAC, IRIS, SKY)
_seed = Random(303)
SEEDS = tuple((_seed.random(), _seed.random(), _seed.random()) for _ in range(2200))


def fade(c: RGB, k: float) -> RGB:
    k = min(1., max(k, 0.))
    return int(k*c[0]), int(k*c[1]), int(k*c[2])


@lru_cache(maxsize=48)
def font(size: int, body: bool = False) -> pg.font.Font:
    path = Path(os.getenv("WINDIR","C:/Windows"))/"Fonts"/("seguisb.ttf" if body else "consolab.ttf")
    if path.exists():
        return pg.font.Font(path, size)
    return pg.font.SysFont("dejavusans" if body else "dejavusansmono,menlo", size, bold=True)


def label(s: pg.Surface, text: str, x: float, y: float, size: int, c: RGB = ICE,
          center: bool = True, body: bool = False) -> None:
    image = font(size,body).render(text, True, c)
    point = round(x),round(y)
    s.blit(image,image.get_rect(center=point) if center else point)


def spark(s: pg.Surface, x: float, y: float, r: float, color: RGB) -> None:
    x,y,r = int(x),int(y),max(2,int(r))
    pg.draw.rect(s,color,(x-r,y-1,r*2,2))
    pg.draw.rect(s,color,(x-1,y-r,2,r*2))
    if r>5:
        pg.draw.rect(s,ICE,(x-2,y-2,4,4))


def portal(s: pg.Surface, x: int, y: int, r: int, t: float, color: RGB) -> None:
    for radius in (r, r+12, r+43):
        pg.draw.circle(s,fade(color,.34 if radius==r else .19),(x,y),radius,1)
    for j in range(90):
        a = j*tau/90+t*.07
        size = 14 if j%5==0 else 4
        pg.draw.line(s,fade(color,.58),(x+r*cos(a),y+r*sin(a)),
                     (x+(r+size)*cos(a),y+(r+size)*sin(a)),2)
    for j in range(4):
        a = t*.6+j*tau/4
        pg.draw.arc(s,color,(x-r-12,y-r-12,2*r+24,2*r+24),a,a+.32,3)
        spark(s,x+(r+12)*cos(a),y-(r+12)*sin(a),7,ICE)


def sky_texture() -> pg.Surface:
    """Paint an indigo nebula once. Stars and foreground move independently."""
    y,x = np.mgrid[0:360,0:640]
    pixels = np.zeros((360,640,3),np.float32)
    pixels[:] = (6,4,23)
    for cx,cy,rx,ry,c in ((330,170,265,132,(20,14,55)),(100,174,128,114,(19,8,32)),
                           (500,173,115,125,(15,19,40)),(309,220,230,42,(26,0,34))):
        pixels += np.exp(-((x-cx)/rx)**2-((y-cy)/ry)**2)[:,:,None]*c
    for i in range(4):
        curve = y-214+58*np.sin(x/113+i*.28)+.14*(x-310)
        pixels += np.exp(-(curve/(11+5*i))**2)[:,:,None]*(9,3,13)
    pixels *= (1-.35*(np.abs(y-162)/205)**2)[:,:,None]
    return pg.transform.scale(pg.surfarray.make_surface(pixels.astype('uint8').transpose(1,0,2)),SIZE)


class Sky:
    def __init__(self) -> None:
        self.texture = sky_texture()
        self.glow = pg.Surface((256,144))
        self.diffuse = pg.Surface(SIZE)
        self.stripes = pg.Surface(SIZE,pg.SRCALPHA)
        for y in range(0,720,4):
            pg.draw.line(self.stripes,(0,0,8,30),(0,y),(1280,y))

    def paint(self,s: pg.Surface,t: float,level: float, still: bool = False) -> None:
        s.blit(self.texture,(0,0))
        for i,(a,b,z) in enumerate(SEEDS[:410]):
            x = (a*1280+t*(3+19*z))%1280
            y = 720*b
            intensity = .58+.32*sin(i+t*(1+z))
            c = fade(PALETTE[i%10],intensity)
            if i%12==0:
                spark(s,x,y,2+intensity*5,c)
            else:
                pg.draw.rect(s,c,(x,y,1+int(z*2),1+int(z*2)))
        for i in range(4):
            x = (t*150+i*393)%1550
            y = 119+73*i-x*.096
            for k in range(28):
                pg.draw.rect(s,fade((AQUA,BERRY,LILAC,GOLD)[i],.81-k*.029),
                             (x-4*k,y+k*.38,4,2))
            spark(s,x,y,5,ICE)
        if still:
            return
        # A receding floor of shifting pixels.
        for i in range(13):
            q = ((i+t*2)%13)/13
            yy = 474+74*q*q
            for j in range(-15,16):
                x = 640+j*(32+30*q)
                y = yy+sin(j*.52+t*2.1+i*.38)*9*level
                pg.draw.rect(s,fade(LILAC,.22+.31*q),(x,y,2+q*6,2))

    def finish(self,s: pg.Surface) -> None:
        pg.transform.smoothscale(s,self.glow.get_size(),self.glow)
        self.glow.fill((105,105,115),special_flags=pg.BLEND_RGB_MULT)
        pg.transform.smoothscale(self.glow,SIZE,self.diffuse)
        s.blit(self.diffuse,(0,0),special_flags=pg.BLEND_RGB_ADD)
        s.blit(self.stripes,(0,0))


def eq(s: pg.Surface, bands: list[float], t: float) -> None:
    for i,v in enumerate(bands):
        for side in (-1,1):
            x = 640+side*505
            y = 188+i*11
            c = (AQUA,SKY,LILAC,BERRY,PEACH,GOLD)[i//4]
            for j in range(1+int(v*11)):
                pg.draw.rect(s,fade(c,1.-j*.052),(x+side*8*j,y,5,5))
    for side in (-1,1):
        x = 640+side*462
        pg.draw.line(s,(75,57,129),(x,192),(x,441))
        spark(s,x,316+121*sin(t*1.6),5,AQUA if side<0 else BERRY)
