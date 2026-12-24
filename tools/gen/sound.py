"""Original synthesised audio. No samples, no recordings, nothing taken from the film. numpy -> ffmpeg (vorbis)."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from core import RP, write_json

SR = 32000
rng = np.random.default_rng(1962)
T = lambda d: np.arange(int(d * SR)) / SR
TAU = 2 * np.pi


def env(t, a, d, curve=3.0):
    return np.clip(t / max(a, 1e-4), 0, 1) * np.exp(-np.clip(t - a, 0, None) * curve / d)


def filt(x, lo=0, hi=SR, soft=.25, wrap=False):
    n = len(x) if wrap else len(x) * 2
    f = np.fft.rfftfreq(n, 1 / SR) + 1e-6
    h = 1 / (1 + (f / hi) ** (2 / soft)) * (1 if lo <= 0 else 1 / (1 + (lo / f) ** (2 / soft)))
    return np.fft.irfft(np.fft.rfft(x, n) * h, n)[:len(x)]


noise = lambda n: rng.uniform(-1, 1, n)
saw = lambda ph: 2 * (ph / TAU % 1) - 1


def osc(freq, t, wave=np.sin):
    return wave(TAU * np.cumsum(np.broadcast_to(freq, t.shape)) / SR)


def verb(x, d=1.2, mix_=.3, bright=5000, wrap=False, pad=True):
    t = T(d)
    ir = filt(noise(len(t)), 120, bright) * np.exp(-t * 6 / d)
    ir /= np.sqrt((ir ** 2).sum()) + 1e-9
    if wrap:
        n = len(x)
        r = np.zeros(n)
        for i in range(0, len(ir), n):
            r[:len(ir[i:i + n])] += ir[i:i + n]
        return x + mix_ * np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(r), n)
    n = len(x) + (len(ir) if pad else 0)
    m = len(x) + len(ir)
    w = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[:n]
    w[:len(x)] += x / max(mix_, 1e-6)
    return w * mix_


def clang(t, f, partials=(1, 1.52, 2.31, 2.87, 3.93, 5.12), d=.6):
    return sum(np.sin(TAU * f * p * t + i) * np.exp(-t * (3 + i * 2.2) / d) / (1 + i * .5) for i, p in enumerate(partials))


def boom(t, f0=95, f1=32, d=.7):
    return np.sin(TAU * np.cumsum(f1 + (f0 - f1) * np.exp(-t * 18)) / SR) * env(t, .003, d, 4) + filt(noise(len(t)), 40, 700) * env(t, .002, d * .35, 5) * 1.2


def sfx():
    S = {}
    def add(name, x, peak=.9, fade=.03):
        x = np.asarray(x, float)
        n = int(fade * SR)
        x[-n:] *= np.linspace(1, 0, n)
        S[name] = np.tanh(x / (np.abs(x).max() + 1e-9) * 1.15) / np.tanh(1.15) * peak
    # --- Doom
    for i in range(3):
        t = T(.34)
        add(f"doom/step{i + 1}", clang(t, 310 + 45 * i, d=.09) * .5 + boom(t, 130, 60, .12) + filt(noise(len(t)), 2500, 7000) * env(t, .001, .05) * .5, .55)
    t = T(1.7)
    x = np.zeros(len(t))
    for i, at in enumerate((.0, .28, .52, .8, 1.1)):
        k = t >= at
        x[k] += clang(t[k] - at, 240 + 70 * i, d=.22) + filt(noise(k.sum()), 1200, 6000) * env(t[k] - at, .02, .1) * .8
    add("doom/don", verb(x, .9, .35))
    t = T(1.6)      # loopable emerald ray: throaty beating saws + air
    lp = lambda f: np.sin(TAU * np.round(f * 1.6) / 1.6 * t)
    x = sum(saw(TAU * np.round(f * 1.6) / 1.6 * t) for f in (82, 82.7, 123.5, 164.6)) * (.7 + .3 * lp(11)) + lp(660) * .5 + lp(990) * .3 * (.5 + .5 * lp(7))
    x = filt(x, 60, 1800, wrap=True) + filt(noise(len(t)), 2200, 7500, wrap=True) * .5
    S["doom/ray_loop"] = np.tanh(x / np.abs(x).max() * 1.4) * .62
    t = T(.55); add("doom/ray_start", verb(osc(120 + 900 * np.exp(-t * 7), t, saw) * env(t, .01, .3) + filt(noise(len(t)), 900, 7000) * env(t, .002, .18), .8, .3))
    t = T(.7); add("doom/repulse", verb(boom(t, 210, 45, .45) * 1.2 + osc(1500 * np.exp(-t * 9) + 90, t) * env(t, .002, .25) + clang(t, 520, d=.1) * .4, .7, .3))
    t = T(.6); add("doom/missile", filt(noise(len(t)), 500, 5200) * env(t, .03, .4, 3) + osc(300 + 700 * t, t, saw) * env(t, .01, .2) * .25 + clang(t, 400, d=.05) * .5, .6)
    t = T(1.0); add("doom/explode", verb(boom(t, 120, 30, .7) + filt(noise(len(t)), 80, 2600) * env(t, .002, .4) * 1.1, 1.0, .35, 3000))
    t = T(.9); add("doom/halt", verb(osc(90 + 60 * t, t, saw) * env(t, .12, .5) * .4 + clang(t, 610, d=.5) * .8 + boom(t, 100, 55, .3), 1.0, .4))
    t = T(1.4); add("doom/parry", verb(clang(t, 740, d=1.1) * 1.4 + boom(t, 180, 40, .6) + filt(noise(len(t)), 3000, 9000) * env(t, .001, .09), 1.6, .45, 7000))
    t = T(1.1); add("doom/ward", verb(sum(np.sin(TAU * f * t) for f in (220, 277, 330, 440)) * env(t, .25, .8) + filt(noise(len(t)), 1500, 6000) * env(t, .3, .4) * .5, 1.2, .45), .6)
    t = T(.5); add("doom/ward_hit", verb(clang(t, 880, (1, 1.5, 2.02, 2.99), .3) + filt(noise(len(t)), 2000, 8000) * env(t, .001, .07), .6, .4), .6)
    t = T(1.3); g = np.zeros(len(t))
    for _ in range(26):
        k = int(rng.uniform(0, .5) * SR); g[k:] += np.sin(TAU * rng.uniform(1800, 5200) * t[:len(t) - k]) * np.exp(-t[:len(t) - k] * 26)
    add("doom/ward_break", verb(g + boom(t, 160, 45, .5) * 2, 1.0, .35))
    t = T(1.9); up = np.clip(t / .7, 0, 1); hit = np.where(t > .7, 1., 0.); tt = np.clip(t - .7, 0, None)
    add("doom/unmake", verb((osc(55 + 200 * up ** 3, t, saw) * up ** 2 + filt(noise(len(t)), 200, 4200) * up ** 3) * (1 - hit) * .8 + hit * (np.sin(TAU * np.cumsum(36 + 170 * np.exp(-tt * 9)) / SR) * np.exp(-tt * 3.2) * 1.6 + osc(1400 * np.exp(-tt * 4), t) * np.exp(-tt * 6) * .5), 1.6, .45))
    t = T(.65); add("doom/blink", verb(osc(260 + 1500 * t ** 1.5, t) * env(t, .05, .3) + filt(noise(len(t)), 1200, 7500) * env(t, .1, .2) * .8 + boom(t, 90, 50, .2) * .6, .9, .4), .7)
    t = T(3.4); r = np.clip(t / 2.2, 0, 1)
    add("doom/raise", verb(filt(noise(len(t)), 25, 260) * r * 2.4 + osc(41, t, saw) * r * .5 + sum(np.sin(TAU * f * t) for f in (147, 175, 220)) * r ** 2 * .35 + np.where(t > 2.2, boom(np.clip(t - 2.2, 0, None), 110, 28, 1.2) * 2.4, 0), 1.8, .4, 3500))
    t = T(3.2); add("doom/incursion", verb(np.where(t < 1.5, (osc(40 + 90 * t ** 2, t, saw) + filt(noise(len(t)), 100, 5000)) * (t / 1.5) ** 3, 0) + np.where(t >= 1.5, boom(np.clip(t - 1.5, 0, None), 140, 24, 1.7) * 2.6, 0), 2.4, .5))
    t = T(1.6); x = filt(noise(len(t)), 150, 1500, wrap=True) * (1 + .2 * np.sin(TAU * 5 / 1.6 * t)) + np.sin(TAU * 90 * t) * .25; S["doom/fly_loop"] = x / np.abs(x).max() * .5
    t = T(.9); add("doom/land", verb(boom(t, 140, 35, .5) * 1.3 + clang(t, 210, d=.2) * .5, .8, .3))
    t = T(.8); add("doom/hurt", clang(t, 260, d=.25) + boom(t, 160, 70, .2), .6)
    # --- Haazareth: three registers of the same wordless choir so they read as one coven
    def choir(f, d, vowel=(600, 1050, 2450), a=.2, vib=5.2):
        t = T(d); x = sum(osc(f * k * (1 + .006 * np.sin(TAU * vib * t + k * 9)), t, saw) for k in (.997, 1, 1.004))
        return sum(filt(x, v * .86, v * 1.16) * g for v, g in zip(vowel, (1, .7, .35))) * env(t, a, d, 3.2)
    add("haaz/arrive", verb(choir(110, 2.8, a=.8) + choir(130.8, 2.8, a=.9) + choir(164.8, 2.8, a=1.0) + filt(noise(int(2.8 * SR)), 200, 1400) * env(T(2.8), 1, 1.6) * .3, 2.4, .5), .7)
    add("haaz/emerald", verb(choir(330, .9, (420, 900, 2300), .06) + osc(500 + 900 * T(.9), T(.9)) * env(T(.9), .02, .3) * .3, 1.2, .5), .7)
    add("haaz/amethyst", verb(choir(207, 1.1, (300, 800, 2100), .1) + clang(T(1.1), 415, (1, 2.01, 3.03, 4.2), .8) * .35, 1.4, .5), .7)
    add("haaz/heliodor", verb(choir(262, .9, (700, 1200, 2600), .04) + filt(noise(int(.9 * SR)), 700, 5000) * env(T(.9), .02, .35) * .7, 1.1, .45), .7)
    add("haaz/hurt", verb(choir(392, .4, (500, 1500, 2700), .02), .6, .3), .5)
    add("haaz/defeat", verb(choir(247, 1.8, (450, 1000, 2300), .05) * np.linspace(1, .5, int(1.8 * SR)) + choir(233, 1.8, (450, 1000, 2300), .3), 2.2, .5), .7)
    # --- Sentinel
    for i in range(2):
        t = T(1.1); add(f"sentinel/step{i + 1}", verb(boom(t, 85 - 8 * i, 26, .8) * 1.8 + clang(t, 118 + 12 * i, d=.28) * .6 + filt(noise(len(t)), 300, 2200) * env(t, .01, .18) * .4, .9, .28, 2500))
    t = T(.9); add("sentinel/servo", filt(osc(140 + 90 * np.sin(np.pi * t / .9), t, saw) + osc(283 + 180 * np.sin(np.pi * t / .9), t, saw) * .5, 100, 1500) * np.sin(np.pi * t / .9), .4)
    t = T(1.15); add("sentinel/charge", osc(110 + 780 * (t / 1.15) ** 2, t, saw) * (t / 1.15) ** 1.5 * .5 + osc(220 + 1560 * (t / 1.15) ** 2, t) * (t / 1.15) ** 2, .7)
    t = T(1.2); add("sentinel/blast", verb(boom(t, 260, 34, .8) * 1.3 + osc(1900 * np.exp(-t * 6) + 60, t, saw) * env(t, .002, .4) * .6 + filt(noise(len(t)), 300, 4500) * env(t, .002, .3), 1.1, .35))
    t = T(1.4); add("sentinel/stomp", verb(boom(t, 75, 22, 1.2) * 2 + filt(noise(len(t)), 40, 900) * env(t, .003, .9) * 1.2 + clang(t, 95, d=.4) * .5, 1.4, .35, 2200))
    t = T(1.9); add("sentinel/wake", verb(filt(osc(48 + 40 * t, t, saw), 40, 900) * env(t, .5, 1.6, 2) + np.where(t > .9, clang(np.clip(t - .9, 0, None), 440, (1, 1.5, 2), 1.) * .7, 0) + clang(t, 130, d=.3) * .6, 1.4, .35))
    t = T(.6); add("sentinel/hurt", clang(t, 145, d=.35) + clang(t, 410, d=.12) * .5 + boom(t, 120, 60, .15) * .5, .65)
    t = T(4.2); x = osc(180 * np.exp(-t * .8) + 26, t, saw) * np.exp(-t * .7) * .5
    for at in (0, .5, 1.1, 1.6, 2.2, 3.55):
        k = t >= at; x[k] += boom(t[k] - at, 120, 24, .8) * (2.6 if at > 3 else 1) + clang(t[k] - at, rng.uniform(90, 260), d=.35) * .7
    add("sentinel/destroy", verb(x, 1.6, .35, 3000))
    # --- heroes
    t = T(2.2); cr = filt(noise(len(t)), 700, 9000) * (np.abs(filt(noise(len(t)), 0, 38)) * 14) * env(t, .001, .3, 3)
    add("hero/thunder", verb(cr * 2.2 + boom(t, 90, 26, 1.8) * 1.1 + filt(noise(len(t)), 30, 420) * env(t, .05, 1.5) * 1.3, 1.8, .35, 3500))
    t = T(1.2); add("hero/hammer", verb(clang(t, 520, (1, 1.34, 1.99, 2.71), .9) + boom(t, 170, 42, .5) * 1.2, 1.2, .35))
    t = T(.8); add("hero/optic", osc(240 + 260 * np.exp(-t * 20), t, saw) * env(t, .01, .7, 1.6) * (.7 + .3 * np.sin(TAU * 41 * t)) + filt(noise(len(t)), 1500, 6000) * env(t, .01, .6, 2) * .35, .7)
    t = T(1.0); add("hero/fire", filt(noise(len(t)), 90, 2400) * env(t, .09, .7) * (1 + .5 * filt(noise(len(t)), 0, 24) * 8), .8)
    t = T(.9); add("hero/force", verb(sum(np.sin(TAU * f * (1 + .02 * np.sin(TAU * 6 * t)) * t) for f in (392, 523, 659)) * env(t, .06, .5) + boom(t, 140, 60, .3) * .8, 1.2, .45), .65)
    t = T(1.2); add("hero/magnet", verb(filt(osc(72 + 8 * np.sin(TAU * 9 * t), t, saw), 50, 700) * env(t, .15, .9) + clang(t, 330, d=.25) * .3 + clang(np.clip(t - .3, 0, None), 460, d=.2) * (t > .3) * .3, 1.0, .3), .75)
    t = T(.6); add("hero/card", osc(900 + 1700 * t, t) * env(t, .005, .16) * .6 + np.where(t > .12, boom(np.clip(t - .12, 0, None), 240, 60, .25), 0) + filt(noise(len(t)), 2500, 9000) * env(t, .001, .05), .65)
    t = T(.36); add("hero/whoosh", filt(noise(len(t)), 350, 2600) * np.sin(np.pi * t / .36) ** 2, .5)
    t = T(.42); add("hero/punch", boom(t, 190, 55, .25) * 1.3 + filt(noise(len(t)), 700, 3800) * env(t, .001, .05), .75)
    t = T(1.0); add("hero/shield", verb(clang(t, 660, (1, 1.62, 2.4, 3.1, 4.2), 1.0), .8, .3), .65)
    t = T(.7); add("hero/claw", filt(noise(len(t)), 2500, 9500) * (env(t, .01, .07) + np.where(t > .13, env(np.clip(t - .13, 0, None), .01, .07), 0)) + clang(t, 1250, d=.12) * .4, .55)
    t = T(2.6); add("hero/arrive", verb(filt(sum(osc(f, t, saw) for f in (146.8, 147.4, 220, 293.7, 440)), 80, 2600) * env(t, .06, 1.7, 2.6) + boom(t, 100, 30, .9) * 1.4, 1.8, .4), .75)
    t = T(.5); add("hero/hurt", boom(t, 170, 80, .16) + filt(noise(len(t)), 500, 2500) * env(t, .001, .06) * .6, .5)
    # --- interface
    t = T(.5); add("ui/command", clang(t, 392, (1, 1.5, 2, 3), .35), .45)
    t = T(.35); add("ui/deny", osc(130, t, saw) * env(t, .005, .16) * .7 + osc(98, t, saw) * env(t, .005, .2), .35)
    t = T(.5); add("ui/warn", (np.sin(TAU * 660 * t) + np.sin(TAU * 990 * t) * .4) * env(t, .004, .14) + np.where(t > .16, np.sin(TAU * 660 * t) * env(np.clip(t - .16, 0, None), .004, .14), 0), .5)
    t = T(.9); add("ui/ready", verb(clang(t, 523, (1, 1.26, 1.5, 2), .8), .8, .35), .35)
    t = T(3.0); add("ui/bell", verb(clang(t, 98, (1, 2.0, 2.4, 3.0, 4.5, 5.33), 2.4), 2.4, .4), .85)
    # --- 1.1: arrivals, speech and the heavier Doom abilities
    t = T(2.4); lq = lambda f: np.sin(TAU * np.round(f * 2.4) / 2.4 * t)      # jet turbines, seamless
    x = filt(noise(len(t)), 90, 1900, wrap=True) * 1.2 + (lq(118) + lq(236) * .6 + lq(119.6) * .7) * .35 + lq(1870) * .10 + lq(1882) * .10
    S["hero/jet"] = np.tanh(x / np.abs(x).max() * 1.6) * .6
    def murmur(f, d, a, b, grit=0.):     # one wordless syllable gliding between two vowels; strung together they read as speech without words
        t = T(d); g = f * (1 + .10 * np.sin(np.pi * t / d)) * (1 - .08 * t / d); src = sum(osc(g * k, t, saw) for k in (.996, 1, 1.005)) + grit * osc(g * .5, t, saw)
        m = np.clip(t / d * 1.4 - .2, 0, 1); v = lambda q: sum(filt(src, p * .82, p * 1.2) * w for p, w in zip(q, (1, .7, .25)))
        return (v(a) * (1 - m) + v(b) * m) * np.clip(t / .012, 0, 1) * np.clip((d - t) / .05, 0, 1)
    V = dict(ah=(710, 1150, 2450), oh=(480, 850, 2400), eh=(540, 1750, 2500), ee=(310, 2150, 2900), uh=(600, 1100, 2400))
    for i, (a, b) in enumerate((("ah", "uh"), ("oh", "ah"), ("eh", "ee"), ("uh", "oh"))): add(f"hero/voice{i + 1}", murmur(126, .15, V[a], V[b]), .5, .02)
    for i, (a, b) in enumerate((("oh", "uh"), ("ah", "oh"), ("eh", "uh"))):
        x = murmur(78, .19, V[a], V[b], .8); t = T(.19); add(f"doom/voice{i + 1}", verb(x * (1 + .35 * np.sin(TAU * 62 * t)) + filt(x, 1800, 6000) * .5, .35, .3), .6, .03)
    t = T(1.8); add("hero/portal", verb(filt(noise(len(t)), 500, 5200) * env(t, .5, .9) * (1 + .6 * np.sin(TAU * 13 * t)) + sum(np.sin(TAU * f * (1 + .15 * t) * t) for f in (174, 261, 349)) * env(t, .4, 1.1) * .4 + boom(t, 100, 48, .5) * .7, 1.2, .4), .7)
    t = T(1.5); x = np.zeros(len(t))
    for _ in range(34):
        k = int(rng.uniform(0, 1.1) * SR); q = t[:len(t) - k]; x[k:] += filt(noise(len(q)), 900, 9000) * np.exp(-q * rng.uniform(40, 120)) * rng.uniform(.3, 1)
    add("doom/storm", verb(x + osc(62, t, saw) * env(t, .3, 1.0) * .3 + boom(t, 120, 30, 1.0) * .9, 1.4, .4), .85)
    t = T(1.4); up = np.clip(t / 1.25, 0, 1); add("doom/grip", verb(osc(70 + 150 * up ** 2, t, saw) * .3 * np.sin(np.pi * np.clip(t / 1.35, 0, 1)) + sum(np.sin(TAU * f * (1 + .4 * up) * t) for f in (110, 165, 233)) * np.sin(np.pi * np.clip(t / 1.35, 0, 1)) * .5, 1.0, .4), .7)
    t = T(1.6); add("doom/crash", verb(boom(t, 150, 24, 1.1) * 2 + filt(noise(len(t)), 60, 3200) * env(t, .002, .6) * 1.3 + clang(t, 160, d=.3) * .5, 1.5, .4, 3000))
    t = T(.9); add("sentinel/roar", verb(filt(sum(osc(f * (1 - .25 * t), t, saw) for f in (58, 87, 116.5, 233)), 40, 1700) * env(t, .06, .8, 1.6) * (1 + .4 * np.sin(TAU * 27 * t)) + boom(t, 90, 40, .5), 1.4, .4), .9)
    return S


# ------------------------------------------------------------------ score (D minor, all loops wrap seamlessly)
N0 = dict(C=0, Db=1, D=2, Eb=3, E=4, F=5, Gb=6, G=7, Ab=8, A=9, Bb=10, B=11, Cs=1, Gs=8)


def hz(n):
    return 440 * 2 ** ((N0[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)


class Score:
    def __init__(s, bpm, bars, tail=0):
        s.b = 60 / bpm; s.bars = bars; s.n = int(s.b * 4 * bars * SR); s.tail = int(tail * SR)
        s.dry = {k: np.zeros(s.n + s.tail) for k in ("lo", "mid", "hi", "perc")}

    def put(s, bus, beat, x, g=1.):
        i = int(beat * s.b * SR); d = s.dry[bus]
        if s.tail:
            x = x[:max(0, len(d) - i)]; d[i:i + len(x)] += x * g
        else:
            np.add.at(d, (i + np.arange(len(x))) % len(d), x * g)

    def strings(s, beat, n, beats, g=1., bus="mid", cut=1500, a=.08):
        t = T(beats * s.b + .25); f = hz(n)
        x = sum(saw(TAU * f * k * t + i * 2) for i, k in enumerate((.994, 1, 1.0035, 1.007)))
        e = np.clip(t / a, 0, 1) * np.clip((beats * s.b + .22 - t) / .22, 0, 1)
        s.put(bus, beat, filt(x, 0, cut) * e, g * .22)

    def brass(s, beat, n, beats, g=1.):
        t = T(beats * s.b + .3); f = hz(n) * (1 + .003 * np.sin(TAU * 5 * t) * np.clip(t * 2, 0, 1))
        x = sum(osc(f * k, t, saw) for k in (1, 1.004, .5)); e = np.clip(t / .05, 0, 1) * np.clip((beats * s.b + .25 - t) / .25, 0, 1)
        lo, hi = filt(x, 0, 700), filt(x, 0, 2600); m = np.clip(1.2 - t * 1.3, .25, 1)
        s.put("mid", beat, (lo * (1 - m) + hi * m) * e, g * .3)

    def choir(s, beat, n, beats, g=1.):
        t = T(beats * s.b + .6); f = hz(n)
        x = sum(osc(f * k * (1 + .005 * np.sin(TAU * (4.8 + i * .3) * t + i)), t, saw) for i, k in enumerate((.996, 1, 1.004)))
        x = filt(x, 480, 720) + filt(x, 900, 1200) * .7 + filt(x, 2300, 2900) * .3
        s.put("hi", beat, x * np.clip(t / .35, 0, 1) * np.clip((beats * s.b + .55 - t) / .5, 0, 1), g * .5)

    def drum(s, beat, g=1., f=68):
        t = T(.9); s.put("perc", beat, np.sin(TAU * np.cumsum(f * .55 + f * 1.4 * np.exp(-t * 26)) / SR) * np.exp(-t * 5.5) + filt(noise(len(t)), 90, 1500) * np.exp(-t * 28) * .7, g)

    def tick(s, beat, g=1.):
        t = T(.09); s.put("perc", beat, filt(noise(len(t)), 3500, 9000) * np.exp(-t * 60), g * .5)

    def bell(s, beat, n, g=1.):
        t = T(3.2); s.put("hi", beat, clang(t, hz(n), (1, 2.0, 2.41, 3.0, 4.53), 1.9), g * .22)

    def mix(s, peak=.8):
        w = not s.tail
        out = []
        for side in range(2):
            x = s.dry["lo"] + s.dry["perc"] + verb(s.dry["mid"], 1.8, .55, 4000, w, False) + verb(s.dry["hi"], 2.8, .9, 5000, w, False)
            out.append(filt(x, 28, 11000, wrap=w))
        x = np.stack(out, 1); x = np.tanh(x / np.abs(x).max() * 1.9) * peak
        if s.tail: x[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))[:, None]
        return x


def score():
    M = {}
    prog = [("D", "F", "A"), ("Bb", "D", "F"), ("G", "Bb", "D"), ("A", "Cs", "E")]
    def ost(s, bar, ch, g, cut, eighth=8, bus="mid"):
        pat = [0, 0, 2, 0, 1, 0, 2, 1]
        for i in range(eighth): s.strings(bar * 4 + i * 4 / eighth, ch[pat[i * 8 // eighth % 8]] + "3", .38, g * (1.25 if i % 4 == 0 else .85), bus, cut, .015)
    s = Score(66, 8)                                   # throne: slow organ-like choir and bell
    for b in range(8):
        ch = prog[b // 2]; s.strings(b * 4, ch[0] + "2", 4, 1.1, "lo", 420, .5)
        if b % 2 == 0:
            for n in ch: s.choir(b * 4, n + "4", 8, .5)
            s.bell(b * 4, ch[0] + "4", .8)
        s.drum(b * 4, .45, 50)
    for bt, n, l in ((4, "A4", 2), (6, "F4", 2), (12, "D4", 3), (20, "Bb4", 2), (22, "A4", 2), (28, "E4", 3)): s.strings(bt, n, l, .6, "mid", 2200, .2)
    M["throne"] = s.mix(.6)
    s = Score(104, 12)                                 # invasion: driving ostinato under a rising brass call
    for b in range(12):
        ch = prog[b // 2 % 4]; ost(s, b, ch, .9, 1900); s.strings(b * 4, ch[0] + "2", 4, 1., "lo", 500, .05)
        for q, g in ((0, 1), (1.5, .55), (2, .8), (3.5, .5)): s.drum(b * 4 + q, g)
        for i in range(8): s.tick(b * 4 + i * .5, .5 + .3 * (i % 2))
    for r in (0, 16, 32):
        for bt, n, l in ((0, "D4", 1.5), (1.5, "F4", .5), (2, "A4", 2), (4, "Bb4", 1), (5, "A4", 1), (6, "F4", 2), (8, "G4", 1.5), (9.5, "Bb4", .5), (10, "D5", 2), (12, "Cs5", 2), (14, "A4", 2)): s.brass(r + bt, n, l, .75 if r else .5)
    M["invasion"] = s.mix()
    s = Score(120, 12)                                 # boss, first movements
    for b in range(12):
        ch = prog[b // 2 % 4]; ost(s, b, ch, 1., 2400); s.strings(b * 4, ch[0] + "2", 4, 1.1, "lo", 600, .03)
        for q, g in ((0, 1.1), (.75, .5), (1.5, .7), (2, 1), (2.75, .5), (3, .8), (3.5, .6)): s.drum(b * 4 + q, g, 62)
        for i in range(8): s.tick(b * 4 + i * .5 + .25, .7)
        if b % 2 == 0:
            for n in ch: s.choir(b * 4, n + "4", 7, .42)
    for bt, n, l in ((0, "D4", 3), (3, "Eb4", 1), (4, "D4", 4), (16, "F4", 3), (19, "Gb4", 1), (20, "F4", 2), (22, "D4", 2), (32, "A4", 3), (35, "Bb4", 1), (36, "A4", 2), (38, "F4", 2), (40, "E4", 4), (44, "Cs4", 4)): s.brass(bt, n, l, .95)
    M["boss"] = s.mix(.85)
    s = Score(138, 16)                                 # final phase: up a fourth, choir on every bar, double drums
    up = [("G", "Bb", "D"), ("Eb", "G", "Bb"), ("C", "Eb", "G"), ("D", "Gb", "A")]
    for b in range(16):
        ch = up[b // 2 % 4]; ost(s, b, ch, 1.05, 3000); s.strings(b * 4, ch[0] + "2", 4, 1.2, "lo", 700, .02)
        for i in range(8): s.drum(b * 4 + i * .5, (1.15, .4, .7, .5, 1., .45, .8, .75)[i], 58); s.tick(b * 4 + i * .5 + .25, .9)
        for n in ch: s.choir(b * 4, n + ("5" if b % 4 > 1 else "4"), 3.6, .46)
        if b % 4 == 0: s.bell(b * 4, ch[0] + "5", 1.)
    for r in (0, 32):
        for bt, n, l in ((0, "G4", 2), (2, "Bb4", 1), (3, "D5", 1), (4, "Eb5", 3), (7, "D5", 1), (8, "Bb4", 4), (16, "C5", 2), (18, "Eb5", 2), (20, "G4", 4), (24, "D5", 3), (27, "C5", 1), (28, "A4", 2), (30, "Gb4", 2)): s.brass(r + bt, n, l, 1.)
    M["final"] = s.mix(.88)
    s = Score(80, 4, 3)                                # victory sting: minor claim resolving onto a hollow fifth
    for bt, n, l in ((0, "D4", 1), (1, "F4", 1), (2, "A4", 2), (4, "Bb4", 1), (5, "A4", 1), (6, "D5", 4)): s.brass(bt, n, l, 1.); s.brass(bt, n[:-1] + str(int(n[-1]) - 1), l, .8)
    for q in (0, 2, 4, 5, 6): s.drum(q, 1.1, 60)
    for n in ("D4", "A4", "D5"): s.choir(6, n, 5, .7)
    s.strings(0, "D2", 11, 1.2, "lo", 500); s.bell(6, "D4", 1.3)
    M["victory"] = s.mix(.85)
    s = Score(60, 3, 3)                                # defeat sting
    for bt, n, l in ((0, "A4", 1.5), (1.5, "F4", 1.5), (3, "E4", 1), (4, "D4", 5)): s.strings(bt, n, l, 1., "mid", 1800, .1); s.choir(bt, n, l, .5)
    s.strings(0, "D2", 9, 1.2, "lo", 400, .3); s.bell(0, "D3", 1.4); s.bell(4, "D3", 1.2); s.drum(0, 1, 46); s.drum(4, .8, 46)
    M["defeat"] = s.mix(.75)
    return M


def write(path, x, q):
    p = os.path.join(RP, "sounds/doomsday", path + ".ogg"); os.makedirs(os.path.dirname(p), exist_ok=True)
    ch = 1 if x.ndim == 1 else x.shape[1]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(SR), "-ac", str(ch), "-i", "-", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-c:a", "libvorbis", "-q:a", str(q), p], input=(np.clip(x, -1, 1) * 32767).astype("<i2").tobytes(), check=True)


def build(music=True):
    S = sfx(); M = score() if music else {}
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(lambda kv: write(kv[0], kv[1], 3), S.items())); list(ex.map(lambda kv: write("music/" + kv[0], kv[1], 3), M.items()))
    defs, FAR = {}, {"sentinel", "haaz"}
    group = {}
    for k in S: group.setdefault(k.rstrip("0123456789"), []).append(k)
    for k, files in group.items():
        fam = k.split("/")[0]
        far = 64 if fam == "sentinel" else 48 if k in ("hero/thunder", "hero/arrive", "hero/jet", "doom/raise", "doom/storm", "doom/crash", "doom/incursion", "doom/unmake", "ui/bell", "haaz/arrive") else 32
        cat = "player" if fam == "doom" else "ui" if k in ("ui/command", "ui/deny", "ui/ready", "hero/voice", "doom/voice") else "hostile" if fam in ("hero", "sentinel") else "neutral"
        defs["doom." + k.replace("/", ".")] = {"category": cat, "min_distance": 8.0 if fam == "sentinel" else 4.0, "max_distance": float(far), "sounds": [{"name": "sounds/doomsday/" + f, "load_on_low_memory": True} for f in files]}
    for m in ("throne", "invasion", "boss", "final", "victory", "defeat"):
        defs["music.doom." + m] = {"category": "music", "sounds": [{"name": "sounds/doomsday/music/" + m, "stream": True, "volume": .7, "load_on_low_memory": True}]}
    write_json(os.path.join(RP, "sounds/sound_definitions.json"), {"format_version": "1.20.20", "sound_definitions": defs})
    hero = lambda h: {"volume": 1.0, "pitch": [.9, 1.1], "events": {"hurt": "doom.hero.hurt", "death": "doom.hero.hurt"}}
    from heroes import ROSTER
    ent = {f"doom:{h}": hero(h) for h in ROSTER}
    ent["doom:ben_grimm"]["pitch"] = [.6, .72]
    for k in ("emerald", "amethyst", "heliodor"): ent[f"doom:haazareth_{k}"] = {"volume": 1.0, "pitch": dict(emerald=1.05, amethyst=.85, heliodor=.95)[k], "events": {"hurt": "doom.haaz.hurt", "death": "doom.haaz.defeat"}}
    ent["doom:sentinel"] = {"volume": 1.0, "pitch": [.9, 1.05], "events": {"hurt": "doom.sentinel.hurt"}}
    ent["doom:latverian_guard"] = {"volume": .8, "pitch": [.95, 1.1], "events": {"hurt": "doom.doom.hurt", "death": "doom.doom.hurt", "step": {"sound": "doom.doom.step", "volume": .25}}}
    write_json(os.path.join(RP, "sounds.json"), {"entity_sounds": {"entities": ent}})
    return S, M


if __name__ == "__main__":
    S, M = build()
    bad = [k for k, x in {**S, **M}.items() if not np.isfinite(x).all() or np.abs(x).max() < .2]
    print(len(S), "effects,", len(M), "music, bad:", bad)
