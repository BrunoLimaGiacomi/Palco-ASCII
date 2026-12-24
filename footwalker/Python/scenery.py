"""Layered nocturnes drawn in a 480 x 270 pixel grid."""
from __future__ import annotations
from functools import lru_cache
from math import sin, cos, tau
from random import Random
import pygame as pg

Color=tuple[int,int,int]
def mix(a:Color,b:Color,f:float)->Color:
    return tuple(int(i+(j-i)*max(0,min(1,f))) for i,j in zip(a,b))

@lru_cache(maxsize=48)
def lamp(r:int,col:Color)->pg.Surface:
    g=pg.Surface((2*r,2*r))
    for j in range(r,0,-1):
        pg.draw.circle(g,tuple(int(a*(1-j/r)**2) for a in col),(r,r),j)
    return g

def glow(s:pg.Surface,x:int,y:int,r:int,c:Color)->None:
    s.blit(lamp(r,c),(x-r,y-r),special_flags=pg.BLEND_ADD)

def tree(s:pg.Surface,rng:Random,x:int,y:int,h:int,c:Color,light:Color)->None:
    pg.draw.line(s,c,(x,y-h),(x,y),max(1,h//21))
    for j in range(5,h-7,4):
        a=y-h+j
        for d in (-1,1):
            b=x+d*int(j*rng.uniform(.15,.36))
            points=[(x,a-7),(b,a+7),(x+(b-x)//2,a+6),(x,a+10)]
            pg.draw.polygon(s,c,points)
            if d*x<0 or d<0:pg.draw.line(s,light,points[0],points[1])

def citadel(s:pg.Surface,rng:Random,x:int,y:int,h:int,c:Color,light:Color,old:bool)->None:
    w=rng.randrange(7,17)
    pg.draw.rect(s,c,(x,y-h,w,h))
    pg.draw.line(s,light,(x,y-h),(x,y-1))
    if old:
        pg.draw.polygon(s,c,[(x-2,y-h),(x+w//2,y-h-w*2),(x+w+2,y-h)])
        pg.draw.line(s,light,(x-2,y-h),(x+w//2,y-h-w*2))
    else:pg.draw.line(s,c,(x+w//2,y-h-10),(x+w//2,y-h))
    for a in range(x+2,x+w-1,4):
        for b in range(y-h+4,y-3,6):
            if rng.random()<.38:pg.draw.rect(s,light,(a,b,1,3))

def arch(s:pg.Surface,a:Color,b:Color,black:Color)->None:
    for x in (0,48,432,480):
        for dx in (-11,9):
            pg.draw.rect(s,black,(x+dx,0,5,225))
            pg.draw.line(s,b,(x+dx,10),(x+dx,214))
        for j,w in [(22,19),(30,14),(198,15),(204,20),(210,25)]:
            pg.draw.rect(s,black,(x-w,j,2*w,7))
            pg.draw.line(s,b,(x-w,j),(x+w,j))
    for d in [-1,1]:
        for i in range(5):
            pts=[(240+d*int((180-i*4)*sin(j*.026)),int((135+i*4)*(1-cos(j*.026)))-21+i*3) for j in range(61)]
            pg.draw.lines(s,b if i%2 else black,False,pts,2 if i%2 else 5)
    for i in range(12):
        ang=tau*i/12
        pts=[(240+round(r*sin(ang+k)),89+round(r*cos(ang+k))) for r,k in [(9,0),(52,-.21),(76,0),(52,.21)]]
        pg.draw.polygon(s,mix(a,b,i%3*.18),pts)
        pg.draw.lines(s,black,True,pts,2)
    for r in (10,16,73,78,82):pg.draw.circle(s,b,(240,89),r,1)

@lru_cache(maxsize=12)
def paint(place:str,seed:int,ink:Color,fire:Color)->pg.Surface:
    rng=Random(seed)
    s=pg.Surface((480,270))
    navy=(6,7,20)
    night=mix(navy,ink,.075)
    horizon=mix(mix(navy,ink,.42),fire,.23)
    for y in range(270):
        pg.draw.line(s,mix(night,horizon,(y/197)**1.8),(0,y),(479,y))
    for _ in range(310):
        x,y=rng.randrange(480),rng.randrange(195)
        s.set_at((x,y),mix(ink,fire,rng.random()))
    cx=95+seed%287
    cy=55+seed%36
    glow(s,cx,cy,132,mix(navy,fire,.54))
    if place not in ('hall','glass','clock','city'):
        r=24+seed%24
        pg.draw.circle(s,fire,(cx,cy),r)
        for j in range(0,r*2,3):
            dx=int((r*r-(r-j)**2)**.5)
            pg.draw.line(s,mix(fire,navy,.07+j/r*.18),(cx-dx,cy-r+j),(cx+dx,cy-r+j))
        if place in ('void','ruins','lake'):pg.draw.circle(s,night,(cx+7,cy-5),r-2)
    for i in range(3):
        fog=mix(navy,horizon,.75-.26*i)
        y=158+i*19
        ridge=[]
        for x in range(480):
            d=abs(x-235)/235
            a=sin(x*.032+seed+i)*14+cos(x*.084+i)*5+sin(x*.17+seed)*3
            ridge.append((x,int(y-46*d+a*d+rng.random()*3)))
        if place not in ('sky','clock','void','glass','hall'):
            pg.draw.polygon(s,fog,ridge+[(479,269),(0,269)])
            pg.draw.lines(s,mix(fog,ink,.14),False,ridge)
        if place in ('woods','field','snow'):
            for x in range(0,480,6):
                tree(s,rng,x,y+7,int(rng.randint(20,62)*abs(x-240)/240)+15,fog,mix(fog,ink,.2))
        if place in ('city','ruins'):
            for x in range(0,480,12):
                citadel(s,rng,x,y+12,int(rng.randrange(20,88)*abs(x-240)/240)+18,fog,mix(fog,fire,.43),place=='ruins')
    if place in ('hall','glass'):
        arch(s,mix(night,ink,.17),mix(navy,fire,.46),navy)
        for j in range(215,270):
            s.blit(s,(0,j),(0,428-j,480,1))
            pg.draw.line(s,night,(0,j),(480,j)) if j%3==0 else None
    if place in ('sea','lake','ice'):
        for i in range(78):
            y=192+i
            s.blit(s,(int(sin(i*3)*3),y),(0,191-i,480,1))
            if i%3==0:pg.draw.line(s,night,(0,y),(480,y))
            dx=rng.randint(2,12+i//2)
            pg.draw.line(s,mix(night,fire,rng.uniform(.24,.73)),(cx-dx,y),(cx+dx,y))
    if place in ('snow','woods','field'):
        for x in (0,25,463,479):tree(s,rng,x,230,rng.randrange(108,177),navy,mix(navy,ink,.33))
    veil=pg.Surface(s.get_size())
    veil.fill((152,153,177))
    s.blit(veil,(0,0),special_flags=pg.BLEND_MULT)
    return s

def animate(s:pg.Surface,place:str,weather:str,t:float,v:float,ink:Color,hot:Color,seed:int)->None:
    s.blit(paint(place,seed,ink,hot),(0,0))
    if place=='clock':
        for i in range(60):
            a=tau*i/60
            def point(r:int)->tuple[int,int]:return (240+round(r*sin(a)),126+round(r*cos(a)))
            pg.draw.line(s,hot,point(99 if i%5 else 91),point(101),1)
        for r in (104,107,74):pg.draw.circle(s,ink,(240,126),r,1)
        for a,r in ((t*.6,87),(t*.05,46)):
            pg.draw.line(s,hot,(240,126),(240+int(r*sin(a)),126-int(r*cos(a))),2)
    if place in ('sky','peaks','sea'):
        for j in range(36):
            x=int((j*179-t*(2+j%5))%620)-70
            y=26+j*97%155
            pg.draw.line(s,mix((10,12,25),ink,.31),(x,y),(x+j%29+11,y))
    if place in ('lake','sea','ice'):
        for i in range(54):
            x=int((t*9+41*i+sin(i*2+t)*8)%500)-20
            y=194+(i*23)%64
            pg.draw.line(s,mix((9,12,22),ink,.45),(x,y),(x+i%21,y))
    for i in range(138):
        speed=1+i%5
        x=int((i*67+sin(i+t*.69)*3+t*speed*(4 if weather=='rain' else 1))%480)
        y=int((i*i*11+53*i+t*speed*dict(rain=21,snow=4,fire=-7,glow=-3,stars=0,petal=4).get(weather,1))%270)
        c=mix((9,11,22),hot if i%3 else ink,.42+.27*sin(i+3*t)+.25*v)
        if weather=='rain':pg.draw.line(s,c,(x,y),(x-3,y+8))
        elif weather=='petal':pg.draw.line(s,c,(x,y),(x+2,y+int(2*sin(t+i))))
        else:
            if i%11==0:glow(s,x,y,6,c)
            s.set_at((x,y),c)

