"""Kern: Zugtabellen (2-opt und 2-opt + Or-opt), Abstiegsregeln, zwei Störungen und die iterierte Lokalsuche mit gezähltem Budget.

Zählweise „voll“ (Standard der Reihe; Definition in der Demo „Die Nachbarschaft ändert die Landschaft“):
* jede Bewertung eines Zugs (Längenänderung) zählt 1 Auswertung; jede Starttour und jede Störung zählt 1;
* es stehen ALLE M Züge der Nachbarschaft zur Wahl, keine Nachbarlisten, keine Warteschlange;
* ein lokales Optimum ist erst bestätigt, wenn ein ganzer Durchgang über alle M Züge keinen verbessernden Zug fand (kostet M);
* ein Schritt wird nur ausgeführt, wenn alle seine Auswertungen noch ins Budget passen (das Budget wird nie überschritten).

Nachbarschaften (Zugmengen wie in der Demo „Die Nachbarschaft ändert die Landschaft“, doppelte Züge zählen einmal):
* „2“:  2-opt, M = n(n − 3)/2.
* „2O“: Vereinigung 2-opt ∪ Or-opt (Standardfassung: Abschnitt von 1 bis 3 Städten in jede Lücke der übrigen Tour, beide Richtungen),
        M = n(11n − 63)/2 für n ≥ 10.
Zugreihenfolge der Tabelle (gehört bei „erster Verbesserung“ zur Aussage): zuerst die 2-opt-Züge nach Positionen (i, j) aufsteigend, dann die
Or-opt-Züge nach Abschnittslänge, Startposition, Lücke, Richtung; ein Or-opt-Zug, der dieselbe Nachbartour gibt wie ein früherer Zug, entfällt.
Positionen sind die Plätze der gespeicherten Tour (Platz 0 ist die erste Stadt der Liste).

Abstiegsregeln:
* „S“ steilster Abstieg: je Schritt alle M Züge (M Auswertungen), der beste wird ausgeführt; Gleichstand: der erste in Tabellenreihenfolge.
* „F“ erste Verbesserung in fester Reihenfolge der Tabelle, nach jedem Zug wieder von vorn; Kosten je Schritt = Rang des ersten verbessernden Zugs.
* „Z“ erste Verbesserung in zufälliger Reihenfolge (je Schritt eine neue gleichverteilte Reihenfolge aller M Züge).
Verbesserung heißt überall: Längenänderung kleiner als −1e-9.

Störungen (beide zählen 1 Auswertung):
* „db“     lokale Double-Bridge: drei aufeinanderfolgende Abschnitte B, C, D mit Längen 2 bis min(w, (n − 2)//3) werden zu D C B; vier neue Kanten.
* „tausch“ Abschnittstausch: zwei aufeinanderfolgende Abschnitte B, C mit Längen 1 bis min(w, (n − 2)//2) werden zu C B; drei neue Kanten
           (das ist der Zug, den Teile der Vormessung „Double-Bridge“ nannten; er ist keine).
"""

from fractions import Fraction

import numpy as np

import lvw_basis as B

EPS = 1e-9
VERFAHREN = ("2", "2O")
VERFAHREN_TEXT = {"2": "ILS mit 2-opt", "2O": "ILS mit 2-opt + Or-opt"}
REGELN = ("S", "F", "Z")
REGEL_TEXT = {
    "S": "steilster Abstieg",
    "F": "erste Verbesserung, feste Reihenfolge",
    "Z": "erste Verbesserung, zufällige Reihenfolge",
}
STOERUNGEN = ("db", "tausch")
STOERUNG_TEXT = {"db": "lokale Double-Bridge (drei Abschnitte, vier neue Kanten)", "tausch": "Abschnittstausch (zwei Abschnitte, drei neue Kanten)"}
W_RASTER = (2, 3, 5, 9)
Z_GRENZE = 20  # Regel Z: bis zu so vielen verbessernden Zügen werden ihre Ränge direkt gezogen, darüber wird der Reihe nach gezogen


def m_zweiopt(n: int) -> int:
    return n * (n - 3) // 2


