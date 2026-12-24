"""A glyph atlas for the optional live phosphor rendering mode."""
from functools import lru_cache

import numpy as np
import pygame as pg

from light import font


@lru_cache(maxsize=1)
def _atlas()->np.ndarray:
    tiles=[]
    for char in "  .:!i+oxX%#@WM&":
        tile=pg.Surface((8,13))
        ink=font(14).render(char,True,"white")
        tile.blit(ink,ink.get_rect(center=(4,6)))
        tiles.append(pg.surfarray.array3d(tile)[:,:,0])
    return np.array(tiles,dtype=np.uint16)


def compose(picture:pg.Surface)->pg.Surface:
    samples=pg.surfarray.array3d(pg.transform.smoothscale(picture,(148,36)))
    intensity=samples.max(2)
    mask=_atlas()[intensity//16]
    result=pg.Surface((1184,468))
    pixels=pg.surfarray.pixels3d(result)
    for channel in range(3):
        shade=samples[:,:,channel].astype(np.uint32)
        lit=(shade[:,:,None,None]*(mask+52))>>8
        pixels[:,:,channel]=np.minimum(lit,255).transpose(0,2,1,3).reshape(1184,468)
    del pixels
    return result