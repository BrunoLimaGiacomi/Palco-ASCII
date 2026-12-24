"""Distinct environments and variations for the returns of musical themes."""
from math import sin,cos,pi,tau
import pygame as pg
from light import (AQUA, MINT, BERRY, LILAC, GOLD, ROSE, ICE, SKY, IRIS, PEACH, DARK,
                   PALETTE, SEEDS, fade, spark)
from dream import heart


def world(s: pg.Surface,key: str,t: float,level: float) -> None:
    if key in {"bubbles","steak","vessel","table","tomato"}:
        tint = (38,143,174) if key in {"bubbles","vessel"} else (170,60,74)
        for layer in range(3):
            for x in range(0,1280,10):
                y = 450+layer*35+18*sin(x*.016+t*2+layer)+14*cos(x*.008-t)
                pg.draw.rect(s,fade(tint,.46-layer*.11),(x,y,10,560-y))
                if (x+10*layer)%50==0:
                    pg.draw.rect(s,fade(tint,1.),(x,y+5,9,3))
    elif key in {"cat","dog","glitch","human","hunt","love"}:
        for i,(a,b,c) in enumerate(SEEDS[:42]):
            x = i*32
            h = int(38+150*a)
            pg.draw.rect(s,(17,14,51),(x,550-h,33,h))
            pg.draw.rect(s,(36,20,68),(x,550-h,8,h))
            if a>.8:
                pg.draw.line(s,LILAC,(x+16,550-h),(x+16,518-h))
                spark(s,x+16,518-h,4,BERRY)
            for j in range(h//16):
                for k in range(2):
                    if sin(i+j*118+k*41+t*.31)>-.2:
                        pg.draw.rect(s,fade(GOLD if k else AQUA,.32+c*.45),
                                     (x+7+k*14,560-h+14*j,6,6))
    elif key in {"flower","eggplant","memory"}:
        for i in range(2):
            for x in range(0,1280,8):
                h = 77+46*cos(x*.014+i*3+t*.19)+29*sin(x*.035+t*.14)-26*i
                pg.draw.rect(s,((47,34,112),(15,28,63))[i],(x,550-h,8,h+10))
        for i,(u,v,w) in enumerate(SEEDS[:43]):
            x = (u*1280+t*13)%1280
            y = 528-v*176+11*sin(t*1.7+i)
            spark(s,x,y,2+w*5,GOLD if i%2 else MINT)


def echo(s: pg.Surface,t: float,q: float,level: float,bands: list[float]) -> None:
    # A mirrored waterfall spectrum, converging on the pulse in the middle.
    for row in range(11):
        for side in (-1,1):
            pts = []
            for i,v in enumerate(bands):
                x = 640+side*(71+i*15)
                y = 450-29*row-68*v*sin(row*.3+i*.31+3*t)
                pts.append((x,y))
            pg.draw.lines(s,fade((AQUA,LILAC,BERRY)[row%3],.44+row*.048),False,pts,2)
    for i in range(4):
        d = (i*.25+q*6)%1
        pg.draw.circle(s,fade(ROSE,1-d),(640,310),int(60+149*d),2)
    heart(s,636,313,11+3*level,BERRY)


def kaleidoscope(s: pg.Surface,t: float,q: float,level: float) -> None:
    # Tunnel of changing polygonal apertures. Each nested ring rotates independently.
    n = 3+min(5,int(q*6))
    for i in range(22):
        z = ((t*.4+i/22)%1)
        r = 20+460*z*z
        c = PALETTE[i%10]
        points = []
        for j in range(n):
            a = tau*j/n+t*.91+z*2.4
            x,y = 640+1.23*r*cos(a),310+r*sin(a)
            points.append((x,y))
            spark(s,x,y,2+4*level,c)
        pg.draw.polygon(s,fade(c,.42+.57*z),points,1+int(2*z))
    for i,(x,y,z) in enumerate(SEEDS[:250]):
        angle = x*tau+t*.21
        r = ((y+t*.72)%1)**2*560
        c = PALETTE[i%10]
        pg.draw.line(s,c,(640+r*cos(angle),310+r*sin(angle)),
                     (640+r*1.05*cos(angle),310+r*1.05*sin(angle)),2)
    heart(s,637,310,5+3*level,ICE)


def garden(s: pg.Surface,t: float,q: float,level: float) -> None:
    for i in range(11):
        x = 247+79*i
        h = (132+195*(1-abs(i-5)/6))*(.52+.45*min(1.,q*4)) + 22*sin(i*114)
        cx = x+19*cos(t*2+i)
        cy = 534-h
        pg.draw.lines(s,MINT,False,[(x,550),(x+9,536-h*.33),(cx-7,536-h*.69),(cx,cy)],4)
        radius = 19+12*cos(i*2)**2+17*level+(30 if i==5 else 0)
        for j in range(8):
            a = j*pi/4+t*.65*(-1)**i
            r = radius*.68
            px,py = cx+r*cos(a),cy+r*sin(a)
            c = (BERRY,AQUA,LILAC,PEACH)[i%4]
            pg.draw.circle(s,fade(c,.82),(px,py),.39*radius)
            pg.draw.circle(s,c,(px-3,py-3),.29*radius)
            spark(s,px,py,4,ICE)
        pg.draw.circle(s,GOLD,(cx,cy),radius*.31)
    for a,b,c in SEEDS[:58]:
        x,y = 228+a*824+sin(t*2+c*6)*20,546-((t*55+b*461)%461)
        spark(s,x,y,3+c*4,GOLD)


def reunion(s: pg.Surface,t: float,q: float,level: float) -> None:
    for side in (-1,1):
        ink = BERRY if side==1 else AQUA
        cx = 640+side*(260-132*q)
        for i,(u,v,w) in enumerate(SEEDS[:560]):
            a = tau*u+t*.33
            r = 1+v*9
            x = cx+sin(a)**3*14*r
            y = 302-(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a)+2)*r
            pg.draw.rect(s,fade(ink,.44+w*.56),(x,y,4,4))
        for k in range(10):
            a = tau*k/10+t
            spark(s,cx+156*cos(a),300+169*sin(a),6+level*3,ink)
    pts = []
    for x in range(-388,389,4):
        y = 310+sin(x*.069-t*6)*(1+cos(x*.033))**4*level*4
        pts.append((640+x,y))
    pg.draw.lines(s,ICE,False,pts,2)
    heart(s,636,315,7+level*5,GOLD)
