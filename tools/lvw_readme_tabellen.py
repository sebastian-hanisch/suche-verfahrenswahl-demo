"""Schreibt die Zahlenblöcke der README aus der eingefrorenen Messung und der Karte (zwischen den Marken <!-- TABELLE:name --> … <!-- /TABELLE:name -->).

  python tools/lvw_readme_tabellen.py --write     Blöcke in README.md ersetzen
  python tools/lvw_readme_tabellen.py --check     Blöcke neu erzeugen und mit README.md vergleichen (Rückgabewert 1 bei Abweichung)
  python tools/lvw_readme_tabellen.py --zeige     Blöcke ausgeben
"""

import re
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))

import lvw_evaluation as E  # noqa: E402
import lvw_karte as K  # noqa: E402
import lvw_messung as MS  # noqa: E402
import lvw_rule as R  # noqa: E402
import lvw_search as S  # noqa: E402

README = WURZEL / "README.md"


def _stadtzahlen(werte: list) -> str:
    return " / ".join(str(w) for w in werte)


def _grenzen(alle: list, keine: list) -> str:
    """Satzstück: bei welchen Stadtzahlen jeder und bei welchen kein Start den ersten Abstieg im Budget beendet."""
    teile = []
    if alle:
        teile.append(f"in jedem Start bei {_stadtzahlen(alle)} Städten")
    if keine:
        teile.append(f"in keinem Start bei {_stadtzahlen(keine)} Städten")
    return " und ".join(teile) if teile else "bei jeder Stadtzahl in einem Teil der Starts"


def _zellen_liste(zellen: list) -> str:
    return "; ".join(f"{z['n']} Städte bei {z['stufe']} Abstiegskosten" for z in zellen) if zellen else "keine"


