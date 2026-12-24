"""Quartet console, drawn entirely from pixel shapes and local type."""
import math
from typeart import compose
import pygame as pg

from light import (AQUA, GOLD, BERRY, ROSE, LILAC, ICE, DARK, MINT, PEACH, MUTED, SIZE,
                   Sky, label, fade, spark, eq, portal, font)
from soundtrack import SECONDS, CUTS, Soundtrack, scene_at
from soundtrack import KEY, TITLE
import palette as ART


ACCENT, SECOND, TINT = {
    "palette": (ROSE, GOLD, (255, 160, 190)),
    "dilemma": (AQUA, BERRY, (135, 195, 255)),
    "resist": (PEACH, MINT, (255, 125, 74)),
    "dizzy": (GOLD, AQUA, (215, 150, 255)),
}[KEY]
PLAY = pg.Rect(77,523,225,60)
FINALE = pg.Rect(322,523,234,60)
TIMELINE = pg.Rect(75,646,1130,36)


def render(s: pg.Surface, code: int, t: float, p: float, level: float) -> None:
    s.blit(pg.transform.scale(ART.draw(code,t,p,level),(1184,474)),(48,74))


def stamp(t: float) -> str:
    return f"{int(t)//60:02d}:{int(t)%60:02d}"


def cover(s: pg.Surface,sky: Sky,t: float,silent: bool,mouse: tuple[int,int],
          effects: bool,length: float = SECONDS) -> None:
    s.fill(DARK)
    scene=ART.draw(0,t,.62,.65)
    pic=pg.transform.scale(scene.subsurface((76,0,328,192)),(670,392))
    s.blit(pic,(549,125))
    for x in (549,1218):
        pg.draw.line(s,SECOND,(x,117),(x,148),2)
        pg.draw.line(s,ACCENT,(x,495),(x,525),2)
    if effects:
        sky.finish(s)
    label(s,"MYTH & ROID   /   0"+str(("palette","dilemma","resist","dizzy").index(KEY)+1),78,62,24,SECOND,False)
    label(s,"SEM ÁUDIO" if silent else "LIVE EDITION",1100,75,21,ACCENT)
    lines = {"palette":["Palette","of Passion"],"dilemma":["DiLe","MMa"],
             "resist":["RESIST","-IST"],"dizzy":["Dizzy","Giddy"]}[KEY]
    for j,line in enumerate(lines):
        size = min(121, int(890/len(line)))
        while font(size,True).size(line)[0]>449:
            size-=1
        for d,ink in [(8,fade(ACCENT,.38)),(0,ACCENT if not j else SECOND)]:
            label(s,line,72+d,177+j*122+d,size,ink,False,True)
    for rect,text,col in [(PLAY,"> INICIAR",ACCENT),(FINALE,"FINAL "+stamp(CUTS[-2]),SECOND)]:
        pg.draw.rect(s,col,rect,border_radius=6)
        if not rect.collidepoint(mouse):
            pg.draw.rect(s,DARK,rect.inflate(-5,-5),border_radius=5)
        label(s,text,*rect.center,24,DARK if rect.collidepoint(mouse) else col)
    pg.draw.line(s,MUTED,(76,622),(1202,622))
    label(s,"ESPAÇO  tocar / pausar     ← →  5s     F  tela cheia     C  efeitos    A  ASCII",76,650,19,ICE,False)
    label(s,stamp(length),1155,660,22,SECOND)


def draw(s: pg.Surface, sky: Sky, music: Soundtrack, t: float,
         effects: bool = True, paused: bool = False, ascii_mode: bool = False) -> None:
    cue,q,idx = scene_at(t)
    level,bands = music.values(t)
    s.fill(DARK)
    s.set_clip((0,74,1280,474))
    if ascii_mode:
        s.blit(compose(ART.draw(int(cue.scene),t,q,level)),(48,77))
    else:
        render(s,int(cue.scene),t,q,level)
    s.set_clip((0,74,1280,474))
    if effects and KEY=="palette" and idx>=3:
        age = t-CUTS[idx]
        if age < .8:
            for i in range(150):
                theta = i*2.4
                r = (i%15+2)*75*(1-(1-age/.8)**3)
                spark(s,640+1.6*r*math.cos(theta),310+r*math.sin(theta),
                      7*(1-age/.8),ACCENT if i%2 else SECOND)
    for j,band in enumerate(bands):
        for side in (1,-1):
            width = 2+int(band*34)
            x = 7 if side<0 else 1273-width
            y = 193+j*10
            pg.draw.rect(s,fade(ACCENT if side<0 else SECOND,.38+.6*band),(x,y,width,4))
    s.set_clip(None)
    if effects:
        sky.finish(s)
    spark(s,87,43,11+level*4,ACCENT)
    label(s,TITLE,118,28,23,ICE,False)
    label(s,f"0x{idx+1:02X}",875,44,19,LILAC)
    label(s,"PAUSA" if paused else "PREVIEW" if music.track is None else "PLAY",992,44,19,GOLD if paused else MINT)
    label(s,stamp(t)+" / "+stamp(music.length),1130,44,20,ICE)
    pg.draw.line(s,(66,52,107),(75,71),(1205,71))
    pg.draw.line(s,(66,52,107),(75,551),(1205,551))
    # The central strip follows the spectrum without covering the animation.
    for i,band in enumerate(bands):
        h=2+round(24*band)
        for direction in (-1,1):
            x=640+direction*(10+i*19)
            pg.draw.rect(s,fade(ACCENT if i<12 else SECOND,.55+.4*band),(x-4,598-h,8,2*h),border_radius=3)
    xx = TIMELINE.left
    head = xx+int(TIMELINE.width*min(1.,t/music.length))
    pg.draw.rect(s,(69,60,121),(xx,661,TIMELINE.width,6))
    pg.draw.rect(s,AQUA,(xx,661,head-xx,6))
    for at in CUTS:
        if at < music.length:
            mark = xx+int(TIMELINE.width*at/music.length)
            pg.draw.rect(s,ROSE if at==CUTS[-2] else LILAC,(mark,658,3,12))
    pg.draw.rect(s,ICE,(head-5,655,11,18))
