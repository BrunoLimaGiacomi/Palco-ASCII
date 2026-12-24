"""Music player for an illustrated terminal score."""
from __future__ import annotations
import argparse
import logging
import sys
import time
from bisect import bisect_right
from dataclasses import dataclass
from functools import lru_cache
from math import sin,cos,pi
from pathlib import Path
import pygame as pg
from scenery import Color,animate,glow,mix

ROOT=Path(sys.executable if getattr(sys,'frozen',False) else __file__).resolve().parent
WHITE=(255,248,227)
BLACK=(5,7,18)

@dataclass(frozen=True)
class Cue:
    at:float
    scene:str
    command:str

def ease(q:float)->float:
    q=max(0,min(1,q))
    return q*q*(3-2*q)

def poses(act:str,p:float,t:float)->list[tuple[float,float,float,bool]]:
    a,b,c=(ease(p*3-i) for i in range(3))
    x,y,u,z,m,n=18+6*a,14,78-6*a,13,48,10
    fa=fb=0.
    fc=1-a
    if act=='meet':x+=11*b;u-=11*b;n-=5*c
    elif act in ('break','burn'):fb=c;fc=1-b;m=28+40*b;n=12
    elif act=='duel':x+=12*b-10*c;u-=12*b-12*c;fc=1-b;n=11
    elif act=='chase':x=11+39*p;u=43+41*p;m=75-60*p;n=5
    elif act in ('rise','grow'):n=19-12*(.5*a+.5*b);z-=4*c
    elif act=='give':m=x+11+(u-x-22)*(.5*a+.5*b);n=12-4*sin(b*pi);fc=c
    elif act=='flight':x=10+54*p;y=15-9*a+3*c;u=35+50*p;z=17-4*b;n=19;fc=max(fc,.95*b)
    elif act in ('sink','fall'):n=5+13*b;fc=1-a+c
    elif act=='cross':
        spread=sin(p*pi)**3
        x=15+64*p
        u=81-64*p
        y=13+5*spread
        z=13-6*spread
        n=6
        fc=max(fc,spread)
    elif act=='open':x-=10*b;u+=10*b;fc=1-b
    elif act=='free':fa=c;n=16-10*b;m=37+37*c
    elif act=='orbit':x=48-30*cos(p*2*pi);u=96-x;y=12+7*sin(p*2*pi);z=24-y;fc=max(fc,abs(sin(p*2*pi))**5)
    elif act=='guard':x=23+10*b;u=76-10*b;m=48;n=6+3*c
    elif act=='call':m=32+32*b;n=8+2*sin(t*2);fc=1-a+c
    return [(x,y+.45*sin(t*1.7),fa,False),(u,z+.45*cos(t*1.5),fb,act in ('cross','duel')),(m,n+.6*sin(t*2),fc,False)]

