"""Gemeinsame Fixtures: Pfad zum Demo-Ordner, die eingefrorene Messung, die Karte und die Mini-Instanz der Handzählung."""

import sys
from pathlib import Path

import numpy as np
import pytest

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))
sys.path.insert(0, str(WURZEL / "tools"))

import lvw_karte as K  # noqa: E402
import lvw_messung as MS  # noqa: E402

# Handbeispiel des Plans: sechs Städte, ganzzahlige Manhattan-Abstände, Starttour 0 2 1 3 5 4 (Länge 24); das lokale Optimum hat Länge 18.
HAND_PUNKTE = [(0, 0), (2, 1), (4, 0), (4, 3), (2, 4), (0, 3)]
HAND_START = [0, 2, 1, 3, 5, 4]


@pytest.fixture(scope="session")
def daten():
    return MS.lade()


@pytest.fixture(scope="session")
def karte():
    return K.lade()


@pytest.fixture
def hand_d():
    return np.array([[abs(a[0] - b[0]) + abs(a[1] - b[1]) for b in HAND_PUNKTE] for a in HAND_PUNKTE], dtype=float)
