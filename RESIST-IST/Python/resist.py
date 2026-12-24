"""Ash, testimony and the road out of town."""
from ink import *

STEEL=(129,155,171)
COAL=(22,20,34)


def city(a:Ink,grey:bool=False)->None:
    t=a.t
    for layer in range(3):
        for j in range(20):
            u,b,z=dust[40*layer+j]
            x=int((j*31-t*(2+layer*4))%588-50)
            y=int(22+72*b+layer*29)
            c=mix(K,STEEL if grey else RUST,.42-layer*.17)
            a.rect(c,x,y,29,H-y)
            a.rect(c,x+7,y-5,17,5)
            a.rect(c,x+17,y-19,2,21)
            a.rect(RED,x+17,y-20,2,1)
            for k in range(4):
                for m in range(6):
                    if sin(m*5+j+k*7)>.13:
                        a.rect(mix(c,STEEL if grey else GOLD,.45),x+3+k*6,y+5+m*7,3,3)
    for j in range(3):
        a.line(K,*[(x,22+j*7+18*sin(x*pi/220)+.043*x) for x in range(0,490,5)])
    for x in (45,408):
        a.rect(K,x,12,6,180)
        a.rect(K,x-13,23,32,4)
        a.rect(K,x-8,34,24,3)
    a.rect(K,0,169,480,26)
    for j in range(48):a.rect(STEEL if grey else GOLD,j*11,173,7,1)


def court(a:Ink)->None:
    a.glow(240,102,137,(191,39,24))
    for k in range(6):
        a.rect((55,21,30),0,145+k*8,W,7)
        a.rect((128,54,40),0,145+k*8,W,1)
    for d in (-1,1):
        for j in range(3):
            a.column(240+d*(126+j*47),10-j*7,132+20*j,10+3*j,(189,106,81))
    for j in range(8):
        a.line(mix(K,GOLD,.52),(85,42-j*4),(240,4-j*4),(395,42-j*4))


def gavel(a:Ink,broken:bool)->None:
    hit=abs(sin(a.t*3.2))
    y=100-49*hit
    for j in range(8):
        a.oval((98,32,32) if j<7 else GOLD,262,151-j,62,10)
    a.oval(RUST,262,144,53,7)
    for w,c in [(16,K),(12,RUST),(4,(255,120,47))]:
        a.line(c,(112,114),(250,y),w=w)
    for d in (-1,1):
        shift=d*(a.p*53 if broken else 0)
        x=262+shift
        a.poly(K,(x,y-34),(x+d*46,y-34),(x+d*46,y+34),(x,y+34),(x+7,y))
        for k in range(33):
            c=mix((77,24,25),(233,90,44),.5+.46*cos((k-6)*.13))
            a.rect(c,x+(1 if d>0 else -39),y-32+2*k,39,2)
        for k in range(5):
            a.rect((GOLD,WHITE,GOLD,RUST,K)[k],x+d*(36+k*2),y-35,2,70)
        a.rect(GOLD,x+d*26,y-31,2,62)
    a.line(GOLD,(260,y-32),(271,y-13),(254,y+7),(264,y+32))
    if hit<.43 or broken:
        for u,b,z in dust[:62]:
            phase=(z+a.t*1.3)%1
            a.line(GOLD,(262+(u-.5)*phase*237,142-b*phase*66),
                   (262+(u-.5)*(phase+.06)*237,142-b*(phase+.06)*66))


