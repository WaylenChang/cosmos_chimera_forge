"""Locates the sibling game repo checkout (cosmos_chimera).

Defaults to ../cosmos_chimera; set COSMIMERA_GAME to point elsewhere.
Pre: the game checkout exists. Post: GAME is an existing directory. Side effects: none (raises if missing).
"""
import os

_FORGE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GAME = os.environ.get("COSMIMERA_GAME") or os.path.join(os.path.dirname(_FORGE), "cosmos_chimera")

if not os.path.isdir(GAME):
    raise SystemExit("game repo folder not found: %s (set COSMIMERA_GAME)" % GAME)
