"""Auswertung der eingefrorenen Messung, die Live-Rechnung von Experiment 1 und alle Verdikte als reine Funktionen `verdict_*(...) -> (Art, Text)`.

Alles gilt für: Rundtour (euklidisch, erfundene Instanzen der gemeinsamen Basis), Zählweise voll, steilster Abstieg (Gleichstand: erster Zug
der Tabelle), eigene Umsetzungen. Andere Zählweisen zeigt die Demo „Die Nachbarschaft ändert die Landschaft“.
"""

from dataclasses import dataclass

import lvw_messung as MS
import lvw_rule as R
import lvw_search as S

BUDGETS_JE_STADT = (100, 1000, 10000)      # Spalten der Kostentabelle
LIVE_LAEUFE = 6
ILS_REGEL = f"ils{S.W_STANDARD}"            # die ILS der Regeln in Experiment 3
REGRET_SCHWELLE = 0.1                      # Prozentpunkte


@dataclass(frozen=True, kw_only=True)
class Settings:
    n: int = 50
    familie: str = "gleich"
    je_stadt: int = 1000
    stufe: int = 3
    n_regel: int = 50
    seed: int = 0


def de(x: float, stellen: int = 2) -> str:
    """Zahl mit Dezimalkomma."""
    return f"{x:.{stellen}f}".replace(".", ",").replace("-", "−")


def ganz(x) -> str:
    """Ganze Zahl mit Tausenderpunkt."""
    return f"{int(round(x)):,}".replace(",", ".")


# ------------------------------------------------------------------------------------------------ Experiment 1: Kosten des ersten Abstiegs
def kosten_zeilen(daten: dict) -> list:
    """Je n und Nachbarschaft über alle vier Familien: Median, Spanne, Median je Stadt, Starts mit beendetem ersten Abstieg je Budget, Gegenprobe."""
    zeilen = []
    for n in MS.N_KOSTEN:
        for nb in MS.NACHBARSCHAFTEN:
            haupt, gegen = [], []
            for familie in MS.FAMILIEN:
                haupt += daten["kosten"]["zellen"][f"{n}|{familie}|haupt"][nb]["ev"]
                gegen += daten["kosten"]["zellen"][f"{n}|{familie}|gegen"][nb]["ev"]
            med = MS.median(haupt)
            zeilen.append({
                "n": n, "nachbarschaft": nb, "starts": len(haupt), "median": med, "min": min(haupt), "max": max(haupt), "je_stadt": med / n,
                "beendet": {k: sum(1 for ev in haupt if ev <= k * n) for k in BUDGETS_JE_STADT},
                "gegen_median": MS.median(gegen), "gegen_starts": len(gegen),
                "gegen_beendet": {k: sum(1 for ev in gegen if ev <= k * n) for k in BUDGETS_JE_STADT},
            })
    return zeilen


def kosten_zeile(zeilen: list, n: int, nb: str) -> dict:
    return next(z for z in zeilen if z["n"] == n and z["nachbarschaft"] == nb)


def kosten_je_familie(daten: dict, nb: str) -> dict:
    """Median der Auswertungen des ersten Abstiegs je Familie und n (Hauptsatz)."""
    return {f: [MS.median(daten["kosten"]["zellen"][f"{n}|{f}|haupt"][nb]["ev"]) for n in MS.N_KOSTEN] for f in MS.FAMILIEN}


def verdict_kosten(zeilen: list) -> tuple:
    """Zählung über die vorgerechnete Reihe: ab welchem n reichen 1.000 Auswertungen je Stadt für keinen ersten Abstieg mehr?"""
    teile = []
    for nb in MS.NACHBARSCHAFTEN:
        keine, alle = kosten_grenzen(zeilen, nb, 1000)
        teile.append(f"mit **{MS.NACHBARSCHAFT_TEXT[nb]}** endet der erste Abstieg in jedem Start {_liste(alle)} und in keinem Start {_liste(keine)}")
    z100 = kosten_zeile(zeilen, 100, "2")
    z30 = kosten_zeile(zeilen, 30, "2")
    text = (
        "Mit 1.000 Auswertungen je Stadt (Zählweise voll, steilster Abstieg, Zufallsstart; Hauptsatz und Gegenprobe): " + "; ".join(teile) + ". "
        f"Der erste Abstieg mit 2-opt kostet im Median {ganz(z30['median'])} Auswertungen bei 30 Städten ({ganz(z30['je_stadt'])} je Stadt) und "
        f"{ganz(z100['median'])} bei 100 ({ganz(z100['je_stadt'])} je Stadt). Wo kein Abstieg endet, ist die Lücke ein abgebrochener Abstieg und sagt nichts über die Verfahren."
    )
    return "info", text


