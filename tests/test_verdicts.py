"""Verdikte als reine Funktionen: Schwellen und jede Zahl im Text an handgesetzten Zeilen; dazu die Urteile der eingefrorenen Messung."""

import lvw_evaluation as E
import lvw_messung as MS
import lvw_rule as R
import lvw_search as S


def _live(ohne, abstiege=(3, 3, 3, 3, 3, 3)):
    verfahren = {}
    for v in S.VERFAHREN:
        liste = list(abstiege)
        for i in range(ohne.get(v, 0)):
            liste[i] = 0
        verfahren[v] = {"erster": [100] * 6, "abstiege": liste, "laenge": [10.0] * 6, "ohne": ohne.get(v, 0), "luecke": 0.0}
    return {"budget": 30000, "verfahren": verfahren, "beste": 10.0}


def test_live_alle_laeufe_mit_abstieg_ist_beantwortbar():
    s = E.Settings(n=30, familie="cluster", je_stadt=1000, seed=7)
    art, text = E.verdict_live(s, _live({}))
    assert art == "success"
    assert "30 Städte, geclustert, Instanz 7, Budget 30.000 Auswertungen (1.000 je Stadt), 6 Läufe" in text
    assert "3,0 bei HC 2-opt / 3,0 bei HC 2-opt + Or-opt / 3,0 bei ILS" in text and "unter voll beantwortbar" in text


def test_live_ein_lauf_ohne_abstieg_reicht_fuer_die_warnung():
    s = E.Settings(n=30, familie="gleich", je_stadt=1000, seed=0)
    art, text = E.verdict_live(s, _live({"ils": 1}))
    assert art == "warning" and "0 von 6 bei HC 2-opt / 0 von 6 bei HC 2-opt + Or-opt / 1 von 6 bei ILS" in text
    art, text = E.verdict_live(s, _live({"hc2o": 6, "ils": 6}))
    assert art == "warning" and "6 von 6 bei HC 2-opt + Or-opt / 6 von 6 bei ILS" in text and "abgebrochener Abstieg" in text


def _kostenzeile(n, nb, median, beendet, starts=10):
    return {"n": n, "nachbarschaft": nb, "starts": starts, "median": median, "min": median, "max": median, "je_stadt": median / n,
            "beendet": dict(zip(E.BUDGETS_JE_STADT, beendet)), "gegen_median": median, "gegen_starts": starts,
            "gegen_beendet": dict(zip(E.BUDGETS_JE_STADT, beendet))}


def test_kosten_verdikt_nennt_grenzen_und_mediane():
    zeilen = []
    for n, b2, bo in ((20, (0, 10, 10), (0, 4, 10)), (30, (0, 10, 10), (0, 0, 10)), (100, (0, 0, 10), (0, 0, 0))):
        zeilen += [_kostenzeile(n, "2", 300 * n, b2), _kostenzeile(n, "2O", 2000 * n, bo)]
    assert E.kosten_grenzen(zeilen, "2", 1000) == ([100], [20, 30])
    assert E.kosten_grenzen(zeilen, "2O", 1000) == ([30, 100], [])
    art, text = E.verdict_kosten(zeilen)
    assert art == "info"
    assert "mit **2-opt** endet der erste Abstieg in jedem Start bei 20 / 30 Städten und in keinem Start bei 100 Städten" in text
    assert "mit **2-opt + Or-opt** endet der erste Abstieg in jedem Start bei keiner der gemessenen Stadtzahlen und in keinem Start bei 30 / 100 Städten" in text
    assert "9.000 Auswertungen bei 30 Städten (300 je Stadt) und 30.000 bei 100 (300 je Stadt)" in text


def _abstzeile(familie, stufe, w_grob, w_alle, frisch, gegen):
    fest = {2: 1.0, 3: 0.9, 5: 0.8, 9: 0.7, 12: 0.75, 16: 0.9}
    return {"familie": familie, "stufe": stufe, "fest": fest, "frisch": fest, "gegen": fest, "w_grob": w_grob, "w_alle": w_alle, "am_rand": w_grob == 9,
            "am_unteren_rand": w_grob == 2, "verschoben": w_alle != w_grob, "diff": {"frisch": frisch, "gegen": gegen}, "instanzen": 10, "instanzen_fest": 10}


NULL = (0.0, 0.0)


