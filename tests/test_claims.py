"""Claims: jede Zahl der README aus der eigenen Messung wird aus `data/lvw_messung.json` neu erzeugt und verglichen.

Die Blöcke zwischen den Marken schreibt `tools/lvw_readme_tabellen.py`; hier werden sie neu erzeugt. Dazu die Einzelzahlen des Fließtexts
und die Sätze, die die Karte aus dieser Demo zitiert."""

from pathlib import Path

import pytest

import lvw_evaluation as E
import lvw_karte as K
import lvw_messung as MS
import lvw_methods as M
import lvw_readme_tabellen as T

WURZEL = Path(__file__).resolve().parent.parent
README = (WURZEL / "README.md").read_text(encoding="utf-8").replace("\r\n", "\n")


@pytest.mark.parametrize("name", list(T.BLOECKE))
def test_block_der_readme_ist_aus_der_messung_erzeugt(name, daten, karte):
    assert T.im_readme(README, name) == T.BLOECKE[name](daten, karte)


def test_kurzfassung_kosten(daten):
    kosten = E.kosten_zeilen(daten)
    med = {(z["n"], z["nachbarschaft"]): z["median"] for z in kosten}
    assert [med[(n, "2")] for n in (30, 50, 100, 200)] == [10531, 55226, 509251, 4383251]
    assert [med[(n, "2O")] for n in (30, 50, 100, 200)] == [76096, 438301, 4355401, 39748201]
    assert E.kosten_grenzen(kosten, "2", 1000) == ([60, 100, 200], [20, 30, 40])
    assert E.kosten_grenzen(kosten, "2O", 1000) == ([30, 40, 50, 60, 100, 200], [])
    assert E.kosten_grenzen(kosten, "2", 10000) == ([200], [20, 30, 40, 50, 60, 100])
    assert E.kosten_grenzen(kosten, "2O", 10000) == ([60, 100, 200], [20, 30, 40])
    z50 = E.kosten_zeile(kosten, 50, "2")
    assert (z50["beendet"][1000], z50["starts"], z50["gegen_beendet"][1000]) == (23, 120, 10)
    assert [E.kosten_zeile(kosten, n, "2")["starts"] for n in (60, 100, 200)] == [120, 40, 12]
    assert daten["einheit"]["werte"] == {"30": 76096, "50": 438301}


def test_lesebeispiel_hundert_staedte(daten):
    z = E.kosten_zeile(E.kosten_zeilen(daten), 100, "2")
    assert E.ganz(z["median"]) == "509.251" and E.ganz(z["je_stadt"]) == "5.093" and z["beendet"][1000] == 0 and z["starts"] == 40
    assert "509.251 Auswertungen, das sind 5.093 je Stadt" in README and "in jedem der 40 Starts" in README


def test_kurzfassung_stoerbreite(daten):
    c = E.zaehlung_abstimmung(E.abstimmung(daten))
    assert (c["zellen"], c["am_rand"], c["am_unteren_rand"], c["verschoben"]) == (12, 9, 0, 10)
    assert (c["frisch"]["besser"], c["gegen"]["besser"], c["besser_in_beiden"]) == (1, 0, 0)
    assert (c["frisch"]["schlechter"], c["gegen"]["schlechter"]) == (0, 0)


def test_kurzfassung_regeln(daten):
    zellen = E.regelzellen(daten)
    c = E.zaehlung_regeln(zellen)
    assert c["zellen"] == 6 and c["beste_feste"] == {"ils": 0, "ilsa": 2, "hc2": 4, "hc2o": 0}
    assert (c["ils"]["frisch"]["schlechter"], c["ils"]["gegen"]["schlechter"], c["ils"]["schlechter_in_beiden"]) == (4, 3, 3)
    assert (c["familie"]["frisch"]["besser"], c["familie"]["gegen"]["besser"], c["familie"]["besser_in_beiden"]) == (2, 1, 0)
    assert (c["familie"]["frisch"]["schlechter"], c["familie"]["gegen"]["schlechter"]) == (0, 0)
    assert c["schwelle"]["schlechter_in_beiden"] == 2 and c["schwelle"]["frisch"]["besser"] == c["schwelle"]["gegen"]["besser"] == 0
    assert (c["abstimmung"]["frisch"]["besser"], c["abstimmung"]["gegen"]["besser"], c["abstimmung"]["besser_in_beiden"]) == (2, 2, 2)
    assert c["ueber_schwelle"] == 4 and c["favorit_einheitlich"] == 0
    assert {(z["n"], z["w_abgestimmt"]) for z in zellen} == {(30, 9), (50, 12)}          # „bei 50 Städten in allen drei Budgets 12, bei 30 Städten 9“


def test_einzelzahlen_der_korrekturtabelle_stehen_in_der_readme():
    for text in ("10.531 (120 Starts, vier Familien", "509.251 und 4.383.251 im Median (2-opt); mit 2-opt + Or-opt 4.355.401 und 39.748.201",
                 "Randlage in 9 von 12 Zellen", "besser in 1 Zelle frisch, 0 in der Gegenprobe", "in keiner der 6 Zellen die beste feste Regel; erst die abgestimmte Fassung ist es in 2",
                 "in 2 Zellen in beiden Sätzen schlechter"):
        assert text in README, text


def test_zugzahlen_im_modellabschnitt():
    assert (M.m_zweiopt(30), M.m_zweiopt(100), M.m_vereinigung(30), M.m_vereinigung(50)) == (405, 4850, 4005, 12175)
    assert "also 405 bei 30 und 4.850 bei 100 Städten" in README and "also 4.005 bei 30 und 12.175 bei 50" in README


def test_umfang_der_messung_wie_in_der_methodik(daten):
    assert MS.N_KOSTEN == (20, 30, 40, 50, 60, 100, 200)
    assert [MS.kosten_umfang(n) for n in (60, 100, 200)] == [(10, 3), (5, 2), (3, 1)]
    assert MS.stoerbreiten(50) == (2, 3, 5, 9, 12, 16) and MS.LAEUFE == 4 and MS.INSTANZEN_JE_SATZ == 10 and E.LIVE_LAEUFE == 6
    assert MS.LAUF_SAETZE == {"fest": 0, "frisch": 1000, "gegen": 2000}
    teile = 7 + len(MS.N_LAUF) * len(MS.FAMILIEN) * len(MS.LAUF_SAETZE)
    assert teile == 31 and "nennt die 31 Teile" in README


def test_saetze_die_die_karte_aus_dieser_demo_zitiert_stehen_in_der_kurzfassung(daten, karte):
    kurz = K.glatt(T.block_kurz(daten, karte))
    eigene = [b for z in karte["zeilen"] for q in z["quellen"] if q.get("demo") == K.EIGENE_DEMO for b in q["belege"]]
    assert len(eigene) >= 10
    for beleg in eigene:
        assert K.glatt(beleg) in kurz, beleg


def test_karte_zaehlung_in_der_kurzfassung(karte):
    zk = K.zaehlung(karte)
    assert (zk["zeilen"], zk["gemessen"], zk["nicht gesichert"], zk["Vormessung"], zk["nicht gemessen"]) == (16, 10, 4, 1, 1)
    assert zk["unter_voll"] == {"gemessen": 14, "nicht gemessen": 1, "gegenstandslos": 1}
