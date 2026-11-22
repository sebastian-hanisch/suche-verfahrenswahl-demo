"""Die Entscheidungskarte: eingefrorene Zeilen (data/lvw_karte.json) mit Zahl, Voraussetzung, Zählweise, Abstiegsregel und Fundstelle.

Regeln der Karte (geprüft von `pruefe` und tests/test_karte.py):
* Jede Zahl einer Zeile steht wörtlich in einem ihrer Belege. Ein Beleg ist ein Satzstück aus der README der Quell-Demo, ein Satzstück aus
  einem Bericht der Vormessung oder, bei Zeilen dieser Demo, ein Satz, den tests/test_claims.py gegen die eingefrorene Messung prüft.
* Stufen: „gemessen“ (in einer gebauten Demo der Reihe), „nicht gesichert“, „nicht gemessen“ und „Vormessung“. Eine Zeile der Stufe
  „Vormessung“ sagt wörtlich „Vormessung, in keiner Demo neu gemessen“.
* Jede Zeile nennt Zählweise und Abstiegsregel der Quelle und, ob die Aussage unter der Zählweise „voll“ gemessen ist.
"""

import json
import re
from pathlib import Path

DATEI = Path(__file__).resolve().parent / "data" / "lvw_karte.json"
EIGENE_DEMO = "suche-verfahrenswahl-demo"
STUFEN = ("gemessen", "nicht gesichert", "nicht gemessen", "Vormessung")
UNTER_VOLL = ("gemessen", "nicht gemessen", "gegenstandslos")
MARKE_VORMESSUNG = "Vormessung, in keiner Demo neu gemessen"
PFLICHT = ("nr", "frage", "antwort", "stufe", "voraussetzung", "zaehlweise", "abstiegsregel", "unter_voll", "quellen")
STUFE_ZEICHEN = {"gemessen": "✅", "nicht gesichert": "⚠️", "nicht gemessen": "🚧", "Vormessung": "🕰️"}
_NAMEN = ("2-opt", "3-opt", "Or-opt")      # Verfahrensnamen mit Ziffer: keine Zahlen der Karte
_ZAHL = re.compile(r"\d+(?:[.,]\d+)*")
_CACHE: dict = {}


def lade(pfad: Path = DATEI) -> dict:
    schluessel = str(pfad)
    if schluessel not in _CACHE:
        _CACHE[schluessel] = json.loads(Path(pfad).read_text(encoding="utf-8"))
    return _CACHE[schluessel]


def zahlen(text: str) -> set:
    """Zahlwörter eines Textes („75,72“, „800.000“, „18“), ohne die Ziffern in Verfahrensnamen."""
    for name in _NAMEN:
        text = text.replace(name, " ")
    return set(_ZAHL.findall(text))


def glatt(text: str) -> str:
    """Text ohne Markdown-Hervorhebung und mit einfachen Leerzeichen: so werden Belege in einer README gesucht."""
    return re.sub(r"\s+", " ", text.replace("**", "").replace("`", "")).strip()


def belege(zeile: dict) -> list:
    return [b for q in zeile["quellen"] for b in q["belege"]]


