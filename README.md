# Verfahrenswahl: Zählweise und Einstellung entscheiden – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-suche-verfahrenswahl-demo.streamlit.app/)**

Schlussstück der Reihe „Landschaften, Einstellung und Vergleich“ (Bereich Optimierung, Feld „Metaheuristiken und Suche“). Die acht Demos davor messen, wie die Landschaft einer Lieferroute (Rundtour, euklidisch) aussieht, was eine Nachbarschaft und eine Zählweise daran ändern, ob Auswählen und Einstellen lohnen und wann ein Vergleich kippt. Diese Demo stellt ihre Antworten auf eine **Entscheidungskarte**: jede Zeile mit Zählweise, Abstiegsregel, Voraussetzung und Fundstelle. Dazu kommen drei eigene Experimente unter der Zählweise voll: ob ein Budget überhaupt für einen Abstieg reicht, wie stark ein Verfahren an seiner Einstellung hängt, und ob eine Regel, die vorher feststeht, auf frischen Instanzen hilft.

Zur Vorgängerin „Einstellen lohnt“ ist die Demo eine Korrektur: Dort gilt die Antwort stillschweigend für eine Zählweise und ein einzelnes Verfahren; hier steht die Bedingung an jeder Zeile. Zu den Demos „Die Nachbarschaft ändert die Landschaft“, „Wann lohnt Auswählen?“ und „Ehrlicher Vergleich“ ist sie ein Kontrast ohne behobene Schwäche: Diese drei nennen ihre Bedingungen schon selbst, die Karte stellt sie nebeneinander.

Alle Instanzen sind erfunden (keine reale Datenquelle), alle Verfahren sind eigene Umsetzungen. Nichts an den Aussagen ist neu: Dass Zählweise, Einstellung und Budget einen Vergleich von Suchverfahren verschieben, ist Lehrbuch- und Forschungswissen. Neu ist nur, dass es sich hier mit Zähleinheiten nachrechnen lässt. Aussagen über das Auswählen von Verfahren und über den Nutzen von Landschaftsmerkmalen stehen als „nicht gesichert“.

## Kernfrage

1. Welches Verfahren, und woran hängt die Antwort?
2. Reicht das Budget überhaupt für einen Abstieg?
3. Zählt die Einstellung mehr als die Regel, nach der man auswählt?

<!-- TABELLE:kurz -->
**Kurzfassung der Messungen dieser Demo** (Rundtour, erfundene Instanzen der gemeinsamen Instanzbasis, vier Familien; Zählweise voll; steilster Abstieg, Gleichstand: erster Zug der Zugtabelle; eigene Umsetzungen; Experimente 2 und 3: je Familie 10 feste, 10 frische Instanzen und 10 der Gegenprobe, 4 Läufe je Aufbau):

* **Karte:** 16 Zeilen, davon 10 gemessen, 4 nicht gesichert, 1 nur Vormessung, 1 nicht gemessen; unter der Zählweise voll gemessen sind 14 Zeilen.
* **Kosten des ersten Abstiegs (Median, Zufallsstart):** Der erste Abstieg mit 2-opt kostet im Median 10.531 Auswertungen bei 30 Städten, 55.226 bei 50, 509.251 bei 100 und 4.383.251 bei 200; mit 2-opt + Or-opt 76.096, 438.301, 4.355.401 und 39.748.201 (120 Starts je Stadtzahl bis 60 Städte, 40 bei 100, 12 bei 200).
* **Mit 1.000 Auswertungen je Stadt** endet der erste Abstieg mit 2-opt in jedem Start bei 20 / 30 / 40 Städten und in keinem Start bei 60 / 100 / 200 Städten (bei 50 Städten in 23 von 120 Starts, Gegenprobe 10 von 120); mit 2-opt + Or-opt in keinem Start bei 30 / 40 / 50 / 60 / 100 / 200 Städten (bei 20 Städten in 89 von 120 Starts, Gegenprobe 73 von 120).
* **Mit 10.000 Auswertungen je Stadt** endet er mit 2-opt in jedem Start bei 20 / 30 / 40 / 50 / 60 / 100 Städten und in keinem Start bei 200 Städten; mit 2-opt + Or-opt in jedem Start bei 20 / 30 / 40 Städten und in keinem Start bei 60 / 100 / 200 Städten.
* **Abstiegskosten als Budget-Einheit:** A(30) = 76.096 und A(50) = 438.301 Auswertungen (Median des ersten Abstiegs mit 2-opt + Or-opt über vier Familien).
* **Störbreite der ILS (50 Städte, grobes Raster 2 / 3 / 5 / 9, Nachschärfung 12 / 16, Budgets 1, 3 und 15 Abstiegskosten):** Die beste Störbreite des groben Rasters liegt in 9 von 12 Zellen (4 Familien × 3 Budgets) am oberen Rand; die Nachschärfung ändert die Wahl in 10 Zellen. Ihr Gewinn ist nicht gesichert: Sie ist besser in 1 Zelle auf den frischen Instanzen und in 0 in der Gegenprobe, in beiden Sätzen in 0; schlechter in 0 und 0 (Differenz der mittleren Lücke ± zwei Standardfehler über je 10 Instanzen).
* **Beste feste Regel (30 und 50 Städte, Budgets 1, 3 und 15 Abstiegskosten, 6 Zellen; je 40 feste und 40 frische Instanzen und 40 der Gegenprobe; vier Verfahren):** Auf den festen Instanzen ist es „immer HC mit 2-opt“ in 4 Zellen und „immer ILS mit abgestimmter Störbreite“ in 2, „immer ILS (Störbreite 5)“ in 0 und „immer HC mit 2-opt + Or-opt“ in 0. „Immer ILS (Störbreite 5)“ ist schlechter als die beste feste Regel in 4 Zellen (frisch) und 3 (Gegenprobe), in beiden Sätzen in 3. Das mittlere Regret der besten festen Regel auf den frischen Instanzen reicht von 0,028 bis 0,394 Prozentpunkten und liegt in 4 Zellen bei mindestens 0,1 (rohes Maß; im Erwartungswert eine obere Schranke).
* **Einstellung:** Gegen die Störbreite 5 hat die auf allen Familien abgestimmte Störbreite das kleinere Regret in 2 von 6 Zellen (frisch) und 2 (Gegenprobe), in beiden Sätzen in 2 (50 Städte bei 3 Abstiegskosten; 50 Städte bei 15 Abstiegskosten); das größere in 0 und 0. Auf einem neuen Instanzsatz anstelle des frischen (Aussagenprüfung, Instanznummern 3000 bis 3009 je Familie, nicht Teil der Daten) war es 1 von 6 Zellen; die Richtung wiederholt sich bei 50 Städten (−0,24 bei 3, −0,30 bei 15 Abstiegskosten).
* **Regeln, die vorher feststehen:** „Favorit je Familie“ ist besser als die beste feste Regel in 2 von 6 Zellen auf den frischen Instanzen und in 1 in der Gegenprobe, in beiden Sätzen in 0; schlechter in 0 und 0. Die Schwellenregel (Hill Climbing mit 2-opt unter 3 Abstiegskosten, sonst ILS mit Störbreite 5) ist in 2 Zellen in beiden Sätzen schlechter und besser in 0 (frisch) und 0 (Gegenprobe). In 0 Zellen haben alle vier Familien denselben Favoriten. Die Familie als Auswahlgrundlage ist damit nicht gesichert: Kein Vorsprung wiederholt sich in beiden Sätzen, und die Urteile sind einzelne Vergleiche mit zwei Standardfehlern, ohne Korrektur für viele Vergleiche.
<!-- /TABELLE:kurz -->

Die Antwort auf Frage 1 ist die Karte. Sie nennt in keiner Zeile ein Verfahren als „das beste“, sondern zu jeder Antwort ihre Bedingungen: In den Messungen der Reihe hing die Lücke eines Verfahrens stark an der Zählweise (Zeile 2) und die Rangfolge der Nachbarschaften nur teilweise (Zeilen 1 und 2), an der Abstiegsregel (Zeile 5), an der Einstellung (Zeilen 7, 9 und 13) und am Budget (Zeilen 3 und 12).

## Die Entscheidungskarte

