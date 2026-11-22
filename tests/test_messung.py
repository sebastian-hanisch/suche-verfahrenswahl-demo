"""Die eingefrorene Messung: Aufbau, Stimmigkeit und eine Stichprobe neu gerechnet.

Neu gerechnet wird als Band (mindestens 90 % der Werte gleich): Die Rechnung nutzt nur `math.sqrt` ganzer Zahlen und einzelne Additionen,
die auf jeder Plattform gleich runden sollten; geprüft ist das nur unter Windows. Den exakten Vergleich macht `tools/lvw_make_messung.py --check`."""

import lvw_messung as MS
import lvw_methods as M


def _anteil_gleich(a, b):
    paare = list(zip(a, b))
    return sum(x == y for x, y in paare) / len(paare)


def _flach(eintrag):
    return [x for konfig in sorted(eintrag) for feld in ("laenge", "abstiege") for lauf in eintrag[konfig][feld] for x in lauf]


def test_meta_nennt_quelle_stand_und_voraussetzung(daten):
    for teil in (daten, daten["kosten"], daten["einheit"], daten["laeufe"]):
        assert set(teil["meta"]) == {"quelle", "stand", "voraussetzung"} and all(teil["meta"].values())


def test_kosten_zellen_sind_vollstaendig(daten):
    zellen = daten["kosten"]["zellen"]
    assert set(zellen) == {f"{n}|{f}|{s}" for n in MS.N_KOSTEN for f in MS.FAMILIEN for s in MS.KOSTEN_SAETZE}
    for schluessel, zelle in zellen.items():
        n = int(schluessel.split("|")[0])
        instanzen, starts = MS.kosten_umfang(n)
        for nb in MS.NACHBARSCHAFTEN:
            assert len(zelle[nb]["ev"]) == len(zelle[nb]["schritte"]) == instanzen * starts


def test_kosten_folgen_der_formel_eins_plus_schritte_plus_eins_mal_m(daten):
    for schluessel, zelle in daten["kosten"]["zellen"].items():
        n = int(schluessel.split("|")[0])
        for nb, m in (("2", M.m_zweiopt(n)), ("2O", M.m_vereinigung(n))):
            assert all(ev == 1 + (s + 1) * m for ev, s in zip(zelle[nb]["ev"], zelle[nb]["schritte"]))


def test_einheit_ist_der_median_der_vereinigung(daten):
    for n in MS.N_LAUF:
        assert daten["einheit"]["werte"][str(n)] == MS.einheit_aus(daten["kosten"]["zellen"], n)


def test_laeufe_zellen_sind_vollstaendig(daten):
    zellen = daten["laeufe"]["zellen"]
    assert set(zellen) == {f"{n}|{f}|{s}" for n in MS.N_LAUF for f in MS.FAMILIEN for s in MS.LAUF_SAETZE}
    for schluessel, zelle in zellen.items():
        n, _, satz = schluessel.split("|")
        assert sorted(int(i) for i in zelle) == [MS.LAUF_SAETZE[satz] + i for i in range(MS.INSTANZEN_JE_SATZ)]
        for eintrag in zelle.values():
            assert tuple(eintrag) == MS.konfigurationen(int(n))
            for konfig in eintrag.values():
                assert len(konfig["laenge"]) == len(konfig["abstiege"]) == MS.LAEUFE
                for laengen, abstiege in zip(konfig["laenge"], konfig["abstiege"]):
                    assert len(laengen) == len(abstiege) == len(MS.STUFEN)
                    assert laengen[0] >= laengen[1] >= laengen[2] > 0 and 0 <= abstiege[0] <= abstiege[1] <= abstiege[2]


def test_kosten_neu_gerechnet_im_band(daten):
    for n, familie, satz in ((20, "gleich", "haupt"), (30, "netz", "gegen")):
        neu = MS.miss_kosten(n, familie, satz)
        alt = daten["kosten"]["zellen"][f"{n}|{familie}|{satz}"]
        for nb in MS.NACHBARSCHAFTEN:
            assert _anteil_gleich(neu[nb]["ev"], alt[nb]["ev"]) >= 0.9
            assert abs(MS.median(neu[nb]["ev"]) - MS.median(alt[nb]["ev"])) <= 0.05 * MS.median(alt[nb]["ev"])


def test_laeufe_einer_instanz_neu_gerechnet_im_band(daten):
    n, familie, satz, idx = 30, "gitter", "frisch", 1002
    neu = MS.miss_instanz(familie, n, idx, daten["einheit"]["werte"][str(n)])
    alt = daten["laeufe"]["zellen"][f"{n}|{familie}|{satz}"][str(idx)]
    assert _anteil_gleich(_flach(neu), _flach(alt)) >= 0.9
