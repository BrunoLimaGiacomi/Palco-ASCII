"""A sanctuary losing its hold over a town."""
from ink import *

SLATE=(51,47,90)
WINE=(104,21,54)


def town(a:Ink,shut:bool)->None:
    for layer in range(2):
        for j in range(11):
            x=round((j*54+a.t*(layer+1)*3)%570)-49
            y=round(74+38*layer+36*cos(j*3.5))
            c=SLATE if not layer else (31,19,50)
            a.rect(c,x,y,52,100)
            a.rect(K,x+5,y-18,7,19)
            a.poly(K,(x-4,y),(x+25,y-27),(x+55,y))
            a.line(PINK if layer else ICE,(x-4,y),(x+25,y-27),(x+55,y))
            a.oval(GOLD,x+24,y-10,3)
            for u in (7,22,37):
                for v in (7,26,45):
                    a.rect(K,x+u,y+v,9,13)
                    if shut:
                        a.line(RUST,(x+u,y+v),(x+u+9,y+v+11),w=2)
                    elif sin(j*2+v+u+a.t*.51)>.05:
                        a.rect(GOLD,x+u+1,y+v+1,6,10)
                        a.rect(K,x+u+3,y+v,1,11)
                        a.rect(K,x+u,y+v+6,8,1)


def eye(a:Ink,x:int,y:int,r:int,blink:bool)->None:
    h=round(r*(.07 if blink else .48))
    pts=[(x+r*cos(k*tau/64),y+h*sin(k*tau/64)**3) for k in range(64)]
    a.poly(WHITE,*pts)
    a.line(GOLD,*pts,w=2)
    if not blink:
        u=x+round(r*.19*sin(a.t*2))
        a.oval(K,u,y,h)
        a.oval(RED,u,y,int(.82*h))
        a.oval(K,u,y,int(.38*h))
        a.oval(WHITE,u-h*.26,y-h*.34,int(.16*h))


def idol(a:Ink,cracks:int)->None:
    x,y=240,69
    for j in range(52):
        u=j*tau/52+a.t*.15
        r=74+9*(j%3)+6*a.v
        a.line(GOLD,(x+51*cos(u),y+51*sin(u)),(x+r*cos(u),y+r*sin(u)))
    for k in (52,59,65):a.oval(GOLD,x,y,k,w=1)
    a.poly(K,(173,166),(193,126),(214,112),(201,38),(279,38),(266,112),(287,126),(307,166))
    for d in (-1,1):
        a.poly(SLATE if d<0 else WINE,(x,32),(x+d*32,41),(x+d*26,98),(x,117))
        a.line(GOLD,(x,117),(x+d*26,98),(x+d*32,41),(x+d*16,25))
        for k in range(8):
            a.line(mix(PURPLE,GOLD,k/8),(x+d*(4+k*3),115-k*2),(x+d*(14+k*6),161))
        a.line(GOLD,(x,92),(x+d*9,88),(x+d*6,80))
    a.poly(GOLD,(209,44),(198,11),(223,29),(239,3),(257,29),(281,11),(271,44))
    a.poly(RED,(231,29),(240,14),(249,29),(240,40))
    eye(a,x,y-4,29,False)
    for j in range(cracks):
        pts=[(x+31*sin(1.6*j)+sin(k*3+j)*8,23+k*8) for k in range(3+int(14*a.p))]
        a.line(K,*pts,w=4)
        a.line(WHITE,*pts)


def mask(a:Ink,x:float,y:float,c:RGB,size:float=1)->None:
    def xy(u:float,v:float)->tuple:
        return (x+u*size,y+v*size)
    a.poly(c,xy(-21,-17),xy(-10,-27),xy(10,-27),xy(21,-17),xy(16,12),xy(4,27),xy(-4,27),xy(-16,12))
    a.poly(mix(c,K,.44),xy(0,-27),xy(12,-24),xy(21,-17),xy(16,12),xy(0,27))
    for d in (-1,1):
        a.poly(K,xy(3*d,-4),xy(15*d,-10),xy(13*d,-1),xy(6*d,1))
        a.line(RED,xy(10*d,2),xy(10*d,12))
    a.line(K,xy(-7,16),xy(0,12),xy(7,16),w=2)


