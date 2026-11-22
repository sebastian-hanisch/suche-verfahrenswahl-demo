"""Orakel-Tests: der Kern gegen einen anderen Rechenweg.

* Steilster 2-opt-Abstieg: langsame Fassung, die jede Nachbartour als Liste bildet und ihre Länge ganz neu summiert (keine Zugtabelle,
  keine Längenänderung), gegen `Lauf.abstieg` (Endtour, Schritte, Auswertungen).
* Vereinigung 2-opt + Or-opt: Zugmenge gegen eine Aufzählung über Kantenmengen nach der Definition; die Längenänderung jedes Zugs gegen die
  volle Neubewertung; die Endtour ist ein Optimum der aufgezählten Nachbarschaft.
* Beste Tour: Held-Karp (dynamische Programmierung) gegen die Aufzählung aller Touren und gegen lange Läufe der drei Verfahren.
* Double-Bridge: vier neue Kanten (Kantenmengen).
* Regret: Handbeispiel des Plans in Brüchen.
* Stände eines langen Laufs gegen einen eigenen Lauf mit dem kleinen Budget.
* Median und Standardfehler gegen `statistics`.
"""

import itertools
import statistics
from fractions import Fraction as Fr

import numpy as np
import pytest

import lvw_methods as M
import lvw_messung as MS
import lvw_rule as R
import lvw_search as S
from lvw_rng import SplitMix64


def _laenge(tour, d):
    return sum(d[tour[i]][tour[(i + 1) % len(tour)]] for i in range(len(tour)))


def _kanten(tour):
    n = len(tour)
    return frozenset(frozenset((tour[i], tour[(i + 1) % n])) for i in range(n))


def _langsamer_abstieg(tour, d):
    """Steilster 2-opt-Abstieg ohne Zugtabelle: jede Nachbartour wird gebildet und ganz neu bewertet. Reihenfolge der Nachbarn wie im Kopf des
    Kerns beschrieben: Plätze (i, j) aufsteigend, Umkehr der Plätze i+1..j, ohne das Paar (0, n − 1). Gleichstand: der erste."""
    n = len(tour)
    tour = list(tour)
    schritte = bewertet = 0
    while True:
        aktuell = _laenge(tour, d)
        beste, beste_laenge = None, float("inf")
        for i in range(n):
            for j in range(i + 2, n):
                if i == 0 and j == n - 1:
                    continue
                nachbar = tour[: i + 1] + tour[i + 1 : j + 1][::-1] + tour[j + 1 :]
                bewertet += 1
                wert = _laenge(nachbar, d)
                if wert < beste_laenge:
                    beste, beste_laenge = nachbar, wert
        if beste_laenge >= aktuell - 1e-9:
            return tour, schritte, bewertet
        tour = beste
        schritte += 1


@pytest.mark.parametrize("familie,n,idx", [("gleich", 8, 0), ("gleich", 12, 1), ("cluster", 15, 2), ("gitter", 16, 0), ("netz", 20, 4), ("gleich", 25, 7)])
def test_zweiopt_abstieg_gegen_langsame_fassung_mit_voller_neubewertung(familie, n, idx):
    _, d = S.instanz(familie, n, idx)
    dl = d.tolist()
    for start_seed in range(3):
        lauf = M.Lauf(d, "2", "S", SplitMix64(100 + start_seed), 10**12)
        lauf.start()
        start = lauf.tour.tolist()
        lauf.abstieg()
        tour, schritte, bewertet = _langsamer_abstieg(start, dl)
        assert lauf.schritte == schritte
        assert lauf.ev == 1 + bewertet
        assert _kanten(lauf.tour.tolist()) == _kanten(tour)
        assert lauf.cur == pytest.approx(_laenge(tour, dl), rel=1e-12)


