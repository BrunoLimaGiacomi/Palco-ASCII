"""Moonlit paths and unreliable bearings."""
from ink import *

MOSS=(42,130,107)
NIGHT=(8,20,34)
TEAL=(15,69,74)
BRONZE=(139,71,42)


def tree(a:Ink,x:float,y:int,h:int,c:RGB,seed:int)->None:
    d=1 if seed%2 else -1
    r=h*.077
    bend=d*h*.09
    a.poly(c,(x-r*2,y),(x-r,y-h*.21),(x+bend-r,y-h*.54),(x-r*.6,y-h),
           (x+.6*r,y-h),(x+bend+r,y-h*.52),(x+r,y-h*.18),(x+2.2*r,y))
    for j in range(9):
        sign=(-1)**j
        u=x+bend*(1-j*.08)
        b=y-h*(.42+.061*j)
        k=(22+j*7)%49+19
        tip=u+sign*k
        a.poly(c,(u,b+15),(u+sign*k*.76,b-13),(tip,b-39),(u+sign*k*.58,b-19),(u,b-2))
        a.line(c,(tip,b-39),(tip+11*sign,b-43),(tip+18*sign,b-57),w=2)
        for n in range(4):
            a.oval(c,tip+13*cos(n*2+j),b-45+9*sin(n*2+j),9+n,7+n)
    edge=mix(c,JADE,.27)
    a.line(edge,(x-r*2,y),(x-r,y-h*.21),(x+bend-r,y-h*.54),(x-r*.6,y-h))
    for j in range(6):
        u=x+r*sin(j*2)
        a.line(mix(c,MOSS,.17),(u,y-5),(u+bend*.5,y-h*.31),(u+bend*.8,y-h*.49))
    for j in range(9):
        a.line(c,(x,y-14),(x+sin(j)*32,y+3),(x+sin(j)*62,y+8),w=3)


def woods(a:Ink,i:int)->None:
    t=a.t
    fast=i in (1,4,11)
    a.moon(285+25*sin(t*.15),51,31,(183,241,220))
    a.pines(131,100,(15,78,85),t*4)
    a.pines(145,87,(11,52,63),t*8)
    a.rect((17,44,52),0,144,W,50)
    for j in range(48):
        x,y,z=dust[j]
        a.rect(mix(TEAL,ICE,z*.3),x*W,132+y*60,6+14*z,1)
    for j in range(53):
        z=j/52
        cx=239+sin(t*.8+z*6)*(15+18*z)
        r=5+z*z*127
        a.rect(mix((65,129,114),NIGHT,z*.87),cx-r,140+j,2*r,1)
        if j%4==0:a.rect((97,145,128),cx-r*.7,140+j,r*.52,1)
    for layer in range(2):
        for j in range(10):
            x=(71*j-(t*(30+layer*24) if fast else 9*sin(.38*t+j)))%690-85
            if abs(x-240)<(190 if i in (2,8,10) else 74):continue
            tree(a,x,147+layer*23,150+12*j%41,(9,41,46) if layer==0 else NIGHT,j)
    if i==11:
        for d in (-1,1):tree(a,240+d*(180-137*a.p),182,224,K,2+d)
    for j in range(90):
        x,y,z=dust[j]
        u=x*W
        h=H-11+sin(15*x)*7
        if abs(u-240)>99:
            a.poly((9,23,24),(u-9,H),(u-11+8*sin(t+u),h-z*27),(u+3,H))
            a.oval((27,97,68),u,h-9,5,2)
    a.sparks((244,245,122),47)


def compass(a:Ink,broken:bool)->None:
    x,y=240,95
    a.oval(GOLD,x,17,12,12,3)
    for r,c in ((77,K),(74,BRONZE),(71,GOLD),(68,NIGHT),(62,TEAL),(60,NIGHT)):
        a.oval(c,x,y,r)
    for j in range(64):
        u=j*tau/64
        r=48 if j%4==0 else 55
        a.line(WHITE if j%4==0 else MOSS,(x+61*cos(u),y+61*sin(u)),(x+r*cos(u),y+r*sin(u)))
        if j%8==0:
            a.poly(TEAL,(x-10*sin(u),y+10*cos(u)),(x+46*cos(u),y+46*sin(u)),(x+10*sin(u),y-10*cos(u)))
    for j in range(5 if broken else 1):
        u=a.t*(2.35+j*.47)+1.22*sin(a.t*2.7+j)
        for d,c in ((1,RED if j==0 else JADE),(-1,WHITE)):
            a.poly(c,(x-7*sin(u),y+7*cos(u)),(x+55*d*cos(u),y+55*d*sin(u)),(x+7*sin(u),y-7*cos(u)))
            a.line(GOLD,(x,y),(x+55*d*cos(u),y+55*d*sin(u)))
    a.oval(GOLD,x,y,6)
    a.oval(BRONZE,x,y,3)
    if broken:
        for j in (-1,1):
            a.line(WHITE,(x+37*j,32),(x+13*j,60),(x+23*j,69),(x-9*j,109),(x+12*j,118),(x-30*j,157))