<!-- TABELLE:karte -->
| Nr | Frage | Antwort der Karte | Stufe | unter „voll“ |
|---|---|---|---|---|
| 1 | Welche Nachbarschaft bei gleichem Budget? | 2-opt hat die kleinste mittlere Lücke in 27 (voll), 33 (Listen) und 28 (Warteschlange) von je 36 Zellen, 3-opt in 0 von 108. Nach der vorab festgelegten Regel „entscheidet“ die Nachbarschaft in 3 von 18 Gruppen (mit Or-opt in der Standardfassung in 4 von 18). | ✅ gemessen | gemessen |
| 2 | Ändert die Zählweise das Ergebnis derselben Nachbarschaft? | Ja. 3-opt endet im Mittel 75,72 % (voll), 3,78 % (Listen, k = 8) und 1,11 % (Warteschlange) über der besten bekannten Tour. Die Rangfolgen der vier Nachbarschaften haben zwischen den Zählweisen Kendall τ 0,67 bis 0,89 (voll / Listen), 0,56 bis 0,78 (voll / Warteschlange) und 0,61 bis 0,94 (Listen / Warteschlange). Das Umschalten zeigt die Quell-Demo; hier gibt es keinen Umschalter. | ✅ gemessen | gemessen |
| 3 | Wie weit liegen schwache und starke Verfahren auseinander? | Unter voll beträgt der Gruppenfaktor zwischen (HC, SA) und (ILS, MA) 0,98 / 1,00 / 0,71 / 1,01 bei 30 · n / 100 · n / 1.000 · n / 5.000 · n Auswertungen über alle Familien (Faktor eins heißt: kein Abstand); je Familie liegt der Faktor zwischen 0,54 und 1,94; über die vier Budgets gibt es vier verschiedene Rangfolgen. Mit einem Bündel aus Listen (k = 8), Warteschlange und Gewinnregel lag er bei 1,37 und 5,45: Vormessung, in keiner Demo neu gemessen. | ✅ gemessen | gemessen |
| 4 | Lohnt Auswählen je Instanz? | Nicht gesichert. Ein Spielraum über 0,1 Prozentpunkten ist in 0 von 18 Zellen gesichert; die Zählung gesichert / offen / kein Spielraum / ohne Vergleich lautet 0 / 3 / 11 / 4. In der Gegenprobe mit anderen Instanzen lautet sie 0 / 0 / 8 / 1 über 9 Zellen. | ⚠️ nicht gesichert | gemessen |
| 5 | Welche Abstiegsregel? | Erste Verbesserung in zufälliger Reihenfolge hat in 6 von 6 Fällen die kleinste mittlere Lücke, bei beiden Verfahren. Welches der zwei Verfahren Favorit ist, hängt an der Regel: „ILS mit 2-opt“ bei steilstem Abstieg in 14 von 18 Fällen, bei fester Reihenfolge in 2 von 18, bei zufälliger in 9 von 18. | ✅ gemessen | gemessen |
| 6 | Helfen Landschaftsmerkmale bei der Wahl? | Nicht gesichert. Ihr Vorsprung vor drei einfachen Koordinatenmerkmalen hat ein 95-%-Intervall ganz über 0 in 0 von 18 Zellen bei Aufteilung nach Familie und in 0 von 18 nach Instanz. Die volle Messung kostet das 1,87-Fache des kleinen Budgets bei 30 Städten und das 2,05-Fache bei 50. | ⚠️ nicht gesichert | gemessen |
| 7 | Lohnt Einstellen? | Gegenüber einer geratenen Standardeinstellung ja: Gitter, Zufallssuche und Racing schlagen den Standard in 4 / 5 / 6 von 6 Bedingungen, der Standard sie in 0 / 0 / 0; die Reihenfolge der drei Zahlen ist nicht stabil, jede der drei Strategien schlägt den Standard in mindestens 4 von 6 Bedingungen. | ✅ gemessen | gemessen |
| 8 | Mit welcher Suchstrategie einstellen? | Nicht gesichert. Racing schlägt die Zufallssuche in 1 von 6 Bedingungen; das liegt an der Nachweisgrenze, in zwei Wiederholungen der Messung mit neuen Zufalls-Seeds waren es 0 von 6. Ein grobes Gitter mit mehreren Läufen je Zelle schlägt die Zufallssuche bei m = 3 (−0,37 Punkte) und m = 6 (−0,23); bei m = 12 ist kein Unterschied festgestellt (−0,04 [−0,16; +0,07]), die Differenz liegt dort an der Regelgrenze (in zwei Wiederholungen −0,13 und −0,10). Ein fester guter Wert aus einem Vorversuch schlägt die drei Suchen in 15 von 18 Vergleichen; er stammt aus einem Versuch mit dem 1,8-fachen Budget. | ⚠️ nicht gesichert | gemessen |
| 9 | Ist die Rangfolge meines Vergleichs belastbar? | Die Ordnung HC < SA < GA hält mit der Standardeinstellung von Simulated Annealing in allen 12 Zellen und kippt trotzdem: Gruppen zu 5 Läufen ordnen 29,5 / 40,8 / 51,6 % der Gruppenpaare verschieden, der Wechsel vom Mittel zum besten Lauf ändert die Rangfolge auf 46,0 / 81,0 / 93,7 % der Instanzen (die 93,7 % entstehen großenteils durch Gleichstand beim Maß „Bestes“), eine abgestimmte Einstellung von Simulated Annealing auf 3,2 / 27,0 / 55,6 % (dann gilt die Ordnung nur noch in 11 von 12 Zellen). Wer 30 Instanzen einzeln testet, findet zwischen einem Verfahren und sich selbst mit 73,5 % mindestens einen „signifikanten“ Unterschied. | ✅ gemessen | gemessen |
| 10 | Double-Bridge oder Abschnittstausch als Störung? | Die Wahl der Störung verschiebt Befunde. Mit dem Abschnittstausch (drei neue Kanten), den Teile der Vormessung „Double-Bridge“ nannten, endet die lokale Fassung in dem 1,65- bis 2,63-Fachen der verschiedenen Touren der globalen; mit der echten Double-Bridge (vier neue Kanten) und Abschnitten höchstens 5 ist es das 1,00- bis 1,15-Fache. Beim Auswahlspielraum lautet die Zählung 0 / 3 / 11 / 4 mit der Double-Bridge und 1 / 2 / 11 / 4 mit dem Abschnittstausch. | ✅ gemessen | gemessen |
| 11 | Was sagen Maße der Landschaft über eine Instanz? | Die exakte Autokorrelation der 2-opt-Wanderung ist für n = 5 bis 9 in jeder von 300 aufgezählten Instanzen je n derselbe Wert: Sie misst n, nicht die Instanz. Der Erfolg eines steilsten Abstiegs reicht bei 9 Städten trotzdem von 0,352 bis 1,000 (240 Instanzen). Die Fitness-Distanz-Korrelation ist in 80 von 80 Instanzen positiv; die Zahl der Gruppen lokaler Optima hängt an der Schwelle (ab 7 Kanten hat jede der 80 Instanzen genau eine). Im NK-Modell mit 16 zyklisch benachbarten Genen hat K = 4 im Mittel 171,7 bis 183,1 Einzugsgebiete. | ✅ gemessen | gemessen |
| 12 | Reicht mein Budget für einen ersten Abstieg? | Mit 1.000 Auswertungen je Stadt endet der erste Abstieg mit 2-opt in jedem Start bei 20 / 30 / 40 Städten und in keinem Start bei 60 / 100 / 200 Städten; mit 2-opt + Or-opt in keinem Start bei 30 / 40 / 50 / 60 / 100 / 200 Städten. Der erste Abstieg mit 2-opt kostet im Median 10.531 Auswertungen bei 30 Städten, 55.226 bei 50, 509.251 bei 100 und 4.383.251 bei 200. Wo kein Abstieg endet, vergleicht man abgebrochene Abstiege und keine Verfahren. Mit erster Verbesserung in Zufallsreihenfolge kostet der erste Abstieg im Median 28 · n (20 Orte) bis 183 · n (80 Orte) Auswertungen. | ✅ gemessen | gemessen |
| 13 | Wie stark hängt die Iterated Local Search an ihrer Störbreite? | Die beste Störbreite des groben Rasters liegt in 9 von 12 Zellen am oberen Rand; die Nachschärfung ändert die Wahl in 10 Zellen. Ihr Gewinn ist nicht gesichert: Sie ist besser in 1 Zelle auf den frischen Instanzen und in 0 in der Gegenprobe. Gegen die Störbreite 5 hat die auf allen Familien abgestimmte Störbreite das kleinere Regret in 2 von 6 Zellen (frisch) und 2 (Gegenprobe), in beiden Sätzen in 2. Auf einem neuen Instanzsatz anstelle des frischen waren es 1 von 6 Zellen; die Richtung wiederholt sich bei 50 Städten (−0,24 bei 3, −0,30 bei 15 Abstiegskosten). | ✅ gemessen | gemessen |
| 14 | Hilft beim Auswählen eine Regel, die vorher feststeht (nach Budget oder Familie)? | Nicht gesichert. „Favorit je Familie“ ist besser als die beste feste Regel in 2 von 6 Zellen auf den frischen Instanzen und in 1 in der Gegenprobe, in beiden Sätzen in 0. Die Schwellenregel (Hill Climbing mit 2-opt unter 3 Abstiegskosten, sonst ILS mit Störbreite 5) ist in 2 Zellen in beiden Sätzen schlechter. Die beste feste Regel ist „immer HC mit 2-opt“ in 4 Zellen und „immer ILS mit abgestimmter Störbreite“ in 2. | ⚠️ nicht gesichert | gemessen |
| 15 | Wie lang sollen Nachbarlisten sein? | Vormessung, in keiner Demo neu gemessen: Auf dem Straßennetz hatte die Iterated Local Search bei Listenlänge k = 5 / 10 / 20 / 40 die Lücke 6,803 / 2,213 / 0,864 / 0,748 %. | 🕰️ Vormessung | gegenstandslos |
| 16 | Exakte Verfahren, Baumsuche, Lin-Kernighan-Löser, Zeit statt Auswertungen, Nebenbedingungen? | Keine Aussage: in keiner Demo der Reihe gemessen. | 🚧 nicht gemessen | nicht gemessen |

Lesehilfe aus der Demo „Plateaus: wenn gleich gut nicht fertig heißt“: Wo eine Zeile lokale Optima zählt, gehört zur Aussage, was als Optimum gilt (einzelne Zustände oder ganze Plateaus); auf dem Gitter mit Manhattan-Abständen sind 98,6 bis 99,9 % der schwachen Optima nicht streng (n = 8 bis 10). Stufen: ✅ gemessen in einer Demo der Reihe, ⚠️ nicht gesichert, 🕰️ nur Vormessung, 🚧 nicht gemessen.
<!-- /TABELLE:karte -->

Voraussetzung, Zählweise, Abstiegsregel und Fundstelle je Zeile:

