"""Randfälle: kleinste Instanzen, Gleichstände, entartete Eingaben, Grenzen der Regeln."""

import numpy as np
import pytest

import lvw_evaluation as E
import lvw_methods as M
import lvw_messung as MS
import lvw_rule as R
import lvw_search as S
from lvw_rng import SplitMix64


def test_fuenf_staedte_haben_fuenf_zweiopt_zuege_und_vier_staedte_zwei():
    assert M.tabelle(5, "2").m == 5 and M.tabelle(4, "2").m == 2


def test_vier_staedte_im_quadrat_die_gekreuzte_tour_wird_in_einem_schritt_entkreuzt():
    punkte = [(0, 0), (10, 0), (10, 10), (0, 10)]
    d = M.abstandsmatrix(punkte)
    lauf = M.Lauf(d, "2", "S", SplitMix64(1), 100)
    lauf.start([0, 2, 1, 3])                       # zwei Diagonalen
    assert lauf.abstieg() and lauf.schritte == 1 and lauf.cur == pytest.approx(40.0)
    assert lauf.ev == 1 + 2 * 2                    # Starttour, ein Durchgang mit Zug, ein Durchgang zur Bestätigung


def test_starttour_schon_optimal_kostet_einen_durchgang():
    punkte = [(0, 0), (10, 0), (10, 10), (0, 10)]
    lauf = M.Lauf(M.abstandsmatrix(punkte), "2", "S", SplitMix64(1), 100)
    lauf.start([0, 1, 2, 3])
    assert lauf.abstieg() and lauf.schritte == 0 and lauf.ev == 3 and lauf.abstiege == [3]


def test_doppelte_punkte_und_punkte_auf_einer_geraden_enden_ohne_fehler():
    gerade = M.abstandsmatrix([(i * 7, 0) for i in range(8)])
    doppelt = M.abstandsmatrix([(0, 0), (0, 0), (5, 5), (5, 5), (9, 1), (9, 1), (3, 8)])
    for d in (gerade, doppelt):
        for nb in ("2",):
            lauf = M.Lauf(d, nb, "S", SplitMix64(4), 10**6)
            lauf.start()
            assert lauf.abstieg()
            assert M.tabelle(d.shape[0], nb).aenderungen(lauf.tour, d).min() >= -M.EPS
    # auf der Geraden ist die optimale Tour hin und zurück: Länge 2 · 49
    lauf = S.laufe(gerade, "hc2", SplitMix64(4), 5000)
    assert lauf.best == pytest.approx(98.0)


def test_gleichstand_der_erste_zug_der_tabelle_gewinnt():
    """Vier Städte, ganzzahlige Abstände: d(0,2) = d(1,3) = 1, alle anderen 5. Von der Tour 0 1 2 3 (Länge 20) führen beide 2-opt-Züge
    auf Länge 12 (jeder ersetzt zwei Fünfer durch die zwei Einser): Gleichstand, der erste Zug der Tabelle (Plätze 0 und 2) gewinnt."""
    d = np.full((4, 4), 5.0)
    np.fill_diagonal(d, 0.0)
    d[0, 2] = d[2, 0] = d[1, 3] = d[3, 1] = 1.0
    tab = M.tabelle(4, "2")
    tour = np.array([0, 1, 2, 3], dtype=np.int64)
    assert tab.aenderungen(tour, d).tolist() == [-8.0, -8.0]
    lauf = M.Lauf(d, "2", "S", SplitMix64(1), 100)
    lauf.start([0, 1, 2, 3])
    assert lauf.abstieg() and lauf.cur == 12.0
    assert lauf.tour.tolist() == [0, 2, 1, 3] == tab.wende_an(tour, 0).tolist()


def test_unbekannte_namen_werden_abgelehnt():
    _, d = S.instanz("gleich", 10, 0)
    with pytest.raises(ValueError):
        S.laufe(d, "tabu", SplitMix64(1), 100)
    with pytest.raises(ValueError):
        R.wahl("orakel", 3)
    with pytest.raises(ValueError):
        R.wahl("familie", 3, "netz", None)
    with pytest.raises(ValueError):
        R.mittleres_regret([])
    with pytest.raises(ValueError):
        R.mittel_und_fehler([])


def test_favorit_bei_gleichstand_ist_das_erste_verfahren_der_tabelle():
    assert R.favorit([{"a": 1.0, "b": 1.0}, {"a": 2.0, "b": 2.0}]) == ("a", 0.0)
    assert R.favorit([{"b": 1.0, "a": 1.0}])[0] == "b"


def test_schwelle_ist_nicht_inklusiv_genau_drei_abstiegskosten_heisst_ils():
    assert R.wahl("schwelle", 3) == "ils" and R.wahl("schwelle", 2.999) == "hc2"


def test_ein_wert_hat_standardfehler_null_und_zwei_werte_den_halben_abstand():
    assert R.mittel_und_fehler([4.0]) == (4.0, 0.0)
    assert R.mittel_und_fehler([1.0, 3.0]) == (2.0, pytest.approx(1.0))


def test_median_bei_gerader_und_ungerader_zahl():
    assert MS.median([5]) == 5 and MS.median([1, 9]) == 5 and MS.median([3, 1, 2]) == 2 and MS.median([4, 1, 3, 2]) == 2.5


def test_kleinste_und_groesste_live_einstellung_laufen():
    for s in (E.Settings(n=20, familie="netz", je_stadt=100, seed=999999), E.Settings(n=20, familie="gitter", je_stadt=10000, seed=1)):
        erg = E.live(s)
        assert erg["budget"] == s.je_stadt * s.n
        for v in S.VERFAHREN:
            e = erg["verfahren"][v]
            assert len(e["abstiege"]) == E.LIVE_LAEUFE and 0 <= e["ohne"] <= E.LIVE_LAEUFE and e["luecke"] >= 0
        assert E.verdict_live(s, erg)[0] in ("success", "warning")


def test_budget_unter_einem_durchgang_meldet_kein_abstieg_beendet():
    s = E.Settings(n=20, familie="gleich", je_stadt=100, seed=0)       # 2.000 Auswertungen; ein Durchgang mit 2-opt + Or-opt kostet 1.570
    erg = E.live(s)
    assert erg["verfahren"]["hc2o"]["ohne"] == E.LIVE_LAEUFE and erg["verfahren"]["ils"]["ohne"] == E.LIVE_LAEUFE
    art, text = E.verdict_live(s, erg)
    assert art == "warning" and "abgebrochener Abstieg" in text