def draw(i:int,t:float,p:float,v:float)->pg.Surface:
    a=Ink(t,p,v,(5,15,40),(43,153,151))
    woods(a,i)
    if i in (0,13):
        # Garden maze viewed from above. Alternating gaps make dead ends.
        a.rect(NIGHT,76,6,328,180)
        for j in range(9):
            x,y=87+j*16,13+j*9
            for k,c in ((3,K),(0,MOSS),(-1,JADE)):
                pg.draw.rect(a.s,c,(x,y+k,480-2*x,192-y*2),2 if k>=0 else 1)
            for d in (-1,1):
                z=240+int((136-j*12)*sin(t*.36+j*1.7+d))
                cy=y if d<0 else 191-y
                a.rect(NIGHT,z-9,cy-2,18,7)
                a.line(MOSS,(z,cy),(z,cy-9*d),w=2)
            for side in (-1,1):
                for m in range(3):
                    u=x+((j*73+m*54+side*13)%(480-2*x))
                    cy=y if side<0 else 191-y
                    a.line(MOSS,(u,cy),(u,cy-side*9),w=2)
                a.rect(NIGHT,x if side<0 else 478-x,45+(j*41)%92,3,10)
        for j in range(24):
            u=t*.8-j*.032
            x,y=240+119*sin(u),95+56*cos(2*u)
            a.oval(mix(GOLD,NIGHT,j/24),x,y,2)
        a.glow(240+119*sin(t*.8),95+56*cos(t*1.6),29,GOLD)
        if i==13:a.walker(240,187,88,GOLD)
    elif i in (2,10):compass(a,i==10)
    elif i==3:
        a.glow(298,94,108,(50,137,132))
        a.walker(297,179,168,(98,22,72),face=-1)
        for x in (292,303):a.star(x,32,2,RED)
        a.walker(195,173,89,GOLD,speed=6)
    elif i==4:
        for j in range(110):
            u=j*.052+t
            a.oval(mix(MOSS,GOLD,j/110),240+157*cos(u),146+32*sin(u),1)
        a.walker(240+157*cos(t+5.72),146+32*sin(t+5.72),76,GOLD,speed=7)
    elif i==5:
        for j in range(11):
            x,y=55+37*j,75+37*sin(j+t*1.8)
            a.glow(x,y,34,(18,135,115))
            a.star(x,y,3+v*5,ICE)
        a.walker(230,177,97,GOLD)
    elif i==6:
        for j in range(13):
            z=(j/13+t*.17)%1
            x=235+40*sin(6*z)+(-1)**j*20*z
            y=103+90*z
            col=mix(WHITE,TEAL,z)
            a.oval(col,x,y,2+z*5,3+z*8)
            a.oval(col,x,y+7+8*z,2+z*4,2+z*3)
            a.oval(ICE,x,y,33*z,9*z,1)
        a.walker(240,122,69,GOLD,speed=5)
    elif i==7:
        a.walker(240,182,156,GOLD)
        for j in range(230):
            u,b,z=dust[j]
            x=240+74*(u-.5)
            y=32+b*132
            r=(t*.6+z)%1
            a.rect(NIGHT,x,y,6*r,4*r)
            a.rect(mix(GOLD,JADE,z),x+r*r*110,y-25*r,3-r*2,2)
    elif i==8:
        a.walker(178,186,137,GOLD)
        a.line(GOLD,(184,99),(213,75),(255,73),w=5)
        a.oval(BRONZE,269,71,20,22,3)
        a.rect(K,242,86,54,70)
        a.glow(269,122,99,(172,81,12))
        a.rect((146,60,12),248,91,42,62)
        for h in (83,88,153,158):a.rect(GOLD,236,h,66,3)
        for x in (247,291):a.rect(WHITE,x,90,2,62)
        a.glow(269,131,45,GOLD)
        a.poly(WHITE,(258,146),(254,133),(269+7*sin(8*t),124-24*v-10*sin(6*t)),(281,132),(277,146))
        for u,b,z in dust[:120]:
            x,y=u*W,(b*H+t*154)%H
            a.line((62,137,161),(x,y),(x-4,y+8))
    elif i==9:
        a.walker(240,170,140,GOLD)
        for k in range(7):
            pts=[]
            for n in range(56):
                x=240+(76+24*cos(k))*sin(n*.11+t+k)*(1-n*.009)
                y=202-n*(2.6+p*.66)
                pts.append((x,y))
                if n%6==0:a.poly(MOSS,(x,y),(x-13,y-9),(x-4,y+4))
            a.line(K,*pts,w=5)
            a.line(JADE,*pts,w=1)
    else:
        if i==12:
            for j in range(19):
                x=337+j*3
                a.line(mix(GOLD,JADE,j/19),(x,0),(x-173+sin(t+j)*7,158),w=1)
            a.glow(235,131,84,GOLD)
        a.walker(240,182,103 if i!=11 else 54,GOLD,speed=5)
    return a.s
