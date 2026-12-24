"""Choreography evaluated from the song clock, including particle trajectories."""
from bisect import bisect_right
from math import pi, tau, cos, sin, exp, sqrt

import pygame as pg

from cosmos import DUST, cosmos
from painter import Painter, CYAN, PINK, MINT, GOLD, BLUE, RED, WHITE, VIOLET, DIM, shade
from playback import Cue
import geometry
import portraits

HITS = (147.52,148.59,149.78,150.64,151.53,152.43,153.32,154.31,155.20,156.18,157.12,158.02)


def rain(p: Painter, t: float, error: bool = False) -> None:
    for i in range(64):
        u,v,w = DUST[i]
        x = 78+i*18
        y = (t*(48+u*145)+700*v)%660
        for j in range(12):
            row = y-16*j
            if 85 < row < 540:
                ink = (VIOLET, PINK, RED) if error else (BLUE, CYAN, MINT)
                col = shade(ink[i%3], (.14+.42*(1-j/12)) if j else .85)
                p.glyph("01/$%X"[(i*37+j+int(t*4*w))%6],x,row,14,col)


def boot(p: Painter, key: str, t: float, progress: float, level: float) -> None:
    rain(p,t)
    if key == "objects":
        for k, ink in enumerate((CYAN,PINK)):
            cx = 412+456*k
            for i in range(400):
                a = tau*i/400+t
                r = 126+12*sin(a*5+t*3)
                p.dot(ink,cx+r*cos(a),310+r*sin(a),2)
            pg.draw.circle(p.screen,(6,11,28),(cx,310),102)
            p.text("YOU" if k else "ME",cx,310,66,ink)
        p.line(WHITE,(555,310),(726,310))
        p.text("+",640,310,45,GOLD)
        return
    for i in range(120):
        a = tau*i/120+t*.28
        r = 175+level*9+5*sin(i+t*4)
        col = CYAN if i/120 < progress else (45,64,119)
        p.line(col,(640+r*cos(a),310+r*sin(a)),(640+(r+14)*cos(a),310+(r+14)*sin(a)),3)
    pg.draw.circle(p.screen,(5,9,28),(640,310),165)
    if key == "boot":
        for i in range(240):
            a = -1.13+(tau-.88)*i/240
            p.glyph("#",640+102*cos(a),321+102*sin(a),20,CYAN if i<120 else PINK)
        p.line(WHITE,(640,184),(640,307),14)
    else:
        p.text("MEMORY" if key == "memory" else "SERVER",640,270,30,MINT)
        p.text(f"{progress:.0%}",640,337,76,WHITE)
        p.text("SYSTEM ONLINE",640,399,17,PINK)


def waves(p: Painter, t: float, level: float) -> None:
    for j,c in enumerate((VIOLET,PINK,WHITE,CYAN,BLUE)):
        points = []
        for i in range(-275,276):
            x = i*2
            amp = (85+96*level)*cos(x*.0027)*cos(x*.007+2*t)
            y = amp*sin(x*.023-7*t+j*.44)+11*(j-2)
            points.append((640+x,310+y))
            if i%9 == 0:
                p.glyph("~",640+x,310+y,20,c)
        pg.draw.aalines(p.screen,c,False,points)


