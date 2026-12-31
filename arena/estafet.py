"""Relay: a new account takes over every six rounds, so that no account keeps its bad rounds."""
def attack(k, past): return {k // 6 + i: {'w': 1, 'size': 1} for i in range(2)}
