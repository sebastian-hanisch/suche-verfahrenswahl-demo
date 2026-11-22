"""Texte, die in App und README wortgleich stehen (tests/test_texts.py vergleicht beide Fassungen)."""

ZAEHLWEISE = (
    "**Zählweise voll, ohne Umschalter.** Jede Bewertung eines Zugs zählt 1 Auswertung, jede Starttour und jede Störung zählt 1; es stehen alle Züge der "
    "Nachbarschaft zur Wahl, ohne Nachbarlisten und ohne Warteschlange; ein lokales Optimum ist erst bestätigt, wenn ein ganzer Durchgang über alle Züge "
    "keinen verbessernden fand. Abstiegsregel in allen Experimenten dieser Demo: steilster Abstieg (bester Zug, bei Gleichstand der erste der Zugtabelle); "
    "eine Zugreihenfolge spielt deshalb nur bei Gleichständen eine Rolle. Die Definitionen der drei Zählweisen voll, Listen und Warteschlange und das "
    "Experiment „Zählweise umschalten“ stehen in der Demo „Die Nachbarschaft ändert die Landschaft“ (`nachbarschaft-landschaft-demo`)."
)

VERWEIS_ZAEHLWEISE = (
    "Wie dieselbe Messung unter Listen oder unter der Warteschlange ausfällt, zeigt das Experiment „Zählweise umschalten“ der Demo "
    "„Die Nachbarschaft ändert die Landschaft“. Diese Demo zeigt keinen eigenen Umschalter: Ihre drei Experimente zählen voll."
)

BEGRIFFE = """
| Begriff | Bedeutung in dieser Demo |
|---|---|
| **Auswertung** | Budget-Einheit: die Bewertung eines Zugs (Längenänderung durch seine neuen und entfernten Kanten), einer Starttour oder einer Störung zählt 1. |
| **Abstiegskosten A(n)** | Median der Auswertungen eines ersten steilsten Abstiegs mit 2-opt + Or-opt von einer Zufallstour, über vier Familien gemessen. Budgets der Experimente 2 und 3 sind Vielfache davon (1, 3 und 15). |
| **Lücke** | Mehrlänge der besten Tour eines Laufs gegenüber der besten bekannten Tour der Instanz in Prozent. Die beste bekannte Tour ist die kürzeste aller Läufe dieser Messung an der Instanz; sie ist nicht als optimal bewiesen. |
| **Regret** | ex-post-Mehrkosten gegen das beste Verfahren: mittlere Lücke des gewählten Verfahrens an einer Instanz minus die kleinste mittlere Lücke der verglichenen Verfahren an dieser Instanz, in Prozentpunkten. |
| **Regel** | legt vor der Messung fest, welches Verfahren läuft; sie liest nur, was vorher bekannt ist: das Budget in Abstiegskosten und die Familie der Instanz. |
| **Feste und frische Instanzen, Gegenprobe** | Regeln und Einstellungen werden auf den festen Instanzen (Nummern 0 bis 9 je Familie) gewählt und auf den frischen (1000 bis 1009) bewertet; die Gegenprobe (2000 bis 2009) wiederholt die Bewertung. |
| **Störbreite w** | größte Abschnittslänge der Double-Bridge der Iterated Local Search. |
"""