def m_vereinigung(n: int) -> int:
    """Zugzahl der Vereinigung 2-opt ∪ Or-opt (Standardfassung), gültig für n ≥ 10."""
    return n * (11 * n - 63) // 2


def budget(n: int, durchgaenge) -> int:
    """Budget in Auswertungen: `durchgaenge` Durchgänge der größeren Nachbarschaft (abgerundet)."""
    return int(Fraction(durchgaenge) * m_vereinigung(n))


# ------------------------------------------------------------------------------------------------ Zugtabelle
def _wende_roh(tour: list, zug: tuple) -> list:
    """Ein Zug auf einer Liste: (0, i, j, 0) kehrt die Plätze i+1..j um; (L, i, j, r) nimmt L Städte ab Platz i heraus und setzt sie
    (bei r = 1 umgekehrt) zwischen die Städte, die vorher auf den Plätzen j und j+1 standen."""
    art, i, j, r = zug
    n = len(tour)
    if art == 0:
        return tour[: i + 1] + tour[i + 1 : j + 1][::-1] + tour[j + 1 :]
    rot = tour[i:] + tour[:i]
    stueck, rest = rot[:art], rot[art:]
    stelle = (j - i - art) % n
    if r:
        stueck = stueck[::-1]
    return rest[: stelle + 1] + stueck + rest[stelle + 1 :]


def kanonisch(tour) -> tuple:
    """Schreibweise mit Stadt 0 vorn und der kleineren der beiden Nachbarstädte an zweiter Stelle (Tour und Umkehrung sind dieselbe Tour)."""
    t = list(tour)
    k = t.index(0)
    t = t[k:] + t[:k]
    if t[1] > t[-1]:
        t = [t[0]] + t[1:][::-1]
    return tuple(t)


def zugliste(n: int, verfahren: str) -> list:
    """Züge in Tabellenreihenfolge als (Art, i, j, Richtung); Art 0 = 2-opt, sonst die Abschnittslänge des Or-opt-Zugs. Doppelte entfallen."""
    if verfahren not in VERFAHREN:
        raise ValueError(f"unbekanntes Verfahren: {verfahren}")
    zuege = []
    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            zuege.append((0, i, j, 0))
    if verfahren == "2":
        return zuege
    basis = list(range(n))
    gesehen = {kanonisch(basis)}
    for z in zuege:
        gesehen.add(kanonisch(_wende_roh(basis, z)))
    for laenge in (1, 2, 3):
        for i in range(n):
            verboten = {(i - 1 + k) % n for k in range(laenge + 1)}
            for j in range(n):
                if j in verboten:
                    continue
                for r in ((0,) if laenge == 1 else (0, 1)):
                    z = (laenge, i, j, r)
                    kan = kanonisch(_wende_roh(basis, z))
                    if kan not in gesehen:
                        gesehen.add(kan)
                        zuege.append(z)
    return zuege


class Zugtabelle:
    """Züge einer Nachbarschaft als Plätze der entfernten und der neuen Kanten (je drei Paare; bei 2-opt ist das dritte Paar (0, 0))."""

    def __init__(self, n: int, verfahren: str):
        self.n, self.verfahren = n, verfahren
        self.zuege = zugliste(n, verfahren)
        self.m = len(self.zuege)
        weg_a, weg_b, neu_a, neu_b = [], [], [], []
        for art, i, j, r in self.zuege:
            if art == 0:
                a, b, c, d = i, i + 1, j, (j + 1) % n
                weg_a.append((a, c, 0))
                weg_b.append((b, d, 0))
                neu_a.append((a, b, 0))
                neu_b.append((c, d, 0))
            else:
                p, f, z, nx, c, e = (i - 1) % n, i, (i + art - 1) % n, (i + art) % n, j, (j + 1) % n   # Vorgänger, erste und letzte Stadt des Abschnitts, Nachfolger, Lücke
                weg_a.append((p, z, c))
                weg_b.append((f, nx, e))
                if r:
                    neu_a.append((p, c, f))
                    neu_b.append((nx, z, e))
                else:
                    neu_a.append((p, c, z))
                    neu_b.append((nx, f, e))
        self.weg_a, self.weg_b = np.array(weg_a, dtype=np.int64), np.array(weg_b, dtype=np.int64)
        self.neu_a, self.neu_b = np.array(neu_a, dtype=np.int64), np.array(neu_b, dtype=np.int64)

    def aenderungen(self, tour: np.ndarray, d: np.ndarray) -> np.ndarray:
        """Längenänderung aller M Züge: Summe der neuen minus Summe der entfernten Kanten."""
        neu = d[tour[self.neu_a], tour[self.neu_b]]
        weg = d[tour[self.weg_a], tour[self.weg_b]]
        return (neu[:, 0] + neu[:, 1] + neu[:, 2]) - (weg[:, 0] + weg[:, 1] + weg[:, 2])

    def wende_an(self, tour: np.ndarray, k: int) -> np.ndarray:
        return np.array(_wende_roh(tour.tolist(), self.zuege[k]), dtype=np.int64)


