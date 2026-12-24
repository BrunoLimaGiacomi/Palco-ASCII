"""Score and sample-based audio transport for world.search(you);."""
from __future__ import annotations

import csv
import math
import os
import time
from bisect import bisect_right
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pygame as pg

RATE = 44100
STEP = RATE // 25
TRACKS = {'palette': ('Palette of Passion', 230.677), 'dilemma': ('DiLeMMa', 266.924), 'resist': ('RESIST-IST', 192.387), 'dizzy': ('Dizzy Giddy', 187.14)}
KEY = os.environ.get("QUARTET_TRACK", "dilemma")
TITLE, SECONDS = TRACKS[KEY]


@dataclass(frozen=True)
class Cue:
    at: float
    scene: str
    command: str


def _load() -> tuple[Cue, ...]:
    with Path(__file__).with_name(KEY+".tsv").open(encoding="utf-8-sig") as stream:
        data = tuple(Cue(float(t), *rest) for t, *rest in csv.reader(stream, delimiter="\t"))
    if not data or data[0].at != 0 or any(a.at >= b.at for a, b in zip(data, data[1:])):
        raise ValueError("A sequência de cenas está fora de ordem.")
    return data


CUES = _load()
TIMES = [cue.at for cue in CUES]
CUTS = [cue.at for i, cue in enumerate(CUES) if not i or cue.scene != CUES[i-1].scene]


def scene_at(t: float) -> tuple[Cue, float, int]:
    t = max(0., t)
    cue = CUES[bisect_right(TIMES, t)-1]
    i = bisect_right(CUTS, t)-1
    end = CUTS[i+1] if i+1 < len(CUTS) else SECONDS
    return cue, min(1., (t-CUTS[i])/(end-CUTS[i])), i


def _spectrum(track: pg.mixer.Sound) -> np.ndarray:
    """Analyse stereo samples in small batches. Column zero holds the RMS envelope."""
    pcm = pg.sndarray.samples(track)
    n = len(pcm)//STEP
    if not n:
        raise ValueError("Áudio muito curto.")
    data = np.zeros((n, 25), np.float32)
    window = np.hanning(STEP).astype(np.float32)
    edges = np.round(np.geomspace(1, 641, 25)).astype(int)
    edges = np.maximum.accumulate(edges-np.arange(25)) + np.arange(25)
    for i in range(0, n, 96):
        block = pcm[i*STEP:min(i+96, n)*STEP].astype(np.float32).reshape(-1, STEP, 2)
        band = data[i:i+len(block)]
        band[:, 0] = np.sqrt((block**2).mean(axis=(1, 2)))
        freq = np.abs(np.fft.rfft(block.mean(axis=2)*window, axis=1))
        for j, (a, b) in enumerate(zip(edges, edges[1:])):
            band[:, j+1] = np.sqrt(freq[:, a:b].mean(axis=1))
    data /= np.maximum(1., np.percentile(data, 98, axis=0))
    data[1:] = data[1:]*.68 + data[:-1]*.32
    return np.clip(data, 0., 1.)


class Soundtrack:
    def __init__(self, file: Path | None) -> None:
        self.length = SECONDS
        self.track: pg.mixer.Sound | None = None
        self.bands: np.ndarray | None = None
        self._base = self._clock = 0.
        self.paused = True
        if file is not None:
            if not file.is_file():
                raise FileNotFoundError(f"Arquivo não encontrado: {file}")
            pg.mixer.init(RATE, -16, 2, 512, allowedchanges=0)
            self.track = pg.mixer.Sound(str(file))
            self.length = self.track.get_length()
            self.bands = _spectrum(self.track)

    def values(self, t: float) -> tuple[float, list[float]]:
        if self.bands is None:
            beat = .22+.66*math.cos((t-.24)*math.pi/.42857)**8
            return beat, [.1+beat*abs(math.sin(k*.65+t*3)) for k in range(24)]
        position = min(max(0., t*25), len(self.bands)-1)
        idx = int(position)
        a = self.bands[idx]
        b = self.bands[min(idx+1, len(self.bands)-1)]
        row = a+(b-a)*(position-idx)
        return float(row[0]), row[1:].tolist()

    def position(self) -> float:
        return self._base if self.paused else self._base+(time.perf_counter()-self._clock)

    def go(self, seconds: float, pause: bool = False) -> None:
        self._base = max(0., min(seconds, self.length))
        self.paused = pause
        if self.track:
            channel = pg.mixer.Channel(0)
            channel.stop()
            if not pause and self._base < self.length:
                sample = int(self._base*RATE)
                # Decode only once. Each stereo frame is two signed 16-bit samples.
                data = memoryview(self.track).cast("B")[sample*4:]
                channel.play(self.track if sample == 0 else pg.mixer.Sound(buffer=data))
        self._clock = time.perf_counter()

    def toggle(self) -> None:
        self.go(self.position(), not self.paused)
