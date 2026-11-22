"""Regret und Regeln der Verfahrenswahl als reine Funktionen (ohne Zufall, mit Brüchen rechenbar).

Regret: ex-post-Mehrkosten eines Verfahrens gegen das beste Verfahren auf derselben Instanz. In der Demo sind die „Kosten“ mittlere Lücken
in Prozent, das Regret also eine Differenz in Prozentpunkten; `regret_relativ` teilt zusätzlich durch die besten Kosten (Handbeispiel des Plans).
Eine Regel legt VOR der Messung fest, welches Verfahren läuft; sie liest nur, was vorher bekannt ist (Budget in Abstiegskosten, Familie).
"""

SCHWELLE_STUFE = 3            # Regel „Schwelle“: unter so vielen Abstiegskosten Hill Climbing mit 2-opt, sonst ILS
REGELN = ("ils", "ilsa", "hc2", "hc2o", "schwelle", "familie")
REGEL_TEXT = {
    "ils": "immer ILS (Störbreite 5)",
    "ilsa": "immer ILS mit abgestimmter Störbreite",
    "hc2": "immer HC mit 2-opt",
    "hc2o": "immer HC mit 2-opt + Or-opt",
    "schwelle": "HC mit 2-opt unter 3 Abstiegskosten, sonst ILS (Störbreite 5)",
    "familie": "Favorit je Familie (aus den festen Instanzen)",
}
FESTE_REGELN = ("ils", "ilsa", "hc2", "hc2o")     # zugleich die vier Verfahren, gegen die das Regret gerechnet wird
VERFAHREN_KURZ = {"ils": "ILS (w = 5)", "ilsa": "ILS abgestimmt", "hc2": "HC 2-opt", "hc2o": "HC 2-opt + Or-opt"}


def regret(kosten: dict) -> dict:
    """Je Verfahren: Kosten minus die kleinsten Kosten der Instanz (nie negativ, das beste Verfahren hat 0)."""
    beste = min(kosten.values())
    return {v: k - beste for v, k in kosten.items()}


def regret_relativ(kosten: dict) -> dict:
    """Je Verfahren: (Kosten − beste Kosten) / beste Kosten."""
    beste = min(kosten.values())
    return {v: (k - beste) / beste for v, k in kosten.items()}


def mittleres_regret(tabelle: list, relativ: bool = False) -> dict:
    """Mittel des Regret je Verfahren über die Instanzen (`tabelle`: je Instanz ein Wörterbuch Verfahren → Kosten)."""
    if not tabelle:
        raise ValueError("keine Instanz")
    f = regret_relativ if relativ else regret
    zeilen = [f(z) for z in tabelle]
    return {v: sum(z[v] for z in zeilen) / len(zeilen) for v in tabelle[0]}


def favorit(tabelle: list, relativ: bool = False) -> tuple:
    """(Verfahren mit dem kleinsten mittleren Regret, dieses Regret); Gleichstand: das erste in der Reihenfolge der Tabelle."""
    mittel = mittleres_regret(tabelle, relativ)
    name = min(mittel, key=lambda v: mittel[v])     # min nimmt bei Gleichstand den ersten Schlüssel
    return name, mittel[name]


def wahl(regel: str, stufe, familie: str = "", favoriten: dict | None = None) -> str:
    """Verfahren, das die Regel bei diesem Budget (in Abstiegskosten) und dieser Familie laufen lässt."""
    if regel in FESTE_REGELN:
        return regel
    if regel == "schwelle":
        return "hc2" if stufe < SCHWELLE_STUFE else "ils"
    if regel == "familie":
        if favoriten is None or familie not in favoriten:
            raise ValueError("die Regel „familie“ braucht den Favoriten der Familie aus den festen Instanzen")
        return favoriten[familie]
    raise ValueError(f"unbekannte Regel: {regel}")


def mittel_und_fehler(werte: list) -> tuple:
    """(Mittel, Standardfehler des Mittels); bei einem Wert ist der Standardfehler 0."""
    m = len(werte)
    if m == 0:
        raise ValueError("keine Werte")
    mittel = sum(werte) / m
    if m == 1:
        return mittel, 0.0
    varianz = sum((w - mittel) ** 2 for w in werte) / (m - 1)
    return mittel, (varianz / m) ** 0.5
