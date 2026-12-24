"""The Search console, drawn entirely from pixel shapes and local type."""
import math
import pygame as pg

from light import (AQUA, GOLD, BERRY, ROSE, LILAC, ICE, DARK, MINT, PEACH, MUTED, SIZE,
                   Sky, label, fade, spark, eq, portal, font)
from soundtrack import SECONDS, CUTS, Soundtrack, scene_at
from dream import perform, heart
from koi import carp
import variants

PLAY = pg.Rect(89,491,244,62)
FINALE = pg.Rect(355,491,210,62)
TIMELINE = pg.Rect(75,646,1130,36)

# Seven-row arcade capitals. One byte per row, high bit on the left.
LETTERS = {
    'W':[17,17,17,21,21,31,10], 'O':[14,17,17,17,17,17,14],
    'R':[30,17,17,30,20,18,17], 'L':[16,16,16,16,16,16,31],
    'D':[30,17,17,17,17,17,30], 'S':[15,16,16,14,1,1,30],
    'E':[31,16,16,30,16,16,31], 'A':[14,17,17,31,17,17,17],
    'C':[15,16,16,16,16,16,15], 'H':[17,17,17,31,17,17,17],
    'Y':[17,17,10,4,4,4,4], 'U':[17,17,17,17,17,17,14],
    '(':[2,4,8,8,8,4,2], ')':[8,4,2,2,2,4,8],
    '.':[0,0,0,0,0,12,12], ';':[0,12,12,0,12,4,8],
}


def title(s: pg.Surface, word: str, x: int, y: int, pitch: int,
          ink: tuple[int,int,int]) -> None:
    for i,char in enumerate(word):
        for j,bits in enumerate(LETTERS[char]):
            for k in range(5):
                if bits & (16>>k):
                    px,py = x+(6*i+k)*pitch,y+j*pitch
                    pg.draw.rect(s,fade(ink,.38),(px+3,py+6,pitch,pitch))
                    pg.draw.rect(s,fade(ink,1-j*.029),(px,py,pitch,pitch))
                    if j==0 or not LETTERS[char][j-1] & (16>>k):
                        pg.draw.rect(s,ICE,(px,py,pitch,2))


def stamp(t: float) -> str:
    return f"{int(t)//60:02d}:{int(t)%60:02d}"


def button(s: pg.Surface, rect: pg.Rect, active: bool, first: bool) -> None:
    ink = MINT if first else ROSE
    for dy,c in ((6,fade(ink,.36)), (0,ink)):
        x,y,w,h = rect
        y += dy
        pg.draw.rect(s,c,(x+5,y,w-10,h))
        pg.draw.rect(s,c,(x,y+5,w,h-10))
    bg = ICE if active else (ink if first else DARK)
    pg.draw.rect(s,bg,rect.inflate(-6,-6))
    fg = DARK if first or active else ROSE
    if first:
        pg.draw.polygon(s,fg,[(117,510),(117,534),(135,522)])
        label(s,"INICIAR",228,522,26,fg)
    else:
        label(s,"FINAL  04:21",rect.centerx,522,22,fg)