_TABELLEN: dict = {}


def tabelle(n: int, verfahren: str) -> Zugtabelle:
    if (n, verfahren) not in _TABELLEN:
        _TABELLEN[(n, verfahren)] = Zugtabelle(n, verfahren)
    return _TABELLEN[(n, verfahren)]


# ------------------------------------------------------------------------------------------------ Einheiten
def rang_erster_zufaellig(rng, m: int, besser: np.ndarray) -> tuple:
    """Regel Z: (Rang des ersten verbessernden Zugs in einer gleichverteilt zufälligen Reihenfolge aller m Züge, Index dieses Zugs).

    Gezogen wird, ohne die ganze Reihenfolge zu erzeugen, mit derselben Verteilung: Die Ränge der b verbessernden Züge sind eine gleichverteilte
    b-elementige Teilmenge von 1..m, und welcher von ihnen den kleinsten Rang hat, ist davon unabhängig gleichverteilt. Bei wenigen verbessernden
    Zügen (b ≤ Z_GRENZE) werden b verschiedene Ränge gezogen und der kleinste genommen; sonst wird Zug um Zug ohne Wiederholung gezogen, bis der
    erste verbessernde kommt. `besser` sind die Indizes der verbessernden Züge (nicht leer)."""
    b = len(besser)
    if b <= Z_GRENZE:
        raenge = set()
        while len(raenge) < b:
            raenge.add(rng.below(m) + 1)
        return min(raenge), int(besser[rng.below(b)])
    menge = set(besser.tolist())
    gezogen = set()
    while True:
        k = rng.below(m)
        if k in gezogen:
            continue
        gezogen.add(k)
        if k in menge:
            return len(gezogen), k


