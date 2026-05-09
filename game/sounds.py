import pygame
import math

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False


class SoundManager:
    def __init__(self):
        self.enabled = False
        self.sounds = {}
        if HAS_NUMPY and pygame.mixer.get_init():
            self._generate_sounds()
            self.enabled = True

    def _make_beep(self, freq, duration_ms, vol=0.4, wave='sine', freq2=None):
        sr = 44100
        n = int(sr * duration_ms / 1000)
        t = math.pi * 2 * freq / sr
        samples = []
        for i in range(n):
            if freq2:
                f = freq + (freq2 - freq) * i / n
                v = math.sin(2 * math.pi * f * i / sr)
            elif wave == 'sine':
                v = math.sin(t * i)
            elif wave == 'square':
                v = 1.0 if math.sin(t * i) > 0 else -1.0
            else:
                v = math.sin(t * i)
            fade = min(1.0, min(i / 200, (n - i) / 200))
            samples.append(int(v * fade * vol * 32767))
        arr = np.array([[s, s] for s in samples], dtype=np.int16)
        return pygame.sndarray.make_sound(arr)

    def _generate_sounds(self):
        try:
            self.sounds['jump'] = self._make_beep(300, 120, 0.35, freq2=600)
            self.sounds['coin'] = self._make_beep(880, 90, 0.4, 'sine')
            self.sounds['stomp'] = self._make_beep(120, 130, 0.5, 'square')
            self.sounds['death'] = self._make_beep(220, 450, 0.4, 'square')
            self.sounds['powerup'] = self._make_beep(500, 350, 0.45, freq2=1000)
            self.sounds['level_complete'] = self._make_beep(660, 600, 0.45, freq2=880)
            self.sounds['fireball'] = self._make_beep(280, 110, 0.3, 'square')
            self.sounds['star'] = self._make_beep(700, 200, 0.35, freq2=1400)
        except Exception:
            self.enabled = False

    def play(self, name):
        if self.enabled and name in self.sounds:
            try:
                self.sounds[name].play()
            except Exception:
                pass
