"""Smoke tests with no display, speakers or distributed audio required."""
import os
from pathlib import Path
import unittest
from unittest.mock import patch

os.environ.update(SDL_AUDIODRIVER="dummy", SDL_VIDEODRIVER="dummy", PYGAME_HIDE_SUPPORT_PROMPT="1")
import pygame as pg

from player import play
from soundtrack import CUES, CUTS, SECONDS, Soundtrack, scene_at
from screen import SIZE, Sky, cover, draw


class PlayerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pg.font.init()

    @classmethod
    def tearDownClass(cls) -> None:
        pg.quit()

    def test_score(self) -> None:
        self.assertEqual(len(CUES), 76)
        for cue in CUES:
            self.assertEqual(scene_at(cue.at)[0], cue)
        self.assertIn(261.24, CUTS)
        self.assertLess(CUES[-1].at, SECONDS)

    def test_render(self) -> None:
        s, sky, music = pg.Surface(SIZE), Sky(), Soundtrack(None)
        cover(s, sky, 4, True, (0, 0), True)
        for cue in CUES:
            draw(s, sky, music, cue.at)
            self.assertEqual(s.get_clip(), s.get_rect())
        draw(s, sky, music, 85, False, True)
        first = pg.image.tobytes(s, "RGB")
        draw(s, sky, music, 280)
        self.assertNotEqual(first, pg.image.tobytes(s, "RGB"))
        draw(s, sky, music, 85, False, True)
        self.assertEqual(first, pg.image.tobytes(s, "RGB"))

    def test_controls(self) -> None:
        keys = (pg.K_j, pg.K_SPACE, pg.K_LEFT, pg.K_RIGHT, pg.K_UP, pg.K_ESCAPE)
        music = Soundtrack(None)
        events = [[pg.event.Event(pg.KEYDOWN, key=k)] for k in keys]
        with patch("pygame.event.get", side_effect=[[], *events]):
            play(music, None, True)
        self.assertTrue(music.paused)
        self.assertEqual(music.position(), 275.87)

    @unittest.skipUnless(Path("worldsearch.mp3").is_file(), "Local MP3 required")
    def test_audio(self) -> None:
        music = Soundtrack(Path("worldsearch.mp3"))
        self.assertAlmostEqual(music.length, SECONDS, delta=0.1)
        self.assertEqual(len(music.values(70)[1]), 24)
        self.assertGreater(music.values(85)[0], music.values(293)[0])
        music.go(261.24)
        self.assertTrue(pg.mixer.Channel(0).get_busy())
        music.toggle()
        self.assertFalse(pg.mixer.Channel(0).get_busy())
        music.go(84, True)
        self.assertEqual(music.position(), 84)
        music.toggle()
        self.assertTrue(pg.mixer.Channel(0).get_busy())
        music.toggle()
