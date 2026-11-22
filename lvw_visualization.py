"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import plotly.graph_objects as go

import lvw_constants as C
import lvw_messung as MS
import lvw_rule as R
import lvw_search as S


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=380):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=30, b=10), legend=dict(orientation="h", y=-0.25), plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


def build_kosten(zeilen: list, n_markiert: int, je_stadt: int):
    """Median und Spanne der Auswertungen des ersten Abstiegs gegen n (beide Achsen logarithmisch), dazu das gewählte Budget als Gerade."""
    fig = go.Figure()
    for nb in MS.NACHBARSCHAFTEN:
        zz = [z for z in zeilen if z["nachbarschaft"] == nb]
        xs = [z["n"] for z in zz]
        fig.add_trace(go.Scatter(
            x=xs, y=[z["median"] for z in zz], mode="lines+markers", name=f"erster Abstieg, {MS.NACHBARSCHAFT_TEXT[nb]} (Median, Spanne)",
            line=dict(color=C.FARBE_NACHBARSCHAFT[nb], width=3),
            error_y=dict(type="data", symmetric=False, array=[z["max"] - z["median"] for z in zz], arrayminus=[z["median"] - z["min"] for z in zz]),
            hovertemplate="n = %{x}: %{y:,.0f} Auswertungen<extra></extra>",
        ))
    xs = list(MS.N_KOSTEN)
    fig.add_trace(go.Scatter(x=xs, y=[je_stadt * n for n in xs], mode="lines", name=f"Budget {je_stadt} Auswertungen je Stadt",
                             line=dict(color=C.FARBE_LINIE, dash="dash"), hovertemplate="n = %{x}: %{y:,.0f}<extra></extra>"))
    if n_markiert in xs:
        fig.add_vline(x=n_markiert, line=dict(color=C.FARBE_LINIE, width=1, dash="dot"))
    fig.update_xaxes(title_text="Städte n", type="log", tickvals=xs, ticktext=[str(x) for x in xs])
    fig.update_yaxes(title_text="Auswertungen", type="log")
    return _base(fig, 420)


def build_live(erg: dict):
    """Beendete Abstiege je Lauf und Verfahren (Punkte) in Experiment 1."""
    fig = go.Figure()
    for v in S.VERFAHREN:
        e = erg["verfahren"][v]
        fig.add_trace(go.Box(y=e["abstiege"], name=S.VERFAHREN_KURZ[v], marker_color=C.FARBE[v], boxpoints="all", jitter=0.4, pointpos=0,
                             hovertemplate="%{y} beendete Abstiege<extra></extra>"))
    fig.update_yaxes(title_text="beendete Abstiege im Budget", rangemode="tozero")
    fig.update_layout(showlegend=False)
    return _base(fig, 320)


def build_stoerbreite(zeile: dict):
    """Mittlere Lücke der ILS gegen die Störbreite auf festen und frischen Instanzen und in der Gegenprobe; grobes Raster gefüllt, Nachschärfung hohl."""
    fig = go.Figure()
    breiten = sorted(zeile["fest"])
    beschriftung = [str(w) for w in breiten]
    for satz in ("fest", "frisch", "gegen"):
        werte = zeile[satz]
        fig.add_trace(go.Scatter(
            x=beschriftung, y=[werte[w] for w in breiten], mode="lines+markers", name=C.SATZ_TEXT[satz],
            line=dict(color=C.FARBE_SATZ[satz], width=2),
            marker=dict(size=11, symbol=["circle" if w in S.W_GROB else "circle-open" for w in breiten]),
            hovertemplate="Störbreite %{x}: %{y:.3f} %<extra></extra>",
        ))
    fig.update_xaxes(title_text="Störbreite w (gefüllt: grobes Raster, hohl: Nachschärfung)", type="category")
    fig.update_yaxes(title_text="mittlere Lücke (%)", rangemode="tozero")
    return _base(fig, 340)


def build_regeln(zelle: dict):
    """Mittleres Regret je Regel auf festen und frischen Instanzen und in der Gegenprobe, mit Standardfehler."""
    fig = go.Figure()
    namen = [R.REGEL_TEXT[r] for r in R.REGELN]
    for satz in ("fest", "frisch", "gegen"):
        fig.add_trace(go.Bar(
            y=namen, x=[zelle["mittel"][satz][r][0] for r in R.REGELN], orientation="h", name=C.SATZ_TEXT[satz], marker_color=C.FARBE_SATZ[satz],
            error_x=dict(type="data", array=[zelle["mittel"][satz][r][1] for r in R.REGELN]),
            hovertemplate="%{y}: %{x:.3f} Prozentpunkte<extra></extra>",
        ))
    fig.update_layout(barmode="group")
    fig.update_xaxes(title_text="mittleres Regret (Prozentpunkte, Balken: ein Standardfehler)", rangemode="tozero")
    fig.update_yaxes(autorange="reversed")
    return _base(fig, 460)