def heart(p: Painter, key: str, t: float, progress: float, level: float) -> None:
    """Four emotional states, rather than one heart recoloured for every refrain.

    The broken-heart clock at 1:53 deliberately keeps the original silhouette:
    it is the visual landmark used by the jump button.
    """
    if key == "union":
        # Two independent signals braid together before resolving into one heart.
        for side, ink, phase in ((-1, CYAN, 0), (1, PINK, pi)):
            for i in range(74):
                a = tau*i/74 + t*1.35*side + phase
                r = 72 + 19*sin(3*a+t*2)
                x = 640 + side*105*(1-progress) + r*cos(a)
                y = 310 + r*.58*sin(a)
                p.glyph("o+."[i % 3], x, y, 13, ink)
        p.line(WHITE, (455,310), (825,310), 2)
        p.text("ME  <====>  YOU",640,452,18,GOLD)
        return
    if key == "restore":
        # A reverse particle storm: fragments converge into an outlined memory.
        for i,(u,v,w) in enumerate(DUST[:520]):
            a = tau*u + t*.35
            far = 480*(1-progress)**1.7*v
            x = 640 + cos(a)*far + sin(t*3+w*9)*7
            y = 310 + sin(a)*far*.64
            p.glyph(".:+@"[i % 4],x,y,12, CYAN if i%2 else PINK)
        p.text("RESTORE / YOU",640,469,18,MINT)
        # fall through to the stable, readable heart in the centre
        key = "heart"
    if key == "answer":
        # A query-result heart: signal lines enter and a warm answer propagates.
        for i in range(9):
            y = 170+i*35
            p.line(CYAN,(110,y),(400,y),2)
            p.glyph(">",390+(t*90+i*31)%42,y,16,WHITE)
            p.line(PINK,(880,y),(1170,y),2)
            p.glyph("<",890+(t*90+i*29)%42,y,16,WHITE)
        p.text("return  love",640,470,20,GOLD)
        key = "heart"
    split = key == "break"
    crack = 125*progress if split else 0.
    scatter = 0.
    if key == "shatter":
        scatter = sin(progress*pi)**2 if t < 125 else progress**1.4
    elif split:
        scatter = .025*progress
    if key in ("break","heart"):
        waves(p,t,.18)
    size = (12.4+level*1.4)*(1-.28*scatter)
    for i,(u,v,w) in enumerate(DUST):
        a = u*tau
        k = (1 if i%4 == 0 else sqrt(v))*size
        x = 16*sin(a)**3*k
        y = -(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a)+2)*k
        side = 1 if x > 12*sin(y*.08) else -1
        x += side*crack
        y += side*crack*.14
        angle = w*tau+t*.44
        d = scatter*(95+610*v)
        dx,dy = d*cos(angle), d*sin(angle)*.66+d*d*.00019
        c = (CYAN if side<0 else PINK) if i%4 else WHITE
        if scatter > .2 and i%3 == 0:
            p.line(shade(c,.45),(640+x+dx*.9,310+y+dy*.9),(640+x+dx,310+y+dy))
        char = "01+*"[i%4] if scatter>.2 else "#+:.@"[i%5]
        p.glyph(char,640+x+dx,310+y+dy,15 if i%4==0 else 12,c)
    if split:
        p.text("[ ME ]",263-crack,225,20,CYAN)
        p.text("[ YOU ]" if progress<.8 else "[ --- ]",1017+crack,225,20,PINK)