def kosten_grenzen(zeilen: list, nb: str, je_stadt: int) -> tuple:
    """(Stadtzahlen, bei denen kein Start den ersten Abstieg im Budget beendet; Stadtzahlen, bei denen jeder Start ihn beendet); Hauptsatz und Gegenprobe."""
    zz = [z for z in zeilen if z["nachbarschaft"] == nb]
    keine = [z["n"] for z in zz if z["beendet"][je_stadt] == 0 and z["gegen_beendet"][je_stadt] == 0]
    alle = [z["n"] for z in zz if z["beendet"][je_stadt] == z["starts"] and z["gegen_beendet"][je_stadt] == z["gegen_starts"]]
    return keine, alle


def _liste(werte: list) -> str:
    if not werte:
        return "bei keiner der gemessenen Stadtzahlen"
    return "bei " + " / ".join(str(w) for w in werte) + " Städten"


def live(s: Settings) -> dict:
    """Experiment 1 live: LIVE_LAEUFE Läufe je Verfahren auf einer Instanz mit Budget je_stadt · n."""
    _, d = S.instanz(s.familie, s.n, s.seed)
    budget = s.je_stadt * s.n
    aus = {"budget": budget, "verfahren": {}}
    beste_ueberhaupt = float("inf")
    for v in S.VERFAHREN:
        erste, abstiege, laengen = [], [], []
        for nr in range(LIVE_LAEUFE):
            ev, _ = S.erster_abstieg(d, S.NACHBARSCHAFT[v], S.lauf_rng(s.familie, s.n, s.seed, S.konfig_nr(v), nr))
            lauf = S.laufe(d, v, S.lauf_rng(s.familie, s.n, s.seed, S.konfig_nr(v), nr), budget)
            erste.append(ev)
            abstiege.append(len(lauf.abstiege))
            laengen.append(lauf.best)
            beste_ueberhaupt = min(beste_ueberhaupt, lauf.best)
        aus["verfahren"][v] = {"erster": erste, "abstiege": abstiege, "laenge": laengen, "ohne": sum(1 for a in abstiege if a == 0)}
    for v in S.VERFAHREN:
        e = aus["verfahren"][v]
        e["luecke"] = sum((x - beste_ueberhaupt) / beste_ueberhaupt * 100 for x in e["laenge"]) / LIVE_LAEUFE
    aus["beste"] = beste_ueberhaupt
    return aus


def verdict_live(s: Settings, erg: dict) -> tuple:
    """Ist ein Vergleich der drei Verfahren bei diesem n und Budget unter voll beantwortbar (jeder Lauf beendet mindestens einen Abstieg)?"""
    ohne = {v: erg["verfahren"][v]["ohne"] for v in S.VERFAHREN}
    kopf = f"{s.n} Städte, {MS.FAMILIEN_TEXT_KURZ[s.familie]}, Instanz {s.seed}, Budget {ganz(erg['budget'])} Auswertungen ({ganz(s.je_stadt)} je Stadt), {LIVE_LAEUFE} Läufe je Verfahren: "
    if not any(ohne.values()):
        med = {v: MS.median(erg["verfahren"][v]["abstiege"]) for v in S.VERFAHREN}
        return "success", (
            kopf + "jeder Lauf beendet mindestens einen Abstieg (im Median "
            + " / ".join(f"{de(med[v], 1)} bei {S.VERFAHREN_KURZ[v]}" for v in S.VERFAHREN)
            + "). Der Vergleich der drei Verfahren ist hier unter voll beantwortbar; er gilt für diese eine Instanz."
        )
    teile = " / ".join(f"{ohne[v]} von {LIVE_LAEUFE} bei {S.VERFAHREN_KURZ[v]}" for v in S.VERFAHREN)
    return "warning", (
        kopf + f"ohne beendeten ersten Abstieg bleiben {teile}. Die Länge dieser Läufe ist ein abgebrochener Abstieg; "
        "eine Rangfolge der Verfahren lässt sich aus ihnen nicht lesen."
    )


