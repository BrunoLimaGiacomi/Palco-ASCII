"""A pair of celestial carp, painted in animated pixel scales."""
from math import sin, cos, pi
import pygame as pg

from light import AQUA, BERRY, DARK, GOLD, ICE, IRIS, LILAC, PEACH, ROSE, SKY, fade, spark


def carp(s: pg.Surface,cx: float,cy: float,t: float,scale: float,blue: bool=False,
         facing: int=1,tilt: float=0.) -> None:
    local = pg.Surface((92,64),pg.SRCALPHA)
    high,mid,low,deep = (AQUA,SKY,IRIS,(52,24,121)) if blue else (GOLD,PEACH,BERRY,(150,25,103))
    # Layers of fan-shaped fins share the body motion at their attachment points.
    for flip in (-1,1):
        for j in range(10):
            a = j/10
            for i in range(43):
                q = i/42
                x = 58-i*(1-a*.24)
                y = 32+flip*(7*(1-q)+q*(18-13*a)+8*sin(q*pi)+3*q*sin(t*3+a*4))
                local.set_at((int(x),int(y)),(mid,high,low,low,deep)[j%5])
        for j in range(13):
            for i in range(28):
                q = i/28
                x = 30-i
                y = 32+flip*q*(6+j*.92+6*sin(q*pi)+4*sin(t*3+q*2))
                local.set_at((int(x),int(y)),(low,mid,high,mid,deep)[j%5])
    for i in range(58):
        u = i/57
        x = 25+i
        center = 32+int(2.7*sin(t*2-u*5)*(1-u))
        r = int(1+13.2*(sin(pi*u)**.59)*(.44+.96*u))
        for j in range(-r,r+1):
            v = j/r
            wave = sin(i*.24+v*2+t*.21)
            color = high if v<-.32 else mid if v<.35 else low
            if wave>.27 and 10<i<47:
                color = ICE if v<.05 else (AQUA if blue else ROSE)
            if j%4==0 and (i+j//4*2)%5 in (0,1) and 7<i<46:
                color = deep if v>.2 else high
            if abs(j)==r:
                color = ICE if j<0 else deep
            local.set_at((x,center+j),color)
    for j in range(8):
        for i in range(16):
            local.set_at((63-i,35+j+int(i*.55+sin(i*.22+t)*2)),
                         (deep,low,mid,high)[j%4])
    pg.draw.circle(local,deep,(73,28),5)
    pg.draw.circle(local,high,(73,28),4)
    pg.draw.circle(local,DARK,(73,28),3)
    pg.draw.rect(local,ICE,(71,26,2,2))
    pg.draw.lines(local,deep,False,[(78,34),(80,35),(82,34)])
    for j in (-1,1):
        for i in range(19):
            local.set_at((83-i,35+int(i*.67+j*3*sin(i*.28+t*2))),high)
    if facing<0:
        local = pg.transform.flip(local,True,False)
    fish = pg.transform.rotate(pg.transform.scale(local,(int(92*scale),int(64*scale))),tilt)
    s.blit(fish,fish.get_rect(center=(cx,cy)))
    for j in range(5):
        phase = (t*.57+j*.2)%1
        x = cx+facing*scale*(36+phase*7+sin(t+j))
        y = cy-scale*(phase*28+facing*tilt*.55)
        pg.draw.circle(s,fade(high,1-phase*.75),(x,y),int(scale*(1+phase*1.4)),2)
        spark(s,x-2,y-3,2,ICE)


def dance(s: pg.Surface,t: float,level: float) -> None:
    for j in range(2):
        a = t*.57+j*pi
        x = 640+216*cos(a)
        y = 305+109*sin(a)
        carp(s,x,y,t+j,3.6+.22*level,j==1,1 if sin(a)<0 else -1,22*cos(a))
