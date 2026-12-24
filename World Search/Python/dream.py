"""Choreography for the pixel edition. Every trajectory is a function of song time."""
from __future__ import annotations

from math import sin,cos,pi,tau,sqrt,exp
import pygame as pg

from light import (SEEDS, PALETTE, ICE, AQUA, MINT, BERRY, GOLD, ROSE, PEACH, IRIS, LILAC,
                   SKY, DARK, RGB, label, spark, fade, portal)
from koi import carp, dance
import creatures


def heart(s: pg.Surface, x: float, y: float, r: float, color: RGB) -> None:
    for i,row in enumerate(("0110110","1111111","1111111","0111110","0011100","0001000")):
        for j,c in enumerate(row):
            if c=="1":
                pg.draw.rect(s,ICE if (i,j)==(1,1) else color,
                             (x+(j-3)*r,y+(i-3)*r,r+1,r+1))


def bubbles(s: pg.Surface,t: float,q: float,level: float) -> None:
    for i,(a,b,c) in enumerate(SEEDS[:54]):
        x = 240+790*a+15*sin(i+t*2)
        y = 590-((b*715+t*(38+c*54))%650)
        r = int(7+38*c)
        color = PALETTE[i%10]
        pg.draw.circle(s,fade(color,.6),(x,y),r,2)
        pg.draw.arc(s,ICE,(x-r,y-r,r*2,r*2),1.6,2.46,2)
    for i,col in enumerate((AQUA,BERRY)):
        x = 640+(i*2-1)*(124+66*cos(q*tau))
        y = 430-215*q+17*cos(t*2+i)
        burst = max(0.,q-.74-.11*i)*7
        if burst>0:
            for a,b,c in SEEDS[30:154]:
                d = 91+burst*240*c
                spark(s,x+d*cos(a*tau),y+d*sin(a*tau)+burst*burst*68,6-burst*2,col)
        else:
            r = 94+int(level*9)
            pg.draw.circle(s,(25,13,60),(x,y),r)
            pg.draw.circle(s,col,(x,y),r,4)
            pg.draw.arc(s,ICE,(x-r+9,y-r+9,r*2-18,r*2-18),1.7,2.53,4)
            heart(s,x,y,9,col)


def photos(s: pg.Surface,t: float,q: float,level: float) -> None:
    for i in range(3):
        card = pg.Surface((214,266))
        card.fill(ICE)
        col = (BERRY,IRIS,AQUA)[i]
        for j in range(198):
            pg.draw.line(card,fade(col,.26+.74*j/198),(11,11+j),(202,11+j))
        pg.draw.circle(card,GOLD,(62+i*36,105),36+level*7)
        for k in range(2):
            for x in range(12,202,4):
                y = int(140+30*k+21*sin(x*.05+i*7+t*.45+k)+13*cos(x*.1))
                pg.draw.rect(card,((43,28,104),DARK)[k],(x,y,4,209-y))
        for j in range(3):
            spark(card,42+j*63,38+11*sin(i+j+t),4+j,ICE)
        label(card,("16.08","09.02","24.12")[i],74,235,24,DARK)
        heart(card,172,235,4,BERRY)
        angle = (1-i)*13+3*sin(t+i)
        image = pg.transform.rotate(card,angle)
        y = 312+21*cos(t*1.4+i*2)+330*max(0.,1-q*8+i*.56)**2
        s.blit(image,image.get_rect(center=(640+(i-1)*218,y)))