# ------------------------------------------------------------------------------------------------ Lücken aus den Läufen
def luecken(daten: dict, n: int) -> dict:
    """{(Familie, Satz, Instanznummer): {"luecke": {Aufbau: [je Stufe]}, "ohne": {Aufbau: [Anteil Läufe ohne beendeten Abstieg je Stufe]}}}.

    Referenz je Instanz: die kürzeste Tour aller Läufe aller Aufbauten dieser Messung (nicht bewiesen optimal)."""
    aus = {}
    for familie in MS.FAMILIEN:
        for satz in MS.LAUF_SAETZE:
            for idx, konfigs in daten["laeufe"]["zellen"][f"{n}|{familie}|{satz}"].items():
                ref = min(min(min(lauf) for lauf in k["laenge"]) for k in konfigs.values())
                lu, oh = {}, {}
                for name, k in konfigs.items():
                    r = len(k["laenge"])
                    lu[name] = [sum((lauf[j] - ref) / ref * 100 for lauf in k["laenge"]) / r for j in range(len(MS.STUFEN))]
                    oh[name] = [sum(1 for lauf in k["abstiege"] if lauf[j] == 0) / r for j in range(len(MS.STUFEN))]
                aus[(familie, satz, int(idx))] = {"luecke": lu, "ohne": oh}
    return aus


def _instanzen(lu: dict, satz: str, familie: str | None = None) -> list:
    return sorted(k for k in lu if k[1] == satz and (familie is None or k[0] == familie))


# ------------------------------------------------------------------------------------------------ Experiment 2: Störbreite und Rasterrand
N_ABSTIMMUNG = 50
BEWERTUNG = ("frisch", "gegen")              # gewählt wird auf den festen Instanzen, bewertet auf diesen beiden Sätzen
URTEILE = ("besser", "schlechter", "kein Unterschied", "dieselbe Wahl")


def urteil_differenz(diff: float, fehler: float) -> str:
    """Differenz „Kandidat minus Bezug“ einer Lücke oder eines Regret: „besser“ (Intervall Differenz ± 2 Standardfehler ganz unter 0),
    „schlechter“ (ganz über 0), „kein Unterschied“ (das Intervall enthält 0); „dieselbe Wahl“, wenn Kandidat und Bezug dasselbe tun."""
    if fehler == 0 and diff == 0:
        return "dieselbe Wahl"
    if diff + 2 * fehler < 0:
        return "besser"
    if diff - 2 * fehler > 0:
        return "schlechter"
    return "kein Unterschied"


def abstimmung(daten: dict, n: int = N_ABSTIMMUNG) -> list:
    """Je Familie (und „alle“) und Stufe: mittlere Lücke je Störbreite auf den festen Instanzen, Wahl im groben und im nachgeschärften Raster,
    Bewertung beider Wahlen auf den frischen Instanzen und in der Gegenprobe (gepaarte Differenz nachgeschärft − grob; negativ: Nachschärfung besser)."""
    lu = luecken(daten, n)
    breiten = MS.stoerbreiten(n)
    zeilen = []
    for familie in MS.FAMILIEN + ("alle",):
        f = None if familie == "alle" else familie
        fest = _instanzen(lu, "fest", f)
        for j, stufe in enumerate(MS.STUFEN):
            mittel = {w: sum(lu[k]["luecke"][f"ils{w}"][j] for k in fest) / len(fest) for w in breiten}
            w_grob = min((w for w in breiten if w in S.W_GROB), key=lambda w: mittel[w])
            w_alle = min(breiten, key=lambda w: mittel[w])
            zeile = {
                "familie": familie, "stufe": stufe, "fest": mittel, "w_grob": w_grob, "w_alle": w_alle,
                "am_rand": w_grob == max(S.W_GROB), "am_unteren_rand": w_grob == min(S.W_GROB), "verschoben": w_alle != w_grob,
                "instanzen_fest": len(fest), "diff": {},
            }
            for satz in BEWERTUNG:
                inst = _instanzen(lu, satz, f)
                zeile[satz] = {w: sum(lu[k]["luecke"][f"ils{w}"][j] for k in inst) / len(inst) for w in breiten}
                zeile["diff"][satz] = R.mittel_und_fehler([lu[k]["luecke"][f"ils{w_alle}"][j] - lu[k]["luecke"][f"ils{w_grob}"][j] for k in inst])
                zeile["instanzen"] = len(inst)
            zeilen.append(zeile)
    return zeilen