def cover(s: pg.Surface,sky: Sky,t: float,silent: bool,mouse: tuple[int,int],
          effects: bool,length: float = SECONDS) -> None:
    sky.paint(s,t,.45,True)
    x,y = 915,326
    pg.draw.line(s,(47,26,105),(x+134,y+134),(x+248,y+248),50)
    pg.draw.line(s,BERRY,(x+134,y+134),(x+248,y+248),32)
    pg.draw.line(s,ROSE,(x+145,y+134),(x+247,y+236),6)
    portal(s,x,y,215,t,AQUA)
    for j in range(4):
        pg.draw.arc(s,(AQUA,BERRY,LILAC,GOLD)[j],(x-199,y-199,398,398),
                    j*math.pi/2+t*.19,j*math.pi/2+1.49+t*.19,5)
    for j in range(72):
        a = j*2.4+t*.12
        r = 183*math.sqrt(j/72)
        pg.draw.rect(s,(69,65,138),(x+r*math.cos(a),y+r*math.sin(a),4,4))
    carp(s,x-19,y-83+12*math.sin(2*t),t,3.65,False,1,-12)
    carp(s,x+19,y+89-10*math.sin(2*t),t+.5,3.65,True,-1,-12)
    heart(s,x-3,y+1,6+math.sin(4*t),BERRY)
    for i in range(12):
        a=i*math.pi/6+t*.14
        spark(s,x+247*math.cos(a),y+247*math.sin(a),6+4*math.sin(t*3+i),GOLD if i%3 else ICE)
    title(s,"WORLD.",90,149,12,GOLD)
    title(s,"SEARCH",90,253,13,AQUA)
    title(s,"(YOU);",80,365,12,ROSE)
    if effects:
        sky.finish(s)
    heart(s,99,70,4,BERRY)
    label(s,"MILI   /   MILLENNIUM MOTHER",130,57,22,ICE,False)
    label(s,"SEM ÁUDIO" if silent else "PIXEL EDITION",1107,68,19,LILAC)
    button(s,PLAY,PLAY.collidepoint(mouse),True)
    button(s,FINALE,FINALE.collidepoint(mouse),False)
    pg.draw.line(s,(78,63,131),(88,610),(1192,610))
    label(s,"ESPAÇO  tocar / pausar     ← →  5s     F  tela cheia     C  efeitos",88,640,19,MUTED,False)
    label(s,stamp(length),1153,651,22,ICE)


def draw(s: pg.Surface, sky: Sky, music: Soundtrack, t: float,
         effects: bool = True, paused: bool = False) -> None:
    cue,q,idx = scene_at(t)
    level,bands = music.values(t)
    sky.paint(s,t,level)
    s.set_clip((0,74,1280,474))
    variants.world(s,cue.scene,t,level)
    if cue.scene in ("table","eggplant","cat","human","steak","dog","tomato"):
        portal(s,640,309,199,t,(BERRY,AQUA,GOLD,LILAC)[idx%4])
    if cue.scene=="radar" and t>130:
        variants.echo(s,t,q,level,bands)
    elif cue.scene=="hunt":
        variants.kaleidoscope(s,t,q,level)
    elif cue.scene=="flower" and t>230:
        variants.garden(s,t,q,level)
    elif cue.scene=="human" and t>240:
        variants.reunion(s,t,q,level)
    else:
        perform(s,cue.scene,t,q,level)
    eq(s,bands,t)
    s.set_clip(None)
    if effects:
        sky.finish(s)
    heart(s,87,43,4,BERRY)
    label(s,"Mili  /  world.search(you);",118,28,23,ICE,False)
    label(s,f"0x{idx+1:02X}",875,44,19,LILAC)
    label(s,"PAUSA" if paused else "PREVIEW" if music.track is None else "PLAY",992,44,19,GOLD if paused else MINT)
    label(s,stamp(t)+" / "+stamp(music.length),1130,44,20,ICE)
    pg.draw.line(s,(66,52,107),(75,71),(1205,71))
    pg.draw.line(s,(66,52,107),(75,551),(1205,551))
    # Only the current command is displayed. No lyrics or subtitles.
    text = cue.command.rstrip(";")+";"
    x = 640-font(33).size("> "+text)[0]//2
    count = min(len(text), 1+int((t-cue.at)*48))
    label(s,">",x,584,33,BERRY,False)
    xx = x+font(33).size("> ")[0]
    for i,c in enumerate(text[:count]):
        ink = GOLD if c in "();?=" else ROSE if c=="." else MINT
        label(s,c,xx,584,33,ink,False)
        xx += font(33).size(c)[0]
    if int(t*2)%2 == 0:
        pg.draw.rect(s,AQUA,(xx+3,612,16,4))
    xx = TIMELINE.left
    head = xx+int(TIMELINE.width*min(1.,t/music.length))
    pg.draw.rect(s,(69,60,121),(xx,661,TIMELINE.width,6))
    pg.draw.rect(s,AQUA,(xx,661,head-xx,6))
    for at in CUTS:
        if at < music.length:
            mark = xx+int(TIMELINE.width*at/music.length)
            pg.draw.rect(s,ROSE if at==261.24 else LILAC,(mark,658,3,12))
    pg.draw.rect(s,ICE,(head-5,655,11,18))
