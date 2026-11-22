"""Eigenschaften, die für jede Instanz gelten müssen (feste Zufalls-Seeds, 24 Instanzen)."""

import numpy as np
import pytest

import lvw_basis as B
import lvw_evaluation as E
import lvw_methods as M
import lvw_messung as MS
import lvw_rule as R
import lvw_search as S
from lvw_rng import SplitMix64

FAELLE = [(f, n, idx) for f in B.FAMILIEN for n in (12, 18, 26) for idx in (0, 1)]


@pytest.mark.parametrize("familie,n,idx", FAELLE)
def test_gleicher_seed_gleicher_lauf_und_budget_wird_nie_ueberschritten(familie, n, idx):
    _, d = S.instanz(familie, n, idx)
    for v in S.VERFAHREN:
        a = S.laufe(d, v, S.lauf_rng(familie, n, idx, S.konfig_nr(v), 0), 30_000)
        b = S.laufe(d, v, S.lauf_rng(familie, n, idx, S.konfig_nr(v), 0), 30_000)
        assert a.spur == b.spur and a.abstiege == b.abstiege and a.ev == b.ev <= 30_000
        assert a.best == min(laenge for _, laenge in a.spur)
        evs = [ev for ev, _ in a.spur]
        assert evs == sorted(evs) and all(x > y for (_, x), (_, y) in zip(a.spur, a.spur[1:]))   # die Spur wird nur besser


@pytest.mark.parametrize("familie,n,idx", FAELLE)
def test_groesseres_budget_verschlechtert_die_beste_tour_nie(familie, n, idx):
    _, d = S.instanz(familie, n, idx)
    for v in S.VERFAHREN:
        lauf = S.laufe(d, v, S.lauf_rng(familie, n, idx, S.konfig_nr(v), 1), 60_000)
        staende = [S.stand(lauf, g) for g in (1, 100, 2_000, 20_000, 60_000)]
        assert all(a[0] >= b[0] and a[1] <= b[1] for a, b in zip(staende, staende[1:]))


@pytest.mark.parametrize("familie,n,idx", FAELLE[:8])
def test_skalieren_der_koordinaten_aendert_die_zaehlung_nicht(familie, n, idx):
    punkte, d = S.instanz(familie, n, idx)
    d4 = M.abstandsmatrix([(4 * x, 4 * y) for x, y in punkte])       # Faktor 4: alle Abstände genau das Vierfache (Zweierpotenz)
    for nb in ("2", "2O"):
        assert S.erster_abstieg(d, nb, SplitMix64(5)) == S.erster_abstieg(d4, nb, SplitMix64(5))


@pytest.mark.parametrize("familie,n,idx", FAELLE[:8])
def test_endtour_des_ersten_abstiegs_ist_lokales_optimum(familie, n, idx):
    _, d = S.instanz(familie, n, idx)
    for nb in ("2", "2O"):
        lauf = M.Lauf(d, nb, "S", SplitMix64(3), 10**12)
        lauf.start()
        assert lauf.abstieg()
        assert M.tabelle(n, nb).aenderungen(lauf.tour, d).min() >= -M.EPS
        assert lauf.cur == pytest.approx(M.laenge(lauf.tour, d), rel=1e-12)
        assert sorted(lauf.tour.tolist()) == list(range(n))


def test_lauf_seeds_sind_je_verfahren_stoerbreite_und_lauf_verschieden():
    seeds = {S.lauf_rng("gleich", 30, 0, S.konfig_nr(v, w), lauf).state for v in S.VERFAHREN for w in (2, 3, 5, 9, 12, 16) for lauf in range(4)}
    assert len(seeds) == (2 + 6) * 4            # die Störbreite unterscheidet nur die ILS
    assert B.instanz_seed("gleich", 30, 0) not in seeds


def test_regret_ist_nie_negativ_und_das_beste_verfahren_hat_null():
    rng = SplitMix64(12)
    for _ in range(50):
        kosten = {v: rng.random() * 5 for v in S.VERFAHREN}
        r = R.regret(kosten)
        assert min(r.values()) == 0 and all(x >= 0 for x in r.values())
        assert min(R.regret_relativ({v: k + 1 for v, k in kosten.items()}).values()) == 0