def pruefe(karte: dict) -> list:
    """Verstöße gegen die Regeln der Karte als Liste von Sätzen (leer: alles in Ordnung)."""
    fehler = []
    nummern = [z.get("nr") for z in karte["zeilen"]]
    if len(set(nummern)) != len(nummern):
        fehler.append("Zeilennummern sind nicht eindeutig")
    for z in karte["zeilen"]:
        nr = z.get("nr", "?")
        for feld in PFLICHT:
            if not z.get(feld):
                fehler.append(f"Zeile {nr}: Feld „{feld}“ fehlt oder ist leer")
        if any(not z.get(feld) for feld in PFLICHT):
            continue
        if z["stufe"] not in STUFEN:
            fehler.append(f"Zeile {nr}: unbekannte Stufe „{z['stufe']}“")
        if z["unter_voll"] not in UNTER_VOLL:
            fehler.append(f"Zeile {nr}: unbekannter Eintrag unter voll „{z['unter_voll']}“")
        for q in z["quellen"]:
            if not q.get("abschnitt") or not (q.get("demo") or q.get("vormessung")):
                fehler.append(f"Zeile {nr}: Quelle ohne Demo oder Abschnitt")
            if q.get("demo") and q.get("vormessung"):
                fehler.append(f"Zeile {nr}: eine Quelle ist entweder eine Demo oder ein Bericht der Vormessung")
        hat_vormessung = any(q.get("vormessung") for q in z["quellen"])
        if hat_vormessung and MARKE_VORMESSUNG not in z["antwort"]:
            fehler.append(f"Zeile {nr}: Zahl aus der Vormessung ohne den Satz „{MARKE_VORMESSUNG}“")
        if z["stufe"] == "Vormessung" and not hat_vormessung:
            fehler.append(f"Zeile {nr}: Stufe Vormessung ohne Bericht der Vormessung als Quelle")
        if z["stufe"] == "gemessen" and not any(q.get("demo") for q in z["quellen"]):
            fehler.append(f"Zeile {nr}: Stufe gemessen ohne gebaute Demo als Quelle")
        if z["stufe"] == "nicht gesichert" and "nicht gesichert" not in z["antwort"].lower():
            fehler.append(f"Zeile {nr}: Stufe nicht gesichert, aber die Antwort sagt es nicht")
        if z["stufe"] != "nicht gemessen":
            beleg_zahlen = zahlen(" ".join(belege(z)))
            offen = sorted(zahlen(" ".join((z["antwort"], z["voraussetzung"], z["zaehlweise"], z["abstiegsregel"]))) - beleg_zahlen)
            if offen:
                fehler.append(f"Zeile {nr}: Zahlen ohne Beleg: {', '.join(offen)}")
    return fehler


def fundstelle(zeile: dict, titel: dict) -> str:
    teile = []
    for q in zeile["quellen"]:
        if q.get("demo"):
            teile.append(f"„{titel[q['demo']]}“ ({q['demo']}), README: {q['abschnitt']}")
        else:
            teile.append(f"Vormessung {q['vormessung']}: {q['abschnitt']}")
    return "; ".join(teile)


def kurztabelle(karte: dict) -> str:
    """Markdown-Tabelle für die App und die README: Frage, Antwort, Stufe, Eintrag unter voll."""
    zeilen = ["| Nr | Frage | Antwort der Karte | Stufe | unter „voll“ |", "|---|---|---|---|---|"]
    for z in karte["zeilen"]:
        zeilen.append(f"| {z['nr']} | {z['frage']} | {z['antwort']} | {STUFE_ZEICHEN[z['stufe']]} {z['stufe']} | {z['unter_voll']} |")
    return "\n".join(zeilen)


def quellentabelle(karte: dict) -> str:
    """Markdown-Tabelle: Voraussetzung, Zählweise, Abstiegsregel und Fundstelle je Zeile."""
    zeilen = ["| Nr | Voraussetzung | Zählweise der Quelle | Abstiegsregel | Fundstelle |", "|---|---|---|---|---|"]
    for z in karte["zeilen"]:
        zeilen.append(f"| {z['nr']} | {z['voraussetzung']} | {z['zaehlweise']} | {z['abstiegsregel']} | {fundstelle(z, karte['titel'])} |")
    return "\n".join(zeilen)


def zaehlung(karte: dict) -> dict:
    """Zeilen je Stufe und je Eintrag unter voll."""
    aus = {s: 0 for s in STUFEN}
    for z in karte["zeilen"]:
        aus[z["stufe"]] += 1
    aus["zeilen"] = len(karte["zeilen"])
    aus["unter_voll"] = {u: sum(1 for z in karte["zeilen"] if z["unter_voll"] == u) for u in UNTER_VOLL}
    return aus