def eye(p: Painter, key: str, t: float) -> None:
    fault = key == "fault"
    god = key == "eye" and 83.5 < t < 88.3
    query = key == "eye" and t > 179
    if fault:
        rain(p,t,True)
    aperture = 1-.94*max(0,cos(t*2.9))**26
    center = 640+78*sin(2*t) if not god else 640
    for i in range(-42,43):
        x = 10*i
        h = (1-(i/42)**2)*164*aperture
        for sign in (-1,1):
            p.glyph("#",640+x,310+h*sign,19,PINK if fault else WHITE)
        for j in range(-int(h//10),int(h//10)+1):
            y = j*10
            r = sqrt((640+x-center)**2+y*y)
            if r < 46 or (r > 125 and (j+i)%4):
                continue
            shift = sin(t*30+j)*42 if fault and j%4 == 0 else 0
            c = (RED if fault else GOLD if god else CYAN) if r<125 else (91,49,131)
            if r<82:
                c = GOLD if fault else PINK
            p.glyph("@#+:."[int(t*7+r*.12)%5],640+x+shift,310+y,15,c)
    if god:
        # A watchful halo makes the "only GOD" reprise narratively distinct.
        for i in range(42):
            a = tau*i/42-t*.22
            p.glyph("+",640+225*cos(a),310+184*sin(a),15,GOLD if i%3 else WHITE)
        p.text("[ ROOT ]",640,506,18,GOLD)
    elif query:
        for i in range(5):
            x = 235+i*202
            p.line(MINT,(x,126),(x,164),2)
            p.text("?",x,145,24,MINT)
        p.text("QUERY / RESPONSE",640,506,18,MINT)
    p.text("!" if fault else "?" if query else "+",center,310,44,GOLD)
    if fault:
        p.text("E_ARGUMENT",247,154,22,RED)
        p.text("ACCESS DENIED",1044,477,22,RED)


def cage(p: Painter, key: str, t: float, progress: float) -> None:
    late = t > 186
    if late:
        # The ending cage is a closing hexadecimal lock rather than the first cell.
        r = 255*(1-.45*progress)
        for ring in range(4):
            pts=[]
            for i in range(7):
                a = tau*i/7+t*.16*(1 if ring%2 else -1)
                pts.append((640+(r-ring*39)*cos(a),310+(r-ring*39)*sin(a)*.62))
            pg.draw.polygon(p.screen, (PINK,CYAN,VIOLET,GOLD)[ring], pts, 2)
        p.text("LOCKED",640,310,46,WHITE)
        p.text("while (true) { love(); }",640,474,17,PINK)
        return
    for i in range(30):
        a = i*tau/30+t*.68
        x = 640+195*cos(a)
        y = 310+55*sin(a)
        ink = CYAN if x < 640 else PINK
        p.line(shade(ink,.24 if sin(a)<0 else .72),(x,y-145),(x,y+145),2)
        for j in (-1,1):
            p.glyph("#",x,y+145*j,19,ink)
    for y in (165,455):
        pg.draw.ellipse(p.screen,WHITE,(445,y-55,390,110),1)
    p.text(" (o) ",640,268,36,WHITE)
    p.text("/|\\",640,310,36,WHITE)
    p.text("/ \\",640,352,36,WHITE)
    p.text("[ ME ]" if key == "cage" else "[ ME : LOCKED ]",640,395,19,GOLD)
    for i in range(23):
        p.dot(shade(PINK,1-i/25),906+222*progress-8*i,290-160*progress+13*sin(t*6-i*.3),2)
    p.text("YOU",955+222*progress,290-160*progress,24,PINK)


def execution(p: Painter, key: str, t: float, age: float) -> None:
    n = max(1,bisect_right(HITS,t))
    delay = t-HITS[n-1] if key == "execute" else age
    if key == "count":
        delay = age%.435
    final = key == "final"
    scale = 1-exp(-4*delay)
    # The opening execution is a hostile radial command.  The final execution
    # becomes a calm terminal event horizon instead of replaying that command.
    for i,(u,v,w) in enumerate(DUST[:1600 if final else 440]):
        a = tau*u+.2*n
        r = 65+v*(780 if final else 520)*scale
        c = (MINT,CYAN,WHITE,GOLD)[i%4] if final else (RED,PINK,GOLD)[i%3]
        x,y = cos(a)*r,sin(a)*r
        if i%3:
            p.line(shade(c,.34+w*.65),(640+x,310+y),(640+x*1.12,310+y*1.12))
        else:
            p.glyph("01X"[int(w*3)],640+x,310+y,15,c)
    for i in range(12):
        a = tau*i/12-pi/2
        p.text(f"{i+1:02}",640+204*cos(a),310+202*sin(a),20, GOLD if i<n else DIM)
    pg.draw.circle(p.screen,MINT if final else RED,(640,310),175,2)
    if key == "count" and age<2.72:
        p.text(str(min(6,1+int(age/.435))),640,310,135,WHITE)
    else:
        if final:
            # A final gate closes vertically, with a small exit cursor beyond it.
            for x,ink in ((498,CYAN),(782,MINT)):
                p.line(ink,(x,166),(x,454),7)
                p.glyph("|",x,310+sin(t*9+x)*14,28,WHITE)
            pg.draw.rect(p.screen,(5,20,27),(448,269,384,82),border_radius=7)
            p.text("EXECUTE // 0",640,310,42,WHITE)
            p.text("PROCESS EXIT",640,463,17,MINT)
        else:
            for side in (-1,1):
                p.line(RED,(640-113*side,197),(640+113*side,423),12)
                p.line(WHITE,(640-113*side,197),(640+113*side,423),2)
            pg.draw.rect(p.screen,(15,6,24),(472,278,336,64))
            p.text("EXECUTE",640,310,58,WHITE)


def draw(p: Painter, cue: Cue, t: float, age: float, progress: float, level: float) -> float:
    key = cue.key
    p.sky(t)
    p.screen.set_clip((0,74,1280,470))
    if key in {"points","circle","sine","current","orbit","algebra"}:
        geometry.draw(p,key,t,progress,level)
    elif key in {"eggplant","tomato","cat"}:
        portraits.draw(p,key,t,progress,level)
    elif key in {"planet","globe","eclipse","tunnel"}:
        cosmos(p,key,t,progress,level)
    elif key in {"boot","objects","memory","server"}:
        boot(p,key,t,progress,level)
    elif key in {"eye","fault"}:
        eye(p,key,t)
    elif key == "pulse":
        waves(p,t,level)
    elif key in {"heart","break","shatter","union"}:
        # Later reprises take on a new role without moving a single cue.
        mode = key
        if key == "heart" and 168 < t < 172:
            mode = "restore"
        elif key == "heart" and t > 181:
            mode = "answer"
        heart(p,mode,t,progress,level)
    elif key == "cage":
        cage(p,key,t,progress)
    elif key in {"execute","final","count"}:
        execution(p,key,t,age)
    elif key == "swarm":
        for i in range(60):
            x,y = 163+(i%10)*106,126+(i//10)*72
            lost = i<(progress-.35)*96
            p.text(" X " if lost else "(@)",x,y,23,RED if lost else CYAN)
            p.text("..." if lost else "/|\\",x,y+22,21,VIOLET if lost else PINK)
    elif key == "end":
        p.text("> _" if int(t*2)%2 else ">  ",640,310,46,MINT)
    else:
        raise ValueError(f"Unknown animation: {key}")
    p.screen.set_clip(None)
    return .75 if key == "fault" else .35 if key in {"execute","shatter","final"} else 0.
