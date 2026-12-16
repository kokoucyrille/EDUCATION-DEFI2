"""Filtres persistants : la valeur est conservée dans st.session_state["f_<clé>"], indépendamment du widget
(un widget non affiché perd son état dans Streamlit ; la copie f_<clé> survit aux changements de page et à la
fermeture du panneau des filtres)."""
from __future__ import annotations
import streamlit as st


def _w(key: str) -> str:
    return f"_w_{key}"


def _saved(key: str):
    return st.session_state.get(f"f_{key}")


def _sync(key: str):
    st.session_state[f"f_{key}"] = st.session_state[_w(key)]


def get(key: str, default=None):
    v = _saved(key)
    return default if v in (None, [], ()) else v


def p_multiselect(label: str, options: list, key: str, help: str | None = None):
    saved = [v for v in (_saved(key) or []) if v in options]
    widget_key = _w(key)
    if widget_key in st.session_state:
        current = st.session_state[widget_key]
        valid = [v for v in current if v in options] if isinstance(current, list) else []
        if current != valid:
            st.session_state[widget_key] = valid
    default = {} if widget_key in st.session_state else {"default": saved}
    val = st.multiselect(label, options, key=widget_key, on_change=_sync, args=(key,), help=help, placeholder="Tous", **default)
    st.session_state[f"f_{key}"] = val  # les valeurs devenues impossibles (cascade) sont retirées
    return val


def p_selectbox(label: str, options: list, key: str, default=None, format_func=str, help: str | None = None):
    saved = _saved(key)
    idx = options.index(saved) if saved in options else (options.index(default) if default in options else 0)
    val = st.selectbox(label, options, index=idx, key=_w(key), on_change=_sync, args=(key,), format_func=format_func, help=help)
    st.session_state[f"f_{key}"] = val
    return val


def p_radio(label: str, options: list, key: str, default=None, horizontal: bool = True, help: str | None = None, label_visibility: str = "visible"):
    saved = _saved(key)
    idx = options.index(saved) if saved in options else (options.index(default) if default in options else 0)
    val = st.radio(label, options, index=idx, key=_w(key), on_change=_sync, args=(key,), horizontal=horizontal, help=help, label_visibility=label_visibility)
    st.session_state[f"f_{key}"] = val
    return val


def p_segmented(label: str, options: list, key: str, default=None, format_func=str, help: str | None = None, label_visibility: str = "collapsed"):
    saved = _saved(key)
    cur = saved if saved in options else (default if default in options else options[0])
    val = st.segmented_control(label, options, default=cur, key=_w(key), on_change=_sync, args=(key,), format_func=format_func, help=help, selection_mode="single", label_visibility=label_visibility)
    if val is None:  # un clic sur l'option active la désélectionne : on la conserve
        val = cur
    st.session_state[f"f_{key}"] = val
    return val


def p_slider(label: str, lo: int, hi: int, key: str, default: tuple | None = None, help: str | None = None):
    saved = _saved(key)
    val = tuple(saved) if saved else (default or (lo, hi))
    val = (max(lo, val[0]), min(hi, val[1]))
    widget_key = _w(key)
    if widget_key in st.session_state:
        current = st.session_state[widget_key]
        current = tuple(current) if isinstance(current, (list, tuple)) and len(current) == 2 else val
        val = (max(lo, current[0]), min(hi, current[1]))
        if current != val:
            st.session_state[widget_key] = val
        value = {}
    else:
        value = {"value": val}
    out = st.slider(label, lo, hi, key=widget_key, on_change=_sync, args=(key,), help=help, **value)
    st.session_state[f"f_{key}"] = out
    return out


def reset_button(keys: list[str], label: str = "Réinitialiser les filtres", where=None, btn_key: str = "reset",
                 defaults: dict[str, object] | None = None) -> None:
    defaults = defaults or {}

    def _reset():
        for k in keys:
            value = defaults.get(k, [])
            st.session_state[f"f_{k}"] = value
            st.session_state[_w(k)] = value

    (where or st).button(label, on_click=_reset, icon=":material/restart_alt:", key=btn_key, width="stretch")
