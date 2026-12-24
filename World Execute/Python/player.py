"""Window, keyboard and mouse controls for the ASCII music video."""
import argparse
from math import isfinite, sin
import os
from pathlib import Path
import sys
import time

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame as pg

from cosmos import planet
from painter import Painter, SIZE, MINT, PINK, CYAN, WHITE, DIM, GOLD, RED, font
from playback import DURATION, Transport, locate
import scenes

PLAY = pg.Rect(88, 478, 236, 62)
JUMP = pg.Rect(344, 478, 232, 62)
BAR = pg.Rect(58, 663, 1164, 30)
INK = (4, 10, 24)


def timestamp(t: float) -> str:
    return f"{int(t)//60:02}:{int(t)%60:02}"


def logo(p: Painter, x: int, y: int) -> None:
    for i,c in enumerate((CYAN,MINT,PINK)):
        dx = x+i*11
        pg.draw.polygon(p.screen,c,[(dx,y+10),(dx+8,y-10),(dx+15,y-10),(dx+7,y+10)])


def home(p: Painter, t: float, silent: bool, mouse: tuple[int,int], crt: bool,
         replay: bool = False, duration: float = DURATION) -> None:
    p.sky(t)
    planet(p,921,334,190,t,.5+.5*sin(t*3))
    p.finish(crt,0,t)
    logo(p,88,66)
    p.text("MILI   /   MIRACLE MILK",145,54,21,WHITE,False)
    p.text("PREVIEW  /  SEM ÁUDIO" if silent else "ÁUDIO  /  ONLINE",1040,55,18,DIM,False)
    p.line((32,57,80),(88,100),(1192,100))
    p.text("01    /    SIMULAÇÃO ASCII",90,178,19,CYAN,False)
    p.text("world.",82,205,107,WHITE,False,"title")
    p.text("execute",85,312,83,WHITE,False,"title")
    x = 85 + font(83,"title").size("execute")[0]
    p.text("(me)",x,312,83,PINK,False,"title")
    p.text(";",x+font(83,"title").size("(me)")[0],312,83,MINT,False,"title")
    p.text("> world.activateSimulation()",90,418,21,MINT,False)
    pg.draw.rect(p.screen,WHITE if PLAY.collidepoint(mouse) else MINT, PLAY, border_radius=5)
    pg.draw.polygon(p.screen,INK,[(114,498),(114,520),(132,509)])
    p.text("REPETIR" if replay else "INICIAR",223,510,25,INK)
    pg.draw.rect(p.screen,PINK if JUMP.collidepoint(mouse) else (108,130,166),JUMP,2,border_radius=5)
    p.text("IR PARA  01:53",JUMP.centerx,510,22,WHITE)
    p.line((32,57,80),(88,616),(1192,616))
    p.text("ESPAÇO  tocar / pausar     ← →  5s     F  tela cheia     C  CRT",88,643,18,DIM,False)
    p.text(timestamp(duration),1136,643,18,WHITE,False)


def frame(p: Painter, t: float, level: float, length: float = DURATION, crt: bool = True,
          paused: bool = False, silent: bool = False, offset: float = 0.) -> None:
    song_time = max(0., t-offset)
    cue, age, progress = locate(song_time)
    glitch = scenes.draw(p,cue,song_time,age,progress,level)
    p.finish(crt,glitch if crt else 0.,song_time)
    # Keep UI and lyrics crisp above the CRT post-processing.
    logo(p,59,42)
    p.text("Mili  /  world.execute(me);",114,30,21,WHITE,False)
    status = "PAUSA" if paused else "SEM ÁUDIO" if silent else "PLAY"
    p.text(status,936,42,17,GOLD if paused else MINT)
    for i in range(18):
        h = 3+level*(7+6*sin(t*12+i*.7))
        p.line(PINK if i>11 else CYAN,(1008+4*i,42-h),(1008+4*i,42+h),2)
    p.text(timestamp(t)+" / "+timestamp(length),1154,42,18,WHITE)
    p.line((28,47,74),(58,71),(1222,71))
    ink = RED if cue.key in {"fault","execute","final"} else MINT
    p.text("> "+cue.command,640,574,21,ink)
    p.text(cue.lyric,640,621,35,WHITE,face="body")
    pg.draw.rect(p.screen,(35,52,80),(58,676,1164,4))
    head = 58+int(1164*min(1.,t/length))
    p.line(CYAN,(58,677),(head,677),4)
    for marker in (16.04,29.28,58.65,73.53,105.22,113,147.52,176.96,205.56):
        if marker < length:
            x = 58+int(1164*marker/length)
            p.line(PINK if marker==113 else DIM,(x,673),(x,682),2)
    p.dot(WHITE,head,677,6)
    if paused:
        pg.draw.rect(p.screen,INK,(434,278,412,66),border_radius=7)
        p.text("PAUSA   /   ESPAÇO PARA VOLTAR",640,311,21,WHITE)


def fit(window: pg.Surface) -> pg.Rect:
    return pg.Rect((0,0),SIZE).fit(window.get_rect())