def urteil_abstimmung(z: dict, satz: str = "frisch") -> str:
    """Urteil über die Nachschärfung gegen die grobe Wahl auf einem Bewertungssatz."""
    return urteil_differenz(*z["diff"][satz])


def zaehlung_abstimmung(zeilen: list) -> dict:
    zellen = [z for z in zeilen if z["familie"] != "alle"]
    aus = {
        "zellen": len(zellen), "am_rand": sum(z["am_rand"] for z in zellen), "am_unteren_rand": sum(z["am_unteren_rand"] for z in zellen),
        "verschoben": sum(z["verschoben"] for z in zellen),
    }
    for satz in BEWERTUNG:
        urteile = [urteil_abstimmung(z, satz) for z in zellen]
        aus[satz] = {u: urteile.count(u) for u in URTEILE}
    aus["besser_in_beiden"] = sum(1 for z in zellen if all(urteil_abstimmung(z, satz) == "besser" for satz in BEWERTUNG))
    return aus


def verdict_abstimmung(zeilen: list, familie: str, stufe: int) -> tuple:
    z = next(x for x in zeilen if x["familie"] == familie and x["stufe"] == stufe)
    c = zaehlung_abstimmung(zeilen)
    kopf = (
        f"{N_ABSTIMMUNG} Städte, {MS.FAMILIEN_TEXT_KURZ[familie]}, Budget {stufe} Abstiegskosten: im groben Raster {_raster(S.W_GROB)} hat die Störbreite "
        f"**{z['w_grob']}** die kleinste mittlere Lücke auf den {z['instanzen_fest']} festen Instanzen ({de(z['fest'][z['w_grob']])} %)"
    )
    if z["am_rand"]:
        kopf += ", **am oberen Rand des Rasters**"
    if not z["verschoben"]:
        mitte = f". Die Nachschärfung mit {_raster(S.W_FEIN)} ändert die Wahl nicht."
    else:
        d1, f1 = z["diff"]["frisch"]
        d2, f2 = z["diff"]["gegen"]
        mitte = (
            f". Die Nachschärfung wählt {z['w_alle']}; ihre mittlere Lücke minus die der groben Wahl beträgt auf den frischen Instanzen {de(d1)} Prozentpunkte "
            f"(± {de(2 * f1)}, zwei Standardfehler): {_urteil_text(urteil_abstimmung(z, 'frisch'))}; in der Gegenprobe {de(d2)} (± {de(2 * f2)}): "
            f"{_urteil_text(urteil_abstimmung(z, 'gegen'))}."
        )
    schluss = (
        f" Über die {c['zellen']} Zellen (4 Familien × 3 Budgets): Wahl am oberen Rand in {c['am_rand']}, Nachschärfung ändert die Wahl in {c['verschoben']}; "
        f"sie ist besser in {c['frisch']['besser']} (frisch) und {c['gegen']['besser']} (Gegenprobe), schlechter in {c['frisch']['schlechter']} und "
        f"{c['gegen']['schlechter']}, in beiden Sätzen besser in {c['besser_in_beiden']}."
    )
    art = "warning" if z["verschoben"] and all(urteil_abstimmung(z, satz) == "besser" for satz in BEWERTUNG) else "info"
    return art, kopf + mitte + schluss


def _raster(werte) -> str:
    return " / ".join(str(w) for w in werte)


def _urteil_text(urteil: str) -> str:
    return {"besser": "die Nachschärfung ist besser", "schlechter": "die Nachschärfung ist schlechter", "kein Unterschied": "kein Unterschied festgestellt",
            "dieselbe Wahl": "dieselbe Wahl"}[urteil]


# ------------------------------------------------------------------------------------------------ Experiment 3: Regeln, feste und frische Instanzen
def _kosten(lu: dict, k: tuple, j: int, w_abgestimmt: int) -> dict:
    """Mittlere Lücke der vier Verfahren auf einer Instanz: ILS mit Störbreite 5, ILS mit abgestimmter Störbreite, zwei Hill Climbing."""
    return {"ils": lu[k]["luecke"][ILS_REGEL][j], "ilsa": lu[k]["luecke"][f"ils{w_abgestimmt}"][j],
            "hc2": lu[k]["luecke"]["hc2"][j], "hc2o": lu[k]["luecke"]["hc2o"][j]}