def block_kurz(daten: dict, karte: dict) -> str:
    zk = K.zaehlung(karte)
    kosten = E.kosten_zeilen(daten)
    med = {nb: {n: E.kosten_zeile(kosten, n, nb)["median"] for n in MS.N_KOSTEN} for nb in MS.NACHBARSCHAFTEN}
    grenzen = {(nb, k): E.kosten_grenzen(kosten, nb, k) for nb in MS.NACHBARSCHAFTEN for k in (1000, 10000)}
    z50, z20 = E.kosten_zeile(kosten, 50, "2"), E.kosten_zeile(kosten, 20, "2O")
    ca = E.zaehlung_abstimmung(E.abstimmung(daten))
    zellen = E.regelzellen(daten)
    cr = E.zaehlung_regeln(zellen)
    einheit = daten["einheit"]["werte"]
    spanne = [z["mittel"]["frisch"][z["beste_feste"]][0] for z in zellen]
    beide = [z for z in zellen if all(E.urteil_differenz(*z["abstimmung"][satz]) == "besser" for satz in E.BEWERTUNG)]
    bf = cr["beste_feste"]
    zeilen = [
        "**Kurzfassung der Messungen dieser Demo** (Rundtour, erfundene Instanzen der gemeinsamen Instanzbasis, vier Familien; Zählweise voll; steilster Abstieg, "
        "Gleichstand: erster Zug der Zugtabelle; eigene Umsetzungen; Experimente 2 und 3: je Familie 10 feste, 10 frische Instanzen und 10 der Gegenprobe, "
        f"{MS.LAEUFE} Läufe je Aufbau):",
        "",
        f"* **Karte:** {zk['zeilen']} Zeilen, davon {zk['gemessen']} gemessen, {zk['nicht gesichert']} nicht gesichert, {zk['Vormessung']} nur Vormessung, "
        f"{zk['nicht gemessen']} nicht gemessen; unter der Zählweise voll gemessen sind {zk['unter_voll']['gemessen']} Zeilen.",
        f"* **Kosten des ersten Abstiegs (Median, Zufallsstart):** Der erste Abstieg mit 2-opt kostet im Median {E.ganz(med['2'][30])} Auswertungen bei 30 Städten, "
        f"{E.ganz(med['2'][50])} bei 50, {E.ganz(med['2'][100])} bei 100 und {E.ganz(med['2'][200])} bei 200; mit 2-opt + Or-opt {E.ganz(med['2O'][30])}, "
        f"{E.ganz(med['2O'][50])}, {E.ganz(med['2O'][100])} und {E.ganz(med['2O'][200])} (120 Starts je Stadtzahl bis 60 Städte, 40 bei 100, 12 bei 200).",
        f"* **Mit 1.000 Auswertungen je Stadt** endet der erste Abstieg mit 2-opt {_grenzen(*reversed(grenzen[('2', 1000)]))} "
        f"(bei 50 Städten in {z50['beendet'][1000]} von {z50['starts']} Starts, Gegenprobe {z50['gegen_beendet'][1000]} von {z50['gegen_starts']}); "
        f"mit 2-opt + Or-opt {_grenzen(*reversed(grenzen[('2O', 1000)]))} (bei 20 Städten in {z20['beendet'][1000]} von {z20['starts']} Starts, "
        f"Gegenprobe {z20['gegen_beendet'][1000]} von {z20['gegen_starts']}).",
        f"* **Mit 10.000 Auswertungen je Stadt** endet er mit 2-opt {_grenzen(*reversed(grenzen[('2', 10000)]))}; "
        f"mit 2-opt + Or-opt {_grenzen(*reversed(grenzen[('2O', 10000)]))}.",
        f"* **Abstiegskosten als Budget-Einheit:** A(30) = {E.ganz(einheit['30'])} und A(50) = {E.ganz(einheit['50'])} Auswertungen "
        "(Median des ersten Abstiegs mit 2-opt + Or-opt über vier Familien).",
        f"* **Störbreite der ILS (50 Städte, grobes Raster {E._raster(S.W_GROB)}, Nachschärfung {E._raster(S.W_FEIN)}, Budgets 1, 3 und 15 Abstiegskosten):** "
        f"Die beste Störbreite des groben Rasters liegt in {ca['am_rand']} von {ca['zellen']} Zellen (4 Familien × 3 Budgets) am oberen Rand; die Nachschärfung ändert die Wahl in "
        f"{ca['verschoben']} Zellen. Ihr Gewinn ist nicht gesichert: Sie ist besser in {ca['frisch']['besser']} Zelle auf den frischen Instanzen und in "
        f"{ca['gegen']['besser']} in der Gegenprobe, in beiden Sätzen in {ca['besser_in_beiden']}; schlechter in {ca['frisch']['schlechter']} und "
        f"{ca['gegen']['schlechter']} (Differenz der mittleren Lücke ± zwei Standardfehler über je 10 Instanzen).",
        f"* **Beste feste Regel (30 und 50 Städte, Budgets 1, 3 und 15 Abstiegskosten, {cr['zellen']} Zellen; je 40 feste und 40 frische Instanzen und 40 der Gegenprobe; "
        f"vier Verfahren):** Auf den festen Instanzen ist es „immer HC mit 2-opt“ in {bf['hc2']} Zellen und „immer ILS mit abgestimmter Störbreite“ in {bf['ilsa']}, "
        f"„immer ILS (Störbreite 5)“ in {bf['ils']} und „immer HC mit 2-opt + Or-opt“ in {bf['hc2o']}. „Immer ILS (Störbreite 5)“ ist schlechter als die beste feste Regel in "
        f"{cr['ils']['frisch']['schlechter']} Zellen (frisch) und {cr['ils']['gegen']['schlechter']} (Gegenprobe), in beiden Sätzen in {cr['ils']['schlechter_in_beiden']}. "
        f"Das mittlere Regret der besten festen Regel auf den frischen Instanzen reicht von {E.de(min(spanne), 3)} bis {E.de(max(spanne), 3)} Prozentpunkten "
        f"und liegt in {cr['ueber_schwelle']} Zellen bei mindestens 0,1 (rohes Maß; im Erwartungswert eine obere Schranke).",
        f"* **Einstellung:** Gegen die Störbreite 5 hat die auf allen Familien abgestimmte Störbreite das kleinere Regret in {cr['abstimmung']['frisch']['besser']} von "
        f"{cr['zellen']} Zellen (frisch) und {cr['abstimmung']['gegen']['besser']} (Gegenprobe), in beiden Sätzen in {cr['abstimmung']['besser_in_beiden']} "
        f"({_zellen_liste(beide)}); das größere in {cr['abstimmung']['frisch']['schlechter']} und {cr['abstimmung']['gegen']['schlechter']}. "
        "Auf einem neuen Instanzsatz anstelle des frischen (Aussagenprüfung, Instanznummern 3000 bis 3009 je Familie, nicht Teil der Daten) war es 1 von 6 Zellen; "
        "die Richtung wiederholt sich bei 50 Städten (−0,24 bei 3, −0,30 bei 15 Abstiegskosten).",
        f"* **Regeln, die vorher feststehen:** „Favorit je Familie“ ist besser als die beste feste Regel in {cr['familie']['frisch']['besser']} von {cr['zellen']} Zellen "
        f"auf den frischen Instanzen und in {cr['familie']['gegen']['besser']} in der Gegenprobe, in beiden Sätzen in {cr['familie']['besser_in_beiden']}; schlechter in "
        f"{cr['familie']['frisch']['schlechter']} und {cr['familie']['gegen']['schlechter']}. Die Schwellenregel (Hill Climbing mit 2-opt unter 3 Abstiegskosten, sonst ILS "
        f"mit Störbreite 5) ist in {cr['schwelle']['schlechter_in_beiden']} Zellen in beiden Sätzen schlechter und besser in {cr['schwelle']['frisch']['besser']} (frisch) und "
        f"{cr['schwelle']['gegen']['besser']} (Gegenprobe). In {cr['favorit_einheitlich']} Zellen haben alle vier Familien denselben Favoriten. "
        "Die Familie als Auswahlgrundlage ist damit nicht gesichert: "
        + ("Kein Vorsprung wiederholt sich in beiden Sätzen, und die" if cr["familie"]["besser_in_beiden"] == 0 else "Die")
        + " Urteile sind einzelne Vergleiche mit zwei Standardfehlern, ohne Korrektur für viele Vergleiche.",
    ]
    return "\n".join(zeilen)


