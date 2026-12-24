"""From cold carved marble to a studio overflowing with paint."""
from ink import *

PLUM=(48,20,58)
BRASS=(182,106,45)


def bust(a:Ink,i:int,x:int=240,y:int=87)->None:
    alive=i>=13
    pale=WHITE if alive else (236,234,230)
    mid=(251,162,108) if alive else (158,170,202)
    dark=(136,69,115) if alive else (76,74,116)
    def shape(col:RGB,*pts:tuple)->None:
        a.poly(col,*[(x+u,y+v) for u,v in pts])
    a.glow(x,y,102,PURPLE if alive else (74,88,131))
    shape(dark,(-75,58),(-64,28),(-27,16),(-20,-19),(20,0),(18,19),(55,29),(68,58))
    shape(mid,(-40,58),(-54,36),(-22,18),(-17,-17),(18,4),(14,21),(51,35),(55,58))
    shape(pale,(-11,18),(13,10),(14,21),(43,35),(5,52))
    shape(dark,(-34,-30),(-26,-57),(16,-61),(38,-37),(36,-19),(42,-6),(34,-5),(27,12),(12,16),(-12,5),(-33,-11))
    shape(mid,(-25,-35),(-6,-56),(26,-45),(35,-35),(33,-20),(42,-8),(32,-6),(26,10),(13,12),(-9,-6))
    shape(pale,(6,-40),(31,-46),(34,-34),(31,-24),(16,-20),(28,-19),(39,-8),(30,-7),(27,8),(17,10),(8,0),(14,-17))
    shape(dark,(11,-24),(26,-29),(32,-26),(20,-25))
    shape(dark,(16,-21),(29,-22),(25,-18))
    shape(dark,(19,0),(31,-3),(32,0),(26,2))
    a.oval(mid,x-15,y-15,7,10)
    a.oval(dark,x-14,y-15,4,6)
    for j in range(26):
        u=j/25*2.8-.25
        cx,cy=x-6-35*cos(u),y-27-33*sin(u)
        r=9+int(4*sin(j*5))
        hue=PAINT[j%6] if alive else mid
        a.oval(dark,cx,cy,r+2)
        a.oval(hue,cx+1,cy-3,r)
        a.oval(pale,cx+3,cy-6,r*.58)
        a.oval(hue,cx+1,cy-4,r*.47)
    for j in range(10):
        a.line(pale if j%3 else dark,(x-57+j*4,y+27-j),(x-40+j*7,y+58),w=2)
    for j in range(4):
        a.rect([pale,dark,mid,dark][j],x-77+j*3,y+58+j*5,154-j*6,5)
    if i in (3,13):
        for j in range(7):
            a.line(PAINT[j%6],*[(x-31+j*9+4*sin(k+j),y-48+k*4) for k in range(2+int(24*a.p))],w=2)
    if i==17:
        a.star(x+24,y-21,4+a.v*4,ICE)