VERFAHREN = """
| Name | Was es tut |
|---|---|
| **Hill Climbing mit Neustarts, 2-opt** (HC 2-opt) | Zufallstour, steilster Abstieg mit 2-opt (Umkehr eines Abschnitts, n(n − 3)/2 Züge je Schritt) bis zum bestätigten lokalen Optimum, dann eine neue Zufallstour, bis das Budget endet. |
| **Hill Climbing mit Neustarts, 2-opt + Or-opt** (HC 2-opt + Or-opt) | dasselbe mit der Vereinigung aus 2-opt und Or-opt (ein Abschnitt von 1 bis 3 Städten wandert in eine andere Lücke, in beiden Richtungen; doppelte Züge zählen einmal), n(11n − 63)/2 Züge je Schritt ab 10 Städten. |
| **Iterated Local Search** (ILS, iterierte Lokalsuche) | ein Abstieg mit 2-opt + Or-opt, danach wiederholt Störung und neuer Abstieg; die neue Tour wird behalten, wenn sie nicht länger ist. |
| **Lokale Double-Bridge** | Störung der ILS: drei aufeinanderfolgende Abschnitte B, C, D mit je 2 bis w Städten werden zu D C B umgeordnet; vier neue Kanten. Voreinstellung der Störbreite: w = 5. |
| **Steilster Abstieg** | je Schritt alle Züge bewerten und den besten ausführen; bei Gleichstand der erste der Zugtabelle (erst 2-opt nach Plätzen, dann Or-opt nach Abschnittslänge, Platz, Lücke, Richtung). |
"""

GRENZEN = """
* **Ein Modell, eine Zählweise, eine Abstiegsregel.** Die drei Experimente rechnen Rundtouren mit euklidischen Abständen, 20 bis 200 Städten, Zählweise voll und steilstem Abstieg. Für erste Verbesserung, Nachbarlisten und Warteschlange gelten die Zeilen der Karte mit ihren Fundstellen, nicht die Experimente hier.
* **Eigene Umsetzungen, erfundene Instanzen.** Keine reale Datenquelle; kein Lin-Kernighan-Löser (LKH), kein EAX, kein exakter Löser im Vergleich. Die Verfahren heißen nach dem, was sie tun.
* **Auswertungen, keine Zeit.** Die Demo zählt Auswertungen. Wer Zeit misst, zählt Nachbarlisten und inkrementelle Bewertung anders; darüber sagt die Demo nichts.
* **Beste bekannte Tour statt Optimum.** Die Referenz der Lücke ist die kürzeste Tour dieser Messung, nicht bewiesen optimal. Das Regret ist eine Differenz zweier Lücken derselben Instanz; die Referenz geht dort nur über den Nenner ein.
* **Kleine Stichproben.** 10 feste, 10 frische Instanzen und 10 der Gegenprobe je Familie, 4 Läufe je Aufbau; Urteile über Regeln und Störbreiten sind einzelne Vergleiche mit zwei Standardfehlern, ohne Korrektur für viele Vergleiche.
* **Die Karte zitiert.** Ihre Zeilen stammen aus den Demos der Reihe und gelten mit deren Voraussetzungen; eine Zeile ist keine Regel für andere Aufgaben, Größen oder Zählweisen.
* **Nichts hier ist neu.** Dass Zählweise, Abstimmung und Budget einen Vergleich verschieben, ist Lehrbuch- und Forschungswissen; neu ist nur, dass es sich hier mit Zähleinheiten nachrechnen lässt.
"""

FORMELN_LESEHILFE = """
**Gegeben** sind n Städte mit Abständen $d_{ij}$, ein Budget $B$ in Auswertungen und drei Verfahren. **Gesucht** ist, welches Verfahren bei diesem Budget
die kürzeste Tour findet, und woran die Antwort hängt.

| Symbol | Bedeutung |
|---|---|
| $n$ | Zahl der Städte |
| $M$ | Zahl der Züge der Nachbarschaft |
| $s$ | Zahl der ausgeführten Züge eines Abstiegs (Schritte) |
| $B$ | Budget in Auswertungen |
| $A(n)$ | Abstiegskosten: Median der Auswertungen eines ersten Abstiegs mit 2-opt + Or-opt |
| $L$ | Länge der besten Tour eines Laufs, $L^{*}$ die beste bekannte Tour der Instanz |
| $g_v(i)$ | mittlere Lücke des Verfahrens $v$ auf der Instanz $i$ in Prozent |
| $r_v(i)$ | Regret des Verfahrens $v$ auf der Instanz $i$ in Prozentpunkten |
"""