<!-- TABELLE:quellen -->
| Nr | Voraussetzung | Zählweise der Quelle | Abstiegsregel | Fundstelle |
|---|---|---|---|---|
| 1 | n = 30, 50, 100; Abstieg mit Neustarts und iterierte Lokalsuche; drei Familien; zwei Budgets; 6 Instanzen je Familie, 4 Läufe je Instanz | voll, Listen (k = 8) und Warteschlange nebeneinander | steilster Abstieg über die je Zählweise bewerteten Züge; Gleichstand: der erste Zug | „Die Nachbarschaft ändert die Landschaft“ (nachbarschaft-landschaft-demo), README: „Zitierbare Zahlen mit Voraussetzung, Fundstelle und Test“ und Tabelle nach „Zählweise umschalten“ |
| 2 | 3-opt, n = 50, Abstieg mit Neustarts, 800.000 Auswertungen, 18 Instanzen, 72 Läufe; Referenz nicht bewiesen optimal. Kendall τ: sechs Gruppen aus Stadtzahl und Verfahren, je Mittel über sechs Zellen | voll, Listen (k = 8) und Warteschlange nebeneinander | steilster Abstieg über die je Zählweise bewerteten Züge; Gleichstand: der erste Zug | „Die Nachbarschaft ändert die Landschaft“ (nachbarschaft-landschaft-demo), README: „Zitierbare Zahlen mit Voraussetzung, Fundstelle und Test“; Tabellen „Zählweise umschalten“ und „Rangfolgen zwischen den Zählweisen“ |
| 3 | Hill Climbing (HC), Simulated Annealing (SA), Iterated Local Search (ILS) und ein memetischer Algorithmus (MA); 56 Instanzen mit 20 bis 80 Orten, vier Familien, 12 Läufe; Gruppenfaktor = kleinere der mittleren Lücken von HC und SA geteilt durch die größere von ILS und MA | voll | erste Verbesserung, Zufallsreihenfolge der Züge | „Ehrlicher Vergleich: wann kippt die Rangfolge?“ (vergleich-kippt-demo), README: „Befunde und Korrekturen gegenüber Plan und Vormessung“ und „Experiment 5: Budget und Familie am Quartett“ |
| 4 | „ILS mit 2-opt“ gegen „ILS mit 2-opt + Or-opt“; 40 Instanzen mit 30 und 20 mit 50 Städten, 8 Läufe je Aufbau; Budgets 5, 20 und 80 Durchgänge; lokale Double-Bridge, Störbreite breit abgestimmt; Regret des besten festen Verfahrens als Band aus einer unteren und einer oberen Schranke | voll | drei Regeln nebeneinander: steilster Abstieg, erste Verbesserung in fester und in zufälliger Reihenfolge | „Wann lohnt Auswählen?“ (auswahl-lohnt-demo), README: „Kernfrage“, Kurzfassung der Messungen; „Befunde und Korrekturen gegenüber Plan und Vormessung“ |
| 5 | zwei Fassungen der Iterated Local Search; 40 Instanzen mit 30 und 20 mit 50 Städten; Budgets 5, 20 und 80 Durchgänge; die 6 Fälle sind 2 Stadtzahlen × 3 Budgets, die 18 Fälle 2 Stadtzahlen × 3 Budgets × 3 Abstimmungsbreiten | voll | drei Regeln im Vergleich: steilster Abstieg, erste Verbesserung in fester und in zufälliger Reihenfolge | „Wann lohnt Auswählen?“ (auswahl-lohnt-demo), README: „Kernfrage“, Kurzfassung der Messungen; Tabellen „Abstiegsregeln“ und „Favorit je Abstiegsregel“ |
| 6 | Merkmale aus einer Zufallswanderung mit 1.000 Schritten und aus 20 Abstiegen, in dieser einen Auslegung; 30 und 50 Städte; dieselben zwei Verfahren wie in der Zeile zum Auswählen | voll | wie in der Zeile zum Auswählen | „Wann lohnt Auswählen?“ (auswahl-lohnt-demo), README: „Kernfrage“, Kurzfassung der Messungen; „Messkosten und Wiederholbarkeit der Landschaftsmerkmale“; „Auswahl mit Merkmalen“; „Ein Tal oder mehrere Trichter?“ (trichter-demo), README: „Kernfrage“ |
| 7 | Annealing mit zwei Parametern, Rundtouren mit 20 bis 40 Orten, 3 000 Auswertungen je Lauf, Budget 1 000 Läufe; die sechs Bedingungen: m = 5, 20, 50 Konfigurationsinstanzen, einheitlich oder gemischt | voll | kein Abstieg: Simulated Annealing bewertet je Schritt einen zufällig gezogenen Zug | „Einstellen lohnt: Gitter, Zufallssuche und Racing bei gleichem Budget“ (einstellen-lohnt-demo), README: „Befunde (gemessen, keine Behauptungen)“, erste Zeile der Befundtabelle |
| 8 | wie in der Zeile „Lohnt Einstellen?“; grobes Gitter gegen Zufallssuche bei gleichem Budget, 100 Wiederholungen; Racing in einer vereinfachten eigenen Fassung | voll | kein Abstieg: Simulated Annealing bewertet je Schritt einen zufällig gezogenen Zug | „Einstellen lohnt: Gitter, Zufallssuche und Racing bei gleichem Budget“ (einstellen-lohnt-demo), README: „Kernfrage“, Kurzfassung der Messung; Befundtabelle |
| 9 | Hill Climbing (HC), Simulated Annealing (SA) und ein genetischer Algorithmus ohne Lokalsuche (GA); 63 Instanzen mit 20 bis 40 Orten, 60 Läufe je Zelle; die drei Prozentzahlen gehören zu den Budgets 1.000, 3.000, 10.000 Auswertungen; Mehrfachtest: 10 gegen 10 Läufe, Niveau 0,05, ohne Gleichstände | voll | erste Verbesserung, Zufallsreihenfolge der Züge | „Ehrlicher Vergleich: wann kippt die Rangfolge?“ (vergleich-kippt-demo), README: „Kernfrage“, Kurzfassung der Messungen; Experimente 1 bis 4 |
| 10 | kurze Iterated Local Search mit 2-opt (2·n Störungen, 60 Läufe), n = 30 und 40, 80 Instanzen; die Zählung des Auswahlspielraums wie in der Zeile zum Auswählen | voll | steilster Abstieg; beim Auswahlspielraum drei Regeln nebeneinander | „Ein Tal oder mehrere Trichter?“ (trichter-demo), README: „Kernfrage“, Befund mit seinen Voraussetzungen, Punkte 3 und 5; „Wann lohnt Auswählen?“ (auswahl-lohnt-demo), README: „Kernfrage“, Kurzfassung der Messungen |
| 11 | Rundtour mit 2-opt; alle Touren aufgezählt bis 9 Städte, darüber 200 Abstiege von Zufallstouren je Instanz (n = 30 und 40); NK-Modell der gemeinsamen Instanzbasis; ob solche Maße bei der Wahl eines Verfahrens helfen, steht in der Zeile zu den Landschaftsmerkmalen | voll | steilster Abstieg; Gleichstand: der erste Zug in fester Reihenfolge | „Landschaft sehen und Rauigkeit messen“ (landschaft-messen-demo), README: „Kernfrage“, Antwort in einem Absatz; „Einzugsgebiete: wohin führt ein Abstieg?“ (einzugsgebiete-demo), README: „Kernfrage“, Antwort in einem Absatz; „Ein Tal oder mehrere Trichter?“ (trichter-demo), README: „Kernfrage“, Befund mit seinen Voraussetzungen, Punkte 1 und 2 |
| 12 | Zufallsstarts auf Instanzen der vier Familien: 120 Starts je Stadtzahl bis 60 Städte, 40 bei 100, 12 bei 200; Hauptsatz und Gegenprobe; die Zahl zur ersten Verbesserung stammt aus der Demo zum ehrlichen Vergleich | voll | steilster Abstieg; Gleichstand: der erste Zug der Zugtabelle (letzter Satz: erste Verbesserung, Zufallsreihenfolge der Züge) | „Verfahrenswahl: Zählweise und Einstellung entscheiden“ (suche-verfahrenswahl-demo), README: „Kernfrage“, Kurzfassung der Messungen; Tabelle „Kosten des ersten Abstiegs“; „Wann lohnt Auswählen?“ (auswahl-lohnt-demo), README: Tabelle „Kosten eines Abstiegs“ (dieselben Mediane 10.531 und 55.226 für 2-opt mit steilstem Abstieg); „Ehrlicher Vergleich: wann kippt die Rangfolge?“ (vergleich-kippt-demo), README: „Befunde und Korrekturen gegenüber Plan und Vormessung“; Tabelle der Kosten des ersten Abstiegs |
| 13 | Iterated Local Search mit 2-opt + Or-opt und lokaler Double-Bridge; 50 Städte, grobes Raster 2 / 3 / 5 / 9, Nachschärfung 12 / 16, Budgets 1, 3 und 15 Abstiegskosten; je Familie 10 feste, 10 frische Instanzen und 10 der Gegenprobe, 4 Läufe je Aufbau; Urteile aus Differenz ± zwei Standardfehler; Regret (ex-post-Mehrkosten gegen das beste Verfahren) über 30 und 50 Städte | voll | steilster Abstieg; Gleichstand: der erste Zug der Zugtabelle | „Verfahrenswahl: Zählweise und Einstellung entscheiden“ (suche-verfahrenswahl-demo), README: „Kernfrage“, Kurzfassung der Messungen; Tabellen „Störbreite“ und „Favoriten und Einstellung“ |
| 14 | vier Verfahren (zwei Hill Climbing mit Neustarts, ILS mit Störbreite 5 und mit abgestimmter Störbreite); 30 und 50 Städte, Budgets 1, 3 und 15 Abstiegskosten, 6 Zellen; je 40 feste und 40 frische Instanzen und 40 der Gegenprobe; Regret als rohes Maß; einzelne Vergleiche mit zwei Standardfehlern, ohne Korrektur für viele Vergleiche | voll | steilster Abstieg; Gleichstand: der erste Zug der Zugtabelle | „Verfahrenswahl: Zählweise und Einstellung entscheiden“ (suche-verfahrenswahl-demo), README: „Kernfrage“, Kurzfassung der Messungen; Tabelle „Regeln“ |
| 15 | andere Umsetzung und andere Instanzen als die Demos; Budget 20 000 Auswertungen, 25 Instanzen, 10 Läufe; im Bericht als nicht vorab festgelegte Zusatzmessung geführt | Bündel aus Nachbarlisten, Warteschlange und Gewinnkriterium: keine der drei Zählweisen der Reihe | erste Verbesserung | Vormessung VORMESSUNG_V9b.md: Ursachenprüfung zum Straßennetz (Zusatz, nicht vorab) |
| 16 | entfällt | entfällt | entfällt | „Verfahrenswahl: Zählweise und Einstellung entscheiden“ (suche-verfahrenswahl-demo), README: „Bewusst nicht enthalten und nicht gemessen“ |
<!-- /TABELLE:quellen -->

