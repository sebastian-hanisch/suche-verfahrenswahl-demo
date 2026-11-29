"""Verfahrenswahl: Zählweise und Einstellung entscheiden - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Schlussstück der Reihe „Landschaften, Einstellung und Vergleich“: eine Entscheidungskarte aus den Messungen der Reihe (data/lvw_karte.json,
jede Zeile mit Zählweise, Abstiegsregel, Voraussetzung und Fundstelle) und drei Experimente unter der Zählweise voll
(data/lvw_messung.json, vorgerechnet; Experiment 1 rechnet zusätzlich live).

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import lvw_constants as C
import lvw_evaluation as E
import lvw_karte as K
import lvw_messung as MS
import lvw_rule as R
import lvw_search as S
import lvw_texts as T
import lvw_visualization as V
from lvw_layout import dunkles_design, kopf_css
from lvw_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Verfahrenswahl: Zählweise und Einstellung – Sebastian Hanisch", layout="wide")


@st.cache_resource(show_spinner=False)
def _daten():
    return MS.lade()


@st.cache_resource(show_spinner=False)
def _karte():
    return K.lade()


@st.cache_data(show_spinner=False)
def _kosten():
    return E.kosten_zeilen(_daten())


@st.cache_data(show_spinner="Rechne die Läufe der drei Verfahren auf dieser Instanz (je nach Budget bis etwa 3 Sekunden) …")
def _live(s):
    return E.live(s)


@st.cache_data(show_spinner=False)
def _abstimmung():
    return E.abstimmung(_daten())


@st.cache_data(show_spinner=False)
def _regeln():
    return E.regelzellen(_daten())


def zeige(verdikt):
    getattr(st, verdikt[0])(verdikt[1])


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in lvw_layout.py).
st.html(kopf_css(dunkles_design()))
# Breite Tabellen (die Karte) bekommen einen eigenen waagerechten Rollbalken, damit auf schmalen Bildschirmen nicht die ganze Seite quer rollt.
st.html('<style>[data-testid="stMarkdownContainer"] table { display: block; overflow-x: auto; max-width: 100%; }</style>')
with st.container(key="kopf"):
    st.title("🧭 Verfahrenswahl: Zählweise und Einstellung entscheiden")
st.markdown(
    """
Welches Suchverfahren soll eine **Lieferroute** (Rundtour) planen? Diese Demo ist das **Schlussstück** der Reihe „Landschaften, Einstellung und Vergleich“.
Sie stellt die Messungen der Reihe auf eine **Entscheidungskarte**: jede Zeile mit **Zählweise**, **Abstiegsregel**, **Voraussetzung** und **Fundstelle**.
Die Antwort auf „welches Verfahren?“ hing in diesen Messungen an Bedingungen der Messung selbst: daran, was als **Auswertung** zählt, wie die Verfahren
**eingestellt** sind und wie groß das **Budget** ist. Ob es lohnt, je Instanz ein Verfahren **auszuwählen** oder dafür **Landschaftsmerkmale** zu messen,
ist **nicht gesichert**. Alle Instanzen sind erfunden, alle Verfahren eigene Umsetzungen; nichts an den Aussagen ist neu, neu ist nur, dass sie sich
hier mit Zähleinheiten nachrechnen lassen.

Weiter unten: die **🗺️ Entscheidungskarte**, drei **🔬 Experimente** unter der Zählweise voll, der Abschnitt **🚧 Wo die Annahmen enden** und der Expander
**📐 Mathematische Formulierung**.
"""
)

with st.expander("So funktioniert die Verfahrenswahl mit der Karte", expanded=True):
    st.markdown(
        """
1. **Frage suchen.** Jede Zeile der Karte beantwortet eine Frage („Welche Nachbarschaft?“, „Lohnt Einstellen?“) mit einer Zählung aus einer Demo der Reihe.
2. **Bedingungen lesen.** Zur Antwort gehören Zählweise, Abstiegsregel und Voraussetzung. Stimmen sie nicht mit der eigenen Aufgabe überein, gilt die Zeile dort nicht.
3. **Stufe beachten.** „gemessen“ heißt: in einer Demo der Reihe mit Test belegt. „nicht gesichert“ heißt: gemessen, aber ohne belastbaren Vorsprung.
   „Vormessung“ heißt: nur vor dem Bau gemessen, in keiner Demo wiederholt. „nicht gemessen“ heißt: keine Aussage.