def test_urteil_einer_differenz_an_den_schwellen():
    assert E.urteil_differenz(0.0, 0.0) == "dieselbe Wahl"
    assert E.urteil_differenz(-0.21, 0.1) == "besser" and E.urteil_differenz(-0.20, 0.1) == "kein Unterschied"       # das Intervall berührt 0
    assert E.urteil_differenz(0.21, 0.1) == "schlechter" and E.urteil_differenz(0.20, 0.1) == "kein Unterschied"
    assert E.urteil_differenz(0.0, 0.1) == "kein Unterschied"


def test_urteil_der_nachschaerfung_je_satz():
    z = _abstzeile("gleich", 3, 9, 12, (-0.3, 0.1), (0.05, 0.1))
    assert E.urteil_abstimmung(z, "frisch") == "besser" and E.urteil_abstimmung(z, "gegen") == "kein Unterschied"
    assert E.urteil_abstimmung(_abstzeile("gleich", 3, 9, 9, NULL, NULL)) == "dieselbe Wahl"


def test_abstimmung_verdikt_zaehlt_die_zellen():
    zeilen = [
        _abstzeile("gleich", 3, 9, 12, (-0.30, 0.1), (-0.40, 0.1)), _abstzeile("cluster", 3, 9, 9, NULL, NULL), _abstzeile("gitter", 3, 5, 5, NULL, NULL),
        _abstzeile("netz", 3, 9, 16, (-0.30, 0.1), (0.05, 0.1)), _abstzeile("alle", 3, 9, 12, (-0.5, 0.01), (-0.5, 0.01)),
    ]
    c = E.zaehlung_abstimmung(zeilen)
    assert (c["zellen"], c["am_rand"], c["am_unteren_rand"], c["verschoben"], c["besser_in_beiden"]) == (4, 3, 0, 2, 1)
    assert c["frisch"] == {"besser": 2, "schlechter": 0, "kein Unterschied": 0, "dieselbe Wahl": 2}
    assert c["gegen"] == {"besser": 1, "schlechter": 0, "kein Unterschied": 1, "dieselbe Wahl": 2}
    art, text = E.verdict_abstimmung(zeilen, "gleich", 3)
    assert art == "warning"                                  # in beiden Sätzen besser
    assert "hat die Störbreite **9** die kleinste mittlere Lücke auf den 10 festen Instanzen (0,70 %), **am oberen Rand des Rasters**" in text
    assert "Die Nachschärfung wählt 12; ihre mittlere Lücke minus die der groben Wahl beträgt auf den frischen Instanzen −0,30 Prozentpunkte (± 0,20, zwei Standardfehler)" in text
    assert "in der Gegenprobe −0,40 (± 0,20): die Nachschärfung ist besser" in text
    assert "Wahl am oberen Rand in 3, Nachschärfung ändert die Wahl in 2; sie ist besser in 2 (frisch) und 1 (Gegenprobe), schlechter in 0 und 0, in beiden Sätzen besser in 1" in text
    art, text = E.verdict_abstimmung(zeilen, "netz", 3)
    assert art == "info" and "kein Unterschied festgestellt" in text          # nur in einem Satz besser: keine Warnung
    art, text = E.verdict_abstimmung(zeilen, "gitter", 3)
    assert art == "info" and "**5**" in text and "am oberen Rand des Rasters" not in text and "ändert die Wahl nicht" in text


def _regelzelle(n, stufe, beste, familie, schwelle, abstimmung, favoriten=None):
    """`familie`, `schwelle`, `abstimmung`: je (frisch, Gegenprobe) als (Differenz, Standardfehler)."""
    mittel = {satz: {regel: (0.5, 0.05) for regel in R.REGELN} for satz in ("fest", "frisch", "gegen")}
    mittel["fest"][beste], mittel["frisch"][beste], mittel["gegen"][beste] = (0.2, 0.02), (0.25, 0.03), (0.3, 0.03)
    diff = {}
    for i, satz in enumerate(("frisch", "gegen")):
        diff[satz] = {regel: (0.3, 0.05) for regel in R.REGELN}
        diff[satz][beste] = NULL
        diff[satz]["familie"], diff[satz]["schwelle"] = familie[i], schwelle[i]
    return {"n": n, "stufe": stufe, "favoriten": favoriten or {f: beste for f in MS.FAMILIEN}, "mittel": mittel, "beste_feste": beste, "diff": diff,
            "w_abgestimmt": 12, "abstimmung": {"frisch": abstimmung[0], "gegen": abstimmung[1]}, "instanzen": 40, "ohne": {v: 0.0 for v in S.VERFAHREN}}


