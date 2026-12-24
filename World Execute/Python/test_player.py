"""Offline playback and drawing tests. No speakers, window or MP3 required."""
import os
os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
                  PYGAME_HIDE_SUPPORT_PROMPT="1")

import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pygame as pg

from painter import Painter, SIZE, font, stamp
from playback import DURATION, SAMPLE_RATE, TIMES, Transport, locate
from player import frame, home, run


class TestPlayer(unittest.TestCase):
    def setUp(self) -> None:
        pg.font.init()
        self.stage = Painter(pg.Surface(SIZE))

    def tearDown(self) -> None:
        stamp.cache_clear()
        font.cache_clear()
        pg.quit()

    def test_timeline(self) -> None:
        self.assertEqual(len(TIMES),89)
        self.assertEqual(TIMES,sorted(set(TIMES)))
        self.assertEqual(locate(113)[0].key,"break")
        self.assertEqual(locate(113)[0].command,'"sensation": "vibration"')
        self.assertEqual(locate(147.52)[0].key,"execute")
        for t in TIMES:
            cue,_,progress = locate(t)
            self.assertEqual(cue.at,t)
            self.assertTrue(0 <= progress <= 1)
            frame(self.stage,t,.75)
            self.assertEqual(self.stage.screen.get_clip(),self.stage.screen.get_rect())

    def test_seek_determinism(self) -> None:
        home(self.stage,1,True,(0,0),True)
        for t in (19.,37.,74.,81.,113.,119.,131.,147.7,206.):
            frame(self.stage,t,.78)
            image = pg.image.tobytes(self.stage.screen,"RGB")
            frame(self.stage,t+.23,.78)
            self.assertNotEqual(image,pg.image.tobytes(self.stage.screen,"RGB"))
            frame(self.stage,t,.78)
            self.assertEqual(image,pg.image.tobytes(self.stage.screen,"RGB"))

    def test_transport(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            track = Path(directory)/"signal.wav"
            samples = np.zeros((SAMPLE_RATE*2,2),dtype=np.int16)
            samples[SAMPLE_RATE:] = 500
            with wave.open(str(track),"wb") as f:
                f.setparams((2,2,SAMPLE_RATE,0,"NONE",""))
                f.writeframes(samples.tobytes())
            tr = Transport(track)
            self.assertEqual(tr.level(.25),0)
            self.assertGreater(tr.level(1.5),.9)
            tr.seek(.4)
            self.assertTrue(pg.mixer.Channel(0).get_busy())
            tr.toggle()
            self.assertTrue(tr.paused)
            tr.seek(1.2,paused=True)
            self.assertEqual(tr.position(),1.2)
            tr.toggle()
            self.assertTrue(pg.mixer.Channel(0).get_busy())
            tr.seek(3.)
            self.assertFalse(pg.mixer.Channel(0).get_busy())

    def test_window_events(self) -> None:
        tr = Transport(None)
        self.assertEqual(tr.duration,DURATION)
        events = [pg.event.Event(pg.KEYDOWN,key=k) for k in
                  (pg.K_j,pg.K_SPACE,pg.K_RIGHT,pg.K_c,pg.K_ESCAPE)]
        with patch("pygame.event.get", side_effect=[[],*[ [e] for e in events ]]):
            run(tr,None,True,0.)
        self.assertTrue(tr.paused)
        self.assertAlmostEqual(tr.position(),118.,delta=.5)


if __name__ == "__main__":
    unittest.main()
