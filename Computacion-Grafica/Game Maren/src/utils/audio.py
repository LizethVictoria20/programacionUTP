"""Audio 100 % procedural: efectos y música sintetizados al arrancar (sin archivos externos)."""
import array
import math
import random
import pygame

RATE = 22050


def synth(freq, dur, vol=0.3, wave="square", slide=0.0, noise=0.0, decay=2.0):
    n = int(RATE * dur)
    out, ph = [], 0.0
    for i in range(n):
        t = i / n
        ph += freq * (1 + slide * t) / RATE
        x = ph % 1.0
        if wave == "square":
            v = 1.0 if x < 0.5 else -1.0
        elif wave == "tri":
            v = 4 * abs(x - 0.5) - 1
        elif wave == "saw":
            v = 2 * x - 1
        else:
            v = math.sin(2 * math.pi * x)
        if noise:
            v = v * (1 - noise) + (random.random() * 2 - 1) * noise
        env = (1 - t) ** decay * min(1.0, i / 60)
        out.append(int(32767 * vol * v * env))
    return out


class Audio:
    def __init__(self):
        self.ok = False
        self.muted = False
        self.sounds = {}
        self.music = {}
        self.current = None
        self.ch = 1
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(RATE, -16, 1, 512)
            self.ch = pygame.mixer.get_init()[2]
            self.ok = True
            self._build_sfx()
        except Exception:
            self.ok = False

    def _snd(self, samples):
        buf = array.array("h", samples)
        if self.ch == 2:
            st = array.array("h")
            for v in buf:
                st.append(v)
                st.append(v)
            buf = st
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _build_sfx(self):
        s = self.sounds
        s["jump"] = self._snd(synth(300, 0.14, 0.18, "square", slide=1.2))
        s["dash"] = self._snd(synth(180, 0.16, 0.2, "saw", slide=-0.5, noise=0.5))
        s["slash"] = self._snd(synth(500, 0.12, 0.18, "saw", slide=-0.7, noise=0.4))
        s["hit"] = self._snd(synth(150, 0.12, 0.3, "square", slide=-0.4, noise=0.4))
        s["hurt"] = self._snd(synth(220, 0.3, 0.3, "saw", slide=-0.8, noise=0.3))
        s["pickup"] = self._snd(synth(660, 0.12, 0.2, "sine", slide=1.0))
        s["throw"] = self._snd(synth(700, 0.14, 0.15, "tri", slide=-0.6))
        s["heal"] = self._snd(synth(400, 0.35, 0.22, "sine", slide=1.5, decay=1.0))
        s["boss"] = self._snd(synth(70, 0.6, 0.4, "saw", slide=-0.3, noise=0.3, decay=1.0))
        s["exit"] = self._snd(synth(300, 0.5, 0.25, "tri", slide=2.0, decay=1.0))
        s["click"] = self._snd(synth(520, 0.05, 0.15, "square"))
        s["die"] = self._snd(synth(260, 0.7, 0.3, "saw", slide=-0.9, decay=1.0))

    def _build_music(self, name):
        if name == "calma":
            notes = [220, 262, 330, 262, 196, 247, 294, 247, 175, 220, 262, 220, 196, 247, 330, 294]
            dur, wave, vol = 0.30, "tri", 0.16
        elif name == "bosque":
            notes = [196, 233, 294, 233, 175, 220, 262, 220, 147, 185, 220, 185, 165, 196, 247, 196]
            dur, wave, vol = 0.28, "tri", 0.16
        else:  # jefe
            notes = [110, 110, 131, 110, 147, 110, 131, 123, 110, 110, 165, 147, 131, 123, 98, 123]
            dur, wave, vol = 0.17, "saw", 0.12
        out = []
        for f in notes:
            out += synth(f, dur, vol, wave, decay=1.2)
        drone = synth(55 if name != "jefe" else 41, dur * len(notes), 0.07, "sine", decay=0.0)
        mixed = [max(-32000, min(32000, a + b)) for a, b in zip(out, drone)]
        return self._snd(mixed)

    def play(self, name):
        if self.ok and not self.muted and name in self.sounds:
            self.sounds[name].play()

    def play_music(self, name):
        if not self.ok or self.current == name:
            return
        if self.current in self.music:
            self.music[self.current].stop()
        if name not in self.music:
            self.music[name] = self._build_music(name)
        self.current = name
        self.music[name].set_volume(0.0 if self.muted else 0.5)
        self.music[name].play(loops=-1)

    def toggle_mute(self):
        self.muted = not self.muted
        if self.ok and self.current in self.music:
            self.music[self.current].set_volume(0.0 if self.muted else 0.5)