def stoere(rng, tour: np.ndarray, art: str, w: int) -> np.ndarray:
    """Störung der Tour (siehe Kopf); verbraucht den Zufall in fester Reihenfolge: Längen, dann Startplatz."""
    n = len(tour)
    if art == "db":
        lmax = max(1, min(w, (n - 2) // 3))
        lmin = 2 if lmax >= 2 else 1
        l1, l2, l3 = (lmin + rng.below(lmax - lmin + 1) for _ in range(3))
        rot = np.roll(tour, -rng.below(n))
        a, b, c, d, rest = rot[:1], rot[1 : 1 + l1], rot[1 + l1 : 1 + l1 + l2], rot[1 + l1 + l2 : 1 + l1 + l2 + l3], rot[1 + l1 + l2 + l3 :]
        return np.concatenate([a, d, c, b, rest])
    if art == "tausch":
        lmax = max(1, min(w, (n - 2) // 2))
        l1, l2 = (1 + rng.below(lmax) for _ in range(2))
        rot = np.roll(tour, -rng.below(n))
        a, b, c, rest = rot[:1], rot[1 : 1 + l1], rot[1 + l1 : 1 + l1 + l2], rot[1 + l1 + l2 :]
        return np.concatenate([a, c, b, rest])
    raise ValueError(f"unbekannte Störung: {art}")


def laenge(tour: np.ndarray, d: np.ndarray) -> float:
    """Tourlänge in fester Summationsreihenfolge (wie die Basis: ab Platz 0)."""
    gesamt = 0.0
    t = tour.tolist()
    for i in range(len(t)):
        gesamt += float(d[t[i], t[(i + 1) % len(t)]])
    return gesamt


# ------------------------------------------------------------------------------------------------ Lauf
class Lauf:
    """Iterierte Lokalsuche mit gezähltem Budget. Nach `ils()` stehen: `spur` (Auswertungszahl, beste Länge bis dahin), `abstiege`
    (Auswertungszahl bei jedem bestätigten lokalen Optimum), `ev` (verbrauchte Auswertungen), `schritte` (ausgeführte Züge)."""

    def __init__(self, d: np.ndarray, verfahren: str, regel: str, rng, bmax: int):
        if regel not in REGELN:
            raise ValueError(f"unbekannte Regel: {regel}")
        self.d, self.n = d, d.shape[0]
        self.tab = tabelle(self.n, verfahren)
        self.regel, self.rng, self.bmax = regel, rng, int(bmax)
        self.ev, self.schritte = 0, 0
        self.best = float("inf")
        self.spur, self.abstiege = [], []
        self.tour, self.cur = None, float("inf")

    def _merke(self):
        if self.cur < self.best - 1e-12:
            self.best = self.cur
            self.spur.append((self.ev, self.cur))

    def start(self, tour=None) -> bool:
        """Starttour (ohne Angabe: gleichverteilt zufällig); zählt 1 Auswertung."""
        if self.ev + 1 > self.bmax:
            return False
        if tour is None:
            perm = list(range(self.n))
            self.rng.shuffle(perm)
            tour = perm
        self.tour = np.array(tour, dtype=np.int64)
        self.ev += 1
        self.cur = laenge(self.tour, self.d)
        self._merke()
        return True

    def abstieg(self) -> bool:
        """Bis zum bestätigten lokalen Optimum; False, wenn das Budget vorher endet (der angefangene Schritt wird dann nicht ausgeführt)."""
        m = self.tab.m
        while True:
            dl = self.tab.aenderungen(self.tour, self.d)
            if self.regel == "S":
                k = int(dl.argmin())
                gefunden = bool(dl[k] < -EPS)
                kosten = m
            else:
                besser = np.nonzero(dl < -EPS)[0]
                gefunden = len(besser) > 0
                if not gefunden:
                    k, kosten = -1, m
                elif self.regel == "F":
                    k = int(besser[0])
                    kosten = k + 1
                else:
                    kosten, k = rang_erster_zufaellig(self.rng, m, besser)
            if self.ev + kosten > self.bmax:
                return False
            self.ev += kosten
            if not gefunden:
                self.cur = laenge(self.tour, self.d)
                self.abstiege.append(self.ev)
                return True
            self.tour = self.tab.wende_an(self.tour, k)
            self.cur += float(dl[k])
            self.schritte += 1
            self._merke()

    def ils(self, stoerung: str, w: int):
        """Starttour, Abstieg, dann wiederholt: Störung (1 Auswertung), Abstieg, annehmen, wenn nicht länger; bis das Budget endet."""
        if not self.start() or not self.abstieg():
            return self
        while True:
            alt_tour, alt_len = self.tour, self.cur
            if self.ev + 1 > self.bmax:
                return self
            self.ev += 1
            self.tour = stoere(self.rng, self.tour, stoerung, w)
            self.cur = laenge(self.tour, self.d)
            self._merke()
            if not self.abstieg():
                return self
            if self.cur > alt_len + EPS:
                self.tour, self.cur = alt_tour, alt_len


def beste_bis(spur: list, grenze: int) -> float:
    """Beste Länge unter allen Einträgen der Spur mit Auswertungszahl ≤ grenze (unendlich, wenn es keinen gibt)."""
    wert = float("inf")
    for ev, laenge_ in spur:
        if ev > grenze:
            break
        wert = laenge_
    return wert


def abstandsmatrix(punkte: list) -> np.ndarray:
    return np.array(B.abstaende(punkte), dtype=float)
