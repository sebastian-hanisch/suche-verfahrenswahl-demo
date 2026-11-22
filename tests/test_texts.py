"""Texte: App und README wortgleich, Begriffe der Reihe, Pflichtabschnitte der README, kein eigener Zählweisen-Umschalter."""

import re
from pathlib import Path

import lvw_texts as T

WURZEL = Path(__file__).resolve().parent.parent
README = (WURZEL / "README.md").read_text(encoding="utf-8")
APP = (WURZEL / "app.py").read_text(encoding="utf-8")
QUELLTEXTE = [p for p in WURZEL.glob("*.py") if p.name not in ("lvw_basis.py", "lvw_rng.py", "lvw_methods.py", "modul_frisch.py")]
ALLE_TEXTE = README + "".join(p.read_text(encoding="utf-8") for p in QUELLTEXTE) + (WURZEL / "data" / "lvw_karte.json").read_text(encoding="utf-8")


def test_gemeinsame_texte_stehen_wortgleich_in_der_readme():
    for name in ("ZAEHLWEISE", "VERWEIS_ZAEHLWEISE", "BEGRIFFE", "VERFAHREN", "GRENZEN"):
        assert getattr(T, name).strip() in README, name
        assert f"T.{name}" in APP, name


def test_begriffe_der_reihe():
    assert "Regret" in README and "ex-post-Mehrkosten gegen das beste Verfahren" in README
    for wort in ("Bedauern", "Reue", "Saatwert", "Schwanz", "Becken", "strasse", "läuft lokal"):
        assert wort not in ALLE_TEXTE, wort
    assert not re.search(r"\bträgt\b|\btragen\b", ALLE_TEXTE)
    assert "Zufalls-Seed" in ALLE_TEXTE
    for wort in ("Double-Bridge", "Iterated Local Search", "Hill Climbing", "Einzugsgebiet"):
        assert wort in README, wort


def test_keine_namen_von_verfahren_die_nicht_gebaut_sind():
    assert "concorde" not in ALLE_TEXTE.lower()
    for name in ("LKH", "EAX"):                 # nur als „nicht gemessen“ genannt
        for zeile in ALLE_TEXTE.splitlines():
            if name in zeile:
                assert re.search(r"kein|nicht|weder", zeile), zeile


def test_kein_eigener_umschalter_der_zaehlweise():
    assert "keinen eigenen Umschalter" in README and "Die Nachbarschaft ändert die Landschaft" in README
    regler = re.findall(r"st\.(?:radio|selectbox|slider|toggle|checkbox|select_slider)\(\s*\"([^\"]+)\"", APP)
    assert regler and not [r for r in regler if "Zählweise" in r or "Listen" in r or "Warteschlange" in r]


def test_pflichtabschnitte_der_readme():
    for kopf in ("## Kernfrage", "## Befunde und Korrekturen", "## Modell", "## Methodik", "## Befunde (gemessen, keine Behauptungen)", "### Zahl → Test",
                 "## Ehrliche Grenzen", "## Tests", "## Dateistruktur", "## 🚧 Bewusst nicht enthalten und nicht gemessen", "## Quellen", "## Lokal ausführen"):
        assert kopf in README, kopf


def test_keine_neuheitsaussage_und_erfundene_instanzen_genannt():
    assert "nichts an den Aussagen ist neu" in README.lower() or "Nichts an den Aussagen ist neu" in README
    assert "erfunden" in README and "keine reale Datenquelle" in README
    assert "beste bekannte Tour" in README and "nicht bewiesen optimal" in README


def test_schlussstueck_nennt_die_gestrichene_demo_nicht():
    assert "Verlustlandschaft" not in ALLE_TEXTE
