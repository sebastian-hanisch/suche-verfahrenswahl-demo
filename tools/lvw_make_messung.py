"""Rechnet die Messreihen der Demo in Teilen und friert sie in data/lvw_messung.json ein.

Aufrufe (im Demo-Ordner, mit dem Python des Test-venv):
  python tools/lvw_make_messung.py kosten:30            einen Teil rechnen (Ablage tools/teile/)
  python tools/lvw_make_messung.py laeufe:50:gleich:fest
  python tools/lvw_make_messung.py --liste              alle Teile nennen
  python tools/lvw_make_messung.py --zusammen           Teile zur Datei zusammensetzen
  python tools/lvw_make_messung.py --check              Stichprobe neu rechnen und exakt mit der Datei vergleichen (Bau-Plattform)

Die Teile „laeufe“ brauchen die Teile „kosten:30“ und „kosten:50“ (Abstiegskosten A(n) als Budget-Einheit).
"""

import json
import sys
import time
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))

import lvw_messung as MS  # noqa: E402

TEILE = Path(__file__).resolve().parent / "teile"


def alle_teile() -> list:
    teile = [f"kosten:{n}" for n in MS.N_KOSTEN]
    teile += [f"laeufe:{n}:{f}:{s}" for n in MS.N_LAUF for f in MS.FAMILIEN for s in MS.LAUF_SAETZE]
    return teile


def _pfad(teil: str) -> Path:
    return TEILE / (teil.replace(":", "_") + ".json")


def _lies(teil: str) -> dict:
    return json.loads(_pfad(teil).read_text(encoding="utf-8"))


def _kosten_gesamt() -> dict:
    kosten = {}
    for n in MS.N_KOSTEN:
        kosten.update(_lies(f"kosten:{n}"))
    return kosten


def rechne(teil: str) -> dict:
    art, *rest = teil.split(":")
    if art == "kosten":
        n = int(rest[0])
        return {f"{n}|{f}|{s}": MS.miss_kosten(n, f, s) for f in MS.FAMILIEN for s in MS.KOSTEN_SAETZE}
    n, familie, satz = int(rest[0]), rest[1], rest[2]
    einheit = MS.einheit_aus(_lies(f"kosten:{n}"), n)
    return {f"{n}|{familie}|{satz}": MS.miss_laeufe(n, familie, satz, einheit)}


def zusammen() -> dict:
    kosten = _kosten_gesamt()
    laeufe = {}
    for teil in alle_teile():
        if teil.startswith("laeufe"):
            laeufe.update(_lies(teil))
    return {
        "meta": {
            "quelle": "tools/lvw_make_messung.py (eigene Umsetzung, Instanzen der gemeinsamen Basis, Zufall SplitMix64)",
            "stand": MS.STAND,
            "voraussetzung": "Rundtour, euklidisch, erfundene Instanzen; Zählweise voll; steilster Abstieg, Gleichstand: erster Zug der Tabelle; "
                             "Starttour und Störung zählen je 1 Auswertung",
        },
        "kosten": {
            "meta": {"quelle": "miss_kosten", "stand": MS.STAND,
                     "voraussetzung": "erster Abstieg von einer Zufallstour ohne Budgetgrenze; Schlüssel n|Familie|Satz; je Nachbarschaft die "
                                      "Auswertungen (1 + (Schritte + 1) · M) und Schritte in der Reihenfolge Instanz, Start"},
            "zellen": kosten,
        },
        "einheit": {
            "meta": {"quelle": "einheit_aus", "stand": MS.STAND,
                     "voraussetzung": "A(n) = Median der Auswertungen des ersten Abstiegs mit 2-opt + Or-opt über vier Familien, Hauptsatz, abgerundet"},
            "werte": {str(n): MS.einheit_aus(kosten, n) for n in MS.N_LAUF},
        },
        "laeufe": {
            "meta": {"quelle": "miss_laeufe", "stand": MS.STAND,
                     "voraussetzung": f"Budget 15 · A(n), Stände bei {MS.STUFEN} · A(n); {MS.LAEUFE} Läufe je Aufbau und Instanz; Längen auf 0,01 gerundet; "
                                      "Schlüssel n|Familie|Satz, darin Instanznummer, darin Aufbau"},
            "zellen": laeufe,
        },
    }


def check() -> int:
    """Neu gerechnet und exakt verglichen: Kosten n = 20 (gleichverteilt, beide Sätze) und je n eine Instanz der Läufe."""
    daten = MS.lade()
    fehler = pruefungen = 0
    for satz in MS.KOSTEN_SAETZE:
        neu = MS.miss_kosten(20, "gleich", satz)
        pruefungen += 1
        fehler += neu != daten["kosten"]["zellen"][f"20|gleich|{satz}"]
    for n, familie, satz, idx in ((30, "cluster", "fest", 3), (30, "netz", "frisch", 1004), (50, "gitter", "fest", 1)):
        neu = MS.miss_instanz(familie, n, idx, daten["einheit"]["werte"][str(n)])
        pruefungen += 1
        fehler += neu != daten["laeufe"]["zellen"][f"{n}|{familie}|{satz}"][str(idx)]
    print(f"GESAMT: {pruefungen} Prüfungen, {fehler} Abweichungen")
    return 1 if fehler else 0


def main(argv: list) -> int:
    if not argv or argv[0] == "--liste":
        print("\n".join(alle_teile()))
        return 0
    if argv[0] == "--zusammen":
        MS.DATEI.parent.mkdir(exist_ok=True)
        MS.DATEI.write_text(json.dumps(zusammen(), ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
        print(f"geschrieben: {MS.DATEI} ({MS.DATEI.stat().st_size} Bytes)")
        return 0
    if argv[0] == "--check":
        return check()
    TEILE.mkdir(exist_ok=True)
    for teil in argv:
        t0 = time.time()
        _pfad(teil).write_text(json.dumps(rechne(teil), ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
        print(f"{teil}: {time.time() - t0:.0f} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
