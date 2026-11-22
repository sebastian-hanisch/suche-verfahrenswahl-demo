"""Permalink (nur gültige Werte), Presets und Zufalls-Seed-Button (Standardmuster aus dem Demo-Portfolio)."""

import random
from dataclasses import dataclass

import streamlit as st

import lvw_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: type
    default: object
    lo: object = None        # bei Auswahlreglern: die erste Möglichkeit
    hi: object = None        # bei Auswahlreglern: die letzte Möglichkeit
    optionen: tuple = ()     # leer: Zahlenbereich lo..hi
    schritt: int = 1         # Schrittweite im Zahlenbereich


def _wahl(param, caster, optionen, default):
    return SettingSpec(param, caster, default, optionen[0], optionen[-1], tuple(optionen))


SETTING_SPECS = {
    "n_slider": SettingSpec("n", int, C.DEFAULTS["n"], C.N_MIN, C.N_MAX, (), C.N_SCHRITT),
    "familie_select": _wahl("familie", str, C.FAMILIEN, C.DEFAULTS["familie"]),
    "je_stadt_select": _wahl("budget", int, C.JE_STADT, C.DEFAULTS["je_stadt"]),
    "stufe_radio": _wahl("stufe", int, C.STUFEN, C.DEFAULTS["stufe"]),
    "n_regel_radio": _wahl("nregel", int, C.N_REGEL, C.DEFAULTS["n_regel"]),
    "seed_input": SettingSpec("seed", int, C.DEFAULT_SEED, 0, C.SEED_MAX),
}
PRESET_KEYS = {"n": "n_slider", "familie": "familie_select", "je_stadt": "je_stadt_select", "stufe": "stufe_radio", "n_regel": "n_regel_radio",
               "seed": "seed_input"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def bounds(state_key):
    spec = SETTING_SPECS[state_key]
    return spec.lo, spec.hi


def gueltig(spec: SettingSpec, roh):
    """Wert aus der Adresszeile: bei Auswahlreglern nur eine der Möglichkeiten, sonst auf den Bereich begrenzt; None, wenn unbrauchbar."""
    try:
        value = spec.caster(roh)
    except (ValueError, TypeError):
        return None
    if spec.optionen:
        return value if value in spec.optionen else None
    value = min(spec.hi, max(spec.lo, value))
    return spec.lo + round((value - spec.lo) / spec.schritt) * spec.schritt


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            value = gueltig(spec, qp[spec.url_param])
            if value is not None:
                st.session_state[state_key] = value
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def apply_preset(name):
    """Ein Preset setzt ALLE Regler: die genannten auf seinen Wert, die übrigen auf den Standard."""
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name].get(key, SETTING_SPECS[state_key].default)


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None (zustandslos)."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    if not C.PRESETS:
        return
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )


def randomize_seed():
    st.session_state["seed_input"] = random.randint(0, C.SEED_MAX)