Regeln der Karte (geprüft von `tests/test_karte.py`): Jede Zahl einer Zeile steht wörtlich in einem Beleg, und jeder Beleg steht wörtlich in der README der genannten Demo (Zeile 15: im genannten Bericht der Vormessung). Der Test liest die README der Quell-Demo, solange ihr Ordner neben diesem liegt; sonst überspringt er sich für diese Quelle. Die Zeilen 12 bis 14 stammen aus dieser Demo; ihre Belege sind Sätze der Kurzfassung oben, die `tests/test_claims.py` aus der eingefrorenen Messung neu erzeugt. Eine Zahl aus der Vormessung (Messungen vor dem Bau, mit anderen Instanzen, einem anderen Zufallsgenerator und teils anderen Zählweisen) steht nur, wo keine gebaute Demo sie ersetzt, und ist als „Vormessung, in keiner Demo neu gemessen“ gekennzeichnet.

Verweis statt Umschalter: Wie dieselbe Messung unter Listen oder unter der Warteschlange ausfällt, zeigt das Experiment „Zählweise umschalten“ der Demo „Die Nachbarschaft ändert die Landschaft“. Diese Demo zeigt keinen eigenen Umschalter: Ihre drei Experimente zählen voll.

## Befunde und Korrekturen

Vor dem Bau gab es einen Plan und Messungen mit anderen Instanzen und einem anderen Zufallsgenerator („Vormessung“). Die Demo nutzt die gemeinsame Instanzbasis der Reihe und einen eigenen, plattformgleichen Zufallsgenerator (SplitMix64); jede Zahl der Experimente ist mit der Demo neu gemessen, jede Zahl der Karte aus einer gebauten Demo zitiert. Was sich gegenüber Plan und Vormessung verschoben oder gedreht hat:

| Aussage des Plans oder der Vormessung | Gebaut | Folge |
|---|---|---|
| Karte „nur aus den Berichten der Vormessung“ | Karte aus den READMEs der acht gebauten Demos und aus der eigenen Messung; eine Zeile (Nachbarlisten) und ein Halbsatz (Zeile 3) nennen noch die Vormessung, gekennzeichnet | Wo Plan und gebaute Demo sich widersprechen, steht die gebaute Zahl |
| Unter Listen liegt die Vereinigung aus 2-opt und Or-opt in 21 von 36 Zellen vorn | unter Listen 2-opt in 33 von 36 Zellen (Zeile 1) | **gedreht**; die Demo zur Nachbarschaft zählt Listen nach der festen Definition der Reihe |
| 3-opt bei 50 Städten: 75,7 % (voll), 1,35 % (Warteschlange), 0,68 % (Listen) | 75,72 % / 1,11 % / 3,78 % (Zeile 2) | Listen verschoben, Reihenfolge von Listen und Warteschlange vertauscht |
| Gruppenfaktor unter voll 0,99 und 1,03 | 0,98 / 1,00 / 0,71 / 1,01 über vier Budgets (Zeile 3) | bestätigt bei 30 · n, 100 · n und 5.000 · n über alle Familien; bei 1.000 · n 0,71; je Familie 0,54 bis 1,94 |
| Auswählen: eine Umsetzung der Vormessung fand Spielraum, eine zweite nicht | unter voll in 0 von 18 Zellen gesichert (Zeile 4) | bleibt „nicht gesichert“ |
| Landschaftsmerkmale: in 0 von 4 Zellen ein Vorsprung, Messkosten über dem kleinen Budget | 0 von 18 Zellen; die volle Messung kostet das 1,87- und 2,05-Fache des kleinen Budgets (Zeile 6) | bleibt „nicht gesichert“ |
| Gitter, Zufallssuche und Racing schlagen den Standard in 5 / 4 / 5 von 6 Bedingungen; Racing schlägt die Zufallssuche in 0 von 6 | 4 / 5 / 6 von 6; Racing in 1 von 6 (Zeilen 7 und 8) | Richtung gleich, Zahlen im Rahmen der Streuung (Zählung 4 bis 6 von 6; Racing gegen Zufallssuche 0 bis 1 von 6) |
| Grobes Gitter liegt bei gleichem Budget für 3, 6 und 12 Konfigurationsinstanzen vor der Zufallssuche | bei 3 und 6 ja, bei 12 kein Unterschied festgestellt (Zeile 8) | eingeschränkt |
| Rangfolge HC < SA < GA kippt nicht durch Familie und Budget | gilt nur mit der Standardeinstellung von Simulated Annealing: 12 von 12 Zellen, mit abgestimmter Einstellung 11 von 12 (Zeile 9) | eingeschränkt |
| „Double-Bridge“ der Vormessung | war in Teilen ein Abschnittstausch mit drei neuen Kanten; mit der echten Double-Bridge ändern sich Befunde (Zeile 10) | eigene Zeile der Karte |
| Erster Abstieg mit 2-opt bei 30 Städten: 10.935 Auswertungen im Median | 10.531 (120 Starts, vier Familien; dieselbe Zahl in der Demo „Wann lohnt Auswählen?“) | im Band |
| Erster Abstieg unter voll bei 100 Städten: „über 240.000“; bei 200 Städten nicht gemessen | 509.251 und 4.383.251 im Median (2-opt); mit 2-opt + Or-opt 4.355.401 und 39.748.201 | Messlücke des Plans geschlossen |
| Handbeispiel: „27 Auswertungen in 3 Schritten“ | 28 Auswertungen: 1 für die Starttour und 3 Durchgänge zu je 9 Zügen; ausgeführt werden 2 Züge | Zählregel der Reihe (die Starttour zählt 1); „Schritt“ heißt hier ausgeführter Zug |
| Experiment 2 mit Störbreiten 2 / 5 / 10 / 25 und zwei Werten darüber | 2 / 3 / 5 / 9 und Nachschärfung 12 / 16, nur 50 Städte | Die lokale Double-Bridge begrenzt die Abschnittslänge auf (n − 2)/3, abgerundet; bei 30 Städten wirken Breiten über 9 nicht |
| Experiment 2: Wirkung der Störbreite unter voll nicht gemessen | Randlage in 9 von 12 Zellen; Gewinn der Nachschärfung nicht gesichert (besser in 1 Zelle frisch, 0 in der Gegenprobe) | gemessen |
| Experiment 3: Regeln „immer ILS“, „immer HC mit 2-opt“, Schwelle bei 3 Abstiegskosten, Favorit je Familie | zusätzlich „immer HC mit 2-opt + Or-opt“ und „immer ILS mit abgestimmter Störbreite“; ein dritter Instanzsatz als Gegenprobe | Mit Störbreite 5 ist „immer ILS“ in keiner der 6 Zellen die beste feste Regel; erst die abgestimmte Fassung ist es in 2. Die Schwellenregel des Plans ist in 2 Zellen in beiden Sätzen schlechter |
| Karte neben Experiment 1 eingefärbt nach „beantwortbar“ | nicht gebaut; das Verdikt von Experiment 1 sagt es für die gewählte Instanz, die Karte hat die Spalte „unter voll“ | Die Zeilen der Karte gelten für die Stadtzahlen ihrer Quellen, nicht für den Regler |
| Familie „Straßennetz“ nur im Test | in allen Messungen (vier Familien der Instanzbasis) | |
| Name `landschaft-verfahrenswahl-demo`, Titel mit „Abstimmung“ und „Familie“ | `suche-verfahrenswahl-demo`, „Verfahrenswahl: Zählweise und Einstellung entscheiden“ | Entscheidung des Betreibers |

## Modell

**Aufgabe.** Rundtour durch n Städte mit ganzzahligen Koordinaten in einem Quadrat der Seitenlänge 10.000 und euklidischen Abständen. Vier Familien der gemeinsamen Instanzbasis der Reihe: gleichverteilt, geclustert, Gitter mit Rauschen, Straßennetz (Punkte entlang weniger Strecken). Die Instanznummer bestimmt den Zufalls-Seed der Instanz; jeder Lauf hat einen eigenen Zufalls-Seed aus Instanz, Verfahren und Laufnummer.

**Zählweise voll, ohne Umschalter.** Jede Bewertung eines Zugs zählt 1 Auswertung, jede Starttour und jede Störung zählt 1; es stehen alle Züge der Nachbarschaft zur Wahl, ohne Nachbarlisten und ohne Warteschlange; ein lokales Optimum ist erst bestätigt, wenn ein ganzer Durchgang über alle Züge keinen verbessernden fand. Abstiegsregel in allen Experimenten dieser Demo: steilster Abstieg (bester Zug, bei Gleichstand der erste der Zugtabelle); eine Zugreihenfolge spielt deshalb nur bei Gleichständen eine Rolle. Die Definitionen der drei Zählweisen voll, Listen und Warteschlange und das Experiment „Zählweise umschalten“ stehen in der Demo „Die Nachbarschaft ändert die Landschaft“ (`nachbarschaft-landschaft-demo`).

Ein Schritt wird nur ausgeführt, wenn alle seine Auswertungen noch ins Budget passen; gewertet wird die beste je gesehene Tour. Ein steilster Abstieg mit s ausgeführten Zügen kostet 1 + (s + 1) · M Auswertungen (M Züge je Durchgang, der letzte Durchgang bestätigt das Optimum). Zugzahlen: 2-opt n(n − 3)/2, also 405 bei 30 und 4.850 bei 100 Städten; 2-opt + Or-opt n(11n − 63)/2 ab 10 Städten, also 4.005 bei 30 und 12.175 bei 50.

**Die Verfahren.**


| Name | Was es tut |
|---|---|
| **Hill Climbing mit Neustarts, 2-opt** (HC 2-opt) | Zufallstour, steilster Abstieg mit 2-opt (Umkehr eines Abschnitts, n(n − 3)/2 Züge je Schritt) bis zum bestätigten lokalen Optimum, dann eine neue Zufallstour, bis das Budget endet. |
| **Hill Climbing mit Neustarts, 2-opt + Or-opt** (HC 2-opt + Or-opt) | dasselbe mit der Vereinigung aus 2-opt und Or-opt (ein Abschnitt von 1 bis 3 Städten wandert in eine andere Lücke, in beiden Richtungen; doppelte Züge zählen einmal), n(11n − 63)/2 Züge je Schritt ab 10 Städten. |
| **Iterated Local Search** (ILS, iterierte Lokalsuche) | ein Abstieg mit 2-opt + Or-opt, danach wiederholt Störung und neuer Abstieg; die neue Tour wird behalten, wenn sie nicht länger ist. |
| **Lokale Double-Bridge** | Störung der ILS: drei aufeinanderfolgende Abschnitte B, C, D mit je 2 bis w Städten werden zu D C B umgeordnet; vier neue Kanten. Voreinstellung der Störbreite: w = 5. |
| **Steilster Abstieg** | je Schritt alle Züge bewerten und den besten ausführen; bei Gleichstand der erste der Zugtabelle (erst 2-opt nach Plätzen, dann Or-opt nach Abschnittslänge, Platz, Lücke, Richtung). |