def flower(s: pg.Surface,t: float,q: float,level: float) -> None:
    bloom = .25+.75*min(1.,q*2.7)
    for layer in range(5):
        n = 16-2*layer
        color = (IRIS,BERRY,ROSE,PEACH,GOLD)[layer]
        for i in range(n):
            a = i*tau/n+layer*.26+(-1)**layer*t*.18
            r = (205-32*layer)*bloom*(.96+.06*level+.044*sin(3*t+i))
            def tip(k: float, side: float) -> tuple[float,float]:
                return 640+r*(k*cos(a)-side*sin(a)),306+r*(k*sin(a)+side*cos(a))
            pts = [tip(.03,0),tip(.61,-.22),tip(.86,-.13),tip(1,0),tip(.86,.13),tip(.61,.22)]
            pg.draw.polygon(s,fade(color,.56),pts)
            pg.draw.polygon(s,color,pts[:4])
            pg.draw.lines(s,ICE,False,pts[2:5],2)
            pg.draw.line(s,fade(color,.38),tip(.1,0),tip(.84,0),3)
    pg.draw.circle(s,DARK,(640,306),36)
    heart(s,637,308,6,GOLD)
    for i,(a,b,c) in enumerate(SEEDS[:120]):
        angle = a*tau+t*.27
        r = 113+(b*310+t*44)%310
        spark(s,640+r*cos(angle),306+.57*r*sin(angle),2+4*c,(MINT,BERRY,GOLD)[i%3])


def radar(s: pg.Surface,t: float,q: float,level: float,hunt: bool) -> None:
    portal(s,640,308,187,t,AQUA)
    for i in range(1,5):
        pg.draw.circle(s,(48,74,128),(640,308),i*44,1)
    for i in range(52):
        a = t*2-i*.018
        pg.draw.line(s,fade(AQUA,.2+.68*(1-i/52)**3),(640,308),(640+184*cos(a),308+184*sin(a)),3)
    for i,(a,b,c) in enumerate(SEEDS[:36]):
        angle = a*tau+t*.2
        x = 640+sqrt(b)*176*cos(angle)
        y = 308+sqrt(b)*176*sin(angle)
        power = .36+.64*max(0.,cos(angle-2*t))**5
        pg.draw.rect(s,fade(GOLD if i%2 else BERRY,power),(x,y,7,7))
    angle = .97*t
    x,y = 640+132*cos(angle),308+98*sin(angle)
    pg.draw.rect(s,ICE,(x-24,y-24,48,48),2)
    heart(s,x-2,y,4,BERRY)
    for i in range(8 if hunt else 4):
        k = i%2*2-1
        j = i//2
        x = 640+k*(303+17*sin(t+i))
        y = (159+97*j if hunt else 219+156*j)+16*cos(t+i)
        length = 115 if hunt else 84
        pg.draw.line(s,fade(LILAC,.45),(x,y),(x-length*k,y),1)
        label(s,f"#{int((t*7+c+i*317)%9999):04d}",x,y-20,18,AQUA if i%2 else ROSE)
        if hunt:
            angle = t*2+i
            for n in range(22):
                spark(s,x+35*cos(angle+n*.28),y+22+13*sin(angle+n*.28),3,PALETTE[(i+n)%10])


def word(s: pg.Surface,t: float,q: float,level: float,love: bool) -> None:
    chars = "AMOR" if love else "DOPE"
    for i,(a,b,c) in enumerate(SEEDS[:104]):
        x = 243+a*794
        y = 84+(450*b+t*(22+73*c))%450
        label(s,chr(65+(int(t*5)+i*13)%26),x,y,17,fade(PALETTE[i%10],.35))
    for i,c in enumerate(chars):
        locked = q>.47+i*.126
        x = 640+(i-1.5)*155
        y = 310+15*sin(t*3+i) if locked else 310+30*cos(i+t*7)
        col = (BERRY,PEACH,AQUA,LILAC)[i]
        rect = pg.Rect(x-65,y-84,130,168)
        pg.draw.rect(s,DARK,rect,border_radius=10)
        pg.draw.rect(s,col,rect,4,border_radius=10)
        label(s,c if locked else chr(65+(int(t*15)+i*7)%26),x,y,116,col)
        if locked:
            spark(s,x+63,y-84,9,ICE)
    if love:
        heart(s,638,161,8+level*1.6,BERRY)
    else:
        for i in range(8):
            y = 205+int((i*45+t*92)%226)
            x = int(320+538*SEEDS[(i+int(t*8))%100][0])
            s.blit(s.subsurface((x,y,132,7)).copy(),(x+int(40*sin(t*12+i)),y))


