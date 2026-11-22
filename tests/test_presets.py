"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen, Permalink-Prüfung."""

import lvw_constants as C
import lvw_evaluation as E
import lvw_messung as MS
import lvw_presets as P


def test_every_preset_has_help_and_only_known_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) <= set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_valid_choices():
    for name, preset in C.PRESETS.items():
        for key, wert in preset.items():
            spec = P.SETTING_SPECS[P.PRESET_KEYS[key]]
            assert P.gueltig(spec, str(wert)) == wert, (name, key)


def test_default_preset_equals_the_default_settings():
    erstes = next(iter(C.PRESETS))
    assert C.PRESETS[erstes] == {}
    assert E.Settings() == E.Settings(**C.DEFAULTS)
    for key, state_key in P.PRESET_KEYS.items():
        assert P.SETTING_SPECS[state_key].default == C.DEFAULTS[key]


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)
    assert set(P.PRESET_KEYS) == set(C.DEFAULTS)


def test_presets_sind_paarweise_verschieden():
    voll = [tuple(sorted({**C.DEFAULTS, **p}.items())) for p in C.PRESETS.values()]
    assert len(set(voll)) == len(voll)


def test_auswahl_der_regler_passt_zur_messung():
    assert C.STUFEN == MS.STUFEN and C.N_REGEL == MS.N_LAUF and C.FAMILIEN == MS.FAMILIEN
    assert set(range(C.N_MIN, C.N_MAX + 1, C.N_SCHRITT)) <= set(MS.N_KOSTEN)


def test_permalink_laesst_nur_gueltige_werte_durch():
    n = P.SETTING_SPECS["n_slider"]
    assert P.gueltig(n, "34") == 30 and P.gueltig(n, "36") == 40 and P.gueltig(n, "5") == 20 and P.gueltig(n, "900") == 60 and P.gueltig(n, "x") is None
    fam = P.SETTING_SPECS["familie_select"]
    assert P.gueltig(fam, "netz") == "netz" and P.gueltig(fam, "strasse") is None
    stufe = P.SETTING_SPECS["stufe_radio"]
    assert P.gueltig(stufe, "15") == 15 and P.gueltig(stufe, "2") is None