class Show:
    def __init__(self,folder:Path)->None:
        title,length,palette,seed=(folder/'track.txt').read_text(encoding='utf8').splitlines()
        self.title=title
        self.display={1:'Maou',6:'Oblivion / Eden'}.get((int(seed)-8)//199,title)
        self.length=float(length)
        self.seed=int(seed)
        self.palette=[tuple(bytes.fromhex(v)) for v in palette.split()]
        self.levels=(folder/'pulse.bin').read_bytes()
        self.cues=[Cue(float(a),k,c) for a,k,c in (row.split('\t') for row in (folder/'score.tsv').read_text(encoding='utf8').splitlines())]
        self.times=[c.at for c in self.cues]
        self.art={}
        for block in (folder/'art.txt').read_text(encoding='utf8').strip().split('@'):
            if block:
                key,body=block.rstrip().split('\n',1)
                self.art[key]=[v.splitlines() for v in body.split('\n%\n')]
        self.font=pg.font.SysFont('consolas',21,bold=True)
        self.small=pg.font.SysFont('consolas',16)
        self.background=pg.Surface((480,270))
        self.canvas=pg.Surface((960,540))
        self.lines=pg.Surface((960,540),pg.SRCALPHA)
        for j in range(0,540,3):pg.draw.line(self.lines,(0,0,8,24),(0,j),(960,j))
    @lru_cache(maxsize=140)
    def sprite(self,name:str,frame:int,color:Color,hot:Color,flip:bool)->pg.Surface:
        rows=self.art[name][frame]
        w=max(map(len,rows))
        face=pg.Surface((w*13+24,len(rows)*22+20),pg.SRCALPHA)
        for j,line in enumerate(rows):
            for i,ch in enumerate(line):
                if ch==' ':continue
                k=ord(ch)
                tint=hot if ch in 'o*+' else mix(color,WHITE,.18+.53*(1-j/len(rows)))
                at=(13*i+12,22*j+9)
                face.blit(self.font.render(chr(k),True,tint),at)
        mask=pg.mask.from_surface(face,54)
        edge=mask.to_surface(setcolor=(4,6,17,247),unsetcolor=(0,0,0,0))
        out=pg.Surface(face.get_size(),pg.SRCALPHA)
        for k in range(12):out.blit(edge,(int(3*cos(k*pi/6)),int(3*sin(k*pi/6))))
        # Stained ink inside the contour keeps the figures readable on detailed scenery.
        for j,line in enumerate(rows):
            if not line.strip():continue
            x0=13*(len(line)-len(line.lstrip()))+16
            x1=13*len(line.rstrip())+6
            if x1-x0<10:continue
            tint=mix(BLACK,color,.24-.16*j/len(rows))
            pg.draw.rect(out,(*tint,217),(x0,13+j*22,x1-x0,22))
            pg.draw.line(out,(*mix(tint,color,.22),220),(x0,13+j*22),(x0,34+j*22),3)
        out.blit(face,(0,0))
        out.blit(face,(1,0))
        return pg.transform.flip(out,flip,False)
    def actor(self,i:int,name:str,pose:tuple,t:float,v:float,color:Color,hot:Color,scale:float)->None:
        x,y,gone,flip=pose
        if gone>=1 or name=='-':return
        # Individual gestures preserve the action even inside long orchestral cues.
        if name in ('bird','bug','feather','wing','drake'):
            y+=1.3*sin(t*2.15+i)
            x+=1.7*cos(t*1.73)
        if name in ('ship','boat','carrier'):
            y=16.6+.75*sin(t*1.75)
        if name in ('tower','throne','tomb','gate','well','home','stone','spire','bars','chest'):
            y=14.6
        if name in ('hammer','fist','brush','pen','axe','sword'):
            y-=1.55*max(0,sin(t*4.3))**3
        if name in ('jet','rival','delta','formation'):
            y+=.82*sin(t*2.4+i*2)
            x+=1.36*cos(t*2)
        frames=self.art[name]
        img=self.sprite(name,int(t*3.7)%len(frames),color,hot,flip)
        zoom=min(scale,307/img.get_width(),288/img.get_height())
        img=pg.transform.smoothscale_by(img,zoom)
        angle=0.
        if name in ('hammer','axe','lance','sword','brush','pen'):angle=19*sin(t*4.3)
        if name in ('ship','boat','bell','feather','wing','jet','rival','delta'):angle=7*sin(t*1.84+i)
        if name in ('frost','star','crystal','eclipse','palette'):angle=8*sin(t*1.32)
        if angle:img=pg.transform.rotozoom(img,angle,1)
        r=img.get_rect(center=(int(x*10),int(30+y*18))).clamp(pg.Rect(14,48,932,406))
        g=mix(BLACK,color,.21+round(v*4)*.055)
        glow(self.canvas,*r.center,162,g)
        if gone>0:
            img=img.copy()
            for y0 in range(0,r.height,6):
                for x0 in range(0,r.width,6):
                    q=gone*1.5-((y0*31+x0*17)%97)*.01
                    if q>0:
                        if q<.5 and img.get_at((x0,y0)).a>32:
                            a=r.left+x0+int((x0-r.width/2)*q)
                            b=r.top+y0-int(q*205)
                            pg.draw.line(self.canvas,color,(a,b),(a+3,b))
                        img.fill((0,0,0,0),(x0,y0,6,6))
        if name in ('jet','rival') and gone<.3:
            d=1 if flip else -1
            xx=r.centerx-d*(-r.width//2+18)
            for k in range(4):
                length=round((37+75*v)*(1+.19*sin(t*16+k)))
                col=mix(hot,WHITE,.2*k)
                pg.draw.line(self.canvas,col,(xx,r.centery+k*4),(xx+d*length,r.centery+4*k+int(6*sin(t*3))),2)
            glow(self.canvas,xx,r.centery,42,hot)
        if name in ('choir','bell','radio','singer','harp','bug','drum') and gone<.2:
            for j in range(3):
                size=round((t*.75+j/3)%1*55)
                wave=r.inflate(size*2,size)
                col=mix(BLACK,color,(1-size/55)*(.45+.55*v))
                for start in (-.45,pi-.45):pg.draw.arc(self.canvas,col,wave,start,start+.9,2)
        self.canvas.blit(img,r)
        if name in ('watch','radar') and gone<.1:
            xx,yy=r.centerx,r.centery+int(r.height*(.1 if name=='watch' else 0))
            theta=t*(1.7 if name=='radar' else .72)
            pg.draw.line(self.canvas,hot,(xx,yy),(xx+int(r.width*.32*sin(theta)),yy-int(r.height*.29*cos(theta))),3)
            glow(self.canvas,xx,yy,18,color)
        if name in ('page','book','type','canvas') and gone<.1:
            for k in range(3):
                q=max(0,min(1,(t*.95)%4-k))
                xx=r.x+r.width//4
                yy=r.y+round(r.height*(.22+.12*k))
                pg.draw.line(self.canvas,hot,(xx,yy),(xx+round(q*r.width*.33),yy),2)
        if name in ('sun','crystal','lamp','star','lily','rose','eye','pulse','rune','moon'):
            glow(self.canvas,*r.center,round(28+46*v),mix(BLACK,color,.38))
    def draw(self,t:float,paused:bool=False)->pg.Surface:
        index=max(0,bisect_right(self.times,t)-1)
        cue=self.cues[index]
        start=index//3*3
        end=self.times[start+3] if start+3<len(self.times) else self.length
        p=((index%3)+(t-cue.at)/((self.times[index+1] if index+1<len(self.times) else end)-cue.at))/3
        place,weather,act,a,b,c,scheme=cue.scene.split()
        ink,hot=[self.palette[int(j)] for j in scheme]
        pos=min(int(t*20),len(self.levels)//4-1)*4
        v,bass,mid,hi=[n/255 for n in self.levels[pos:pos+4]]
        animate(self.background,place,weather,t,v,ink,hot,self.seed+start*7)
        dst=self.canvas
        pg.transform.scale(self.background,dst.get_size(),dst)
        cast=poses(act,p,t)
        if act in ('duel','break','burn','call','give'):
            for j in range(57):
                f=(j/57+t*.45)%1
                x=int(10*(cast[0][0]*(1-f)+cast[1][0]*f))
                y=int(30+18*(cast[0][1]*(1-f)+cast[1][1]*f)-sin(f*pi)*(57+hi*24+sin(t*5+j)*10))
                if j%6==0:glow(dst,x,y,11,hot)
                pg.draw.line(dst,hot,(x,y),(x+3,y))
        for i in (2,1,0):
            zoom=1.02+.14*sin(p*pi)+.045*bass+.19*max(0,cos((p*3-i-.45)*pi))
            if act=='cross':zoom*=1-.34*sin(pi*p)**3
            if act=='flight':zoom*=.82
            self.actor(i,(a,b,c)[i],cast[i],t,v,(ink,hot,WHITE)[i],hot,zoom)
        dst.blit(self.lines,(0,0))
        for y,h in [(0,39),(485,55)]:dst.fill(BLACK,(0,y,960,h))
        dst.blit(self.small.render(self.display,True,ink),(22,11))
        stamp=f'{int(t//60):02}:{int(t%60):02} / {int(self.length//60):02}:{int(self.length%60):02}'
        dst.blit(self.small.render(stamp,True,WHITE),(806,11))
        pg.draw.line(dst,ink,(22,39),(937,39))
        for j in range(39):
            n=max(0,pos-4*(38-j))
            h=int(self.levels[n+1+j%3]/25)
            pg.draw.line(dst,hot,(401+j*4,20-h),(401+j*4,20+h),2)
        hint='[ PAUSA ]   Espaco continua' if paused else 'Espaco pausa    < > 5s    PgUp/PgDn cena    F tela    Esc sai'
        helptext=self.small.render(hint,True,(158,174,203))
        dst.blit(helptext,helptext.get_rect(center=(480,510)))
        dst.fill(hot,(0,536,int(960*t/self.length),4))
        return dst


def main()->None:
    ap=argparse.ArgumentParser()
    ap.add_argument('--from',dest='start',type=float,default=0.)
    ap.add_argument('--preview',action='store_true')
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    pg.font.init()
    show=Show(ROOT)
    if not 0<=args.start<show.length:ap.error('Tempo fora da faixa')
    if not args.preview:
        pg.mixer.init(44100,-16,2,512)
        pg.mixer.music.load(str(ROOT/(show.title+'.mp3')))
    if args.check:
        for at in show.times:show.draw(at+.2)
        return
    pg.display.set_caption(show.title)
    window=pg.display.set_mode((1152,648),pg.RESIZABLE)
    clock=pg.time.Clock()
    fullscreen=paused=False
    def seek(t:float)->tuple[float,float]:
        t=max(0,min(t,show.length-.1))
        if not args.preview:
            pg.mixer.music.play(start=t)
            if paused:pg.mixer.music.pause()
        return t,time.perf_counter()
    base,origin=seek(args.start)
    while True:
        since=time.perf_counter()-origin if args.preview else pg.mixer.music.get_pos()/1000
        if not paused and since<0:break
        t=base if paused else base+since
        if t>=show.length:break
        for event in pg.event.get():
            if event.type==pg.QUIT:return
            if event.type!=pg.KEYDOWN:continue
            k=event.key
            if k==pg.K_ESCAPE:return
            if k==pg.K_SPACE:
                paused=not paused
                base,origin=seek(t)
            if k in (pg.K_LEFT,pg.K_RIGHT,pg.K_HOME,pg.K_PAGEDOWN,pg.K_PAGEUP,pg.K_j):
                cuts=show.times[::3]
                i=bisect_right(cuts,t)
                target={pg.K_HOME:0,pg.K_LEFT:t-5,pg.K_RIGHT:t+5,pg.K_j:cuts[-1],
                        pg.K_PAGEUP:cuts[max(0,i-2)],pg.K_PAGEDOWN:cuts[min(i,len(cuts)-1)]}[k]
                base,origin=seek(target)
            if k in (pg.K_f,pg.K_F11):
                fullscreen=not fullscreen
                window=pg.display.set_mode((0,0),pg.FULLSCREEN) if fullscreen else pg.display.set_mode((1152,648),pg.RESIZABLE)
        window.fill(BLACK)
        box=pg.Rect(0,0,960,540).fit(window.get_rect())
        window.blit(pg.transform.smoothscale(show.draw(t,paused),box.size),box)
        pg.display.flip()
        clock.tick(40)

if __name__=='__main__':
    try:main()
    except (OSError,ValueError,pg.error) as exc:
        logging.basicConfig(filename=ROOT/'falha.log',level=logging.ERROR)
        logging.exception('Falha no player')
        raise SystemExit(1) from exc
    finally:pg.quit()

