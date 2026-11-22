"""Die Entscheidungskarte: Regeln der Karte, jede Zahl mit Beleg, jeder Beleg wörtlich in der README der Quell-Demo.

Die README einer Quell-Demo wird gelesen, solange ihr Ordner neben dieser Demo liegt; sonst (etwa in der CI) überspringt sich die Prüfung
dieser Quelle. Belege aus Berichten der Vormessung werden gegen den Planungsordner geprüft, wenn er daneben liegt."""

from pathlib import Path

import pytest

import lvw_karte as K

WURZEL = Path(__file__).resolve().parent.parent
PLANUNG = WURZEL.parent / "landschaften-planung"
QUELL_DEMOS = ("landschaft-messen-demo", "einzugsgebiete-demo", "plateaus-landschaft-demo", "trichter-demo", "nachbarschaft-landschaft-demo",
               "auswahl-lohnt-demo", "einstellen-lohnt-demo", "vergleich-kippt-demo")


def test_karte_haelt_ihre_regeln_ein(karte):
    assert K.pruefe(karte) == []
    assert K.zahlen(karte["fusszeile"]) <= K.zahlen(" ".join(K.belege(karte["fuss"])))
    assert [z["nr"] for z in karte["zeilen"]] == [str(i) for i in range(1, len(karte["zeilen"]) + 1)]


def test_pruefe_findet_verstoesse():
    gut = {"nr": "1", "frage": "F?", "antwort": "in 3 von 18 Zellen", "stufe": "gemessen", "voraussetzung": "n = 30", "zaehlweise": "voll",
           "abstiegsregel": "steilster Abstieg", "unter_voll": "gemessen",
           "quellen": [{"demo": "x-demo", "abschnitt": "Befunde", "belege": ["in 3 von 18 Zellen bei n = 30"]}]}
    assert K.pruefe({"zeilen": [gut]}) == []
    assert any("ohne Beleg: 19" in f for f in K.pruefe({"zeilen": [{**gut, "antwort": "in 3 von 19 Zellen"}]}))
    assert any("unbekannte Stufe" in f for f in K.pruefe({"zeilen": [{**gut, "stufe": "sicher"}]}))
    assert any("Feld „zaehlweise“" in f for f in K.pruefe({"zeilen": [{**gut, "zaehlweise": ""}]}))
    assert any("nicht eindeutig" in f for f in K.pruefe({"zeilen": [gut, gut]}))
    assert any("sagt es nicht" in f for f in K.pruefe({"zeilen": [{**gut, "stufe": "nicht gesichert"}]}))
    vor = {**gut, "stufe": "Vormessung", "quellen": [{"vormessung": "V.md", "abschnitt": "A", "belege": ["in 3 von 18 Zellen bei n = 30"]}]}
    assert any(K.MARKE_VORMESSUNG in f for f in K.pruefe({"zeilen": [vor]}))
    assert K.pruefe({"zeilen": [{**vor, "antwort": f"in 3 von 18 Zellen ({K.MARKE_VORMESSUNG})"}]}) == []
    assert any("ohne gebaute Demo" in f for f in K.pruefe({"zeilen": [{**vor, "stufe": "gemessen", "antwort": f"3 von 18 ({K.MARKE_VORMESSUNG})"}]}))


def test_zahlen_lesen_keine_ziffern_aus_verfahrensnamen():
    assert K.zahlen("2-opt in 27 von 36 Zellen, 3-opt in 0; Lücke 75,72 %, 800.000 Auswertungen") == {"27", "36", "0", "75,72", "800.000"}


@pytest.mark.parametrize("demo", QUELL_DEMOS + (K.EIGENE_DEMO,))
def test_jeder_beleg_steht_woertlich_in_der_readme_der_quell_demo(karte, demo):
    readme = WURZEL.parent / demo / "README.md"
    if not readme.exists():
        pytest.skip(f"{demo} liegt nicht neben dieser Demo")
    text = K.glatt(readme.read_text(encoding="utf-8"))
    gesucht = [(z["nr"], b) for z in karte["zeilen"] + [karte["fuss"]] for q in z["quellen"] if q.get("demo") == demo for b in q["belege"]]
    fehlt = [(nr, b) for nr, b in gesucht if K.glatt(b) not in text]
    assert not fehlt, fehlt


def test_jede_gebaute_demo_der_reihe_ist_quelle_mindestens_einer_zeile(karte):
    genannt = {q.get("demo") for z in karte["zeilen"] + [karte["fuss"]] for q in z["quellen"]}
    assert set(QUELL_DEMOS) <= genannt
    assert set(karte["titel"]) == set(QUELL_DEMOS) | {K.EIGENE_DEMO}


def test_belege_der_vormessung_stehen_im_bericht(karte):
    gesucht = [(q["vormessung"], b) for z in karte["zeilen"] for q in z["quellen"] if q.get("vormessung") for b in q["belege"]]
    assert gesucht
    if not PLANUNG.exists():
        pytest.skip("der Planungsordner liegt nicht neben dieser Demo")
    for datei, beleg in gesucht:
        assert K.glatt(beleg) in K.glatt((PLANUNG / datei).read_text(encoding="utf-8")), (datei, beleg)


def test_auswahl_und_landschaftsmerkmale_stehen_als_nicht_gesichert(karte):
    for stichwort in ("Auswählen", "Landschaftsmerkmale"):
        zeilen = [z for z in karte["zeilen"] if stichwort in z["frage"]]
        assert zeilen and all(z["stufe"] == "nicht gesichert" for z in zeilen), stichwort


def test_zaehlung_der_karte(karte):
    zk = K.zaehlung(karte)
    assert zk["zeilen"] == len(karte["zeilen"]) == sum(zk[s] for s in K.STUFEN)
    assert zk["Vormessung"] >= 1 and zk["nicht gemessen"] >= 1
    assert sum(zk["unter_voll"].values()) == zk["zeilen"]


def test_tabellen_der_karte_nennen_jede_zeile_und_jede_fundstelle(karte):
    kurz, quellen = K.kurztabelle(karte), K.quellentabelle(karte)
    for z in karte["zeilen"]:
        assert f"| {z['nr']} | {z['frage']} |" in kurz
        assert z["zaehlweise"] in quellen and z["abstiegsregel"] in quellen
        for q in z["quellen"]:
            assert q["abschnitt"] in quellen
    assert "|" not in "".join(z["antwort"] + z["voraussetzung"] + z["zaehlweise"] + z["abstiegsregel"] for z in karte["zeilen"])


def test_karte_und_readme_dieser_demo_stimmen_ueberein(karte):
    readme = (WURZEL / "README.md").read_text(encoding="utf-8")
    assert K.kurztabelle(karte) in readme and K.quellentabelle(karte) in readme and karte["fusszeile"] in readme
