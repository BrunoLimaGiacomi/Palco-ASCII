"""Quartet / Pixel Edition. Windows executable or Python 3.11+."""
import argparse
import os
from pathlib import Path
import sys
import time

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame as pg

from screen import SIZE, TIMELINE, PLAY, FINALE, Sky, draw, cover
from soundtrack import Soundtrack, CUTS, TITLE


def local_point(window: pg.Surface,pos: tuple[int,int]) -> tuple[int,int]:
    box = pg.Rect((0,0),SIZE).fit(window.get_rect())
    return ((pos[0]-box.x)*1280//max(1,box.w),(pos[1]-box.y)*720//max(1,box.h))


def play(track: Soundtrack, start: float | None, effects: bool, ascii_mode: bool = False) -> None:
    pg.display.init()
    pg.display.set_caption(TITLE+"  /  Pixel Edition")
    screen = pg.Surface(SIZE)
    sky = Sky()
    sw,sh = pg.display.get_desktop_sizes()[0]
    w = min(1280,int(sw*.92),int(sh*1.48))
    windowed = (w,w*9//16)
    window = pg.display.set_mode(windowed,pg.RESIZABLE)
    timer = pg.time.Clock()
    home = start is None
    fullscreen = False
    if start is not None:
        track.go(start)
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return
            key = event.key if event.type==pg.KEYDOWN else None
            click = event.type==pg.MOUSEBUTTONDOWN and event.button==1
            pt = local_point(window,event.pos) if click else (-1,-1)
            if key==pg.K_ESCAPE:
                return
            if key==pg.K_f:
                fullscreen = not fullscreen
                if fullscreen:
                    windowed = window.get_size()
                window = pg.display.set_mode((0,0) if fullscreen else windowed,
                                             pg.FULLSCREEN if fullscreen else pg.RESIZABLE)
            elif key==pg.K_a:
                ascii_mode=not ascii_mode
            elif key==pg.K_c:
                effects = not effects
            elif key==pg.K_j or (home and FINALE.collidepoint(pt)):
                track.go(CUTS[-2] if track.length>CUTS[-2] else 0)
                home = False
            elif home:
                if key in (pg.K_SPACE,pg.K_RETURN) or PLAY.collidepoint(pt):
                    track.go(0)
                    home = False
            elif TIMELINE.collidepoint(pt):
                track.go(track.length*(pt[0]-TIMELINE.x)/TIMELINE.w,track.paused)
            elif key==pg.K_SPACE or click:
                track.toggle()
            elif key in (pg.K_LEFT,pg.K_RIGHT,pg.K_HOME,pg.K_UP,pg.K_DOWN):
                pos = track.position()
                destinations = {
                    pg.K_LEFT:pos-5,pg.K_RIGHT:pos+5,pg.K_HOME:0,
                    pg.K_UP:next((k for k in CUTS if k>pos+.1),0),
                    pg.K_DOWN:next((k for k in reversed(CUTS) if k<pos-.5),0),
                }
                track.go(destinations[key],track.paused)
        t = track.position()
        if not home and t>=track.length:
            track.go(0,True)
            home = True
        if home:
            cover(screen,sky,time.perf_counter()%10000,track.track is None,
                  local_point(window,pg.mouse.get_pos()),effects,track.length)
        else:
            draw(screen,sky,track,t,effects,track.paused,ascii_mode)
        area = pg.Rect((0,0),SIZE).fit(window.get_rect())
        window.fill((0,0,0))
        if area.w and area.h:
            window.blit(screen if area.size==SIZE else pg.transform.smoothscale(screen,area.size),area)
        pg.display.flip()
        timer.tick(30 if home or track.paused else 60)


def main() -> int:
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("audio",type=Path,nargs="?")
    parser.add_argument("--from",type=float,dest="start")
    parser.add_argument("--frame",type=Path,metavar="PNG")
    parser.add_argument("--preview",action="store_true")
    parser.add_argument("--no-fx",action="store_true")
    parser.add_argument("--ascii",action="store_true")
    args = parser.parse_args()
    root = Path(sys.executable if getattr(sys,"frozen",False) else __file__).resolve().parent
    source = root/(TITLE+".mp3")
    if not source.exists() and not getattr(sys,"frozen",False):
        source=root/TITLE/source.name
    if args.frame:
        os.environ["SDL_AUDIODRIVER"] = "dummy"
    try:
        pg.font.init()
        audio = Soundtrack(None if args.preview else args.audio or (source if source.exists() else None))
        if args.start is not None and not 0<=args.start<audio.length:
            raise ValueError("Tempo fora da faixa.")
        if args.frame:
            if args.frame.suffix.lower()!=".png" or args.frame.exists():
                raise ValueError("Escolha um novo arquivo .png para a imagem.")
            s = pg.Surface(SIZE)
            if args.start is None:
                cover(s,Sky(),4,audio.track is None,(0,0),not args.no_fx,audio.length)
            else:
                draw(s,Sky(),audio,args.start,not args.no_fx,False,args.ascii)
            pg.image.save(s,str(args.frame))
        else:
            play(audio,args.start,not args.no_fx,args.ascii)
        return 0
    except (pg.error,ValueError,OSError) as error:
        message = f"{error}\nUse --preview para executar sem som."
        if sys.stderr is not None:
            sys.stderr.write(message+"\n")
        elif sys.platform == "win32":
            import ctypes
            ctypes.windll.user32.MessageBoxW(None,message,TITLE,16)
        return 1
    finally:
        pg.quit()


if __name__ == "__main__":
    raise SystemExit(main())
