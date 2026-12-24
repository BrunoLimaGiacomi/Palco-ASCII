"""Articulated pixel sprites. Coordinates are in a 128 x 112 sprite atlas."""
from math import sin, cos, pi, tau, sqrt
from functools import lru_cache
import pygame as pg

INK, MILK, BLUSH, HONEY = "1a1038","fff5df","ff7995","ffcb53"


@lru_cache(None)
def color(c: str) -> pg.Color:
    return pg.Color("#"+c)


class Sprite:
    def __init__(self) -> None:
        self.surface = pg.Surface((128,112),pg.SRCALPHA)

    def oval(self,c:str,x:float,y:float,a:float,b:float) -> None:
        pg.draw.ellipse(self.surface,color(c),(round(x-a),round(y-b),round(2*a+1),round(2*b+1)))

    def line(self,c:str,w:int,*pts:tuple) -> None:
        pg.draw.lines(self.surface,color(c),False,pts,w)

    def poly(self,c:str,*pts:tuple) -> None:
        pg.draw.polygon(self.surface,color(c),pts)

    def fur(self,x:float,y:float,a:int,b:int,light:str,shade:str) -> None:
        self.oval(INK,x,y,a+2,b+2)
        self.oval(shade,x,y,a,b)
        self.oval(light,x-1,y-2,a-1,b-2)

    def portrait(self,t:float,v:float) -> None:
        o,l=self.oval,self.line
        hair="422963"
        skin="ffbc8c"
        self.fur(64,52,34,43,hair,"271d4a")
        self.fur(64,86,29,21,"5c57c9","383381")
        self.fur(64,43,26,27,skin,"e18273")
        for d in (-1,1):
            x=64+d*11
            o(BLUSH,x+5*d,54,5,2)
            if t%3>.18:
                o(INK,x,46,4,6)
                o("7b43a0",x,48,3,3)
                o(MILK,x-1,43,1,1)
            l(hair,2,(x-4,41 if t%3>.18 else 47),(x+5,41 if t%3>.18 else 47))
            l("a69bff",2,(64+8*d,84),(64+10*d,98))
            y=round(77+sin(t*3+d)*6-7*v)
            self.fur(64+d*33,88,10,12,"8069dd","403276")
            self.fur(64+d*37,y,7,8,skin,"ea877d")
            for j in range(4):
                o(skin,64+d*(33+j*3),y-6-j%2*2,1,4)
        l("8f3051",1,(60,58),(63,60),(66,60),(69,58))
        for j in range(9):
            x=38+j*6
            h=15+abs(4-j)*3
            self.poly(hair,(x-6,h),(x+6,h-2),(x-4+3*sin(t+j*.4),h+17))
            l("98528f",1,(x-3,h+1),(x-4,h+4))
        for j in range(7):
            o("f84574",64+4*cos(tau*j/7)+21,31+4*sin(tau*j/7),2,2)
        o(HONEY,85,31,2,2)
        for d in (-1,1):
            o(BLUSH,64+d*3,80,4,4)
        self.poly(BLUSH,(57,81),(71,81),(64,89))

    def pet(self,t:float,p:float,v:float,dog:bool) -> None:
        o,l,f=self.oval,self.line,self.fur
        base,shadow,mark,iris=(("fca348","bb5040","85382c","ffa835") if dog else
                               ("77c7fa","4574c5","304589","3fe8bf"))
        y=43+round(1.6*sin(t*3)+v*2)
        # The tail bends more at its tip. The paws remain planted.
        for width,c in ((7,INK),(5,base)):
            for i in range(28):
                a=i/27
                x=80+32*sin(a*1.85)+a*a*9*sin(t*(9 if dog else 3))
                h=87-a*a*(29+9*sin(t*7) if dog else 41)
                o(c if c==INK or i<21 else MILK,x,h,width,width)
        f(64,78,25,21,base,shadow)
        o(MILK,64,80,14,17)
        for d in (-1,1):
            x=64+16*d
            f(x,94,11,6,MILK,"e7a591")
            for k in (-3,2):
                l("ce938c",1,(x+k,95),(x+k,99))
            if not dog:
                tip=64+30*d+2*sin(t*4+d)
                for c,dx in ((INK,0),(base,3),(BLUSH,7)):
                    self.poly(c,(64+d*(37-dx),y-2),(tip-d*dx*.2,y-36+dx*2),(64+d*(6+dx),y-22+dx))
        l("ba164b",5,(43,68),(64,73),(85,68))
        l("ff4060",2,(43,67),(64,72),(85,67))
        f(64,77,4,4,HONEY,"ce6c19")
        l(INK,1,(62,78),(66,78))
        f(64,y,35,26,base,shadow)
        if dog:
            o(MILK,64,y-5,9,20)
            for d in (-1,1):
                x=64+d*(34+2*sin(t*4))
                f(x,y-1+3*sin(t*5+d),11,20,mark,"54203a")
                l("bc5837",2,(x+3*d,y-13),(x+6*d,y-6),(x+6*d,y))
        else:
            for i in (-1,0,1):
                x=64+10*i
                self.poly(mark,(x-4,y-24+abs(i)*2),(x+4,y-24+abs(i)*2),(x-i*3,y-12-2*abs(i)))
            for d in (-1,1):
                for j in (0,7):
                    self.poly(mark,(64+d*34,y+j-6),(64+d*33,y+j),(64+d*26,y+j-2))
        o(MILK,64,y+12,23,11)
        for d in (-1,1):
            x=64+d*16
            o(BLUSH,x+d*6,y+9,5,2)
            if t%3.15<.15:
                l(INK,2,(x-6,y+1),(x,y-1),(x+6,y+1))
            else:
                o(INK,x,y,7,9)
                o(iris,x,y+2,5,6)
                o(INK,x+sin(t*2)*1.7,y,4,6)
                o("ffffff",x-2,y-4,2,2)
                o(MILK,x+3,y+3,1,1)
            if not dog:
                for j in (-1,1):
                    l(MILK,1,(64+23*d,y+12+j*2),(64+43*d,y+12+j*6))
        if dog:
            o(INK,64,y+14,8,6)
            o(BLUSH,64,y+19,5,5+2*sin(t*8))
            l("c83969",1,(64,y+17),(64,y+21))
        for d in (-1,1):
            o(MILK,64+d*6,y+10,7,5)
            l(INK,1,(64,y+10),(64+d*4,y+14),(64+d*8,y+13))
        o(INK if dog else "cb507b",64,y+7,5 if dog else 3,3 if dog else 2)
        o(MILK,63,y+6,1,0)
        if p>.45:
            for j in range(3):
                u=(t*.83+j/3)%1
                x,h=103+10*sin(4*u+j),46-u*37
                o("ffdd6a",x,h,2,1)
                l("ffdd6a",1,(x+2,h),(x+2,h-6),(x+5,h-4))

    def fruit(self,t:float,p:float,v:float,tomato:bool) -> None:
        o,l=self.oval,self.line
        # Scanline contours with stepped highlights and a cool reflected edge.
        shades=(("651333","af1636","dc2634","f33c38","ff5642","ff8960") if tomato
                else ("321058","501784","7422ad","a038cd","c453ed","e481ff"))
        for j in range(70):
            a=j/69
            x=64 if tomato else 84-40*a**1.4
            half=(41*(1-.13*a) if tomato else (14+19*a*a))*sqrt(max(0,1-(2*a-1)**2))
            if not tomato: half+=4*(1-a)
            y=27+j
            for d,c in ((1,INK),(.94,shades[0]),(.84,shades[1]),(.72,shades[2]),(.56,shades[3]),(.36,shades[4])):
                w=half*d
                cx=x-(1-d)*half*.66
                l(c,1,(round(cx-w),y),(round(cx+w),y))
            if 9<j<58:
                o(shades[4],x+half*.88,y,0,0)
            if 10<j<33:
                o(shades[5],x-.67*half,y,1+1.8*sin((j-10)*pi/23),0)
            if 13<j<23:
                o(MILK,x-.69*half,y,1,0)
        x=64 if tomato else 84
        l(INK,7,(x,32),(x+3,19),(x+12,12))
        l("48cf62",4,(x,32),(x+3,19),(x+12,12))
        for j in range(6):
            a=j*tau/6+.24
            tx,ty=x+cos(a)*(26 if tomato else 19),33+sin(a)*13+sin(t*3+j)*2
            self.poly("123e43",(x-8,26),(x+9,28),(tx,ty),(x,39))
            self.poly("3fcc6c" if j%2 else "1f955d",(x-7,28),(x+7,28),(tx,ty-2))
            l("b5ee65",1,(x,31),(tx,ty-3))
        if tomato and p>.36:
            for i in range(12):
                a=(i+.5)*tau/12
                k=(t*1.35+i*.37)%1
                o("ff593b",64+(38+k*23)*cos(a),60+(33+k*18)*sin(a)-12*sin(pi*k),2-k,2-k)

    def steam(self,t:float,x:int,y:int) -> None:
        for j in range(3):
            for i in range(21):
                u=(i+t*14)%21
                self.oval(("fff4c6","ffceed","bc95fc")[int(u//7)],x+j*9+2*sin(u*.5+t*3+j),y-u,1 if u<11 else 0,0)

    def table(self,t:float,p:float,v:float) -> None:
        o,l=self.oval,self.line
        for x,y in [(32,83),(96,83),(19,102),(109,102)]:
            for w,c in [(8,INK),(6,"80365c"),(3,"d47457")]:
                l(c,w,(x,53),(x,y))
            for h in (62,69,y-3):
                o("ffb762",x,h,4,1)
            o("783857",x,y,6,2)
        self.poly(INK,(17,44),(111,44),(124,58),(124,66),(4,66),(4,58))
        self.poly("b85e50",(18,45),(110,45),(121,58),(7,58))
        for h in range(46,59,3):
            l("e79051",1,(63-h,h),(65+h,h))
        for x in range(8,120,7):
            o("a34a51",x,62,3,2)
        self.poly("c72e65",(48,45),(80,45),(84,58),(84,73),(64,84),(44,73),(44,58))
        l("ffd072",2,(46,58),(46,72),(64,81),(82,72),(82,58))
        for x in range(50,82,7):
            self.poly(MILK,(x,60),(x+2,64),(x,68),(x-2,64))
        o("733552",64,52,26,5)
        o("ffceb2",64,51,23,3)
        o(MILK,82,38,8,7)
        o("503276",82,38,5,4)
        self.fur(62,37,17,13,MILK,"ef89ac")
        l("d89937",2,(47,40),(62,43),(77,40))
        o("fff1da",62,29,18,5)
        o("ad4135",62,29,15,3)
        o("ffac51",59,29,8,1)
        self.steam(t,53,25)
        for j in range(3):
            o("a84e33",99,50-4*j,9,3)
            o("ffc35c",99,49-4*j,9,2)
            for k in range(4):o("763445",95+k*3,48-4*j+k%2,1,0)

    def steak(self,t:float,p:float,v:float) -> None:
        o,l=self.oval,self.line
        for y,a,b,c in [(75,59,24,"4f2c81"),(71,59,23,MILK),(71,54,20,"949be9"),(71,49,17,"f0b9aa"),(67,45,17,"98333b")]:
            o(c,64,y,a,b)
        for j in range(8):
            o("6b2131" if j<7 else "cf5d36",60,63-j,38,18)
            o("6b2131" if j<7 else "cf5d36",81,58-j,21,15)
        for j in range(6):
            l("7d2923",2,(33+j*10,59+4*sin(j)),(46+j*9,45))
            l("8a2e25",2,(36+j*10,46),(49+j*8,64))
        for j in range(5):
            x,y=40+j*11,60+sin(j*2)*6
            o("ffce86",x,y,5,3)
            o("fff2c5",x,y+3,2,2)
        for j in range(8):
            o("67cb53",31+9*j,77+sin(j)*3,3,1)
        self.steam(t,53,35)


def draw(s:pg.Surface,key:str,t:float,progress:float,level:float) -> None:
    sprite=Sprite()
    if key in ("cat","dog"):
        sprite.pet(t,progress,level,key=="dog")
    elif key in ("eggplant","tomato"):
        sprite.fruit(t,progress,level,key=="tomato")
    elif key=="table":
        sprite.table(t,progress,level)
    elif key=="steak":
        sprite.steak(t,progress,level)
    else:
        sprite.portrait(t,level)
    frame=pg.transform.scale(sprite.surface,(512,448))
    if key in ("tomato","eggplant"):
        frame=pg.transform.rotate(frame,7*sin(t*2))
    dy=round(9*sin(3*t)) if key in ("tomato","eggplant") else 0
    s.blit(frame,frame.get_rect(center=(640,310+dy)))
