"""Orbiting glyphs, simulated terrain and the collapse of the world."""
from functools import lru_cache
from math import sin, cos, sqrt, atan2, asin, tau, pi
from random import Random

import pygame as pg

from painter import Painter, CYAN, MINT, BLUE, PINK, WHITE, GOLD, VIOLET, DIM, shade

rng = Random(915)
DUST = [(rng.random(), rng.random(), rng.random()) for _ in range(1700)]


@lru_cache(maxsize=4)
def globe_grid(radius: int) -> list[tuple]:
    pixels = []
    for y in range(-radius, radius+1, 12):
        for x in range(-radius, radius+1, 8):
            u, v = x/radius, y/radius
            if u*u+v*v >= 1:
                continue
            z = sqrt(1-u*u-v*v)
            pixels.append((x, y, atan2(u,z), asin(v), z, .67*z-.55*u-.48*v))
    return pixels


def planet(p: Painter, x: int, y: int, radius: int, t: float, level: float) -> None:
    """Rotate an analytic surface in spherical coordinates under stationary light."""
    for k in range(3):
        pg.draw.circle(p.screen, [(11,47,78), (19,84,119), (19,136,174)][k],
                       (x,y), radius+9-4*k, 1)
    pg.draw.circle(p.screen, (4, 9, 27), (x,y), radius)
    for dx,dy,lon,lat,z,light in globe_grid(radius):
        a = lon+t*.39
        elevation = sin(3*a+lat*2)+.77*sin(a-6*lat)+.4*sin(7*a+lat*5)+.24*cos(11*a-lat*13)
        night = light < .14
        if elevation > .36:
            ink = (31, 122, 149) if night else MINT if light > .55 else CYAN
            char = "#" if elevation > .95 else "%"
        else:
            ink = (51, 56, 138) if night else BLUE if light < .83 else CYAN
            char = "~" if light > .45 else ":"
        if abs(lat)>1.05 or sin(11*lat+2*cos(4*a-t*.48))>.96:
            ink, char = (VIOLET if night else WHITE), "="
        if night and elevation > .4 and (dx*7+dy*3)%19<3:
            ink, char = GOLD, "*"
        if z < .24:
            ink, char = (PINK if night else CYAN), "@"
        p.glyph(char,x+dx,y+dy,14,ink)
    for k in range(3):
        for i in range(410):
            a = tau*i/410
            dx = radius*(1.52+.085*k)*cos(a)
            dy = radius*(.32+.022*k)*sin(a)-dx*.32
            if sin(a)<0 and dx*dx+dy*dy < (radius+9)**2:
                continue
            spark = cos(a-1.7*t+k*.12)>.992
            color = WHITE if spark else (PINK,(117,49,131),GOLD)[k]
            p.dot(color,x+dx,y+dy,3 if spark else 2 if k == 0 else 1)
            if i%19==0:
                p.glyph("+",x+dx,y+dy,14,color)
    mx = x+radius*(1.08+.18*cos(t*.74))
    my = y-radius*(.88+.19*sin(t*.74))
    pg.draw.circle(p.screen,(28,24,65),(mx,my),28)
    for i in range(75):
        r = 27*sqrt(i/75)
        u,v = r*cos(i*2.4+t*.3),r*sin(i*2.4+t*.3)
        p.glyph("o.+"[i%3],mx+u,my+v,11,WHITE if u-v < -4 else VIOLET)
    pg.draw.circle(p.screen, GOLD, (mx,my), 29+level*2,1)


def cosmos(p: Painter, key: str, t: float, progress: float, level: float) -> None:
    if key == "planet":
        planet(p, 640, 312, 175, t, level)
        for i, label in enumerate(("OCEANS", "CLIMATE", "LIFE", "ONLINE")):
            ink = MINT if progress*4 >= i else DIM
            p.text(f"{i+1:02}  {label}", 90, 233+34*i, 18, ink,False)
        p.text(f"{progress:.0%}",1080,306,40,CYAN)
    elif key == "globe":
        planet(p,434,310,162,t,level)
        past = 50 < t < 55
        p.text("BABYLON" if past else "ARCADIA",808,193,42,WHITE,False)
        for i,(field,value) in enumerate((("EPOCH","2332 BC" if past else "PRESENT"),
                                         ("ORBIT","365 DAYS"),("POPULATION","02"),("BIOSPHERE","ONLINE"))):
            p.text(field,810,269+i*38,18,DIM,False)
            p.text(value,994,269+i*38,18,CYAN if i%2 else MINT,False)
    elif key == "tunnel":
        for i in range(20):
            z = ((i/20)+t*.42)%1
            r = 18+570*z**3
            a = t*.83+z*2.6
            pts = [(640+r*cos(a+k*pi/2),310+r*sin(a+k*pi/2)) for k in range(4)]
            ink = (CYAN,PINK,VIOLET,GOLD)[i%4]
            pg.draw.polygon(p.screen, shade(ink,.24+z*.66),pts,1+int(2*z))
            for j,(x,y) in enumerate(pts):
                p.glyph("01#!"[j],x,y,int(13+18*z),ink)
        p.text("!",640,310,36,WHITE)
    else:
        eclipse(p,t,progress,level, key == "eclipse" and t > 190)


def eclipse(p: Painter, t: float, progress: float, level: float, unwind: bool = False) -> None:
    """Collapse at 2:20, then an unmistakable reverse-unwind near the ending."""
    r = 63+64*sin(progress*pi)+10*level
    for i,(u,v,w) in enumerate(DUST):
        distance = r+7+u*u*375
        a = v*tau+t*190/distance * (-1 if unwind else 1)
        x = distance*cos(a)
        y = distance*sin(a)*.18-x*.18+(w-.5)*19
        if sin(a)<0:
            y -= (r+9)*max(0,1-(x/(r*1.5))**2)**1.6
        c = WHITE if u < .12 else MINT if unwind and u < .45 else GOLD if u<.45 else PINK if u<.7 else VIOLET
        if i%4:
            p.dot(c,640+x,310+y,1+int(w*2))
        else:
            p.glyph(".:+*01"[i%6],640+x,310+y,12,c)
    pg.draw.circle(p.screen,(0,0,5),(640,310),r)
    pg.draw.circle(p.screen,MINT if unwind else WHITE,(640,310),r,3)
    pg.draw.circle(p.screen,GOLD,(640,310),r+5,1)
    for i in range(60):
        a = i*tau/60+t
        p.glyph("<" if unwind else "+",640+(r+12)*cos(a),310+(r+12)*sin(a),9,MINT if unwind else PINK)
    if unwind:
        p.text("UNWIND // MEMORY REVERSED",640,486,17,MINT)
