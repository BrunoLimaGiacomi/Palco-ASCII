"""Sample-aligned transport and a 50 Hz envelope for local audio."""
from bisect import bisect_right
from dataclasses import dataclass
from pathlib import Path
import json
import time

import numpy as np
import pygame as pg

DURATION = 212.375
SAMPLE_RATE = 44100
BLOCK = SAMPLE_RATE // 50


@dataclass(frozen=True)
class Cue:
    at: float
    lyric: str
    command: str
    key: str


SCORE = [Cue(*row) for row in json.loads(Path(__file__).with_name("score.json").read_text("utf-8"))]
TIMES = [cue.at for cue in SCORE]


def locate(t: float) -> tuple[Cue, float, float]:
    """Adjacent lyric cues can share one uninterrupted animation."""
    i = max(0, bisect_right(TIMES, t)-1)
    left = right = i
    while left and SCORE[left-1].key == SCORE[i].key:
        left -= 1
    while right+1 < len(SCORE) and SCORE[right+1].key == SCORE[i].key:
        right += 1
    end = TIMES[right+1] if right+1 < len(SCORE) else DURATION
    age = max(0., t-TIMES[left])
    return SCORE[i], age, min(1., age/(end-TIMES[left]))


def envelope(sound: pg.mixer.Sound) -> np.ndarray:
    stereo = pg.sndarray.samples(sound)
    frames = len(stereo)//BLOCK
    result = np.zeros(frames+1, dtype=np.float32)
    for start in range(0, frames, 250):
        end = min(start+250, frames)
        samples = stereo[start*BLOCK:end*BLOCK].astype(np.float32).reshape(end-start, -1)
        result[start:end] = np.sqrt((samples*samples).mean(axis=1))
    result /= max(float(np.percentile(result, 98)), 1.)
    return np.minimum(1., np.convolve(result, [.55, .3, .15])[:len(result)])


class Transport:
    def __init__(self, path: Path | None) -> None:
        self.sound = None
        self.duration = DURATION
        self.levels = None
        self.paused = True
        self.base = 0.
        self.anchor = 0.
        if path:
            if not path.is_file():
                raise FileNotFoundError(f"Audio file not found: {path}")
            pg.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=512, allowedchanges=0)
            self.sound = pg.mixer.Sound(str(path))
            self.duration = self.sound.get_length()
            if self.duration <= 0:
                raise ValueError("Empty audio file")
            self.levels = envelope(self.sound)

    def level(self, t: float) -> float:
        if self.levels is None:
            return .32+.68*np.cos((t-.27)*np.pi*130/60)**6
        return float(self.levels[min(len(self.levels)-1, max(0, int(t*50)))])

    def position(self) -> float:
        return self.base if self.paused else self.base + (time.perf_counter()-self.anchor)

    def seek(self, seconds: float, paused: bool = False) -> None:
        self.base = min(max(seconds, 0.), self.duration)
        self.paused = paused
        if self.sound:
            channel = pg.mixer.Channel(0)
            channel.stop()
            if not paused and self.base < self.duration:
                # Seek in decoded stereo PCM. MP3 headers and variable bitrate
                # cannot move the visual timeline relative to the selected sample.
                start = int(self.base*SAMPLE_RATE)
                tail = memoryview(self.sound).cast("B")[4*start:]
                channel.play(self.sound if start == 0 else pg.mixer.Sound(buffer=tail))
        self.anchor = time.perf_counter()

    def toggle(self) -> None:
        self.base = self.position()
        self.paused = not self.paused
        if self.sound:
            channel = pg.mixer.Channel(0)
            if self.paused:
                channel.pause()
            elif channel.get_busy():
                channel.unpause()
            else:
                self.seek(self.base)
                return
        self.anchor = time.perf_counter()
