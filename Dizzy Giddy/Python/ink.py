"""Small stage for the four performances. Distances are in art pixels."""
from math import sin, cos, tau, pi, sqrt
from functools import lru_cache
from random import Random
import pygame as pg

W,H=480,192
K=(8,7,18)
WHITE=(255,244,211)
GOLD=(255,188,71)
RUST=(154,45,35)
RED=(255,50,51)
JADE=(40,216,166)
ICE=(118,233,252)
PURPLE=(140,92,230)
PINK=(255,68,143)
PAINT=(RED,GOLD,JADE,ICE,PURPLE,PINK)
RGB=tuple[int,int,int]
seed=Random(914)
dust=[(seed.random(),seed.random(),seed.random()) for _ in range(520)]


def mix(a:RGB,b:RGB,u:float)->RGB:
    u=max(0,min(1,u))
    return tuple(int(v+(w-v)*u) for v,w in zip(a,b))


@lru_cache(maxsize=64)
def sky(top:RGB,bottom:RGB)->pg.Surface:
    s=pg.Surface((W,H))
    for y in range(H):
        pg.draw.line(s,mix(top,bottom,y/H),(0,y),(W,y))
    return s


@lru_cache(maxsize=150)
def halo(r:int,c:RGB)->pg.Surface:
    s=pg.Surface((r*2+1,r*2+1))
    for j in range(r,0,-1):
        pg.draw.circle(s,mix((0,0,0),c,(1-j/r)**2),(r,r),j)
    return s


class Ink:
    def __init__(self,t:float,p:float,v:float,top:RGB,bottom:RGB)->None:
        self.t,self.p,self.v=t,p,v
        self.s=sky(top,bottom).copy()

    def glow(self,x:float,y:float,r:int,c:RGB)->None:
        self.s.blit(halo(r,c),(round(x-r),round(y-r)),special_flags=pg.BLEND_RGB_ADD)

    def rect(self,c:RGB,x:float,y:float,w:float,h:float)->None:
        pg.draw.rect(self.s,c,(round(x),round(y),round(w),round(h)))

    def line(self,c:RGB,*pts:tuple,w:int=1)->None:
        pg.draw.lines(self.s,c,False,pts,w)

    def poly(self,c:RGB,*pts:tuple)->None:
        pg.draw.polygon(self.s,c,pts)

    def oval(self,c:RGB,x:float,y:float,r:float,h:float|None=None,w:int=0)->None:
        h=r if h is None else h
        pg.draw.ellipse(self.s,c,(round(x-r),round(y-h),round(2*r+1),round(2*h+1)),w)

    def star(self,x:float,y:float,r:float,c:RGB)->None:
        self.line(c,(x-r,y),(x+r,y))
        self.line(c,(x,y-r),(x,y+r))
        self.rect(WHITE,x,y,1,1)

    def sparks(self,c:RGB,n:int=100,fall:bool=False)->None:
        for j,(a,b,z) in enumerate(dust[:n]):
            y=(b*H+self.t*(3+21*z)*(1 if fall else -1))%H
            x=(a*W+7*sin(self.t+z*16)+self.t*z*12)%W
            lum=.55+.39*sin(j+self.t*3)
            if j%10==0 and lum>.65:self.star(x,y,z*2+1,c)
            else:self.rect(mix(K,c,lum),x,y,1+z,1)

    def moon(self,x:float,y:float,r:int,c:RGB)->None:
        self.glow(x,y,2*r,mix(K,c,.58))
        self.oval(c,x,y,r)
        for a,b,z in dust[:33]:
            dx,dy=(a-.5)*r*1.75,(b-.5)*r*1.75
            if dx*dx+dy*dy<r*r*.68:
                self.oval(mix(c,K,.09),x+dx,y+dy,z*r*.11)

    def walker(self,x:float,y:float,h:float,c:RGB,*,speed:float=0,wind:float=1,
               hood:bool=True,face:int=1)->None:
        """Boots, knees and swinging sleeves pivot around a moving hip."""
        step=self.t*speed
        bob=abs(sin(step))*2 if speed else sin(self.t*2)
        coat=mix(K,c,.29)
        def pt(a:float,b:float)->tuple:
            return (x+a*h*.01*face,y-(b+bob)*h*.01)
        def stroke(col:RGB,w:float,*pts:tuple)->None:
            self.line(col,*(pt(*q) for q in pts),w=max(1,round(w*h*.01)))
        def cloth(col:RGB,*pts:tuple)->None:
            self.poly(col,*(pt(*q) for q in pts))
        for d in (-1,1):
            stride=d*18*sin(step) if speed else d*6
            knee=(stride*.44+4,21+max(0,d*5*cos(step)) if speed else 21)
            foot=(stride,4+max(0,d*6*cos(step))-bob if speed else 3-bob)
            stroke(K,8,(0,40),knee,foot,(foot[0]+5,foot[1]-1))
            stroke(coat,3,(2,37),knee,foot)
        cloth(K,(-10,78),(10,80),(14,53),(22,29),(7,31),(-4,27),(-29,32),(-15,57))
        cloth(coat,(4,76),(10,75),(13,52),(18,33),(5,35),(-6,31))
        for j in range(4):
            stroke(mix(K,c,.38),1,(-7+j*4,69),(-20+j*9,33))
        stroke(K,7,(6,74),(11,55),(14-10*sin(step),46))
        stroke(c,2,(9,74),(15,55),(16-10*sin(step),46))
        self.oval(K,*pt(0,88),h*.125,h*.145)
        if hood:
            cloth(K,(-14,78),(-11,97),(-2,104),(12,98),(17,88),(8,84),(5,77))
            stroke(c,2,(-6,101),(-1,103),(10,99),(16,89),(10,89))
        else:
            cloth(K,(-10,94),(-12,103),(-4,99),(1,104),(13,99),(16,91))
        cloth(mix(c,WHITE,.65),(7,87),(12,88),(11,82),(7,79))
        stroke(c,5,(-12,78),(2,76),(10,79))
        for k in range(2):
            pts=[(-9-j*wind,78+sin(j*.17+self.t*5+k)*j*.13+j*(.21-k*.25)) for j in range(0,44,2)]
            stroke(c,3-k,*pts)

    def pines(self,y:int,height:int,c:RGB,scroll:float,spacing:int=16)->None:
        for j in range(-2,W//spacing+4):
            k=int(scroll//spacing)
            a,b,z=dust[(j+k)%500]
            x=j*spacing-scroll%spacing+a*6
            h=height*(.5+b*.55)
            self.rect(c,x-1,y-h,3,h+2)
            for n in range(6):
                top=y-h+h*.11*n
                width=h*(.054+n*.022)
                self.poly(c,(x,top),(x+width,top+h*.31),(x+2,top+h*.28),(x-width,top+h*.33))

    def column(self,x:float,y:float,h:int,r:int,c:RGB)->None:
        self.rect(K,x-r-2,y,2*r+5,h)
        for j in range(-r,r):
            self.rect(mix(K,c,(.54-.37*sin(j/r*2))*(.6 if (j+r)%4==0 else 1)),x+j,y,1,h)
        for d in (0,1):
            for j in range(4):
                yy=y+d*h+(1-2*d)*j*3
                self.rect(mix(K,c,.95-j*.19),x-r-6+j,yy,2*r+12-2*j,2)