def brush(a:Ink,x:float,y:float,angle:float,r:float)->None:
    def pt(d:float,b:float=0)->tuple:
        return (x+r*(d*cos(angle)-b*sin(angle)),y+r*(d*sin(angle)+b*cos(angle)))
    for top,bottom,col in [(0,6,PLUM),(1,4,BRASS),(2,3,GOLD)]:
        a.poly(col,pt(top,0),pt(93,bottom),pt(93,-bottom))
    for i in range(19):
        a.line([WHITE,BRASS,GOLD][min(i//7,2)],pt(90+i,-6),pt(90+i,6),w=2)
    a.poly(PINK,pt(108,-6),pt(124,-9),pt(138,3),pt(126,7),pt(108,6))
    a.line(WHITE,pt(110,-4),pt(123,-7),pt(134,0))


def studio(a:Ink)->None:
    for d in (-1,1):
        for j in range(2):
            x=240+d*(130+j*73)
            a.column(x,0,159,11,(127,67,114))
        for j in range(8):
            x=240+d*(150+10*j)
            a.line((102,37,82),(x,0),(x+15*d,72),(x+8*d,145),w=5)
    for j in range(32):a.line((88,49,67),(240,115),(j*36-275,H))
    for j in range(5):a.rect((60,34,52),0,155+j*j*2,W,2)


def draw(i:int,t:float,p:float,v:float)->pg.Surface:
    a=Ink(t,p,v,(15,8,31),(94,45,82) if i>=3 else (50,64,89))
    studio(a)
    if i in (0,1,3,13,17):
        if i==17:
            for j in range(62):
                u=t*.23+j*2.4
                a.line(PAINT[j%6],(240+54*cos(u),85+54*sin(u)),(240+164*cos(u),85+99*sin(u)))
        bust(a,i)
        if i==1:
            for j in range(7):
                r=18+(j*12+t*25)%84
                pg.draw.arc(a.s,mix(ICE,K,r/116),(275-r,83-r,2*r,2*r),-.65,.65,2)
        if i==13:brush(a,90,154,-.65+.28*sin(t*3),1)
    elif i==2:
        for j in range(7):
            x=240+152*sin(t*.29+j*tau/7)
            y=86+38*cos(t*.29+j*tau/7)
            a.rect(WHITE,x-36,y-51,72,104)
            a.rect(PLUM,x-33,y-48,66,89)
            a.oval(PAINT[j%6],x+13,y-21,13)
            a.poly(mix(PAINT[j%6],K,.45),(x-33,y+25),(x-4,y-12),(x+32,y+24),(x+32,y+39),(x-33,y+39))
            a.walker(x-6,y+39,46,WHITE)
    elif i==4:
        for j in range(6):a.oval(BRASS if j<5 else (235,159,81),240,103-j,123,71)
        a.oval(PLUM,294,101,29,20)
        for j in range(10):
            u=.77+j*.52
            x,y=240+97*cos(u),97+50*sin(u)
            col=PAINT[j%6]
            for n in range(9):a.oval(mix(K,col,.4+n*.075),x+n*.3,y-n,15-n*.6,10-n*.5)
            a.oval(WHITE,x-3,y-10,5,2)
        brush(a,57,161,-.42+.27*sin(t*2),1.32)
    elif i in (5,6,7,9,14):
        for j in range(16):
            pts=[]
            for k in range(65):
                u=k/64
                if i in (5,14):
                    x=49+373*u
                    y=97+54*sin(u*6+j*.22+t*1.5)+j*2-15
                elif i==6:
                    theta=u*4.8+t+j*1.27
                    x=240+(38+j*9)*cos(theta)
                    y=94+(17+j*4)*sin(theta)
                elif i==7:
                    x=21+28*j+11*sin(u*6+j+t)
                    y=-12+u*(90+76*sin(j+t*2))
                else:
                    x=240+(j-7.5)*23*u
                    y=171-475*u*(1-u)*(1+.28*sin(t+j))
                pts.append((x,y))
            c=PAINT[j%6]
            a.line(mix(c,K,.4),*pts,w=6)
            a.line(c,*pts,w=3)
            for k in range(18):
                x,y=pts[(j+int(t*30)+k*4)%65]
                a.oval(WHITE if k%4==0 else c,x+5*sin(k),y+8*cos(k),k%3)
            if i==14 and j%3==0:brush(a,x-64,y+49,-.65,.58)
        if i==5:brush(a,51+120*(1+sin(t)),154,-.48+.36*cos(t*2),1)
        if i==7:
            for j,(x,y,z) in enumerate(dust[:170]):a.oval(PAINT[j%6],x*W,(y*200+t*(68+114*z))%200,1+3*z,3+6*z)
    elif i in (8,10,12):
        for j in (-1,1):a.line(BRASS,(272+j*35,8),(272+j*89,186),w=8)
        a.rect(GOLD,182,26,180,118)
        a.rect(WHITE,187,31,170,108)
        # Pencil contours of the same profile, progressively filled in.
        drawing=Ink(t,p,v,WHITE,WHITE)
        bust(drawing,17 if i==12 else 0)
        crop=pg.transform.scale(drawing.s.subsurface((159,17,162,149)),(102,100))
        width=max(1,min(102,int(115*p))) if i!=10 else 48
        a.s.blit(crop,(221,35),(0,0,width,100))
        for j in range(12):
            a.line(PAINT[j%6] if i==12 else PLUM,(197,45+j*7),(208,44+j*7))
        a.walker(135,182,108,PINK,hood=False)
        brush(a,148,127,-.46+.31*sin(t*3),.75+width/138)
    elif i==11:
        for j in range(27):
            ang=j*2.4+t
            x=240+141*sin(ang)*p
            y=90+69*cos(ang)*p
            a.poly(mix(WHITE,PURPLE,j%6*.1),(x-17,y+14),(x+12,y-23),(x+21,y+6),(x,y+12))
            a.line(PLUM,(x-6,y+6),(x+4,y-7),(x+9,y))
    elif i==15:
        for j in range(17):
            x=41+(j*83+t*32)%398
            y=92+61*sin(j*6.8+t)
            for d in (-1,1):
                r=4+abs(15*sin(6*t+j))
                a.oval(PAINT[j%6],x+d*r,y-7,r,14)
                a.oval(GOLD,x+d*r*.8,y+6,r*.75,7)
                a.oval(WHITE,x+d*r,y-10,r*.36,4)
            a.rect(K,x-1,y-12,3,26)
    else:
        for j in range(6):
            x=(j*111-t*32)%666-66
            for r,c in [(0,GOLD),(3,BRASS),(6,WHITE),(9,K)]:a.rect(c,x+r,29+r,98-2*r,118-2*r)
            for k in range(8):
                a.oval(PAINT[(j+k)%6],x+47+20*cos(j+k),89+32*sin(k*2+j),7,11)
        a.walker(218,191,81,GOLD)
    a.sparks(GOLD if i>2 else ICE,124)
    return a.s