4. **Budget prüfen.** Reicht das Budget für keinen einzigen Abstieg, vergleicht man abgebrochene Abstiege und keine Verfahren. Das zeigt Experiment 1.
        """
    )
    st.markdown(T.ZAEHLWEISE)

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Instanz und Budget")
    n = st.slider("Städte n (Experiment 1)", *bounds("n_slider"), step=C.N_SCHRITT, key="n_slider",
                  help="Größe der Instanz, auf der Experiment 1 die drei Verfahren laufen lässt.")
    familie = st.selectbox("Familie (Experimente 1 und 2)", C.FAMILIEN, key="familie_select", format_func=lambda f: MS.FAMILIEN_TEXT_KURZ[f],
                           help="Art der erfundenen Instanz: gleichverteilt, geclustert, Gitter mit Rauschen oder Punkte entlang weniger Strecken (Straßennetz).")
    je_stadt = st.selectbox("Budget je Stadt (Experiment 1)", C.JE_STADT, key="je_stadt_select", format_func=lambda k: f"{E.ganz(k)} Auswertungen",
                            help="Das Budget von Experiment 1 ist dieser Wert mal die Zahl der Städte.")
    seed = st.number_input("Instanznummer (Experiment 1)", *bounds("seed_input"), key="seed_input", step=1,
                           help="Nummer der Instanz in der gemeinsamen Instanzbasis der Reihe; sie bestimmt den Zufalls-Seed der Instanz.")
    st.button("🎲 Neue Instanz generieren", width="stretch", on_click=randomize_seed)
    st.header("⚙️ Vorgerechnete Messung")
    stufe = st.radio("Budget in Abstiegskosten (Experimente 2 und 3)", C.STUFEN, key="stufe_radio", horizontal=True,
                     help="Vielfaches der Abstiegskosten A(n): so viele Auswertungen kostet ein erster Abstieg mit 2-opt + Or-opt im Median.")
    n_regel = st.radio("Städte n (Experiment 3)", C.N_REGEL, key="n_regel_radio", horizontal=True,
                       help="Experiment 3 ist für 30 und 50 Städte vorgerechnet; Experiment 2 für 50.")

sync_query_params({"n_slider": int(n), "familie_select": familie, "je_stadt_select": int(je_stadt), "stufe_radio": int(stufe),
                   "n_regel_radio": int(n_regel), "seed_input": int(seed)})
s = E.Settings(n=int(n), familie=familie, je_stadt=int(je_stadt), stufe=int(stufe), n_regel=int(n_regel), seed=int(seed))

daten, karte = _daten(), _karte()
kosten = _kosten()
erg = _live(s)
abst = _abstimmung()
zellen = _regeln()

# --- Karte ---------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🗺️ Entscheidungskarte")
zk = K.zaehlung(karte)
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Zeilen der Karte", zk["zeilen"])
m2.metric("gemessen", zk["gemessen"])
m3.metric("nicht gesichert", zk["nicht gesichert"])
m4.metric("nur Vormessung", zk["Vormessung"])
m5.metric("nicht gemessen", zk["nicht gemessen"])
st.markdown(K.kurztabelle(karte))
st.caption(karte["fusszeile"])
st.info(T.VERWEIS_ZAEHLWEISE)
with st.expander("Voraussetzung, Zählweise, Abstiegsregel und Fundstelle je Zeile"):
    st.markdown(K.quellentabelle(karte))
    st.caption(
        "Jede Zahl der Karte steht wörtlich in der README der genannten Demo (Zeile 15: im genannten Bericht der Vormessung); ein Test dieser Demo vergleicht das, "
        "solange die Ordner nebeneinander liegen. "
        "Die Zeilen dieser Demo prüft ein Test gegen die eingefrorene Messung."
    )

st.markdown("---")

# --- Kernfragen ----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfragen")
st.markdown("**1. Reicht das Budget überhaupt für einen Abstieg?**")
zeige(E.verdict_live(s, erg))
st.markdown("**2. Liegt die gewählte Einstellung am Rand des Rasters?**")
zeige(E.verdict_abstimmung(abst, s.familie, s.stufe))
st.markdown("**3. Hilft eine Regel, die vorher feststeht, auch auf frischen Instanzen?**")
zeige(E.verdict_regeln(zellen, s.n_regel, s.stufe))

st.markdown("---")

# --- Experiment 1 --------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 1: Reicht das Budget für einen Abstieg?")
st.caption(
    f"Live: Instanz {s.seed} der Familie „{MS.FAMILIEN_TEXT_KURZ[s.familie]}“ mit {s.n} Städten, Budget {E.ganz(erg['budget'])} Auswertungen, "
    f"{E.LIVE_LAEUFE} Läufe je Verfahren. Zählweise voll, steilster Abstieg; andere Zählweisen: Demo „Die Nachbarschaft ändert die Landschaft“."
)
links, rechts = st.columns([3, 2])
with links:
    st.dataframe(
        [
            {
                "Verfahren": S.VERFAHREN_TEXT[v],
                "erster Abstieg (Auswertungen, Median)": E.ganz(MS.median(erg["verfahren"][v]["erster"])),
                "beendete Abstiege (Median)": E.de(MS.median(erg["verfahren"][v]["abstiege"]), 1),
                "Läufe ohne beendeten Abstieg": f"{erg['verfahren'][v]['ohne']} von {E.LIVE_LAEUFE}",
                "mittlere Lücke zur besten Tour dieser Läufe (%)": E.de(erg["verfahren"][v]["luecke"]),
            }
            for v in S.VERFAHREN
        ],
        hide_index=True, width="stretch",
    )
    st.caption(
        "„Erster Abstieg“ ist ohne Budgetgrenze gerechnet (dieselben Starttouren wie die Läufe). Die Lücke bezieht sich auf die kürzeste Tour dieser "
        f"{3 * E.LIVE_LAEUFE} Läufe, nicht auf ein Optimum; bei Läufen ohne beendeten Abstieg ist sie ein abgebrochener Abstieg."
    )
with rechts:
    st.plotly_chart(V.build_live(erg), width="stretch", key="live_chart")
st.markdown("**Vorgerechnet: Kosten des ersten Abstiegs gegen die Zahl der Städte** (alle vier Familien, Zufallsstarts; die gestrichelte Gerade ist das gewählte Budget je Stadt)")
st.plotly_chart(V.build_kosten(kosten, s.n, s.je_stadt), width="stretch", key="kosten_chart")
st.dataframe(
    [
        {
            "n": z["n"],
            "Nachbarschaft": MS.NACHBARSCHAFT_TEXT[z["nachbarschaft"]],
            "Starts": z["starts"],
            "erster Abstieg (Median)": E.ganz(z["median"]),
            "Spanne": f"{E.ganz(z['min'])} bis {E.ganz(z['max'])}",
            "Median je Stadt": E.ganz(z["je_stadt"]),
            "Starts mit beendetem Abstieg bei 100 / 1.000 / 10.000 je Stadt": " / ".join(str(z["beendet"][k]) for k in E.BUDGETS_JE_STADT),
            "Gegenprobe: Median": E.ganz(z["gegen_median"]),
        }
        for z in kosten
    ],
    hide_index=True, width="stretch",
)
zeige(E.verdict_kosten(kosten))

st.markdown("---")

# --- Experiment 2 --------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 2: Abstimmung und Randlage der Störbreite")
einheit = daten["einheit"]["werte"]
st.caption(
    f"Vorgerechnet: Iterated Local Search mit 2-opt + Or-opt bei {E.N_ABSTIMMUNG} Städten, Störbreiten {E._raster(MS.stoerbreiten(E.N_ABSTIMMUNG))}, "
    f"je Familie 10 feste und 10 frische Instanzen und 10 weitere als Gegenprobe, {MS.LAEUFE} Läufe; Budget {s.stufe} Abstiegskosten = "
    f"{E.ganz(s.stufe * einheit[str(E.N_ABSTIMMUNG)])} Auswertungen. Gewählt wird auf den festen Instanzen, bewertet auf den frischen und in der Gegenprobe. "
    "Zählweise voll, steilster Abstieg."
)
zeile = next(z for z in abst if z["familie"] == s.familie and z["stufe"] == s.stufe)
links, rechts = st.columns([3, 2])
with links:
    st.plotly_chart(V.build_stoerbreite(zeile), width="stretch", key="stoer_chart")
with rechts:
    st.dataframe(
        [
            {
                "Familie": MS.FAMILIEN_TEXT_KURZ[z["familie"]],
                "Wahl grob": z["w_grob"],
                "am oberen Rand": "ja" if z["am_rand"] else "nein",
                "Wahl nachgeschärft": z["w_alle"],
                "nachgeschärft − grob, frisch (Punkte)": f"{E.de(z['diff']['frisch'][0], 3)} ± {E.de(2 * z['diff']['frisch'][1], 3)}",
                "Gegenprobe": f"{E.de(z['diff']['gegen'][0], 3)} ± {E.de(2 * z['diff']['gegen'][1], 3)}",
                "Urteil frisch / Gegenprobe": f"{E.urteil_abstimmung(z, 'frisch')} / {E.urteil_abstimmung(z, 'gegen')}",
            }
            for z in abst if z["stufe"] == s.stufe
        ],
        hide_index=True, width="stretch",
    )
    st.caption("Differenz der mittleren Lücke in Prozentpunkten, ± zwei Standardfehler über die Instanzen des Satzes. Negativ heißt: die Nachschärfung ist besser.")
zeige(E.verdict_abstimmung(abst, s.familie, s.stufe))

st.markdown("---")

# --- Experiment 3 --------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 3: Regel vor der Messung, frische Instanzen, Regret")
zelle = next(z for z in zellen if z["n"] == s.n_regel and z["stufe"] == s.stufe)
st.caption(
    f"Vorgerechnet: {s.n_regel} Städte, Budget {s.stufe} Abstiegskosten = {E.ganz(s.stufe * einheit[str(s.n_regel)])} Auswertungen; je 40 feste und 40 frische "
    f"Instanzen und 40 weitere als Gegenprobe (vier Familien), {MS.LAEUFE} Läufe je Verfahren. Vier Verfahren: zwei Hill Climbing, die ILS mit Störbreite {S.W_STANDARD} und die ILS mit der auf "
    f"den festen Instanzen abgestimmten Störbreite (hier {zelle['w_abgestimmt']}). Regret (ex-post-Mehrkosten gegen das beste der vier Verfahren "
    "auf derselben Instanz) in Prozentpunkten der Lücke. Zählweise voll, steilster Abstieg."
)
st.plotly_chart(V.build_regeln(zelle), width="stretch", key="regel_chart")
st.dataframe(
    [
        {
            "Regel": R.REGEL_TEXT[regel],
            "Regret fest": E.de(zelle["mittel"]["fest"][regel][0], 3),
            "Regret frisch": E.de(zelle["mittel"]["frisch"][regel][0], 3),
            "Regret Gegenprobe": E.de(zelle["mittel"]["gegen"][regel][0], 3),
            "minus beste feste Regel, frisch": f"{E.de(zelle['diff']['frisch'][regel][0], 3)} ± {E.de(2 * zelle['diff']['frisch'][regel][1], 3)}",
            "minus beste feste Regel, Gegenprobe": f"{E.de(zelle['diff']['gegen'][regel][0], 3)} ± {E.de(2 * zelle['diff']['gegen'][regel][1], 3)}",
        }
        for regel in R.REGELN
    ],
    hide_index=True, width="stretch",
)
st.caption(
    "Favorit je Familie (aus den festen Instanzen): "
    + ", ".join(f"{MS.FAMILIEN_TEXT_KURZ[f]}: {R.VERFAHREN_KURZ[v]}" for f, v in zelle["favoriten"].items())
    + ". Läufe ohne beendeten Abstieg auf den frischen Instanzen: "
    + ", ".join(f"{S.VERFAHREN_KURZ[v]} {E.de(100 * a, 0)} %" for v, a in zelle["ohne"].items())
    + ". Auf den festen Instanzen sind „Favorit je Familie“ und die abgestimmte Störbreite an denselben Instanzen gewählt und bewertet."
)
zeige(E.verdict_regeln(zellen, s.n_regel, s.stufe))

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(T.GRENZEN)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(T.FORMELN_LESEHILFE)
    st.markdown(
        r"""
