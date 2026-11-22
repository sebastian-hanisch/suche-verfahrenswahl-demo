"""Zähltest: die gezählten Auswertungen stimmen an Mini-Instanzen mit der Handzählung überein (Zählweise voll, steilster Abstieg).

Handzählung am Handbeispiel des Plans (sechs Städte, Manhattan-Abstände, Starttour 0 2 1 3 5 4, Länge 24): 2-opt hat n(n − 3)/2 = 9 Züge.
Der Abstieg führt zwei Züge aus (24 → 20 → 18) und braucht einen dritten Durchgang ohne Verbesserung: 3 · 9 = 27 Auswertungen für die Züge,
dazu 1 für die Starttour, zusammen 28."""

import numpy as np

import lvw_methods as M
import lvw_search as S
from lvw_rng import SplitMix64

from conftest import HAND_START


def _lauf(d, nb, bmax, seed=1):
    return M.Lauf(d, nb, "S", SplitMix64(seed), bmax)


def test_zugzahlen_der_formel():
    assert [M.m_zweiopt(n) for n in (6, 30, 100)] == [9, 405, 4850]
    assert [M.m_vereinigung(n) for n in (12, 30, 50)] == [414, 4005, 12175]
    assert M.tabelle(6, "2").m == 9 and M.tabelle(30, "2").m == 405 and M.tabelle(30, "2O").m == 4005


def test_handbeispiel_drei_durchgaenge_zu_je_neun_plus_starttour(hand_d):
    lauf = _lauf(hand_d, "2", 10**9)
    assert lauf.start(HAND_START) and lauf.cur == 24
    assert lauf.abstieg()
    assert lauf.schritte == 2 and lauf.cur == 18
    assert lauf.ev == 1 + 3 * 9 == 28
    assert lauf.abstiege == [28]
    assert [ev for ev, _ in lauf.spur] == [1, 1 + 9, 1 + 18] and [laenge for _, laenge in lauf.spur] == [24, 20, 18]


def test_budget_genau_ausreichend_und_um_eins_zu_klein(hand_d):
    genau = _lauf(hand_d, "2", 28)
    genau.start(HAND_START)
    assert genau.abstieg() and genau.ev == 28
    knapp = _lauf(hand_d, "2", 27)
    knapp.start(HAND_START)
    assert not knapp.abstieg()                       # der dritte Durchgang passt nicht mehr: kein bestätigtes Optimum
    assert knapp.ev == 19 and knapp.schritte == 2 and knapp.abstiege == [] and knapp.cur == 18


def test_budget_kleiner_als_ein_durchgang_fuehrt_keinen_schritt_aus(hand_d):
    lauf = _lauf(hand_d, "2", 9)                     # 1 für den Start, es bleiben 8 < 9
    lauf.start(HAND_START)
    assert not lauf.abstieg() and lauf.ev == 1 and lauf.schritte == 0 and lauf.best == 24


def test_budget_null_erlaubt_nicht_einmal_die_starttour(hand_d):
    lauf = _lauf(hand_d, "2", 0)
    assert not lauf.start(HAND_START) and lauf.ev == 0 and lauf.spur == []


def test_neustart_zaehlt_eins_und_hill_climbing_schoepft_das_budget_nie_ueber(hand_d):
    for bmax in (0, 1, 9, 10, 28, 29, 57, 200, 1000):
        lauf = S.laufe(hand_d, "hc2", SplitMix64(7), bmax)
        assert lauf.ev <= bmax
        # jede Auswertung ist eine Starttour (1) oder Teil eines ganzen Durchgangs (9)
        starts = len(lauf.abstiege) + (1 if lauf.ev > (lauf.abstiege[-1] if lauf.abstiege else 0) else 0)
        assert (lauf.ev - starts) % 9 == 0


def test_stoerung_zaehlt_eins():
    """ILS: Auswertungen = 1 Starttour + 1 je Störung + M je Durchgang. Die Durchgänge zählt ein Umschlag um die Zugbewertung; es bleibt
    genau eine Auswertung je Störung, und Störungen gibt es so viele wie beendete Abstiege (eine weniger, wenn das Budget nach einem Abstieg endet)."""
    _, d = S.instanz("gleich", 12, 0)
    tab = M.tabelle(12, "2O")
    for bmax in (5000, 20000, 20001, 77777):
        durchgaenge = {"zahl": 0}
        original = tab.aenderungen

        def gezaehlt(tour, matrix, original=original, durchgaenge=durchgaenge):
            durchgaenge["zahl"] += 1
            return original(tour, matrix)

        tab.aenderungen = gezaehlt
        try:
            lauf = S.laufe(d, "ils", SplitMix64(9), bmax, 3)
        finally:
            del tab.aenderungen
        assert lauf.ev <= bmax
        # der letzte bewertete Durchgang wird nicht gezählt, wenn er nicht mehr ins Budget passte
        for bezahlte in (durchgaenge["zahl"], durchgaenge["zahl"] - 1):
            stoerungen = lauf.ev - 1 - bezahlte * tab.m
            if stoerungen in (len(lauf.abstiege) - 1, len(lauf.abstiege)) and stoerungen >= 0:
                break
        else:
            raise AssertionError((bmax, lauf.ev, durchgaenge["zahl"], len(lauf.abstiege)))


def test_erster_abstieg_kostet_eins_plus_schritte_plus_eins_mal_m():
    for n, nb in ((12, "2"), (12, "2O"), (30, "2"), (30, "2O")):
        _, d = S.instanz("gleich", n, 3)
        ev, schritte = S.erster_abstieg(d, nb, SplitMix64(11))
        assert ev == 1 + (schritte + 1) * M.tabelle(n, nb).m


def test_unabhaengiger_zaehler_jede_bewertung_eines_zugs_liest_die_matrix():
    """Zählender Umschlag um die Zugbewertung: die Zahl der bewerteten Züge ist die Zahl der Auswertungen minus die Starttouren und Störungen."""
    _, d = S.instanz("cluster", 14, 2)
    zaehler = {"zuege": 0}
    tab = M.tabelle(14, "2O")
    original = tab.aenderungen

    def gezaehlt(tour, matrix):
        dl = original(tour, matrix)
        zaehler["zuege"] += len(dl)
        return dl

    tab.aenderungen = gezaehlt
    try:
        lauf = M.Lauf(d, "2O", "S", SplitMix64(5), 10**9)
        lauf.start()
        lauf.abstieg()
    finally:
        del tab.aenderungen
    assert zaehler["zuege"] == lauf.ev - 1
    assert np.isclose(lauf.cur, M.laenge(lauf.tour, d))