def abgestimmte_stoerbreite(lu: dict, n: int, j: int) -> int:
    """Störbreite mit der kleinsten mittleren Lücke über alle festen Instanzen (alle Familien, alle Breiten der Messung); Gleichstand: die kleinere."""
    fest = _instanzen(lu, "fest")
    return min(MS.stoerbreiten(n), key=lambda w: sum(lu[k]["luecke"][f"ils{w}"][j] for k in fest))


def regelzelle(daten: dict, n: int, stufe: int) -> dict:
    """Eine Zelle (n, Budget): abgestimmte Störbreite und Favorit je Familie aus den festen Instanzen, mittleres Regret jeder Regel je Satz,
    gepaarte Differenz jeder Regel gegen die beste feste Regel (bestimmt auf den festen Instanzen) auf den frischen Instanzen und in der Gegenprobe."""
    lu = luecken(daten, n)
    j = MS.STUFEN.index(stufe)
    w_a = abgestimmte_stoerbreite(lu, n, j)
    favoriten = {f: R.favorit([_kosten(lu, k, j, w_a) for k in _instanzen(lu, "fest", f)])[0] for f in MS.FAMILIEN}
    regret = {}
    for satz in MS.LAUF_SAETZE:
        regret[satz] = {regel: [] for regel in R.REGELN}
        for k in _instanzen(lu, satz):
            r = R.regret(_kosten(lu, k, j, w_a))
            for regel in R.REGELN:
                regret[satz][regel].append(r[R.wahl(regel, stufe, k[0], favoriten)])
    mittel = {satz: {regel: R.mittel_und_fehler(regret[satz][regel]) for regel in R.REGELN} for satz in MS.LAUF_SAETZE}
    beste_feste = min(R.FESTE_REGELN, key=lambda regel: mittel["fest"][regel][0])
    diff = {satz: {regel: R.mittel_und_fehler([a - b for a, b in zip(regret[satz][regel], regret[satz][beste_feste])]) for regel in R.REGELN}
            for satz in BEWERTUNG}
    return {
        "n": n, "stufe": stufe, "favoriten": favoriten, "mittel": mittel, "beste_feste": beste_feste, "diff": diff, "w_abgestimmt": w_a,
        "abstimmung": {satz: R.mittel_und_fehler([a - b for a, b in zip(regret[satz]["ilsa"], regret[satz]["ils"])]) for satz in BEWERTUNG},
        "instanzen": len(regret["frisch"]["ils"]),
        "ohne": {v: sum(lu[k]["ohne"][name][j] for k in _instanzen(lu, "frisch")) / len(_instanzen(lu, "frisch"))
                 for v, name in (("hc2", "hc2"), ("hc2o", "hc2o"), ("ils", ILS_REGEL))},
        "luecke": {satz: {v: sum(_kosten(lu, k, j, w_a)[v] for k in _instanzen(lu, satz)) / len(_instanzen(lu, satz)) for v in R.FESTE_REGELN}
                   for satz in MS.LAUF_SAETZE},
    }


def regelzellen(daten: dict) -> list:
    return [regelzelle(daten, n, stufe) for n in MS.N_LAUF for stufe in MS.STUFEN]


def urteil_regel(zelle: dict, regel: str, satz: str = "frisch") -> str:
    """Regel gegen die beste feste Regel der Zelle auf einem Bewertungssatz; „Bezug“, wenn sie selbst die beste feste Regel ist."""
    if zelle["beste_feste"] == regel:
        return "Bezug"
    return urteil_differenz(*zelle["diff"][satz][regel])