def vessel(s: pg.Surface,t: float,q: float,level: float) -> None:
    for i in range(5):
        x = 320+i*161
        col = (LILAC,AQUA,ROSE,MINT,GOLD)[i]
        height = 260 if i==2 else 195
        base = 427+13*cos(t*2+i)
        amount = (.47+.39*sin(i*1.78+t*.83)) * min(1,q*5)
        surface = base-height*amount
        for j in range(-54,55,5):
            y = surface+7*sin(j*.08+i+t*4)
            pg.draw.line(s,fade(col,.67),(x+j,base),(x+j,y),5)
            pg.draw.rect(s,col,(x+j,y,5,4))
        pg.draw.lines(s,ICE,False,[(x-62,base-height),(x-62,base),(x+62,base),(x+62,base-height)],4)
        heart(s,x-2,surface-33,5+level,col)
        label(s,f"{amount:.0%}",x,base+38,18,col)
        for j in range(7):
            pg.draw.circle(s,ICE,(x+34*sin(i*8+j),base-(t*52+j*32)%max(1,height*amount)),2)


def cells(s: pg.Surface,t: float,q: float,level: float) -> None:
    still = 225.24<=t<226.05 or 227.1<=t<227.57
    clock = 225.24 if still else t
    spread = min(1.,q*3.3,(1-q)*2.3)
    for i,(a,b,c) in enumerate(SEEDS[:150]):
        angle = tau*a+clock*.33
        radius = sqrt(b)
        if q<.5:
            x0,y0 = radius*103*cos(angle),radius*103*sin(angle)
        else:
            x0 = 164*sin(angle)**3
            y0 = -10*(13*cos(angle)-5*cos(2*angle)-2*cos(3*angle)-cos(4*angle)+2)
        x = 640+x0*(1-spread)+spread*radius*395*cos(angle)
        y = 309+y0*(1-spread)+spread*radius*205*sin(angle)
        col = PALETTE[i%10]
        pg.draw.circle(s,fade(col,.3 if still else .7),(x,y),6+c*16+level*4,2)
        pg.draw.circle(s,col,(x,y),3+c*3)


def fireworks(s: pg.Surface,t: float,q: float,level: float) -> None:
    for i,(a,b,c) in enumerate(SEEDS):
        group = i%8
        cycle = q*3.6+group*.13
        phase = cycle%1
        x,y,z = SEEDS[group+int(cycle)*31]
        cx,cy = 296+690*x,154+230*y
        theta = tau*a
        radius = (1-exp(-phase*5))*(70+135*z)*(.48+.52*b)
        dx,dy = radius*cos(theta),radius*sin(theta)
        col = PALETTE[(group+int(cycle)*3)%10]
        ink = fade(col,(1-phase)**.72)
        pg.draw.line(s,ink,(cx+dx,cy+dy+phase*phase*84),
                     (cx+dx*.92,cy+dy*.92+phase*phase*78),1+int(c*2))
    for k in (-1,1):
        a = t*.96+(pi if k<0 else 0)
        carp(s,640+202*cos(a),310+98*sin(a),t,2.7+.5*level,k<0,1 if sin(a)<0 else -1,14*cos(a))
    heart(s,636,307,10+level*2,BERRY)


def perform(s: pg.Surface,key: str,t: float,q: float,level: float) -> None:
    if key in {"table","eggplant","cat","steak","human","dog","tomato"}:
        creatures.draw(s,key,t,q,level)
    elif key=="overture":
        portal(s,640,305,191,t,LILAC)
        dance(s,t,level)
    elif key in {"radar","hunt"}:
        radar(s,t,q,level,key=="hunt")
    elif key in {"glitch","love"}:
        word(s,t,q,level,key=="love")
    elif key=="end":
        heart(s,637,306,3+29*(1-q)**3,BERRY)
        for i in range(30):
            a = i*tau/30+q*pi
            spark(s,640+310*q*cos(a),310+190*q*sin(a),5-4*q,fade(AQUA,1-q))
    else:
        functions = {"flower":flower, "bubbles":bubbles, "memory":photos,
                     "vessel":vessel, "cells":cells, "finale":fireworks}
        functions[key](s,t,q,level)
