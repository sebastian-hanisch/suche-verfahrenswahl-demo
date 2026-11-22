"""Die drei Verfahren der Demo auf dem kopierten Kern `lvw_methods.py`: Hill Climbing mit Neustarts (zwei Nachbarschaften) und Iterated Local Search.

Alle drei zählen „voll“ und steigen mit steilstem Abstieg ab (bester Zug, Gleichstand: der erste der Zugtabelle). Zählregel wie im Kern:
jede Starttour 1, jede Bewertung eines Zugs 1, jede Störung 1; ein Schritt läuft nur, wenn er ganz ins Budget passt.

* „hc2“   Hill Climbing mit Neustarts, 2-opt (M = n(n − 3)/2 Züge je Schritt).
* „hc2o“  Hill Climbing mit Neustarts, 2-opt + Or-opt (Vereinigung, M = n(11n − 63)/2 ab n = 10).
* „ils“   Iterated Local Search mit 2-opt + Or-opt und lokaler Double-Bridge der Störbreite w (drei Abschnitte der Längen 2 bis
          min(w, (n − 2)//3) werden zu D C B; vier neue Kanten); angenommen wird, was nicht länger ist.
"""

import lvw_basis as B
import lvw_methods as M
from lvw_rng import SplitMix64

VERFAHREN = ("hc2", "hc2o", "ils")
VERFAHREN_TEXT = {
    "hc2": "Hill Climbing mit Neustarts, 2-opt",
    "hc2o": "Hill Climbing mit Neustarts, 2-opt + Or-opt",
    "ils": "Iterated Local Search, 2-opt + Or-opt, Double-Bridge",
}
VERFAHREN_KURZ = {"hc2": "HC 2-opt", "hc2o": "HC 2-opt + Or-opt", "ils": "ILS"}
NACHBARSCHAFT = {"hc2": "2", "hc2o": "2O", "ils": "2O"}
W_STANDARD = 5                       # Störbreite der ILS, wo nichts anderes gesagt ist (vor der Messung festgelegt)
W_GROB = (2, 3, 5, 9)                # grobes Raster der Störbreite
W_FEIN = (12, 16)                    # Nachschärfung jenseits des oberen Rasterrands (bei n = 50 wirksam bis (n − 2)//3 = 16)
KONFIG_NR = {"hc2": 0, "hc2o": 1}    # Nummer im Lauf-Seed; ILS mit Störbreite w hat die Nummer 10 + w


def konfig_nr(verfahren: str, w: int = W_STANDARD) -> int:
    return 10 + int(w) if verfahren == "ils" else KONFIG_NR[verfahren]


def instanz(familie: str, n: int, idx: int):
    """(Punkte, Abstandsmatrix) der Instanz Nummer idx aus der gemeinsamen Basis."""
    punkte = B.rundtour_punkte(SplitMix64(B.instanz_seed(familie, n, idx)), familie, n)
    return punkte, M.abstandsmatrix(punkte)


def lauf_rng(familie: str, n: int, idx: int, nr: int, lauf: int) -> SplitMix64:
    """Eigener Zufallsstrom je (Instanz, Verfahren samt Störbreite, Lauf); nie der Strom der Instanz."""
    return SplitMix64(B.lauf_seed(B.instanz_seed(familie, n, idx), nr, lauf))


def hc(lauf: M.Lauf) -> M.Lauf:
    """Hill Climbing mit Neustarts: Zufallstour (1 Auswertung), Abstieg bis zum bestätigten lokalen Optimum, wieder von vorn, bis das Budget endet."""
    while lauf.start() and lauf.abstieg():
        pass
    return lauf


def laufe(d, verfahren: str, rng, bmax: int, w: int = W_STANDARD) -> M.Lauf:
    """Ein Lauf des Verfahrens mit Budget bmax (Auswertungen)."""
    if verfahren not in VERFAHREN:
        raise ValueError(f"unbekanntes Verfahren: {verfahren}")
    lauf = M.Lauf(d, NACHBARSCHAFT[verfahren], "S", rng, bmax)
    if verfahren == "ils":
        return lauf.ils("db", int(w))
    return hc(lauf)


def erster_abstieg(d, nachbarschaft: str, rng) -> tuple:
    """(Auswertungen, Schritte) des ersten steilsten Abstiegs von einer Zufallstour, ohne Budgetgrenze. Die Starttour zählt 1,
    der letzte Durchgang ohne Verbesserung zählt mit: Auswertungen = 1 + (Schritte + 1) · M."""
    lauf = M.Lauf(d, nachbarschaft, "S", rng, 10**15)
    lauf.start()
    lauf.abstieg()
    return lauf.ev, lauf.schritte


def beendete_abstiege(lauf: M.Lauf, grenze: int) -> int:
    """Zahl der bestätigten lokalen Optima mit Auswertungszahl ≤ grenze."""
    return sum(1 for ev in lauf.abstiege if ev <= grenze)


def stand(lauf: M.Lauf, grenze: int) -> tuple:
    """(beste Länge, beendete Abstiege) mit höchstens `grenze` Auswertungen. Ein Lauf mit größerem Budget ist bis zur Grenze derselbe Lauf:
    Schritte hängen nur am Zufallsstrom und laufen nur, wenn sie ganz ins Budget passen."""
    return M.beste_bis(lauf.spur, grenze), beendete_abstiege(lauf, grenze)