**Begriffe.**


| Begriff | Bedeutung in dieser Demo |
|---|---|
| **Auswertung** | Budget-Einheit: die Bewertung eines Zugs (Längenänderung durch seine neuen und entfernten Kanten), einer Starttour oder einer Störung zählt 1. |
| **Abstiegskosten A(n)** | Median der Auswertungen eines ersten steilsten Abstiegs mit 2-opt + Or-opt von einer Zufallstour, über vier Familien gemessen. Budgets der Experimente 2 und 3 sind Vielfache davon (1, 3 und 15). |
| **Lücke** | Mehrlänge der besten Tour eines Laufs gegenüber der besten bekannten Tour der Instanz in Prozent. Die beste bekannte Tour ist die kürzeste aller Läufe dieser Messung an der Instanz; sie ist nicht als optimal bewiesen. |
| **Regret** | ex-post-Mehrkosten gegen das beste Verfahren: mittlere Lücke des gewählten Verfahrens an einer Instanz minus die kleinste mittlere Lücke der verglichenen Verfahren an dieser Instanz, in Prozentpunkten. |
| **Regel** | legt vor der Messung fest, welches Verfahren läuft; sie liest nur, was vorher bekannt ist: das Budget in Abstiegskosten und die Familie der Instanz. |
| **Feste und frische Instanzen, Gegenprobe** | Regeln und Einstellungen werden auf den festen Instanzen (Nummern 0 bis 9 je Familie) gewählt und auf den frischen (1000 bis 1009) bewertet; die Gegenprobe (2000 bis 2009) wiederholt die Bewertung. |
| **Störbreite w** | größte Abschnittslänge der Double-Bridge der Iterated Local Search. |


Die Formeln (Kosten eines Abstiegs, Lücke, Regret, mittleres Regret einer Regel) stehen im Expander „📐 Mathematische Formulierung“ der App.

## Methodik

1. **Karte.** Die Zeilen sind von Hand aus den READMEs der Reihe zusammengestellt und in `data/lvw_karte.json` eingefroren: je Zeile Frage, Antwort, Stufe, Voraussetzung, Zählweise, Abstiegsregel, Eintrag „unter voll“ und die Belege (wörtliche Satzstücke der Quelle).
2. **Experiment 1: Reicht das Budget für einen Abstieg?** Vorgerechnet: erste steilste Abstiege von Zufallstouren bei 20, 30, 40, 50, 60, 100 und 200 Städten, vier Familien, zwei Instanzsätze (Hauptsatz und Gegenprobe), 2-opt und 2-opt + Or-opt. Bis 60 Städte 10 Instanzen je Familie und 3 Starts, bei 100 Städten 5 und 2, bei 200 Städten 3 und 1. Live: 6 Läufe je Verfahren auf einer wählbaren Instanz mit 20 bis 60 Städten und einem Budget von 100 bis 10.000 Auswertungen je Stadt.
3. **Experiment 2: Abstimmung und Randlage.** ILS bei 50 Städten mit den Störbreiten 2, 3, 5, 9 (grobes Raster) und 12, 16 (Nachschärfung). Die Störbreite mit der kleinsten mittleren Lücke wird je Familie und Budget auf den festen Instanzen gewählt, einmal im groben und einmal im ganzen Raster, und auf den frischen Instanzen und in der Gegenprobe bewertet.
4. **Experiment 3: Regel vor der Messung.** Vier Verfahren (HC 2-opt, HC 2-opt + Or-opt, ILS mit Störbreite 5, ILS mit der auf allen festen Instanzen abgestimmten Störbreite) bei 30 und 50 Städten und drei Budgets. Sechs Regeln: viermal „immer dieses Verfahren“, die Schwellenregel (HC 2-opt unter 3 Abstiegskosten, sonst ILS mit Störbreite 5) und „Favorit je Familie“ (je Familie das Verfahren mit dem kleinsten mittleren Regret auf den festen Instanzen). Verglichen wird jede Regel mit der besten festen Regel der festen Instanzen als gepaarte Differenz des Regret über 40 Instanzen.
5. **Urteile.** „besser“ und „schlechter“ heißen: das Intervall Differenz ± zwei Standardfehler liegt ganz unter oder ganz über 0. Das ist ein einzelner Vergleich ohne Korrektur für viele Vergleiche; als gesichert gilt hier nur, was sich in beiden Bewertungssätzen zeigt.

Alle Läufe der Experimente 2 und 3 haben das Budget 15 · A(n); die Stände bei 1 und 3 · A(n) sind Anfangsstücke desselben Laufs (ein Test vergleicht das mit eigenen Läufen des kleinen Budgets).

## Befunde (gemessen, keine Behauptungen)

Alle Tabellen schreibt `tools/lvw_readme_tabellen.py` aus der eingefrorenen Messung `data/lvw_messung.json`; `tests/test_claims.py` vergleicht sie mit dieser README. Alles gilt für: Rundtour, erfundene Instanzen der gemeinsamen Instanzbasis, Zählweise voll, steilster Abstieg mit Gleichstandsregel „erster Zug der Zugtabelle“, eigene Umsetzungen.

### Kosten des ersten Abstiegs

Auswertungen eines ersten steilsten Abstiegs von einer Zufallstour, über alle vier Familien. „Beendet“ zählt die Starts, deren Abstieg mit dem genannten Budget je Stadt fertig wird.

<!-- TABELLE:kosten -->
| n | Nachbarschaft | Starts | erster Abstieg (Auswertungen, Median) | Spanne | Median je Stadt | Starts mit beendetem Abstieg bei 100 / 1.000 / 10.000 je Stadt | Gegenprobe: Median | Gegenprobe: beendet bei 100 / 1.000 / 10.000 |
|---|---|---|---|---|---|---|---|---|
| 20 | 2-opt | 120 | 2.721 | 1.531 bis 3.571 | 136 | 2 / 120 / 120 | 2.891 | 2 / 120 / 120 |
| 20 | 2-opt + Or-opt | 120 | 18.841 | 12.561 bis 21.981 | 942 | 0 / 89 / 120 | 18.841 | 0 / 73 / 120 |
| 30 | 2-opt | 120 | 10.531 | 7.696 bis 13.771 | 351 | 0 / 120 / 120 | 10.531 | 0 / 120 / 120 |
| 30 | 2-opt + Or-opt | 120 | 76.096 | 60.076 bis 104.131 | 2.537 | 0 / 0 / 120 | 80.101 | 0 / 0 / 120 |
| 40 | 2-opt | 120 | 27.011 | 20.721 bis 33.301 | 675 | 0 / 120 / 120 | 26.641 | 0 / 120 / 120 |
| 40 | 2-opt + Or-opt | 120 | 211.121 | 158.341 bis 271.441 | 5.278 | 0 / 0 / 120 | 211.121 | 0 / 0 / 120 |
| 50 | 2-opt | 120 | 55.226 | 43.476 bis 71.676 | 1.105 | 0 / 23 / 120 | 55.226 | 0 / 10 / 120 |
| 50 | 2-opt + Or-opt | 120 | 438.301 | 353.076 bis 547.876 | 8.766 | 0 / 0 / 115 | 438.301 | 0 / 0 / 115 |
| 60 | 2-opt | 120 | 99.181 | 75.241 bis 126.541 | 1.653 | 0 / 0 / 120 | 99.181 | 0 / 0 / 120 |
| 60 | 2-opt + Or-opt | 120 | 805.951 | 662.671 bis 967.141 | 13.433 | 0 / 0 / 0 | 805.951 | 0 / 0 / 0 |
| 100 | 2-opt | 40 | 509.251 | 417.101 bis 591.701 | 5.093 | 0 / 0 / 40 | 504.401 | 0 / 0 / 40 |
| 100 | 2-opt + Or-opt | 40 | 4.355.401 | 3.836.901 bis 4.770.201 | 43.554 | 0 / 0 / 0 | 4.303.551 | 0 / 0 / 0 |
| 200 | 2-opt | 12 | 4.383.251 | 3.979.401 bis 4.925.001 | 21.916 | 0 / 0 / 0 | 4.462.051 | 0 / 0 / 0 |
| 200 | 2-opt + Or-opt | 12 | 39.748.201 | 37.824.901 bis 45.304.401 | 198.741 | 0 / 0 / 0 | 39.855.051 | 0 / 0 / 0 |
<!-- /TABELLE:kosten -->

Median je Familie (Hauptsatz):

<!-- TABELLE:familien -->
| Nachbarschaft | Familie | n = 20 | n = 30 | n = 40 | n = 50 | n = 60 | n = 100 | n = 200 |
|---|---|---|---|---|---|---|---|---|
| 2-opt | gleichverteilt | 2.721 | 10.126 | 25.901 | 55.226 | 95.761 | 506.826 | 4.452.201 |
| 2-opt | geclustert | 2.806 | 10.531 | 28.491 | 59.926 | 104.311 | 511.676 | 4.314.301 |
| 2-opt | Gitter mit Rauschen | 2.466 | 9.316 | 24.791 | 48.764 | 87.211 | 455.901 | 4.018.801 |
| 2-opt | Straßennetz | 2.721 | 10.936 | 29.601 | 59.926 | 107.731 | 552.901 | 4.826.501 |
| 2-opt + Or-opt | gleichverteilt | 18.841 | 76.096 | 211.121 | 444.388 | 814.906 | 4.355.401 | 39.320.801 |
| 2-opt + Or-opt | geclustert | 17.271 | 80.101 | 211.121 | 450.476 | 841.771 | 4.355.401 | 40.175.601 |
| 2-opt + Or-opt | Gitter mit Rauschen | 17.271 | 72.091 | 196.041 | 432.214 | 770.131 | 4.148.001 | 38.038.601 |
| 2-opt + Or-opt | Straßennetz | 18.841 | 80.101 | 211.121 | 438.301 | 823.861 | 4.433.176 | 43.167.401 |
<!-- /TABELLE:familien -->