def _nachbarn_nach_definition(n):
    """Kantenmengen aller Nachbartouren der Identität: 2-opt (Umkehr eines Abschnitts) und Or-opt (Abschnitt von 1 bis 3 Städten in eine andere
    Lücke, beide Richtungen), jede Nachbartour einmal, die Tour selbst nicht."""
    basis = list(range(n))
    eigen = _kanten(basis)
    zwei, alle = set(), set()
    for i in range(n):
        for j in range(i + 1, n):
            t = basis[:i] + basis[i : j + 1][::-1] + basis[j + 1 :]
            if _kanten(t) != eigen:
                zwei.add(_kanten(t))
    alle |= zwei
    for laenge in (1, 2, 3):
        for a in range(n):
            stueck = [(a + k) % n for k in range(laenge)]
            rest = [x for x in ((a + laenge + k) % n for k in range(n - laenge))]
            for luecke in range(len(rest)):
                for richtung in (stueck, stueck[::-1]):
                    t = rest[: luecke + 1] + richtung + rest[luecke + 1 :]
                    if _kanten(t) != eigen:
                        alle.add(_kanten(t))
    return zwei, alle


@pytest.mark.parametrize("n", [10, 11, 13])
def test_zugmengen_gegen_aufzaehlung_ueber_kantenmengen(n):
    zwei, alle = _nachbarn_nach_definition(n)
    assert len(zwei) == n * (n - 3) // 2 == M.tabelle(n, "2").m
    assert len(alle) == n * (11 * n - 63) // 2 == M.tabelle(n, "2O").m
    basis = list(range(n))
    assert {_kanten(M._wende_roh(basis, z)) for z in M.tabelle(n, "2").zuege} == zwei
    assert {_kanten(M._wende_roh(basis, z)) for z in M.tabelle(n, "2O").zuege} == alle


def test_laengenaenderung_jedes_zugs_gegen_volle_neubewertung():
    for n, familie in ((10, "gleich"), (13, "netz")):
        _, d = S.instanz(familie, n, 1)
        tab = M.tabelle(n, "2O")
        rng = SplitMix64(21)
        perm = list(range(n))
        rng.shuffle(perm)
        tour = np.array(perm, dtype=np.int64)
        dl = tab.aenderungen(tour, d)
        basis = _laenge(perm, d.tolist())
        for k in range(tab.m):
            neu = tab.wende_an(tour, k).tolist()
            assert dl[k] == pytest.approx(_laenge(neu, d.tolist()) - basis, abs=1e-6)


def test_endtour_der_vereinigung_ist_optimum_der_aufgezaehlten_nachbarschaft():
    n = 11
    _, alle = _nachbarn_nach_definition(n)
    _, d = S.instanz("cluster", n, 5)
    ev, _ = S.erster_abstieg(d, "2O", SplitMix64(2))
    lauf = M.Lauf(d, "2O", "S", SplitMix64(2), 10**12)
    lauf.start()
    lauf.abstieg()
    assert lauf.ev == ev
    end = lauf.tour.tolist()
    # Nachbarn der Endtour: die Kantenmengen der Identität, umbenannt mit der Endtour
    for kanten in alle:
        nachbar_laenge = sum(d[end[a], end[b]] for a, b in (tuple(k) for k in kanten))
        assert nachbar_laenge >= lauf.cur - 1e-9


def _held_karp(d):
    n = len(d)
    beste = {(1, 0): 0.0}
    for groesse in range(2, n + 1):
        for teil in itertools.combinations(range(1, n), groesse - 1):
            maske = 1 | sum(1 << k for k in teil)
            for letzter in teil:
                vorher = maske ^ (1 << letzter)
                kandidaten = [beste[(vorher, k)] + d[k][letzter] for k in ((0,) if vorher == 1 else teil) if k != letzter and (vorher, k) in beste]
                beste[(maske, letzter)] = min(kandidaten)
    voll = (1 << n) - 1
    return min(beste[(voll, k)] + d[k][0] for k in range(1, n))


def test_held_karp_gegen_aufzaehlung_aller_touren():
    _, d = S.instanz("gleich", 7, 0)
    dl = d.tolist()
    kuerzeste = min(_laenge((0,) + p, dl) for p in itertools.permutations(range(1, 7)))
    assert _held_karp(dl) == pytest.approx(kuerzeste, rel=1e-12)