def test_regret_des_favoriten_ist_das_kleinste_mittlere_regret():
    rng = SplitMix64(13)
    tabelle = [{v: rng.random() for v in S.VERFAHREN} for _ in range(20)]
    name, wert = R.favorit(tabelle)
    mittel = R.mittleres_regret(tabelle)
    assert wert == min(mittel.values()) and mittel[name] == wert


def test_regel_schwelle_liest_nur_das_budget():
    assert [R.wahl("schwelle", c) for c in (1, 2, 3, 15)] == ["hc2", "hc2", "ils", "ils"]
    assert [R.wahl(regel, 1) for regel in R.FESTE_REGELN] == list(R.FESTE_REGELN)
    assert R.wahl("familie", 15, "netz", {"netz": "hc2o"}) == "hc2o"


def test_auswertung_der_messung_ist_in_sich_stimmig(daten):
    for n in MS.N_LAUF:
        lu = E.luecken(daten, n)
        assert len(lu) == 4 * len(MS.LAUF_SAETZE) * MS.INSTANZEN_JE_SATZ
        for eintrag in lu.values():
            alle = [x for werte in eintrag["luecke"].values() for x in werte]
            assert min(alle) >= 0                                           # die Referenz ist die kürzeste Tour der Messung
            for werte in eintrag["luecke"].values():
                assert werte[0] >= werte[1] >= werte[2]                     # mehr Budget: nie schlechter
            for anteile in eintrag["ohne"].values():
                assert 1 >= anteile[0] >= anteile[1] >= anteile[2] >= 0
    for zelle in E.regelzellen(daten):
        for satz in MS.LAUF_SAETZE:
            assert min(m[0] for m in zelle["mittel"][satz].values()) >= 0
        for satz in E.BEWERTUNG:
            assert zelle["diff"][satz][zelle["beste_feste"]] == (0.0, 0.0)
            assert E.urteil_regel(zelle, zelle["beste_feste"], satz) == "Bezug"
        assert zelle["w_abgestimmt"] in MS.stoerbreiten(zelle["n"])
        # „Favorit je Familie“ ist auf den festen Instanzen nie schlechter als die beste feste Regel (dort gewählt)
        assert zelle["mittel"]["fest"]["familie"][0] <= zelle["mittel"]["fest"][zelle["beste_feste"]][0] + 1e-12


def test_abstimmung_waehlt_auf_festen_instanzen_das_minimum(daten):
    for z in E.abstimmung(daten):
        assert z["fest"][z["w_alle"]] == min(z["fest"].values())
        assert z["fest"][z["w_grob"]] == min(z["fest"][w] for w in S.W_GROB)
        assert z["fest"][z["w_alle"]] <= z["fest"][z["w_grob"]]
        assert (z["w_alle"] != z["w_grob"]) == z["verschoben"]
        for satz in E.BEWERTUNG:
            if not z["verschoben"]:
                assert z["diff"][satz] == (0.0, 0.0) and E.urteil_abstimmung(z, satz) == "dieselbe Wahl"


def test_stoerbreiten_sind_bei_n_staedten_wirksam():
    assert MS.stoerbreiten(30) == (2, 3, 5, 9) and MS.stoerbreiten(50) == (2, 3, 5, 9, 12, 16)
    assert MS.konfigurationen(30) == ("hc2", "hc2o", "ils2", "ils3", "ils5", "ils9")
    assert MS.zerlege("ils12") == ("ils", 12) and MS.zerlege("hc2o") == ("hc2o", S.W_STANDARD)
    # jenseits der Grenze (n − 2)//3 gibt eine größere Störbreite dieselben Züge
    tour = np.arange(30, dtype=np.int64)
    assert M.stoere(SplitMix64(1), tour, "db", 9).tolist() == M.stoere(SplitMix64(1), tour, "db", 16).tolist()