**Kosten eines steilsten Abstiegs unter der Zählweise voll.** Ein Abstieg mit $s$ ausgeführten Zügen bewertet $s + 1$ Mal alle $M$ Züge (der letzte
Durchgang bestätigt das lokale Optimum) und einmal die Starttour:
"""
    )
    st.latex(r"E = 1 + (s + 1)\,M, \qquad M_{\text{2-opt}} = \frac{n(n-3)}{2}, \qquad M_{\text{2-opt + Or-opt}} = \frac{n(11n-63)}{2} \quad (n \ge 10).")
    st.markdown(r"**Lücke** eines Laufs und **Regret** eines Verfahrens $v$ auf der Instanz $i$ (über die Läufe gemittelte Lücke $g_v(i)$):")
    st.latex(r"g = 100 \cdot \frac{L - L^{*}}{L^{*}}, \qquad r_v(i) = g_v(i) - \min_{u} g_u(i) \;\ge\; 0.")
    st.markdown(
        r"""
**Regel.** Eine Regel $\rho$ ordnet jeder Instanz vor der Messung ein Verfahren zu; ihr mittleres Regret über $m$ Instanzen ist
"""
    )
    st.latex(r"\bar r(\rho) = \frac{1}{m} \sum_{i=1}^{m} r_{\rho(i)}(i).")
    st.markdown(
        r"""
Die Regel „Favorit je Familie“ wählt je Familie das Verfahren mit dem kleinsten mittleren Regret auf den festen Instanzen. Verglichen wird auf den
frischen Instanzen die gepaarte Differenz $\bar r(\rho) - \bar r(\rho_0)$ zur besten festen Regel $\rho_0$, mit zwei Standardfehlern über die Instanzen.
Das ist eine Skizze der Auswertung, kein Optimierungsmodell: die Verfahren selbst sind Heuristiken ohne Gütegarantie.
"""
    )
    st.markdown("**Begriffe**")
    st.markdown(T.BEGRIFFE)
    st.markdown("**Die Verfahren**")
    st.markdown(T.VERFAHREN)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Landschaften: Rauigkeit bis Verfahrenswahl](https://sebastianhanisch.net/konzepte-landschaften-einstellung-vergleich.html)."
)
