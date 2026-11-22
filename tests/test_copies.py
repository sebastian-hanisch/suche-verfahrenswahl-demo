"""Kopie-Test des Kerns: `lvw_methods.py` ist die wörtliche Kopie von `awl_methods.py` der Demo „Wann lohnt Auswählen?“ (nur das Präfix der
Importe ist ersetzt). Geprüft wird, solange der Ordner `auswahl-lohnt-demo` neben dieser Demo liegt; sonst (etwa in der CI) überspringt sich der Test.
Eine Korrektur am Kern gehört in beide Ordner."""

from pathlib import Path

import pytest

WURZEL = Path(__file__).resolve().parent.parent
QUELLE = WURZEL.parent / "auswahl-lohnt-demo" / "awl_methods.py"


def test_kern_ist_die_kopie_aus_auswahl_lohnt_demo():
    if not QUELLE.exists():
        pytest.skip("auswahl-lohnt-demo liegt nicht neben dieser Demo")
    quelle = QUELLE.read_text(encoding="utf-8").replace("\r\n", "\n").replace("awl_", "lvw_")
    kopie = (WURZEL / "lvw_methods.py").read_text(encoding="utf-8").replace("\r\n", "\n")
    assert kopie == quelle


def test_kern_importiert_nur_die_eigene_basis():
    text = (WURZEL / "lvw_methods.py").read_text(encoding="utf-8")
    assert "import lvw_basis as B" in text and "awl_" not in text