Lesebeispiel: Bei 100 Städten kostet der erste Abstieg mit 2-opt im Median 509.251 Auswertungen, das sind 5.093 je Stadt. Wer dort mit 1.000 Auswertungen je Stadt vergleicht, vergleicht in jedem der 40 Starts einen abgebrochenen Abstieg.

### Störbreite: Wahl im groben Raster und Nachschärfung

50 Städte, Iterated Local Search mit 2-opt + Or-opt. Negative Differenz heißt: die nachgeschärfte Wahl hat die kleinere mittlere Lücke.

<!-- TABELLE:abstimmung -->
| Familie | Budget (Abstiegskosten) | mittlere Lücke fest je Störbreite 2 / 3 / 5 / 9 / 12 / 16 (%) | Wahl grob | am oberen Rand | Wahl nachgeschärft | Lücke der groben / der nachgeschärften Wahl, frisch (%) | nachgeschärft − grob, frisch (Punkte ± 2 Standardfehler) | nachgeschärft − grob, Gegenprobe | Urteil frisch / Gegenprobe |
|---|---|---|---|---|---|---|---|---|---|
| gleichverteilt | 1 | 3,740 / 3,618 / 3,802 / 3,113 / 2,599 / 2,288 | 9 | ja | 16 | 2,809 / 2,824 | 0,015 ± 1,277 | 0,031 ± 1,234 | kein Unterschied / kein Unterschied |
| gleichverteilt | 3 | 2,915 / 2,301 / 2,052 / 0,960 / 0,832 / 0,698 | 9 | ja | 16 | 0,856 / 1,027 | 0,171 ± 0,304 | −0,514 ± 0,652 | kein Unterschied / kein Unterschied |
| gleichverteilt | 15 | 1,853 / 0,753 / 0,597 / 0,206 / 0,060 / 0,052 | 9 | ja | 16 | 0,250 / 0,179 | −0,071 ± 0,184 | −0,064 ± 0,089 | kein Unterschied / kein Unterschied |
| geclustert | 1 | 1,304 / 1,181 / 1,303 / 1,134 / 1,486 / 2,081 | 9 | ja | 9 | 1,639 / 1,639 | 0,000 ± 0,000 | 0,000 ± 0,000 | dieselbe Wahl / dieselbe Wahl |
| geclustert | 3 | 0,838 / 0,386 / 0,503 / 0,365 / 0,317 / 0,402 | 9 | ja | 12 | 0,462 / 0,197 | −0,264 ± 0,194 | 0,132 ± 0,358 | besser / kein Unterschied |
| geclustert | 15 | 0,590 / 0,168 / 0,090 / 0,076 / 0,024 / 0,065 | 9 | ja | 12 | 0,038 / 0,030 | −0,008 ± 0,086 | 0,012 ± 0,021 | kein Unterschied / kein Unterschied |
| Gitter mit Rauschen | 1 | 3,120 / 2,474 / 2,631 / 2,823 / 2,472 / 2,643 | 3 | nein | 12 | 2,916 / 3,554 | 0,638 ± 0,815 | −0,288 ± 0,588 | kein Unterschied / kein Unterschied |
| Gitter mit Rauschen | 3 | 1,881 / 1,575 / 1,822 / 1,147 / 0,961 / 1,159 | 9 | ja | 12 | 1,560 / 1,624 | 0,064 ± 0,569 | 0,048 ± 0,278 | kein Unterschied / kein Unterschied |
| Gitter mit Rauschen | 15 | 1,327 / 0,982 / 0,800 / 0,322 / 0,159 / 0,234 | 9 | ja | 12 | 0,443 / 0,245 | −0,198 ± 0,217 | −0,056 ± 0,104 | kein Unterschied / kein Unterschied |
| Straßennetz | 1 | 0,837 / 0,620 / 0,706 / 1,366 / 1,008 / 0,981 | 3 | nein | 3 | 1,524 / 1,524 | 0,000 ± 0,000 | 0,000 ± 0,000 | dieselbe Wahl / dieselbe Wahl |
| Straßennetz | 3 | 0,736 / 0,217 / 0,089 / 0,265 / 0,140 / 0,071 | 5 | nein | 16 | 0,583 / 0,247 | −0,336 ± 0,665 | −0,513 ± 0,626 | kein Unterschied / kein Unterschied |
| Straßennetz | 15 | 0,565 / 0,161 / 0,059 / 0,020 / 0,030 / 0,005 | 9 | ja | 16 | 0,083 / 0,002 | −0,081 ± 0,166 | 0,004 ± 0,005 | kein Unterschied / kein Unterschied |
| alle vier Familien | 1 | 2,250 / 1,973 / 2,110 / 2,109 / 1,891 / 1,998 | 3 | nein | 12 | 2,027 / 2,714 | 0,687 ± 0,447 | −0,100 ± 0,445 | schlechter / kein Unterschied |
| alle vier Familien | 3 | 1,592 / 1,120 / 1,116 / 0,684 / 0,563 / 0,582 | 9 | ja | 12 | 0,861 / 0,807 | −0,054 ± 0,180 | 0,019 ± 0,190 | kein Unterschied / kein Unterschied |
| alle vier Familien | 15 | 1,084 / 0,516 / 0,386 / 0,156 / 0,068 / 0,089 | 9 | ja | 12 | 0,203 / 0,146 | −0,057 ± 0,089 | −0,024 ± 0,036 | kein Unterschied / kein Unterschied |
<!-- /TABELLE:abstimmung -->

### Regeln auf festen und frischen Instanzen

Mittleres Regret in Prozentpunkten gegen das je Instanz beste der vier Verfahren. Auf den festen Instanzen sind die beste feste Regel, „Favorit je Familie“ und die abgestimmte Störbreite an denselben Instanzen gewählt und bewertet; belastbar sind nur die Spalten „frisch“ und „Gegenprobe“.