def draw(i:int,t:float,p:float,v:float)->pg.Surface:
    grey=i<=1
    a=Ink(t,p,v,K,(116,148,157) if grey else (187,36,21))
    if i in (0,1,2,6,11,13):
        a.moon(242,91,68,WHITE if grey else (255,107,45))
        city(a,grey)
    if i in (0,1):
        if i==1:
            for j in range(10):
                a.walker((j*62+t*23)%590-40,176,79,STEEL,speed=4,hood=False)
        a.walker(244,177,92 if not i else 117,RED,face=-1)
        for x in range(-100,490,13):
            y=(x*37+t*115)%202
            a.line(STEEL,(x+7,y),(x,y+13))
    elif i==2:
        a.walker(242,174,132,RED)
        for j in range(-7,8):
            x=240+j*38
            a.rect(K,x,0,12,192)
            a.rect(STEEL,x+10,0,2,192)
        a.glow(245,91,52,GOLD)
        a.star(245,91,10+v*12,WHITE)
    elif i in (3,12):
        court(a)
        gavel(a,i==12)
    elif i==4:
        for j in range(8):
            x=j*60+30
            a.column(x,0,160,13,STEEL)
            if p>j*.08:
                for n in range(9):
                    d=(p-j*.08)*n*4
                    a.rect(K,x-15,80+n*9,32,10)
                    a.rect(mix(K,STEEL,.5+.4*sin(n)),x-13+d*cos(j),80+n*9+d,25,7)
        a.walker(240,183,88,GOLD)
    elif i==5:
        for j in range(-7,8):
            x=240+j*36+(1 if j>0 else -1)*max(0,p-.36)*150
            y=98+13*sin(t*3+j*.64)
            h=7 if j%2 else 19
            for w,c in ((9,K),(6,STEEL),(2,WHITE)):
                a.oval(c,x,y,27,h,w)
        a.glow(250,103,103,RED)
        a.star(250,103,24+13*v,GOLD)
    elif i==6:
        for d in (-1,1):
            x=240+d*(19+164*p)
            a.rect(K,x-(145 if d<0 else 0),7,145,156)
            for k in range(10):
                a.rect(RUST,x+d*k*14,12,3,142)
            a.column(x,9,151,10,STEEL)
        a.walker(240,181,102-p*48,GOLD,speed=10)
    elif i==7:
        court(a)
        a.column(240,42,122,6,GOLD)
        a.oval(GOLD,240,37,10)
        for d in (-1,1):
            x,y=240+d*100,63+d*24*sin(t*2)
            a.line(GOLD,(240,63),(x,y),w=4)
            for k in (-1,1):a.line(WHITE,(x,y),(x+38*k,y+52))
            a.poly(K,(x-39,y+52),(x+39,y+52),(x+22,y+67),(x-22,y+67))
            a.oval(GOLD,x,y+52,39,4)
            a.oval(RED if d>0 else WHITE,x,y+40,11)
    elif i in (8,9):
        for j in range(5):
            x,y=round((j*71+t*21)%590)-65,round(85+54*cos(j+t*1.3))
            if j==4:x,y=240,98
            paper=pg.Surface((86,118))
            paper.fill((236,198,148))
            pg.draw.rect(paper,RUST,(4,4,78,110),1)
            for k in range(13):
                pg.draw.rect(paper,COAL,(10,11+k*7,47+(k*13)%20,2 if i==9 or k%3==0 or k<12*p else 6))
            pg.draw.circle(paper,RED,(58,95),14,3)
            pg.draw.circle(paper,RUST,(58,95),10,1)
            leaf=pg.transform.rotozoom(paper,22*sin(j+t),1.17 if j==4 else .48)
            a.s.blit(leaf,leaf.get_rect(center=(x,y)))
    elif i==10:
        a.moon(240,80,55,WHITE)
        for j in range(3):a.pines(154+18*j,80+j*30,mix(K,JADE,.33-j*.14),t*17*(j+1))
        a.rect(K,0,154,W,40)
        a.walker(240,175,96,RED,speed=10)
    elif i==11:
        y=21+16*sin(t*3)-v*8
        a.poly(K,(191,H),(208,y+76),(187,y+29),(290,y+28),(271,y+81),(289,H))
        a.poly(RED,(205,H),(216,y+77),(259,y+85),(278,H))
        for j in range(4):
            x=188+j*25
            h=y+abs(j-1)*7
            a.rect(K,x,h,27,62)
            a.rect(RED,x+2,h+2,21,49)
            a.rect(GOLD,x+3,h+2,18,4)
            a.rect(RUST,x+3,h+39,19,11)
        a.poly(RED,(183,y+29),(247,y+45),(238,y+62),(217,y+58),(230,y+83),(200,y+75))
        a.line(WHITE,(183,y+29),(247,y+45),(238,y+62),(217,y+58),w=2)
        a.rect(K,208,y+84,62,10)
    elif i==13:
        for j in range(29):
            x=240+sin(j)*p*p*153
            a.rect(mix(K,STEEL,.6+.3*cos(j)),x-25,28+j*4+p*p*(j%4)*16,50,4)
        a.walker(212,184,80,RED)
    else:
        a=Ink(t,p,v,(30,15,52),(255,125,59))
        a.moon(240,142-74*p,53,WHITE)
        for j in range(5):
            pts=[(x,113+j*14+14*sin(x*.02+j*3+t*.15)+4*sin(x*.07+j)) for x in range(0,490,4)]
            a.poly(mix((161,57,58),K,j*.245),(0,H),*pts,(W,H))
        a.poly((96,36,43),(236,136),(248,136),(334,H),(140,H))
        a.walker(240,179-23*p,104-53*p,RED,speed=5)
    a.sparks(STEEL if grey else GOLD,88)
    return a.s