def pointer(window: pg.Surface, pos: tuple[int,int]) -> tuple[int,int]:
    box = fit(window)
    return ((pos[0]-box.x)*1280//max(1,box.w),(pos[1]-box.y)*720//max(1,box.h))


def run(audio: Transport, start: float | None, crt: bool, offset: float) -> None:
    pg.display.init()
    pg.display.set_caption("Mili  /  world.execute(me);")
    sw,sh = pg.display.get_desktop_sizes()[0]
    width = min(1280, int(sw*.9), int(sh*1.45))
    windowed = (width, width*9//16)
    window = pg.display.set_mode(windowed,pg.RESIZABLE)
    p = Painter(pg.Surface(SIZE))
    fps = pg.time.Clock()
    menu = start is None
    replay = fullscreen = False
    silent = audio.sound is None
    if not menu:
        audio.seek(start)
    while True:
        for e in pg.event.get():
            if e.type == pg.QUIT:
                return
            key = e.key if e.type == pg.KEYDOWN else None
            click = e.type == pg.MOUSEBUTTONDOWN and e.button == 1
            pos = pointer(window,e.pos) if click else (-1,-1)
            if key == pg.K_ESCAPE:
                return
            if key == pg.K_f:
                fullscreen = not fullscreen
                if fullscreen:
                    windowed = window.get_size()
                window = pg.display.set_mode((0,0) if fullscreen else windowed,
                                             pg.FULLSCREEN if fullscreen else pg.RESIZABLE)
            elif key == pg.K_c:
                crt = not crt
            elif menu:
                jump = JUMP.collidepoint(pos) or key == pg.K_j
                if key in (pg.K_SPACE,pg.K_RETURN) or PLAY.collidepoint(pos) or jump:
                    audio.seek(113 if jump and audio.duration > 113 else 0)
                    menu = False
            elif BAR.collidepoint(pos):
                audio.seek(audio.duration*(pos[0]-BAR.left)/BAR.width,audio.paused)
            elif key == pg.K_SPACE or click:
                audio.toggle()
            elif key in (pg.K_LEFT,pg.K_RIGHT,pg.K_HOME,pg.K_j):
                target = {pg.K_LEFT:audio.position()-5,pg.K_RIGHT:audio.position()+5,
                          pg.K_HOME:0,pg.K_j:113}[key]
                audio.seek(target,audio.paused)
        now = audio.position()
        if not menu and now >= audio.duration:
            audio.seek(audio.duration,True)
            menu = replay = True
        if menu:
            home(p,time.perf_counter()%10000,silent,pointer(window,pg.mouse.get_pos()),crt,replay,audio.duration)
        else:
            frame(p,now,audio.level(now),audio.duration,crt,audio.paused,silent,offset)
        box = fit(window)
        window.fill((0,0,0))
        image = p.screen if box.size == SIZE else pg.transform.smoothscale(p.screen,box.size)
        window.blit(image,box)
        pg.display.flip()
        fps.tick(30 if menu or audio.paused else 60)


def main() -> int:
    parser = argparse.ArgumentParser(description="Mili / world.execute(me);")
    parser.add_argument("audio",type=Path,nargs="?")
    parser.add_argument("--preview",action="store_true",help="Rodar sem áudio")
    parser.add_argument("--from",dest="start",type=float,help="Iniciar neste segundo")
    parser.add_argument("--offset",type=float,default=0.,help="Atraso visual em segundos")
    parser.add_argument("--no-crt",action="store_true")
    parser.add_argument("--frame", type=Path, metavar="PNG",
                        help="Salvar um quadro de --from e sair")
    args = parser.parse_args()
    if args.frame and (args.frame.suffix.lower() != ".png" or args.frame.exists()):
        parser.error("Escolha um novo nome de arquivo .png.")
    if args.frame:
        os.environ["SDL_AUDIODRIVER"] = "dummy"
    root = Path(sys.executable if getattr(sys,"frozen",False) else __file__).resolve().parent
    path = args.audio or next((f for f in (root/"ghost.mp3",Path.cwd()/"ghost.mp3") if f.is_file()),None)
    if not isfinite(args.offset) or abs(args.offset)>60:
        parser.error("O ajuste deve estar entre -60 e 60 segundos.")
    try:
        pg.font.init()
        transport = Transport(None if args.preview else path)
        if args.start is not None and not 0 <= args.start < transport.duration:
            parser.error("Tempo inicial fora da faixa.")
        if args.frame:
            p = Painter(pg.Surface(SIZE))
            moment = args.start or 0.
            frame(p,moment,transport.level(moment),transport.duration,not args.no_crt,
                  silent=transport.sound is None,offset=args.offset)
            pg.image.save(p.screen,str(args.frame))
        else:
            run(transport,args.start,not args.no_crt,args.offset)
        return 0
    except (pg.error,OSError,ValueError) as exc:
        message = f"{exc}\nUse --preview para assistir sem áudio."
        if sys.stderr is not None:
            sys.stderr.write(message+"\n")
        elif sys.platform == "win32":
            import ctypes
            ctypes.windll.user32.MessageBoxW(None,message,"world.execute(me)",16)
        return 1
    finally:
        pg.quit()


if __name__ == "__main__":
    raise SystemExit(main())