def zaehlung_regeln(zellen: list) -> dict:
    aus = {"zellen": len(zellen)}
    for regel in R.REGELN:
        aus[regel] = {}
        for satz in BEWERTUNG:
            urteile = [urteil_regel(z, regel, satz) for z in zellen]
            aus[regel][satz] = {u: urteile.count(u) for u in URTEILE + ("Bezug",)}
        aus[regel]["besser_in_beiden"] = sum(1 for z in zellen if all(urteil_regel(z, regel, satz) == "besser" for satz in BEWERTUNG))
        aus[regel]["schlechter_in_beiden"] = sum(1 for z in zellen if all(urteil_regel(z, regel, satz) == "schlechter" for satz in BEWERTUNG))
    aus["abstimmung"] = {}
    for satz in BEWERTUNG:
        urteile = [urteil_differenz(*z["abstimmung"][satz]) for z in zellen]
        aus["abstimmung"][satz] = {u: urteile.count(u) for u in URTEILE}
    aus["abstimmung"]["besser_in_beiden"] = sum(1 for z in zellen if all(urteil_differenz(*z["abstimmung"][satz]) == "besser" for satz in BEWERTUNG))
    aus["beste_feste"] = {regel: sum(1 for z in zellen if z["beste_feste"] == regel) for regel in R.FESTE_REGELN}
    aus["ueber_schwelle"] = sum(1 for z in zellen if z["mittel"]["frisch"][z["beste_feste"]][0] >= REGRET_SCHWELLE)
    aus["favorit_einheitlich"] = sum(1 for z in zellen if len(set(z["favoriten"].values())) == 1)
    return aus


def verdict_regeln(zellen: list, n: int, stufe: int) -> tuple:
    z = next(x for x in zellen if x["n"] == n and x["stufe"] == stufe)
    c = zaehlung_regeln(zellen)
    bf = z["beste_feste"]
    d1, f1 = z["diff"]["frisch"]["familie"]
    d2, f2 = z["diff"]["gegen"]["familie"]
    text = (
        f"{n} Städte, Budget {stufe} Abstiegskosten: Die beste feste Regel auf den festen Instanzen ist „{R.REGEL_TEXT[bf]}“ "
        f"(mittleres Regret {de(z['mittel']['fest'][bf][0], 3)} Prozentpunkte auf den festen, {de(z['mittel']['frisch'][bf][0], 3)} auf den {z['instanzen']} frischen Instanzen, "
        f"{de(z['mittel']['gegen'][bf][0], 3)} in der Gegenprobe). "
        f"„Favorit je Familie“ minus diese Regel: {de(d1, 3)} Prozentpunkte (± {de(2 * f1, 3)}) auf den frischen Instanzen, {_regel_urteil_text(urteil_regel(z, 'familie', 'frisch'))}; "
        f"{de(d2, 3)} (± {de(2 * f2, 3)}) in der Gegenprobe, {_regel_urteil_text(urteil_regel(z, 'familie', 'gegen'))}. "
        f"Über die {c['zellen']} Zellen (2 Stadtzahlen × 3 Budgets) ist „Favorit je Familie“ besser als die beste feste Regel in {c['familie']['frisch']['besser']} (frisch) "
        f"und {c['familie']['gegen']['besser']} (Gegenprobe), in beiden Sätzen in {c['familie']['besser_in_beiden']}; schlechter in {c['familie']['frisch']['schlechter']} und "
        f"{c['familie']['gegen']['schlechter']}. Die Schwellenregel ist besser in {c['schwelle']['frisch']['besser']} und {c['schwelle']['gegen']['besser']}, schlechter in "
        f"{c['schwelle']['frisch']['schlechter']} und {c['schwelle']['gegen']['schlechter']} Zellen. "
        f"Die Einstellung zählt mit: Die ILS mit abgestimmter Störbreite (hier {z['w_abgestimmt']}) hat gegen die ILS mit Störbreite {S.W_STANDARD} das kleinere Regret in "
        f"{c['abstimmung']['frisch']['besser']} (frisch) und {c['abstimmung']['gegen']['besser']} (Gegenprobe) Zellen, in beiden Sätzen in {c['abstimmung']['besser_in_beiden']}. "
        "**Die Familie als Auswahlgrundlage ist nicht gesichert**: die Urteile sind einzelne Vergleiche mit zwei Standardfehlern, ohne Korrektur für viele Vergleiche; "
        "sie gelten für diese vier Verfahren, Zählweise voll und steilsten Abstieg."
    )
    return ("info", text)


def _regel_urteil_text(urteil: str) -> str:
    return {"besser": "besser", "schlechter": "schlechter", "kein Unterschied": "kein Unterschied festgestellt",
            "dieselbe Wahl": "dieselbe Wahl in jeder Familie", "Bezug": "sie ist selbst die beste feste Regel"}[urteil]