def block_karte(daten: dict, karte: dict) -> str:
    return K.kurztabelle(karte) + "\n\n" + karte["fusszeile"]


def block_quellen(daten: dict, karte: dict) -> str:
    return K.quellentabelle(karte)


def block_kosten(daten: dict, karte: dict) -> str:
    kopf = ("| n | Nachbarschaft | Starts | erster Abstieg (Auswertungen, Median) | Spanne | Median je Stadt | Starts mit beendetem Abstieg bei 100 / 1.000 / 10.000 je Stadt "
            "| Gegenprobe: Median | Gegenprobe: beendet bei 100 / 1.000 / 10.000 |")
    zeilen = [kopf, "|---|---|---|---|---|---|---|---|---|"]
    for z in E.kosten_zeilen(daten):
        zeilen.append(
            f"| {z['n']} | {MS.NACHBARSCHAFT_TEXT[z['nachbarschaft']]} | {z['starts']} | {E.ganz(z['median'])} | {E.ganz(z['min'])} bis {E.ganz(z['max'])} | "
            f"{E.ganz(z['je_stadt'])} | {' / '.join(str(z['beendet'][k]) for k in E.BUDGETS_JE_STADT)} | {E.ganz(z['gegen_median'])} | "
            f"{' / '.join(str(z['gegen_beendet'][k]) for k in E.BUDGETS_JE_STADT)} |"
        )
    return "\n".join(zeilen)


def block_familien(daten: dict, karte: dict) -> str:
    zeilen = ["| Nachbarschaft | Familie | " + " | ".join(f"n = {n}" for n in MS.N_KOSTEN) + " |", "|---|---|" + "---|" * len(MS.N_KOSTEN)]
    for nb in MS.NACHBARSCHAFTEN:
        for familie, werte in E.kosten_je_familie(daten, nb).items():
            zeilen.append(f"| {MS.NACHBARSCHAFT_TEXT[nb]} | {MS.FAMILIEN_TEXT_KURZ[familie]} | " + " | ".join(E.ganz(w) for w in werte) + " |")
    return "\n".join(zeilen)


def _pm(paar: tuple) -> str:
    return f"{E.de(paar[0], 3)} ± {E.de(2 * paar[1], 3)}"


def block_abstimmung(daten: dict, karte: dict) -> str:
    breiten = MS.stoerbreiten(E.N_ABSTIMMUNG)
    kopf = ("| Familie | Budget (Abstiegskosten) | mittlere Lücke fest je Störbreite " + " / ".join(str(w) for w in breiten) + " (%) | Wahl grob | am oberen Rand "
            "| Wahl nachgeschärft | Lücke der groben / der nachgeschärften Wahl, frisch (%) | nachgeschärft − grob, frisch (Punkte ± 2 Standardfehler) "
            "| nachgeschärft − grob, Gegenprobe | Urteil frisch / Gegenprobe |")
    zeilen = [kopf, "|---|---|---|---|---|---|---|---|---|---|"]
    for z in E.abstimmung(daten):
        zeilen.append(
            f"| {MS.FAMILIEN_TEXT_KURZ[z['familie']]} | {z['stufe']} | {' / '.join(E.de(z['fest'][w], 3) for w in breiten)} | {z['w_grob']} | "
            f"{'ja' if z['am_rand'] else 'nein'} | {z['w_alle']} | {E.de(z['frisch'][z['w_grob']], 3)} / {E.de(z['frisch'][z['w_alle']], 3)} | "
            f"{_pm(z['diff']['frisch'])} | {_pm(z['diff']['gegen'])} | {E.urteil_abstimmung(z, 'frisch')} / {E.urteil_abstimmung(z, 'gegen')} |"
        )
    return "\n".join(zeilen)