<!-- TABELLE:regeln -->
| n | Budget (Abstiegskosten) | Regel | mittleres Regret fest / frisch / Gegenprobe | minus beste feste Regel, frisch (± 2 Standardfehler) | minus beste feste Regel, Gegenprobe | Urteil frisch / Gegenprobe |
|---|---|---|---|---|---|---|
| 30 | 1 | immer ILS (Störbreite 5) | 0,958 / 0,783 / 0,876 | 0,449 ± 0,376 | 0,692 ± 0,353 | schlechter / schlechter |
| 30 | 1 | immer ILS mit abgestimmter Störbreite | 0,699 / 0,834 / 0,671 | 0,499 ± 0,326 | 0,487 ± 0,342 | schlechter / schlechter |
| 30 | 1 | immer HC mit 2-opt (beste feste Regel) | 0,224 / 0,334 / 0,184 | 0,000 ± 0,000 | 0,000 ± 0,000 | Bezug / Bezug |
| 30 | 1 | immer HC mit 2-opt + Or-opt | 0,969 / 0,756 / 0,777 | 0,421 ± 0,335 | 0,594 ± 0,334 | schlechter / schlechter |
| 30 | 1 | HC mit 2-opt unter 3 Abstiegskosten, sonst ILS (Störbreite 5) | 0,224 / 0,334 / 0,184 | 0,000 ± 0,000 | 0,000 ± 0,000 | dieselbe Wahl / dieselbe Wahl |
| 30 | 1 | Favorit je Familie (aus den festen Instanzen) | 0,173 / 0,333 / 0,271 | −0,001 ± 0,227 | 0,087 ± 0,167 | kein Unterschied / kein Unterschied |
| 30 | 3 | immer ILS (Störbreite 5) | 0,214 / 0,280 / 0,332 | 0,102 ± 0,176 | 0,204 ± 0,209 | kein Unterschied / kein Unterschied |
| 30 | 3 | immer ILS mit abgestimmter Störbreite | 0,165 / 0,157 / 0,188 | −0,020 ± 0,128 | 0,059 ± 0,133 | kein Unterschied / kein Unterschied |
| 30 | 3 | immer HC mit 2-opt (beste feste Regel) | 0,130 / 0,178 / 0,129 | 0,000 ± 0,000 | 0,000 ± 0,000 | Bezug / Bezug |
| 30 | 3 | immer HC mit 2-opt + Or-opt | 0,229 / 0,135 / 0,192 | −0,043 ± 0,108 | 0,064 ± 0,153 | kein Unterschied / kein Unterschied |
| 30 | 3 | HC mit 2-opt unter 3 Abstiegskosten, sonst ILS (Störbreite 5) | 0,214 / 0,280 / 0,332 | 0,102 ± 0,176 | 0,204 ± 0,209 | kein Unterschied / kein Unterschied |
| 30 | 3 | Favorit je Familie (aus den festen Instanzen) | 0,103 / 0,065 / 0,188 | −0,113 ± 0,083 | 0,060 ± 0,150 | besser / kein Unterschied |
| 30 | 15 | immer ILS (Störbreite 5) | 0,031 / 0,035 / 0,028 | 0,007 ± 0,045 | −0,008 ± 0,025 | kein Unterschied / kein Unterschied |
| 30 | 15 | immer ILS mit abgestimmter Störbreite | 0,019 / 0,011 / 0,038 | −0,017 ± 0,028 | 0,002 ± 0,029 | kein Unterschied / kein Unterschied |
| 30 | 15 | immer HC mit 2-opt (beste feste Regel) | 0,012 / 0,028 / 0,036 | 0,000 ± 0,000 | 0,000 ± 0,000 | Bezug / Bezug |
| 30 | 15 | immer HC mit 2-opt + Or-opt | 0,013 / 0,006 / 0,014 | −0,022 ± 0,024 | −0,022 ± 0,037 | kein Unterschied / kein Unterschied |
| 30 | 15 | HC mit 2-opt unter 3 Abstiegskosten, sonst ILS (Störbreite 5) | 0,031 / 0,035 / 0,028 | 0,007 ± 0,045 | −0,008 ± 0,025 | kein Unterschied / kein Unterschied |
| 30 | 15 | Favorit je Familie (aus den festen Instanzen) | 0,009 / 0,000 / 0,031 | −0,028 ± 0,023 | −0,005 ± 0,027 | besser / kein Unterschied |
| 50 | 1 | immer ILS (Störbreite 5) | 1,187 / 1,195 / 0,942 | 0,811 ± 0,441 | 0,290 ± 0,431 | schlechter / kein Unterschied |
| 50 | 1 | immer ILS mit abgestimmter Störbreite | 0,968 / 1,530 / 1,135 | 1,146 ± 0,566 | 0,483 ± 0,502 | schlechter / kein Unterschied |
| 50 | 1 | immer HC mit 2-opt (beste feste Regel) | 0,382 / 0,384 / 0,652 | 0,000 ± 0,000 | 0,000 ± 0,000 | Bezug / Bezug |
| 50 | 1 | immer HC mit 2-opt + Or-opt | 1,134 / 0,857 / 0,857 | 0,473 ± 0,404 | 0,205 ± 0,497 | schlechter / kein Unterschied |
| 50 | 1 | HC mit 2-opt unter 3 Abstiegskosten, sonst ILS (Störbreite 5) | 0,382 / 0,384 / 0,652 | 0,000 ± 0,000 | 0,000 ± 0,000 | dieselbe Wahl / dieselbe Wahl |
| 50 | 1 | Favorit je Familie (aus den festen Instanzen) | 0,250 / 0,364 / 0,361 | −0,020 ± 0,150 | −0,291 ± 0,223 | kein Unterschied / besser |
| 50 | 3 | immer ILS (Störbreite 5) | 0,815 / 0,798 / 0,646 | 0,404 ± 0,245 | 0,339 ± 0,281 | schlechter / schlechter |
| 50 | 3 | immer ILS mit abgestimmter Störbreite (beste feste Regel) | 0,261 / 0,394 / 0,307 | 0,000 ± 0,000 | 0,000 ± 0,000 | Bezug / Bezug |
| 50 | 3 | immer HC mit 2-opt | 0,404 / 0,332 / 0,417 | −0,062 ± 0,235 | 0,110 ± 0,231 | kein Unterschied / kein Unterschied |
| 50 | 3 | immer HC mit 2-opt + Or-opt | 0,345 / 0,342 / 0,374 | −0,052 ± 0,177 | 0,067 ± 0,181 | kein Unterschied / kein Unterschied |
| 50 | 3 | HC mit 2-opt unter 3 Abstiegskosten, sonst ILS (Störbreite 5) | 0,815 / 0,798 / 0,646 | 0,404 ± 0,245 | 0,339 ± 0,281 | schlechter / schlechter |
| 50 | 3 | Favorit je Familie (aus den festen Instanzen) | 0,128 / 0,245 / 0,203 | −0,150 ± 0,166 | −0,104 ± 0,116 | kein Unterschied / kein Unterschied |
| 50 | 15 | immer ILS (Störbreite 5) | 0,357 / 0,517 / 0,421 | 0,426 ± 0,212 | 0,409 ± 0,208 | schlechter / schlechter |
| 50 | 15 | immer ILS mit abgestimmter Störbreite (beste feste Regel) | 0,039 / 0,091 / 0,012 | 0,000 ± 0,000 | 0,000 ± 0,000 | Bezug / Bezug |
| 50 | 15 | immer HC mit 2-opt | 0,244 / 0,217 / 0,304 | 0,126 ± 0,117 | 0,292 ± 0,164 | schlechter / schlechter |
| 50 | 15 | immer HC mit 2-opt + Or-opt | 0,049 / 0,069 / 0,108 | −0,023 ± 0,059 | 0,096 ± 0,081 | kein Unterschied / schlechter |
| 50 | 15 | HC mit 2-opt unter 3 Abstiegskosten, sonst ILS (Störbreite 5) | 0,357 / 0,517 / 0,421 | 0,426 ± 0,212 | 0,409 ± 0,208 | schlechter / schlechter |
| 50 | 15 | Favorit je Familie (aus den festen Instanzen) | 0,018 / 0,038 / 0,013 | −0,053 ± 0,056 | 0,001 ± 0,009 | kein Unterschied / kein Unterschied |
<!-- /TABELLE:regeln -->

### Favoriten und Einstellung

<!-- TABELLE:favoriten -->
| n | Budget (Abstiegskosten) | Auswertungen | abgestimmte Störbreite | Favorit je Familie: gleichverteilt / geclustert / Gitter mit Rauschen / Straßennetz | Läufe ohne beendeten Abstieg, frisch: HC 2-opt / HC 2-opt + Or-opt / ILS (%) | mittlere Lücke frisch: ILS (w = 5) / ILS abgestimmt / HC 2-opt / HC 2-opt + Or-opt (%) | mittlere Lücke Gegenprobe (%) | ILS abgestimmt − ILS (w = 5), Regret frisch | Gegenprobe |
|---|---|---|---|---|---|---|---|---|---|
| 30 | 1 | 76.096 | 9 | HC 2-opt / HC 2-opt / ILS abgestimmt / HC 2-opt | 0 / 49 / 53 | 1,221 / 1,272 / 0,773 / 1,194 | 1,398 / 1,193 / 0,706 / 1,300 | 0,050 ± 0,359 | −0,204 ± 0,352 |
| 30 | 3 | 228.288 | 9 | HC 2-opt / ILS (w = 5) / ILS abgestimmt / HC 2-opt | 0 / 0 / 0 | 0,379 / 0,256 / 0,277 / 0,234 | 0,427 / 0,283 / 0,223 / 0,287 | −0,123 ± 0,187 | −0,144 ± 0,221 |
| 30 | 15 | 1.141.440 | 9 | HC 2-opt / ILS (w = 5) / ILS abgestimmt / ILS (w = 5) | 0 / 0 / 0 | 0,039 / 0,015 / 0,032 / 0,009 | 0,028 / 0,038 / 0,036 / 0,014 | −0,024 ± 0,037 | 0,010 ± 0,020 |
| 50 | 1 | 438.301 | 12 | HC 2-opt / HC 2-opt / HC 2-opt + Or-opt / HC 2-opt | 0 / 49 / 52 | 2,379 / 2,714 / 1,568 / 2,040 | 1,893 / 2,086 / 1,603 / 1,808 | 0,335 ± 0,563 | 0,193 ± 0,459 |
| 50 | 3 | 1.314.903 | 12 | HC 2-opt / ILS abgestimmt / ILS abgestimmt / HC 2-opt | 0 / 0 / 0 | 1,211 / 0,807 / 0,745 / 0,755 | 0,982 / 0,643 / 0,753 / 0,710 | −0,404 ± 0,245 | −0,339 ± 0,281 |
| 50 | 15 | 6.574.515 | 12 | HC 2-opt / HC 2-opt + Or-opt / ILS abgestimmt / HC 2-opt | 0 / 0 / 0 | 0,571 / 0,146 / 0,271 / 0,123 | 0,435 / 0,026 / 0,318 / 0,122 | −0,426 ± 0,212 | −0,409 ± 0,208 |
<!-- /TABELLE:favoriten -->

Bei einem Budget von 1 Abstiegskosten beendet rund die Hälfte der Läufe mit 2-opt + Or-opt keinen Abstieg (Spalte „ohne beendeten Abstieg“); die Regret-Zahlen dieser Zeilen vergleichen dort zum Teil abgebrochene Abstiege.

### Handbeispiel (exakt)

Sechs Städte (0,0), (2,1), (4,0), (4,3), (2,4), (0,3) mit Manhattan-Abständen, Starttour 0 2 1 3 5 4 der Länge 24. 2-opt hat 9 Züge. Der steilste Abstieg führt 2 Züge aus (24 → 20 → 18) und braucht einen dritten Durchgang zur Bestätigung: 1 + 3 · 9 = 28 Auswertungen. Mit einem Budget von 27 endet der Lauf ohne bestätigtes Optimum bei 19 Auswertungen.

### Zahl → Test

| Zahl oder Aussage | Test | Art |
|---|---|---|
| Handbeispiel: 28 = 1 + 3 · 9 Auswertungen, 2 Züge, Längen 24, 20, 18; Budget 27 endet bei 19 | `tests/test_zaehlung.py` | exakt, Handzählung |
| Zugzahlen 9, 405, 4.850 (2-opt) und 414, 4.005, 12.175 (2-opt + Or-opt) | `tests/test_zaehlung.py`, `tests/test_oracle_suche_verfahrenswahl.py` | exakt, gegen eine Aufzählung über Kantenmengen |
| Kosten eines Abstiegs 1 + (s + 1) · M | `tests/test_zaehlung.py`, `tests/test_messung.py` | exakt, für jeden Eintrag der Messdatei |
| Alle Tabellen und die Kurzfassung dieser README | `tests/test_claims.py` | exakt gegen die eingefrorene Messung |
| Einzelzahlen der Tabelle „Befunde und Korrekturen“ aus der eigenen Messung (10.531; 509.251; 4.383.251; 4.355.401; 39.748.201; 9 von 12; 1 und 0; 2 Zellen) | `tests/test_claims.py` | exakt gegen die eingefrorene Messung |
| Jede Zahl der Karte | `tests/test_karte.py` | wörtlich in der README der Quell-Demo, solange deren Ordner daneben liegt |
| Eingefrorene Messung: zwei Zellen der Kosten und eine Instanz der Läufe | `tests/test_messung.py` | neu gerechnet, als Band (mindestens 90 % der Werte gleich) |
| Stand eines langen Laufs bei kleinerem Budget = eigener Lauf mit dem kleinen Budget | `tests/test_oracle_suche_verfahrenswahl.py` | exakt |
| Verdikt-Texte der App (jede Zahl, jede Schwelle) | `tests/test_verdicts.py`, `tests/test_app_szenarien.py` | handgesetzte Zeilen und je Preset die erwartete Art |

Nicht im Test, sondern Messung dieser README: die Rechenzeiten. Die Zahlen der Karte aus anderen Demos prüft diese Demo nur als Zitat; ob sie stimmen, prüfen die Tests der Quell-Demos.