def draw(i:int,t:float,p:float,v:float)->pg.Surface:
    anger=min(1,t/220)
    a=Ink(t,p,v,K,mix((70,81,178),(231,14,38),anger))
    if i in (7,15):
        a.moon(228,46,31,WHITE)
        for j in range(3):a.pines(128+31*j,130+j*12,mix(SLATE,K,.35*j),t*12*(j+1))
        for d in (-1,1):
            a.poly((92,50,104),(220,191),(265,191),(240+158*d,121),(240+147*d,121))
        if i==15:
            for j in range(8):
                z=(j+t*.84)%8
                pg.draw.rect(a.s,mix(PINK,K,z/9),(240-z*23,104-z*12,z*46,24*z),2)
        a.walker(240,187,84,GOLD,speed=3)
    else:
        for d in (-1,1):
            for k in range(4):
                x=240+d*(104+k*40)
                a.column(x,0,144+k*14,8,mix((115,95,177),RUST,anger))
                a.line(GOLD,(x-10,13),(x,28),(x+10,13))
        for j in range(20):a.line(WINE,(240,123),(j*43-190,H))
        if i in (0,1,10,17,18):town(a,i>=10)
        if i in (0,5,12,18):idol(a,0 if i<12 else 3 if i==12 else 8)
        if i in (1,5,17):
            for j in range(13):
                x=18+37*j
                y=152+13*cos(j+t*2)+(16*sin(t*4) if i==5 else 0)
                a.poly(K,(x-26,193),(x-15,y+6),(x+15,y+6),(x+26,193))
                mask(a,x,y,WHITE if i!=17 else RED,.68)
        elif i==3:
            a.glow(240,93,96,RUST)
            for j in range(72):
                u=j*tau/72+t*.1
                a.line(GOLD,(240+102*cos(u),93+59*sin(u)),(240+143*cos(u),93+81*sin(u)))
            eye(a,240,93,98,t%3.7<.18)
        elif i in (2,14):
            for j in range(8):
                a.oval((GOLD,K,PURPLE,K)[j%4],240,95,81-j*2,93-j*2,w=1)
            for d in (-1,1):
                a.walker(240+d*(43+11*sin(t)),155,109,ICE if d<0 else PINK,face=-d)
            a.line(WHITE,(240,15),(240,178))
            if i==14:
                for j in range(16):
                    u=j*tau/16+t*.034
                    a.line(ICE,(240,96),(240+42*cos(u+.14),96+42*sin(u+.14)),(240+93*cos(u),96+93*sin(u)))
        elif i in (4,13):
            a.walker(240,176,136,RED)
            for d in (-1,1):
                for j in range(14):
                    x=240+d*((95-71*p if i==13 else 75)+12*sin(t*2+j*.26))
                    y=j*16-8
                    a.oval(K,x,y,11,14,w=6)
                    a.oval(WHITE,x,y,4 if j%2 else 10,13,w=2)
            a.line(GOLD,(148,112),(240,137),(329,112),w=4)
        elif i in (6,16):
            a.column(240,43,121,5,GOLD)
            tilt=(39 if i==16 else 23)*sin(t*(5 if i==16 else 1.6))
            for d in (-1,1):
                x,y=240+d*101,53+d*tilt
                a.line(GOLD,(240,53),(x,y),w=3)
                for side in (-1,1):a.line(WHITE,(x,y),(x+side*40,y+58))
                a.poly(K,(x-40,y+58),(x+40,y+58),(x+20,y+76),(x-20,y+76))
                a.line(GOLD,(x-40,y+58),(x+40,y+58),w=3)
                mask(a,x,y+38,ICE if d<0 else RED,.72)
            a.oval(GOLD,240,53,10)
            a.oval(RED,240,53,6)
        elif i==8:
            a.walker(240,177,87,GOLD)
            for d in (-1,1):
                for j in range(4):
                    x=240+d*(67+34*j+12*cos(j+t*4))
                    y=39+30*j
                    a.poly(K,(240+d*245,y),(x+d*24,y),(x,y+6),(x+d*32,y+9),(x+d*38,y+21),(240+d*245,y+23))
                    a.line(RED,(240+d*245,y),(x+d*24,y),(x,y+6))
        elif i==9:
            for j in (-1,0,1):
                x,y=240+j*92,159+17*sin(t*3+j)
                a.walker(x,y,107,PAINT[j+2],speed=6)
                for d in (-1,1):
                    a.line(WHITE,(x+d*45,0),(x+d*17,y-54))
                a.line(GOLD,(x,0),(x,y-99))
        elif i==11:
            for j in range(9):
                u=j*tau/9+t*.53
                mask(a,240+172*cos(u),93+59*sin(u),WHITE if j%3 else PINK,.95+.3*sin(u))
            eye(a,240,93,41,False)
        elif i==19:
            width=32+65*p
            a.glow(249,102,119,RED)
            a.rect(GOLD,203,16,width,154)
            a.rect(WHITE,209,20,width-11,150)
            a.poly(GOLD,(203,170),(203+width,170),(380,192),(113,192))
            a.walker(145+97*p,183-p*20,115-43*p,RED,speed=4)
    a.sparks(PINK if t>120 else ICE,95,True)
    return a.s
