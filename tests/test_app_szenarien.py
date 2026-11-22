"""App-Szenarien (AppTest): jedes Preset mit seinen Verdikten, Permalink, Regler, Karte in der Anzeige."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import lvw_constants as C
import lvw_evaluation as E
import lvw_karte as K
import lvw_messung as MS

APP = str(Path(__file__).resolve().parent.parent / "app.py")
# erwartete Art der drei Kernfragen-Verdikte je Preset: (Budget reicht?, Abstimmung am Rand?, Regel)
ERWARTET = {
    "Budget unter einem Abstieg": ("warning", "info", "info"),
    "Budget für mehrere Abstiege": ("success", "info", "info"),
    "Störstärke am Gitterrand": ("warning", "info", "info"),
    "Regel auf frischen Instanzen": ("warning", "info", "info"),
}


def _app(**query) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=300)
    for k, v in query.items():
        at.query_params[k] = str(v)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _meldungen(at) -> list:
    """(Art, Text) aller Verdikt- und Hinweisfelder der Seite."""
    aus = []
    for art in ("success", "info", "warning", "error"):
        aus += [(art, e.value) for e in getattr(at, art)]
    return aus


def test_presets_decken_die_erwartungstabelle():
    assert set(ERWARTET) == set(C.PRESETS)


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_preset_zeigt_die_erwarteten_verdikte(name, daten):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception, [str(e) for e in at.exception]
    s = E.Settings(**{**C.DEFAULTS, **C.PRESETS[name]})
    texte = {t: a for a, t in _meldungen(at)}
    erwartet = (
        E.verdict_live(s, E.live(s)),
        E.verdict_abstimmung(E.abstimmung(daten), s.familie, s.stufe),
        E.verdict_regeln(E.regelzellen(daten), s.n_regel, s.stufe),
        E.verdict_kosten(E.kosten_zeilen(daten)),
    )
    for art, text in erwartet:
        assert texte.get(text) == art, text[:80]
    assert tuple(v[0] for v in erwartet[:3]) == ERWARTET[name]
    assert not at.error


def test_karte_steht_vollstaendig_auf_der_seite(karte):
    at = _app()
    markdown = "\n".join(m.value for m in at.markdown)
    assert K.kurztabelle(karte) in markdown and K.quellentabelle(karte) in markdown
    assert karte["fusszeile"] in [c.value for c in at.caption]
    werte = {m.label: m.value for m in at.metric}
    zk = K.zaehlung(karte)
    assert werte["Zeilen der Karte"] == str(zk["zeilen"]) and werte["nicht gesichert"] == str(zk["nicht gesichert"])


def test_expander_und_abschnitte():
    at = _app()
    titel = [e.label for e in at.expander]
    for erwartet in ("So funktioniert die Verfahrenswahl mit der Karte", "Voraussetzung, Zählweise, Abstiegsregel und Fundstelle je Zeile", "📐 Mathematische Formulierung"):
        assert erwartet in titel
    ueberschriften = [h.value for h in at.subheader]
    assert sum("🔬 Experiment" in h for h in ueberschriften) == 3 and any("🚧 Wo die Annahmen enden" in h for h in ueberschriften)


def test_permalink_setzt_die_regler_und_begrenzt_unsinn():
    at = _app(n=40, familie="gitter", budget=3000, stufe=15, nregel=30, seed=12)
    assert at.sidebar.slider(key="n_slider").value == 40 and at.sidebar.selectbox(key="familie_select").value == "gitter"
    assert at.sidebar.selectbox(key="je_stadt_select").value == 3000 and at.sidebar.radio(key="stufe_radio").value == 15
    assert at.sidebar.radio(key="n_regel_radio").value == 30 and at.sidebar.number_input(key="seed_input").value == 12
    at = _app(n=999, familie="unsinn", budget=7, stufe=2, seed=-5)
    assert at.sidebar.slider(key="n_slider").value == 60 and at.sidebar.selectbox(key="familie_select").value == C.DEFAULTS["familie"]
    assert at.sidebar.selectbox(key="je_stadt_select").value == C.DEFAULTS["je_stadt"] and at.sidebar.radio(key="stufe_radio").value == C.DEFAULTS["stufe"]
    assert at.sidebar.number_input(key="seed_input").value == 0


@pytest.mark.parametrize("familie", MS.FAMILIEN)
def test_jede_familie_und_jede_stufe_laeuft(familie):
    at = _app(familie=familie, n=20, budget=300)
    for stufe in C.STUFEN:
        at.sidebar.radio(key="stufe_radio").set_value(stufe).run()
        assert not at.exception, (familie, stufe, [str(e) for e in at.exception])
    for n_regel in C.N_REGEL:
        at.sidebar.radio(key="n_regel_radio").set_value(n_regel).run()
        assert not at.exception


def test_kein_regler_fuer_die_zaehlweise():
    at = _app()
    labels = [w.label for art in ("slider", "selectbox", "radio", "number_input", "toggle", "checkbox") for w in getattr(at.sidebar, art)]
    assert len(labels) == 6 and not [x for x in labels if "Zählweise" in x or "Listen" in x or "Warteschlange" in x]


def test_adresszeile_spiegelt_die_einstellungen():
    at = _app()
    at.sidebar.button(key="preset_Budget für mehrere Abstiege").click().run()
    assert at.query_params["n"] in ("30", ["30"]) and at.query_params["budget"] in ("10000", ["10000"])