@pytest.mark.parametrize("familie,idx", [("gleich", 0), ("cluster", 1), ("gitter", 2), ("netz", 3)])
def test_lange_laeufe_unterbieten_held_karp_nie_und_treffen_es(familie, idx):
    n = 10
    _, d = S.instanz(familie, n, idx)
    optimum = _held_karp(d.tolist())
    treffer = 0
    for v in S.VERFAHREN:
        lauf = S.laufe(d, v, S.lauf_rng(familie, n, idx, S.konfig_nr(v), 0), 60 * M.m_vereinigung(n))
        assert lauf.best >= optimum - 1e-6
        treffer += lauf.best <= optimum + 1e-6
    assert treffer >= 2          # gemessen beim Bau: 3 von 3 in allen vier Instanzen; das Band lässt einen Ausfall zu


def test_double_bridge_hat_vier_neue_kanten():
    rng = SplitMix64(17)
    for n in (12, 30, 50):
        tour = np.arange(n, dtype=np.int64)
        for w in S.W_GROB + S.W_FEIN:
            neu = M.stoere(rng, tour, "db", w)
            assert sorted(neu.tolist()) == list(range(n))
            assert len(_kanten(neu.tolist()) - _kanten(tour.tolist())) == 4


def test_regret_handbeispiel_des_plans_in_bruechen():
    """Drei Verfahren, vier Instanzen, ganzzahlige Kosten. Unter „voll“ ist A Favorit mit (10/190 + 2/148 + 2/118)/4; unter „Listen“ ist C
    überall am besten (Regret 0) und A hat 4/100, 22/192, 8/150, 8/118: der Favorit wechselt mit der Zählweise."""
    voll = [{"A": Fr(100), "B": Fr(102), "C": Fr(110)}, {"A": Fr(200), "B": Fr(190), "C": Fr(205)},
            {"A": Fr(150), "B": Fr(160), "C": Fr(148)}, {"A": Fr(120), "B": Fr(118), "C": Fr(130)}]
    listen = [{"A": Fr(104), "B": Fr(101), "C": Fr(100)}, {"A": Fr(214), "B": Fr(196), "C": Fr(192)},
              {"A": Fr(158), "B": Fr(152), "C": Fr(150)}, {"A": Fr(126), "B": Fr(120), "C": Fr(118)}]
    assert R.favorit(voll, relativ=True) == ("A", (Fr(10, 190) + Fr(2, 148) + Fr(2, 118)) / 4)
    assert R.favorit(listen, relativ=True) == ("C", Fr(0))
    assert [R.regret_relativ(z)["A"] for z in listen] == [Fr(4, 100), Fr(22, 192), Fr(8, 150), Fr(8, 118)]
    assert R.regret(voll[1]) == {"A": Fr(10), "B": Fr(0), "C": Fr(15)}


@pytest.mark.parametrize("verfahren", S.VERFAHREN)
def test_stand_eines_langen_laufs_gegen_eigenen_lauf_mit_kleinem_budget(verfahren):
    _, d = S.instanz("gleich", 15, 6)
    gross = S.laufe(d, verfahren, SplitMix64(31), 400_000)
    for grenze in (1, 500, 5_000, 31_337, 100_000, 400_000):
        klein = S.laufe(d, verfahren, SplitMix64(31), grenze)
        assert S.stand(gross, grenze) == (klein.best, len(klein.abstiege))


def test_median_und_standardfehler_gegen_statistics():
    rng = SplitMix64(8)
    for m in (1, 2, 5, 12):
        werte = [rng.random() * 10 for _ in range(m)]
        assert MS.median(werte) == pytest.approx(statistics.median(werte))
        mittel, fehler = R.mittel_und_fehler(werte)
        assert mittel == pytest.approx(statistics.fmean(werte))
        assert fehler == pytest.approx(statistics.stdev(werte) / m**0.5 if m > 1 else 0.0)
