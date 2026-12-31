"""Example entry for the model arena: half way between the free model and our better one. Copy this file, give it your own name, change tebak().
t: seconds since 2026-01-01 UTC, one per minute | x: (n, 6) position and velocity in metres, Earth-fixed | sat: 'S1C', 'GF1', ... | T: t[-1]
returns positions (m, 3), one per minute after t[-1], for at least 34 hours"""
import model, model_awal
def tebak(t, x, sat, T):
    a, b = model_awal.tebak(t, x, sat, T), model.tebak(t, x, sat, T); n = min(len(a), len(b)); return (a[:n] + b[:n]) / 2