def test_urteil_einer_regel_je_satz_und_bezug():
    z = _regelzelle(30, 3, "ils", (NULL, (0.21, 0.1)), ((-0.21, 0.1), (-0.20, 0.1)), (NULL, NULL))
    assert E.urteil_regel(z, "familie", "frisch") == "dieselbe Wahl" and E.urteil_regel(z, "familie", "gegen") == "schlechter"
    assert E.urteil_regel(z, "schwelle", "frisch") == "besser" and E.urteil_regel(z, "schwelle", "gegen") == "kein Unterschied"
    assert E.urteil_regel(z, "ils", "frisch") == "Bezug" and E.urteil_regel(z, "hc2", "gegen") == "schlechter"


def test_regel_verdikt_zaehlt_und_bleibt_bei_nicht_gesichert():
    b, k = (-0.3, 0.1), (0.05, 0.04)
    zellen = [
        _regelzelle(30, 1, "hc2", (NULL, NULL), (NULL, NULL), (k, k)),
        _regelzelle(30, 3, "ils", (k, b), (NULL, NULL), (b, b)),
        _regelzelle(50, 3, "ilsa", (b, b), ((0.3, 0.1), (0.3, 0.1)), (b, k), {"gleich": "ils", "cluster": "ils", "gitter": "hc2", "netz": "ils"}),
    ]
    c = E.zaehlung_regeln(zellen)
    assert c["familie"]["frisch"] == {"besser": 1, "schlechter": 0, "kein Unterschied": 1, "dieselbe Wahl": 1, "Bezug": 0}
    assert c["familie"]["gegen"]["besser"] == 2 and c["familie"]["besser_in_beiden"] == 1
    assert c["schwelle"]["frisch"]["dieselbe Wahl"] == 2 and c["schwelle"]["schlechter_in_beiden"] == 1
    assert c["ils"]["frisch"]["Bezug"] == 1 and c["ils"]["schlechter_in_beiden"] == 2
    assert c["abstimmung"]["frisch"]["besser"] == 2 and c["abstimmung"]["gegen"]["besser"] == 1 and c["abstimmung"]["besser_in_beiden"] == 1
    assert c["beste_feste"] == {"ils": 1, "ilsa": 1, "hc2": 1, "hc2o": 0} and c["ueber_schwelle"] == 3 and c["favorit_einheitlich"] == 2
    art, text = E.verdict_regeln(zellen, 30, 3)
    assert art == "info"
    assert "„immer ILS (Störbreite 5)“ (mittleres Regret 0,200 Prozentpunkte auf den festen, 0,250 auf den 40 frischen Instanzen, 0,300 in der Gegenprobe)" in text
    assert "„Favorit je Familie“ minus diese Regel: 0,050 Prozentpunkte (± 0,080) auf den frischen Instanzen, kein Unterschied festgestellt; −0,300 (± 0,200) in der Gegenprobe, besser" in text
    assert "besser als die beste feste Regel in 1 (frisch) und 2 (Gegenprobe), in beiden Sätzen in 1; schlechter in 0 und 0" in text
    assert "(hier 12)" in text and "in 2 (frisch) und 1 (Gegenprobe) Zellen, in beiden Sätzen in 1" in text
    assert "nicht gesichert" in text


def test_zahlformate():
    assert E.de(1.005, 2) in ("1,00", "1,01") and E.de(-0.5, 1) == "−0,5" and E.de(12.3456, 3) == "12,346"
    assert E.ganz(1234567) == "1.234.567" and E.ganz(999) == "999" and E.ganz(10530.6) == "10.531"


def test_urteile_der_eingefrorenen_messung_sind_bekannte_woerter(daten):
    zeilen = E.abstimmung(daten)
    for z in zeilen:
        for satz in E.BEWERTUNG:
            assert E.urteil_abstimmung(z, satz) in E.URTEILE
        assert E.verdict_abstimmung(zeilen, z["familie"], z["stufe"])[0] in ("info", "warning")
    zellen = E.regelzellen(daten)
    for z in zellen:
        assert E.verdict_regeln(zellen, z["n"], z["stufe"])[0] == "info"
        for regel in R.REGELN:
            for satz in E.BEWERTUNG:
                assert E.urteil_regel(z, regel, satz) in E.URTEILE + ("Bezug",)
