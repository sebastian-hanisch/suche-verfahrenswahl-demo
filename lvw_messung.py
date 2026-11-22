"""Messreihen der Demo: Kosten des ersten Abstiegs über n und die Läufe der drei Verfahren auf festen und frischen Instanzen.

Gerechnet wird einmal mit `tools/lvw_make_messung.py` und in `data/lvw_messung.json` eingefroren; die App liest die Datei.
Alles Zählweise voll, steilster Abstieg, Instanzen der gemeinsamen Basis, Zufall aus SplitMix64.
"""

import json
from pathlib import Path

import lvw_basis as B
import lvw_search as S

DATEI = Path(__file__).resolve().parent / "data" / "lvw_messung.json"
STAND = "2026-11-21"
FAMILIEN = B.FAMILIEN
FAMILIEN_TEXT_KURZ = {"gleich": "gleichverteilt", "cluster": "geclustert", "gitter": "Gitter mit Rauschen", "netz": "Straßennetz", "alle": "alle vier Familien"}

# ---- Teil „kosten“: erster steilster Abstieg von einer Zufallstour, ohne Budgetgrenze
N_KOSTEN = (20, 30, 40, 50, 60, 100, 200)
NACHBARSCHAFTEN = ("2", "2O")
NACHBARSCHAFT_TEXT = {"2": "2-opt", "2O": "2-opt + Or-opt"}
KOSTEN_SAETZE = {"haupt": 0, "gegen": 100}          # erste Instanznummer des Satzes


def kosten_umfang(n: int) -> tuple:
    """(Instanzen je Familie, Starts je Instanz): bei großen n weniger, die Rechenzeit je Abstieg wächst etwa mit n⁴."""
    if n <= 60:
        return 10, 3
    return (5, 2) if n <= 100 else (3, 1)


def miss_kosten(n: int, familie: str, satz: str) -> dict:
    """Auswertungen und Schritte der ersten Abstiege einer Zelle, je Nachbarschaft; Reihenfolge: Instanz, dann Start."""
    instanzen, starts = kosten_umfang(n)
    aus = {nb: {"ev": [], "schritte": []} for nb in NACHBARSCHAFTEN}
    for i in range(instanzen):
        idx = KOSTEN_SAETZE[satz] + i
        _, d = S.instanz(familie, n, idx)
        for k, nb in enumerate(NACHBARSCHAFTEN):
            for start in range(starts):
                ev, schritte = S.erster_abstieg(d, nb, S.lauf_rng(familie, n, idx, 90 + k, start))
                aus[nb]["ev"].append(ev)
                aus[nb]["schritte"].append(schritte)
    return aus


def median(werte) -> float:
    w = sorted(werte)
    m = len(w)
    return float(w[m // 2]) if m % 2 else (w[m // 2 - 1] + w[m // 2]) / 2


def einheit_aus(kosten: dict, n: int) -> int:
    """Abstiegskosten A(n): Median der Auswertungen des ersten Abstiegs mit 2-opt + Or-opt über alle vier Familien (Hauptsatz), abgerundet."""
    alle = []
    for familie in FAMILIEN:
        alle += kosten[f"{n}|{familie}|haupt"]["2O"]["ev"]
    return int(median(alle))


# ---- Teil „laeufe“: drei Verfahren mit Budget 15 · A(n); Stände bei 1, 3 und 15 · A(n)
N_LAUF = (30, 50)
STUFEN = (1, 3, 15)
LAEUFE = 4
LAUF_SAETZE = {"fest": 0, "frisch": 1000, "gegen": 2000}     # gewählt wird auf „fest“, bewertet auf „frisch“; „gegen“ ist die Gegenprobe
INSTANZEN_JE_SATZ = 10


def stoerbreiten(n: int) -> tuple:
    """Störbreiten, die bei n Städten verschiedene Züge geben: die Abschnittslänge ist durch (n − 2)//3 begrenzt."""
    return tuple(w for w in S.W_GROB + S.W_FEIN if w <= (n - 2) // 3)


def konfigurationen(n: int) -> tuple:
    """Namen der gemessenen Aufbauten: zwei Hill Climbing und die ILS je Störbreite („ils5“ = Störbreite 5)."""
    return ("hc2", "hc2o") + tuple(f"ils{w}" for w in stoerbreiten(n))


def zerlege(konfig: str) -> tuple:
    """(Verfahren, Störbreite) eines Aufbaunamens."""
    return ("ils", int(konfig[3:])) if konfig.startswith("ils") else (konfig, S.W_STANDARD)


def miss_instanz(familie: str, n: int, idx: int, einheit: int) -> dict:
    """Alle Aufbauten auf einer Instanz: je Aufbau `laenge[lauf][stufe]` (auf 0,01 gerundet) und `abstiege[lauf][stufe]`."""
    _, d = S.instanz(familie, n, idx)
    grenzen = [c * einheit for c in STUFEN]
    aus = {}
    for konfig in konfigurationen(n):
        verfahren, w = zerlege(konfig)
        laengen, abstiege = [], []
        for lauf_nr in range(LAEUFE):
            lauf = S.laufe(d, verfahren, S.lauf_rng(familie, n, idx, S.konfig_nr(verfahren, w), lauf_nr), grenzen[-1], w)
            staende = [S.stand(lauf, g) for g in grenzen]
            laengen.append([round(s[0], 2) for s in staende])
            abstiege.append([s[1] for s in staende])
        aus[konfig] = {"laenge": laengen, "abstiege": abstiege}
    return aus


def miss_laeufe(n: int, familie: str, satz: str, einheit: int) -> dict:
    return {str(LAUF_SAETZE[satz] + i): miss_instanz(familie, n, LAUF_SAETZE[satz] + i, einheit) for i in range(INSTANZEN_JE_SATZ)}


# ---- Datei
_CACHE: dict = {}


def lade(pfad: Path = DATEI) -> dict:
    """Die eingefrorene Messung (einmal je Prozess gelesen)."""
    schluessel = str(pfad)
    if schluessel not in _CACHE:
        _CACHE[schluessel] = json.loads(Path(pfad).read_text(encoding="utf-8"))
    return _CACHE[schluessel]
