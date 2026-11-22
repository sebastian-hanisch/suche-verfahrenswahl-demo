"""Konstanten: Auswahlmöglichkeiten der Regler, Farben und Presets."""

N_MIN, N_MAX, N_SCHRITT = 20, 60, 10                 # Experiment 1 live
FAMILIEN = ("gleich", "cluster", "gitter", "netz")
JE_STADT = (100, 300, 1000, 3000, 10000)             # Budget in Auswertungen je Stadt
STUFEN = (1, 3, 15)                                  # Budget in Abstiegskosten A(n), Experimente 2 und 3
N_REGEL = (30, 50)
SEED_MAX, DEFAULT_SEED = 999999, 0

DEFAULTS = {"n": 50, "familie": "gleich", "je_stadt": 1000, "stufe": 3, "n_regel": 50, "seed": DEFAULT_SEED}

FARBE = {"hc2": "#4c78a8", "hc2o": "#f58518", "ils": "#54a24b"}
FARBE_NACHBARSCHAFT = {"2": "#4c78a8", "2O": "#f58518"}
FARBE_SATZ = {"fest": "#4c78a8", "frisch": "#e45756", "gegen": "#b279a2"}
SATZ_TEXT = {"fest": "feste Instanzen", "frisch": "frische Instanzen", "gegen": "Gegenprobe"}
FARBE_LINIE = "#8a8a8a"

PRESETS = {
    "Budget unter einem Abstieg": {},
    "Budget für mehrere Abstiege": {"n": 30, "je_stadt": 10000},
    "Störstärke am Gitterrand": {"familie": "netz", "stufe": 15},
    "Regel auf frischen Instanzen": {"n_regel": 30, "stufe": 1},
}
PRESET_HELP = {
    "Budget unter einem Abstieg": "Voreinstellung: 50 Städte, gleichverteilt, 1.000 Auswertungen je Stadt. Das Budget liegt unter den Kosten eines ersten Abstiegs.",
    "Budget für mehrere Abstiege": "30 Städte mit 10.000 Auswertungen je Stadt: jedes der drei Verfahren beendet mehrere Abstiege.",
    "Störstärke am Gitterrand": "Experiment 2 für das Straßennetz bei 15 Abstiegskosten: Wo liegt die beste Störbreite im groben Raster, und was bringt die Nachschärfung?",
    "Regel auf frischen Instanzen": "Experiment 3 für 30 Städte bei einem Budget von 1 Abstiegskosten: Dort greift die Schwellenregel zu Hill Climbing mit 2-opt.",
}