## Ehrliche Grenzen


* **Ein Modell, eine Zählweise, eine Abstiegsregel.** Die drei Experimente rechnen Rundtouren mit euklidischen Abständen, 20 bis 200 Städten, Zählweise voll und steilstem Abstieg. Für erste Verbesserung, Nachbarlisten und Warteschlange gelten die Zeilen der Karte mit ihren Fundstellen, nicht die Experimente hier.
* **Eigene Umsetzungen, erfundene Instanzen.** Keine reale Datenquelle; kein Lin-Kernighan-Löser (LKH), kein EAX, kein exakter Löser im Vergleich. Die Verfahren heißen nach dem, was sie tun.
* **Auswertungen, keine Zeit.** Die Demo zählt Auswertungen. Wer Zeit misst, zählt Nachbarlisten und inkrementelle Bewertung anders; darüber sagt die Demo nichts.
* **Beste bekannte Tour statt Optimum.** Die Referenz der Lücke ist die kürzeste Tour dieser Messung, nicht bewiesen optimal. Das Regret ist eine Differenz zweier Lücken derselben Instanz; die Referenz geht dort nur über den Nenner ein.
* **Kleine Stichproben.** 10 feste, 10 frische Instanzen und 10 der Gegenprobe je Familie, 4 Läufe je Aufbau; Urteile über Regeln und Störbreiten sind einzelne Vergleiche mit zwei Standardfehlern, ohne Korrektur für viele Vergleiche.
* **Die Karte zitiert.** Ihre Zeilen stammen aus den Demos der Reihe und gelten mit deren Voraussetzungen; eine Zeile ist keine Regel für andere Aufgaben, Größen oder Zählweisen.
* **Nichts hier ist neu.** Dass Zählweise, Abstimmung und Budget einen Vergleich verschieben, ist Lehrbuch- und Forschungswissen; neu ist nur, dass es sich hier mit Zähleinheiten nachrechnen lässt.


Weitere Grenzen: Das Regret ist ein rohes Maß (das beste Verfahren je Instanz wird aus denselben vier Läufen gelesen) und damit im Erwartungswert eine obere Schranke (das Minimum aus verrauschten Mitteln ist nach unten verzerrt, nicht für jede Stichprobe); die Zerlegung in eine untere und eine obere Schranke zeigt die Demo „Wann lohnt Auswählen?“. Die abgestimmte Störbreite liegt bei 50 Städten in allen drei Budgets bei 12 und damit im Inneren des nachgeschärften Rasters, bei 30 Städten bei 9 am Rand des dort möglichen Bereichs. Die Kosten des ersten Abstiegs bei 200 Städten ruhen auf 12 Starts je Satz. Alle Zahlen sind unter Windows mit Python 3.14 gerechnet.

## Tests

**233 Tests** in 18 Dateien, Laufzeit der Suite 123 s mit `-n 4` auf einem mitbenutzten Rechner (davon der größte Teil der Smoke-Test der App; ohne ihn 25 s).

| Art | Datei | Zahl |
|---|---|---|
| Zähltest (Handzählung, Budgetgrenzen, zählender Umschlag) | `test_zaehlung.py` | 9 |
| Orakel (langsame Fassung mit voller Neubewertung, Aufzählung über Kantenmengen, Held-Karp, Brüche, eigener Lauf, `statistics`) | `test_oracle_suche_verfahrenswahl.py` | 22 |
| Eigenschaften | `test_properties.py` | 71 |
| Randfälle | `test_edge_cases.py` | 12 |
| Kopie-Tests (gemeinsame Instanzbasis, Zufallsgenerator, Kern aus „Wann lohnt Auswählen?“) | `test_basis_copy.py`, `test_copies.py` | 5 + 2 |
| Eingefrorene Messung (Aufbau, Formel, neu gerechnet als Band) | `test_messung.py` | 7 |
| Karte (Regeln, Belege gegen die READMEs der Quell-Demos) | `test_karte.py` | 18 |
| Claims (README gegen die Messung) | `test_claims.py` | 17 |
| Verdikte | `test_verdicts.py` | 10 |
| Texte (App und README wortgleich, Begriffe) | `test_texts.py` | 7 |
| App (Smoke, Szenarien), Layout, Presets | `test_app.py`, `test_app_szenarien.py`, `test_layout.py`, `test_presets.py` | 3 + 14 + 14 + 7 |
| Footer, Laufzeit-Importe, Neuladen der Hilfsmodule | `test_footer.py`, `test_runtime_imports.py`, `test_modul_frisch.py` | 2 + 1 + 12 |

Keine Mutationstests. Kein Orakel gibt es für die Urteile der Experimente 2 und 3 (sie sind Messungen; geprüft sind die Rechenschritte, die Schwellen an handgesetzten Zeilen und Eigenschaften wie „das Regret ist nie negativ“) und für die Güte bei 30 und mehr Städten (Held-Karp reicht hier bis 10 Städte).

## Dateistruktur

| Datei | Inhalt |
|---|---|
| `app.py` | Streamlit-App: Karte, Kernfragen, drei Experimente |
| `lvw_karte.py`, `data/lvw_karte.json` | die Entscheidungskarte, ihre Regeln und ihre Tabellen |
| `lvw_methods.py` | Kern (Zugtabellen, Abstieg, Störung, gezähltes Budget); wörtliche Kopie aus der Demo „Wann lohnt Auswählen?“ |
| `lvw_search.py` | die drei Verfahren auf dem Kern, Instanzen, Zufalls-Seeds der Läufe |
| `lvw_rule.py` | Regret, Regeln, Mittel und Standardfehler |
| `lvw_messung.py`, `data/lvw_messung.json` | Messreihen und die eingefrorene Messung (Quelle, Stand, Voraussetzung je Teil) |
| `lvw_evaluation.py` | Auswertung der Messung, Live-Rechnung, Verdikte als reine Funktionen |
| `lvw_texts.py` | Texte, die in App und README wortgleich stehen |
| `lvw_visualization.py`, `lvw_layout.py`, `lvw_presets.py`, `lvw_constants.py` | Abbildungen, fester Kopf, Presets und Permalink, Konstanten |
| `lvw_basis.py`, `lvw_rng.py` | unveränderte Kopien: gemeinsame Instanzbasis der Reihe und SplitMix64 |
| `modul_frisch.py` | lädt geänderte Hilfsmodule nach einem Update neu |
| `tools/lvw_make_messung.py` | rechnet die Messung in Teilen (`--zusammen`, `--check`) |
| `tools/lvw_readme_tabellen.py` | schreibt die Zahlenblöcke dieser README (`--write`, `--check`) |
| `tests/` | 18 Testdateien, `tests/data/basis_eingefroren.json` |

## 🚧 Bewusst nicht enthalten und nicht gemessen

* **Kein Umschalter der Zählweise** (er gehört der Demo „Die Nachbarschaft ändert die Landschaft“) und keine Messung unter Listen oder Warteschlange.
* **Erste Verbesserung** in den Experimenten: nicht gemessen; die Karte zitiert dazu die Zeilen 3, 5, 9 und 12.
* **Exakte Verfahren, Baumsuche, Lin-Kernighan-Löser, EAX, Zeit statt Auswertungen, Nebenbedingungen:** nicht gemessen (Zeile 16).
* **Simulated Annealing, memetische und genetische Algorithmen** als Verfahren dieser Demo: nicht gebaut; ihre Zahlen stehen als Zitat in den Zeilen 3, 7, 8 und 9.
* **Nachbarlisten:** nicht gemessen; Zeile 15 ist Vormessung.
* **Experiment 2 bei 30 Städten und Störbreiten über 16:** nicht gemessen (bei 30 Städten wirken Breiten über 9 nicht).
* **Abstimmung der Hill-Climbing-Verfahren:** sie haben keine Stellschraube; die Abstiegsregel als Stellschraube steht in Zeile 5.
* **Aus dem Plan nicht gebaut:** die nach Beantwortbarkeit eingefärbte Karte, eine Gegenprobe der Referenz mit einem fremden Löser, die Nachrechnungen der Vormessung (Gruppenfaktoren, Kendall τ) als Tests, ein PDF-Export.
* **Unabhängige Aussagenprüfung:** Die Aussagen dieser README sind unabhängig geprüft; die Zahlen der eigenen Messung wurden überwiegend mit eigenem Code nachgerechnet. Nicht neu gerechnet sind die zitierten Zahlen der Karte (Zeilen 1, 2, 4, 5, 6, 10, 13 und 15), die Kosten des ersten Abstiegs bei 100 und 200 Städten und einzelne Zahlen der Zeile 11; `demo_linux_check.py` (Linux, Python 3.12) ist nicht gelaufen.
* **Die Demo „Hill Climbing“** der Trajektorien-Reihe misst erste gegen beste Verbesserung mit Nachbarlisten und Marken; das ist eine andere Zählweise und wird hier nicht wiederholt und nicht zitiert.

## Quellen

Diese Demo zitiert keine Literatur selbst. Die Quellen mit Lesestand stehen in den READMEs der Demos, aus denen die Zeilen der Karte stammen. Die Ursprungsarbeiten zu 2-opt, Or-opt, Double-Bridge und Iterated Local Search sind **nicht gelesen** und deshalb nicht zitiert; die Namen sind die üblichen des Fachs.

## Lokal ausführen

```bash
pip install -r requirements.txt
streamlit run app.py
```

Tests: `pip install -r requirements-dev.txt`, dann `python -m pytest tests -q`. Gebaut und getestet mit Python 3.14; die CI des Repos nimmt Python 3.12. Die Messung neu erzeugen: `python tools/lvw_make_messung.py --liste` nennt die 31 Teile (zusammen rund 40 Minuten Rechenzeit, kein Teil über 3 Minuten), danach `python tools/lvw_make_messung.py --zusammen` und `python tools/lvw_readme_tabellen.py --write`.

Gebaut mit Streamlit, Plotly und NumPy.

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Landschaften: Rauigkeit bis Verfahrenswahl](https://sebastianhanisch.net/konzepte-landschaften-einstellung-vergleich.html).
