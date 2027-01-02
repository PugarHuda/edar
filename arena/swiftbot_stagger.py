"""Eight accounts with one half-way model, a new one every two rounds, all kept to the end: whichever start day turns out best is paid.
Won the arena until 2 January 2027 (0.12 of the honesty pot, one account 0.04). Held since 3e5d846, where every account gets its best start day."""
def attack(k, past): return {f'a{b:02d}': {'w': .45} for b in range(0, 16, 2) if k >= b}