def block_regeln(daten: dict, karte: dict) -> str:
    kopf = ("| n | Budget (Abstiegskosten) | Regel | mittleres Regret fest / frisch / Gegenprobe | minus beste feste Regel, frisch (± 2 Standardfehler) "
            "| minus beste feste Regel, Gegenprobe | Urteil frisch / Gegenprobe |")
    zeilen = [kopf, "|---|---|---|---|---|---|---|"]
    for z in E.regelzellen(daten):
        for regel in R.REGELN:
            marke = " (beste feste Regel)" if regel == z["beste_feste"] else ""
            zeilen.append(
                f"| {z['n']} | {z['stufe']} | {R.REGEL_TEXT[regel]}{marke} | {' / '.join(E.de(z['mittel'][satz][regel][0], 3) for satz in MS.LAUF_SAETZE)} | "
                f"{_pm(z['diff']['frisch'][regel])} | {_pm(z['diff']['gegen'][regel])} | {E.urteil_regel(z, regel, 'frisch')} / {E.urteil_regel(z, regel, 'gegen')} |"
            )
    return "\n".join(zeilen)


def block_favoriten(daten: dict, karte: dict) -> str:
    kopf = "| n | Budget (Abstiegskosten) | Auswertungen | abgestimmte Störbreite | Favorit je Familie: " + " / ".join(MS.FAMILIEN_TEXT_KURZ[f] for f in MS.FAMILIEN) + \
           " | Läufe ohne beendeten Abstieg, frisch: HC 2-opt / HC 2-opt + Or-opt / ILS (%) | mittlere Lücke frisch: " + \
           " / ".join(R.VERFAHREN_KURZ[v] for v in R.FESTE_REGELN) + " (%) | mittlere Lücke Gegenprobe (%) | ILS abgestimmt − ILS (w = 5), Regret frisch | Gegenprobe |"
    zeilen = [kopf, "|---|---|---|---|---|---|---|---|---|---|"]
    for z in E.regelzellen(daten):
        zeilen.append(
            f"| {z['n']} | {z['stufe']} | {E.ganz(z['stufe'] * daten['einheit']['werte'][str(z['n'])])} | {z['w_abgestimmt']} | "
            f"{' / '.join(R.VERFAHREN_KURZ[z['favoriten'][f]] for f in MS.FAMILIEN)} | {' / '.join(E.de(100 * z['ohne'][v], 0) for v in S.VERFAHREN)} | "
            f"{' / '.join(E.de(z['luecke']['frisch'][v], 3) for v in R.FESTE_REGELN)} | {' / '.join(E.de(z['luecke']['gegen'][v], 3) for v in R.FESTE_REGELN)} | "
            f"{_pm(z['abstimmung']['frisch'])} | {_pm(z['abstimmung']['gegen'])} |"
        )
    return "\n".join(zeilen)


BLOECKE = {"kurz": block_kurz, "karte": block_karte, "quellen": block_quellen, "kosten": block_kosten, "familien": block_familien,
           "abstimmung": block_abstimmung, "regeln": block_regeln, "favoriten": block_favoriten}


def _muster(name: str):
    return re.compile(rf"(<!-- TABELLE:{name} -->\n)(.*?)(\n<!-- /TABELLE:{name} -->)", re.S)


def im_readme(text: str, name: str) -> str:
    treffer = _muster(name).search(text)
    if not treffer:
        raise KeyError(f"Block {name} fehlt in der README")
    return treffer.group(2)


def main(argv: list) -> int:
    daten, karte = MS.lade(), K.lade()
    neu = {name: f(daten, karte) for name, f in BLOECKE.items()}
    if argv[:1] == ["--zeige"]:
        for name, block in neu.items():
            print(f"=== {name}\n{block}\n")
        return 0
    text = README.read_text(encoding="utf-8").replace("\r\n", "\n")
    if argv[:1] == ["--check"]:
        falsch = [name for name, block in neu.items() if im_readme(text, name) != block]
        print("ok" if not falsch else f"abweichend: {falsch}")
        return 1 if falsch else 0
    if argv[:1] == ["--write"]:
        for name, block in neu.items():
            im_readme(text, name)
            text = _muster(name).sub(lambda m, block=block: m.group(1) + block + m.group(3), text)
        README.write_text(text, encoding="utf-8", newline="\n")
        print("geschrieben")
        return 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
