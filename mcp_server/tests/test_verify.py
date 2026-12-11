#!/usr/bin/env python3
"""
Golden tests for claude2max_verify.

Each test constructs a spec with a known violation (or a clean spec) and asserts
verify_spec() reports exactly the expected rule ids. Run:

    python3 mcp_server/tests/test_verify.py        # plain (no pytest needed)
    pytest mcp_server/tests/test_verify.py          # also works under pytest
"""

import sys
from pathlib import Path

# import the package whether run from repo root or from mcp_server/
_MCP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_MCP))

from claude2max_verify import format_report, verify_spec, verify_spec_json  # noqa: E402

# spec2maxpat lives at the repo root; the spec-vs-boxes tests need it.
_REPO = _MCP.parent
sys.path.insert(0, str(_REPO))
import spec2maxpat  # noqa: E402

_FIXTURES = Path(__file__).resolve().parent / "fixtures"


def _rules(result):
    return {v["rule"] for v in result["violations"]}


# jbox base attrs every box inherits (subset, enough for tests) — mirrors what
# the real resolver unions in from jbox.maxref.xml.
FAKE_JBOX = {"textcolor", "background", "hidden", "varname", "presentation",
             "fontsize", "color", "annotation"}


class FakeResolver:
    """Deterministic stand-in for build_resolver() so the anti-guessing rules can
    be tested without Max installed. Mirrors the duck type the real resolver
    implements (see spec2maxpat._GateResolver), including the jbox base union."""

    def __init__(self, objects, attrs=None, abstractions=None, base=FAKE_JBOX, messages=None):
        self._objs = set(objects)                 # resolvable object names
        self._msgs = messages or {}               # class -> set(documented methods)
        self._attrs = attrs or {}                 # class -> set(own valid attrs) or None
        self._abs = set(abstractions or [])       # abstractions on disk
        self._base = set(base)                    # jbox base attrs

    def resolve_object(self, name):
        return {"source": "fake"} if name in self._objs else None

    def attrs_for(self, name):
        if name in self._attrs:
            return self._attrs[name] | self._base, "fake"  # own UNION jbox base
        return None, "no-refpage"

    def abstraction_exists(self, name):
        return name in self._abs

    def messages_for(self, name):
        if name in self._msgs:
            return self._msgs[name], "fake"
        return None, "no-refpage"


# ── ERROR rules ───────────────────────────────────────────────────────────────

def test_connection_missing_object():
    spec = {
        "objects": {"a": {"type": "newobj", "text": "metro 500"}},
        "connections": [["a", 0, "ghost", 0]],
    }
    r = verify_spec(spec)
    assert "connection-missing-object" in _rules(r)
    assert r["counts"]["error"] >= 1
    assert not r["ok"]


def test_connection_shape():
    spec = {
        "objects": {"a": {"type": "toggle"}, "b": {"type": "newobj", "text": "metro 500"}},
        "connections": [["a", 0, "b"]],  # 3 elements — malformed
    }
    assert "connection-shape" in _rules(verify_spec(spec))


def test_connection_attrs_not_dict():
    spec = {
        "objects": {"a": {"type": "toggle"}, "b": {"type": "newobj", "text": "metro 500"}},
        "connections": [["a", 0, "b", 0, "hidden"]],  # 5th not a dict
    }
    assert "connection-shape" in _rules(verify_spec(spec))


def test_io_index_range():
    spec = {
        "objects": {
            "a": {"type": "newobj", "text": "unpack 0 0", "outlets": 2},
            "b": {"type": "newobj", "text": "print"},
        },
        "connections": [["a", 5, "b", 0]],  # outlet 5 > declared 2
    }
    assert "io-index-range" in _rules(verify_spec(spec))


def test_io_index_range_silent_when_undeclared():
    # No declared outlets -> we must NOT guess / flag.
    spec = {
        "objects": {
            "a": {"type": "newobj", "text": "unpack 0 0"},
            "b": {"type": "newobj", "text": "print"},
        },
        "connections": [["a", 5, "b", 0]],
    }
    assert "io-index-range" not in _rules(verify_spec(spec))


def test_empty_newobj():
    spec = {"objects": {"a": {"type": "newobj", "text": "  "}}, "connections": []}
    assert "empty-newobj" in _rules(verify_spec(spec))


# ── WARNING rules ─────────────────────────────────────────────────────────────

def test_presentation_required():
    spec = {
        "objects": {
            "t": {"type": "toggle"},
            "m": {"type": "newobj", "text": "metro 500"},
        },
        "connections": [["t", 0, "m", 0]],
    }
    assert "presentation-required" in _rules(verify_spec(spec))


def test_presentation_satisfied():
    spec = {
        "objects": {
            "t": {"type": "toggle", "presentation": [10, 10, 20, 20]},
            "lbl": {"type": "comment", "text": "On/Off", "presentation": [40, 10, 60, 20]},
            "m": {"type": "newobj", "text": "metro 500"},
        },
        "connections": [["t", 0, "m", 0]],
    }
    assert "presentation-required" not in _rules(verify_spec(spec))


def test_presented_controls_need_labels():
    spec = {
        "objects": {
            "t": {"type": "toggle", "presentation": [10, 10, 20, 20]},
            "m": {"type": "newobj", "text": "metro 500"},
        },
        "connections": [["t", 0, "m", 0]],
    }
    rules = _rules(verify_spec(spec))
    assert "presented-controls-need-labels" in rules


def test_hidden_cord_flagged():
    spec = {
        "objects": {
            "n": {"type": "number"},
            "msg": {"type": "message", "text": "setport $1"},
        },
        "connections": [["n", 0, "msg", 0, {"hidden": 1}]],
    }
    assert "hidden-cord" in _rules(verify_spec(spec))


def test_hidden_box_flagged():
    spec = {
        "objects": {
            "n": {"type": "number"},
            "msg": {"type": "message", "text": "setport $1", "attrs": {"hidden": 1}},
        },
        "connections": [["n", 0, "msg", 0]],
    }
    assert "hidden-box" in _rules(verify_spec(spec))


def test_visible_cords_and_boxes_ok():
    spec = {
        "objects": {
            "n": {"type": "number"},
            "msg": {"type": "message", "text": "setport $1"},
        },
        "connections": [["n", 0, "msg", 0]],
    }
    rules = _rules(verify_spec(spec))
    assert "hidden-cord" not in rules and "hidden-box" not in rules


def test_spec_embed_box_exempt_from_hidden_rule():
    spec = {
        "objects": {
            "n": {"type": "number"},
            "obj-spec-embed": {"type": "text.codebox", "attrs": {"hidden": 1}},
        },
        "connections": [],
    }
    assert "hidden-box" not in _rules(verify_spec(spec))


def test_subpatcher_label_missing():
    spec = {
        "objects": {
            "sub": {
                "type": "newobj", "text": "p VOICE",
                "patcher": {
                    "objects": {
                        "in0": {"type": "inlet"},  # no comment attr
                        "out0": {"type": "outlet", "attrs": {"comment": "out 0: signal"}},
                    },
                    "connections": [],
                },
            },
        },
        "connections": [],
    }
    rules = _rules(verify_spec(spec))
    assert "subpatcher-label-missing" in rules   # outside comment missing
    assert "io-label-missing" in rules           # inlet has no comment


def test_subpatcher_labels_ok():
    spec = {
        "objects": {
            "sub": {
                "type": "newobj", "text": "p VOICE",
                "attrs": {"comment": "in 0: bang | out 0: signal"},
                "patcher": {
                    "objects": {
                        "in0": {"type": "inlet", "attrs": {"comment": "in 0: bang"}},
                        "out0": {"type": "outlet", "attrs": {"comment": "out 0: signal"}},
                    },
                    "connections": [],
                },
            },
        },
        "connections": [],
    }
    rules = _rules(verify_spec(spec))
    assert "subpatcher-label-missing" not in rules
    assert "io-label-missing" not in rules


def test_debug_untracked():
    spec = {
        "objects": {
            "dbg": {"type": "newobj", "text": "print DBG",
                    "attrs": {"bgcolor": [1.0, 0.3, 0.8, 1.0]}},
        },
        "connections": [],
        # no debug_additions
    }
    assert "debug-untracked" in _rules(verify_spec(spec))


def test_debug_tracked_ok():
    spec = {
        "objects": {
            "dbg": {"type": "newobj", "text": "print DBG",
                    "attrs": {"bgcolor": [1.0, 0.3, 0.8, 1.0]}},
        },
        "connections": [],
        "debug_additions": ["dbg"],
    }
    assert "debug-untracked" not in _rules(verify_spec(spec))


def test_debug_in_presentation():
    spec = {
        "objects": {
            "dbg": {"type": "newobj", "text": "print DBG",
                    "attrs": {"bgcolor": [1.0, 0.3, 0.8, 1.0]},
                    "presentation": [10, 10, 40, 20]},
        },
        "connections": [],
        "debug_additions": ["dbg"],
    }
    assert "debug-in-presentation" in _rules(verify_spec(spec))


# ── STYLE rules ───────────────────────────────────────────────────────────────

def test_allcaps_name():
    spec = {
        "objects": {"s": {"type": "newobj", "text": "send tempo"}},
        "connections": [],
    }
    assert "allcaps-name" in _rules(verify_spec(spec))


def test_allcaps_name_ok():
    spec = {
        "objects": {"s": {"type": "newobj", "text": "send TEMPO"}},
        "connections": [],
    }
    assert "allcaps-name" not in _rules(verify_spec(spec))


def test_allcaps_name_skips_arg_substitution():
    spec = {
        "objects": {"s": {"type": "newobj", "text": "send #1"}},
        "connections": [],
    }
    assert "allcaps-name" not in _rules(verify_spec(spec))


def test_prefer_v8():
    spec = {
        "objects": {"j": {"type": "newobj", "text": "js logic.js"}},
        "connections": [],
    }
    assert "prefer-v8" in _rules(verify_spec(spec))


# ── clean spec / robustness ──────────────────────────────────────────────────

def test_clean_dsp_patch_has_no_warnings():
    # Pure DSP, no operator UI -> no presentation warning.
    spec = {
        "objects": {
            "osc": {"type": "newobj", "text": "saw~ 220"},
            "out": {"type": "newobj", "text": "dac~"},
        },
        "connections": [["osc", 0, "out", 0], ["osc", 0, "out", 1]],
    }
    r = verify_spec(spec)
    assert r["counts"]["error"] == 0
    assert r["counts"]["warning"] == 0


def test_invalid_json():
    r = verify_spec_json("{not valid")
    assert "invalid-json" in _rules(r)
    assert not r["ok"]


def test_non_dict_spec():
    r = verify_spec_json("[1, 2, 3]")
    assert "invalid-spec" in _rules(r)


def test_empty_spec_is_clean():
    r = verify_spec({"objects": {}, "connections": []})
    assert r["ok"]


def test_format_report_runs():
    spec = {"objects": {"a": {"type": "newobj", "text": "  "}}, "connections": []}
    txt = format_report(verify_spec(spec))
    assert "empty-newobj" in txt


# ── resolver-gated anti-guessing rules (deterministic FakeResolver) ───────────

def test_object_unresolved_blocks():
    spec = {"objects": {"o": {"type": "newobj", "text": "oscparse"}}, "connections": []}
    res = FakeResolver(objects={"metro", "udpreceive"})
    r = verify_spec(spec, resolver=res)
    assert "object-unresolved" in _rules(r)
    assert r["counts"]["error"] >= 1


def test_object_resolves_ok():
    spec = {"objects": {"o": {"type": "newobj", "text": "metro 500"}}, "connections": []}
    res = FakeResolver(objects={"metro"})
    assert "object-unresolved" not in _rules(verify_spec(spec, resolver=res))


def test_object_resolved_via_abstraction():
    spec = {"objects": {"o": {"type": "newobj", "text": "mySynth foo"}}, "connections": []}
    res = FakeResolver(objects=set(), abstractions={"mySynth"})
    assert "object-unresolved" not in _rules(verify_spec(spec, resolver=res))


def test_object_unverified_downgrades():
    spec = {"objects": {"o": {"type": "newobj", "text": "weird", "unverified": True}},
            "connections": []}
    res = FakeResolver(objects=set())
    r = verify_spec(spec, resolver=res)
    assert "object-unresolved" not in _rules(r)
    assert "object-unverified" in _rules(r)
    assert r["counts"]["error"] == 0  # style only, does not block


def test_subpatcher_p_not_flagged():
    spec = {"objects": {"sub": {"type": "newobj", "text": "p VOICE",
                               "attrs": {"comment": "in 0: x | out 0: y"},
                               "patcher": {"objects": {}, "connections": []}}},
            "connections": []}
    res = FakeResolver(objects=set())
    assert "object-unresolved" not in _rules(verify_spec(spec, resolver=res))


def test_live_attribute_invalid_blocks():
    spec = {"objects": {"g": {"type": "live.gain~", "attrs": {"bgcolor": [0, 0, 0, 1]}}},
            "connections": []}
    res = FakeResolver(objects={"live.gain~"},
                       attrs={"live.gain~": {"coldcolor", "warmcolor", "textcolor"}})
    r = verify_spec(spec, resolver=res)
    assert "attribute-invalid" in _rules(r)
    assert r["counts"]["error"] >= 1


def test_live_attribute_valid_ok():
    spec = {"objects": {"g": {"type": "live.gain~", "attrs": {"coldcolor": [0, 0, 0, 1]}}},
            "connections": []}
    res = FakeResolver(objects={"live.gain~"},
                       attrs={"live.gain~": {"coldcolor", "warmcolor"}})
    assert "attribute-invalid" not in _rules(verify_spec(spec, resolver=res))


def test_universal_attr_never_flagged():
    # hidden / varname are box-universal — must never be flagged on any object
    spec = {"objects": {"g": {"type": "live.gain~",
                              "attrs": {"hidden": 1, "varname": "G"}}},
            "connections": []}
    res = FakeResolver(objects={"live.gain~"}, attrs={"live.gain~": {"coldcolor"}})
    assert "attribute-invalid" not in _rules(verify_spec(spec, resolver=res))


def test_inherited_jbox_attr_not_blocked():
    # textcolor lives on the jbox base, not comment's own refpage — must be valid
    # via the own-UNION-jbox set, on a non-live object.
    spec = {"objects": {"c": {"type": "comment", "text": "hi",
                              "attrs": {"textcolor": [1, 1, 1, 1]}}},
            "connections": []}
    res = FakeResolver(objects={"comment"}, attrs={"comment": set()})  # jbox base has textcolor
    assert "attribute-invalid" not in _rules(verify_spec(spec, resolver=res))


def test_nonlive_bogus_attr_blocked():
    # An attr in neither the object's own refpage NOR jbox base IS blocked,
    # for non-live objects too (general, not live.*-scoped).
    spec = {"objects": {"n": {"type": "number",
                              "attrs": {"tribordercolor": [0, 0, 0, 1]}}},
            "connections": []}
    res = FakeResolver(objects={"number"}, attrs={"number": {"mindigits"}})
    r = verify_spec(spec, resolver=res)
    assert "attribute-invalid" in _rules(r)
    assert r["counts"]["error"] >= 1


def test_no_resolver_skips_anti_guessing():
    # Without a resolver, anti-guessing rules don't run (graceful degradation).
    spec = {"objects": {"o": {"type": "newobj", "text": "totallyfake"}}, "connections": []}
    assert "object-unresolved" not in _rules(verify_spec(spec))


# ── spec-vs-boxes staleness (spec2maxpat.spec_matches_patch) ─────────────────
#
# Fixture: patches/kslider-restrike.maxpat as committed at fab50b0 — its
# embedded spec describes the previous commit (27 objects) while the boxes
# (28) carry a later session's s/r rework, a `print v8`, the loaded plug-in on
# `vst~`, and two presentation rects Max resized. The exact case the check
# exists for.

def _load_fixture(name):
    import json
    return json.loads((_FIXTURES / name).read_text())


def test_spec_stale_fixture_detected():
    m = _load_fixture("kslider-restrike-stale-spec.maxpat")
    rep = spec2maxpat.spec_matches_patch(m)
    assert rep["has_spec"] and rep["matches"] is False
    assert (rep["spec_objects"], rep["boxes"]) == (27, 28)
    only_patch = {d["key"] for d in rep["only_in_patch"]}
    only_spec = {d["key"] for d in rep["only_in_spec"]}
    assert {"newobj s VST", "newobj r VST", "newobj print v8",
            "newobj vst~ C74_VST3:/Podolski"} <= only_patch
    assert {"newobj prepend set", "message (none)", "newobj vst~"} <= only_spec
    drift = {d["key"]: (d["spec"], d["patch"]) for d in rep["presentation_drift"]}
    assert drift["kslider"] == ([22.0, 104.0, 576.0, 70.0], [22.0, 104.0, 560.0, 83.0])
    assert drift["live.gain~"] == ([22.0, 330.0, 200.0, 39.0], [22.0, 330.0, 200.0, 47.0])
    assert rep["connection_diff"]["only_in_patch"] and rep["connection_diff"]["only_in_spec"]
    assert "STALE" in rep["summary"]
    # the report renders, and tells the reader what to do
    txt = spec2maxpat.format_spec_match_report(rep)
    assert "sync" in txt and "only in patch" in txt


def test_spec_matches_after_sync():
    m = _load_fixture("kslider-restrike-stale-spec.maxpat")
    _spec, synced = spec2maxpat.sync_spec(m)
    rep = spec2maxpat.spec_matches_patch(synced)
    assert rep["matches"] is True, rep["summary"]
    assert not rep["only_in_spec"] and not rep["only_in_patch"]
    assert not rep["presentation_drift"]


def test_spec_match_no_spec():
    m = {"patcher": {"boxes": [{"box": {"id": "obj-1", "maxclass": "toggle",
                                        "patching_rect": [10, 10, 24, 24]}}],
                     "lines": []}}
    rep = spec2maxpat.spec_matches_patch(m)
    assert rep["has_spec"] is False and rep["matches"] is None


def test_spec_match_by_content_not_id():
    # Spec ids are semantic, box ids are obj-N: identical content must match.
    spec = {"objects": {"go": {"type": "toggle"},
                        "clock": {"type": "newobj", "text": "metro 500"}},
            "connections": [["go", 0, "clock", 0]]}
    m = spec2maxpat.convert_spec(spec)
    rep = spec2maxpat.spec_matches_patch(m)
    assert rep["matches"] is True, rep["summary"]
    # now edit a box "in Max": change metro's text
    for w in m["patcher"]["boxes"]:
        if w["box"].get("text") == "metro 500":
            w["box"]["text"] = "metro 250"
    rep = spec2maxpat.spec_matches_patch(m)
    assert rep["matches"] is False
    assert [d["key"] for d in rep["only_in_spec"]] == ["newobj metro 500"]
    assert [d["key"] for d in rep["only_in_patch"]] == ["newobj metro 250"]


def test_verify_patch_file_reports_stale_first():
    path = _FIXTURES / "kslider-restrike-stale-spec.maxpat"
    r = spec2maxpat.verify_patch_file(str(path), use_resolver=False)
    assert r["checked"] and r["mode"] == "embedded-spec"
    assert r["violations"] and r["violations"][0]["rule"] == "spec-stale"
    assert r["violations"][0]["severity"] == "warning"
    assert not r["ok"]
    assert r["summary"].startswith("SPEC STALE")
    assert r["spec_matches_patch"]["matches"] is False


def test_verify_patch_file_clean_after_sync(tmp_path=None):
    import json, tempfile
    m = _load_fixture("kslider-restrike-stale-spec.maxpat")
    _spec, synced = spec2maxpat.sync_spec(m)
    with tempfile.NamedTemporaryFile("w", suffix=".maxpat", delete=False) as f:
        json.dump(synced, f)
        name = f.name
    r = spec2maxpat.verify_patch_file(name, use_resolver=False)
    assert "spec-stale" not in {v["rule"] for v in r["violations"]}
    assert r["spec_matches_patch"]["matches"] is True


# ── item 13 rules (2026-09-08) ────────────────────────────────────────────────
# Each rule: one spec that fires, one that is clean, and a negative case for
# every stated exemption. Specs carry `pos` so geometry rules can measure.

def _panel(x, y, w, h):
    return {"type": "panel", "presentation": [x, y, w, h]}


def _pres(t, rect, **kw):
    o = {"type": t, "presentation": rect}
    o.update(kw)
    return o


def test_nominal_ui_sizes_mirror_converter():
    import spec2maxpat
    from claude2max_verify.rules import _NOMINAL_UI_SIZES, _UNREGISTERED_UI_SIZES
    assert _UNREGISTERED_UI_SIZES == spec2maxpat.UI_SIZES, "rules table drifted from spec2maxpat.UI_SIZES"
    for mc in ("toggle", "dial", "meter~", "multislider", "number", "live.dial", "inlet"):
        if mc in _NOMINAL_UI_SIZES:
            assert _NOMINAL_UI_SIZES[mc] == spec2maxpat.resolve_box_size(mc, ""), mc
    assert "comment" not in _NOMINAL_UI_SIZES and "message" not in _NOMINAL_UI_SIZES


# (a) presentation-overlap ---------------------------------------------------
def test_presentation_overlap_kslider_restrike_geometry():
    spec = {"objects": {
        "panel": _panel(10, 90, 600, 150),
        "kslider": _pres("kslider", [22, 104, 560, 83]),
        "hint": _pres("comment", [22, 178, 560, 20], text="click keys"),
    }, "connections": []}
    r = verify_spec(spec)
    hits = [v for v in r["violations"] if v["rule"] == "presentation-overlap"]
    assert len(hits) == 1 and "9 px" in hits[0]["message"]


def test_presentation_overlap_clean_when_kslider_original_size():
    spec = {"objects": {
        "panel": _panel(10, 90, 600, 150),
        "kslider": _pres("kslider", [22, 104, 576, 70]),
        "hint": _pres("comment", [22, 178, 560, 20], text="click keys"),
    }, "connections": []}
    assert "presentation-overlap" not in _rules(verify_spec(spec))


def test_presentation_outside_panel():
    spec = {"objects": {
        "panel": _panel(10, 10, 200, 100),
        "n": _pres("number", [300, 300, 50, 22]),
        "lbl": _pres("comment", [300, 280, 50, 18], text="n"),
    }, "connections": []}
    assert "presentation-outside-panel" in _rules(verify_spec(spec))


def test_presentation_no_panels_no_containment_check():
    spec = {"objects": {
        "n": _pres("number", [300, 300, 50, 22]),
        "lbl": _pres("comment", [300, 280, 50, 18], text="n"),
    }, "connections": []}
    assert "presentation-outside-panel" not in _rules(verify_spec(spec))


def test_transparent_button_over_comment_is_a_click_target():
    """A button with bgcolor alpha 0 laid exactly over a comment is deliberate
    (a clickable title); the overlap rule must not report it."""
    spec = {"objects": {
        "pnl": {"type": "panel", "presentation": [0, 0, 300, 100], "attrs": {"background": 1}},
        "btn": {"type": "button", "presentation": [10, 10, 160, 20],
                "attrs": {"bgcolor": [0.0, 0.0, 0.0, 0.0], "outlinecolor": [0.0, 0.0, 0.0, 0.0]}},
        "ttl": {"type": "comment", "text": "2 · Live-Reverb", "presentation": [10, 10, 160, 20]},
    }, "connections": [], "bglocked": 1}
    assert "presentation-overlap" not in _rules(verify_spec(spec))
    # an opaque button over the same comment is still an overlap
    spec["objects"]["btn"]["attrs"]["bgcolor"] = [0.2, 0.2, 0.2, 1.0]
    assert "presentation-overlap" in _rules(verify_spec(spec))


def test_two_overlapping_panels_not_reported():
    spec = {"objects": {"outer": _panel(0, 0, 400, 400), "inner": _panel(20, 20, 100, 100)},
            "connections": []}
    assert "presentation-overlap" not in _rules(verify_spec(spec))


# (a2) panel-background-layer ------------------------------------------------
def _bg_panel(x, y, w, h):
    p = _panel(x, y, w, h)
    p["attrs"] = {"background": 1}
    return p


def test_panel_not_background_warns():
    spec = {"objects": {"panel": _panel(0, 0, 200, 100),
                        "n": _pres("number", [10, 10, 50, 22])},
            "connections": [], "bglocked": 1}
    assert "panel-not-background" in _rules(verify_spec(spec))


def test_panel_bglocked_missing_warns_once():
    spec = {"objects": {"a": _bg_panel(0, 0, 200, 100), "b": _bg_panel(0, 110, 200, 100),
                        "n": _pres("number", [10, 10, 50, 22])},
            "connections": []}
    r = verify_spec(spec)
    hits = [v for v in r["violations"] if v["rule"] == "panel-bglocked-missing"]
    assert len(hits) == 1 and hits[0]["location"] == "(patcher)"
    assert "panel-not-background" not in _rules(r)


def test_panel_layer_clean():
    spec = {"objects": {"panel": _bg_panel(0, 0, 200, 100),
                        "n": _pres("number", [10, 10, 50, 22])},
            "connections": [], "bglocked": 1}
    rules = _rules(verify_spec(spec))
    assert "panel-not-background" not in rules and "panel-bglocked-missing" not in rules


def test_panel_layer_ignores_patching_only_panels():
    # a panel with no presentation is patching-view scenery; the rule is about the operator's view
    spec = {"objects": {"panel": {"type": "panel", "pos": [0, 0]},
                        "n": _pres("number", [10, 10, 50, 22])},
            "connections": []}
    rules = _rules(verify_spec(spec))
    assert "panel-not-background" not in rules and "panel-bglocked-missing" not in rules


def test_panel_layer_native_mode_checks_background_only():
    # native derivation: attrs carry names only, no rects, no patcher keys
    spec = {"objects": {"obj-1": {"type": "panel", "attrs": {"presentation": 1}},
                        "obj-2": {"type": "panel", "attrs": {"presentation": 1, "background": 1}}},
            "connections": []}
    r = verify_spec(spec, native=True)
    hits = [v for v in r["violations"] if v["rule"] == "panel-not-background"]
    assert [v["location"] for v in hits] == ["obj-1"]
    assert "panel-bglocked-missing" not in _rules(r)


def test_saved_attribute_attributes_not_an_invented_attr():
    res = FakeResolver({"live.tab"}, attrs={"live.tab": {"num_lines_patching", "mode"}})
    spec = {"objects": {"lt": {"type": "live.tab", "attrs": {
        "saved_attribute_attributes": {"valueof": {"parameter_longname": "live.tab"}}}}},
        "connections": []}
    assert "attribute-invalid" not in _rules(verify_spec(spec, resolver=res))
    spec["objects"]["lt"]["attrs"]["bgcolour"] = [0, 0, 0, 1]
    assert "attribute-invalid" in _rules(verify_spec(spec, resolver=res))


# cord-too-short: a straight drop in a column is exempt ---------------------
def test_short_vertical_drop_in_column_is_fine():
    spec = {"objects": {"init": {"type": "message", "text": "0.72", "pos": [508, 2854]},
                        "f": {"type": "flonum", "pos": [508, 2884]},
                        "m": {"type": "message", "text": "\"Small/Large Mix\" $1", "pos": [508, 2914]}},
            "connections": [["init", 0, "f", 0], ["f", 0, "m", 0]]}
    assert "cord-too-short" not in _rules(verify_spec(spec))


def test_short_sideways_cord_still_flagged():
    spec = {"objects": {"a": {"type": "message", "text": "0", "pos": [100, 100]},
                        "b": {"type": "flonum", "pos": [260, 130]}},
            "connections": [["a", 0, "b", 0]]}
    assert "cord-too-short" in _rules(verify_spec(spec))


# (b) comment-contrast -------------------------------------------------------
def test_comment_contrast_fires_dark_on_dark():
    spec = {"objects": {"c": {"type": "comment", "text": "note",
                              "attrs": {"bgcolor": [0.13, 0.13, 0.15, 1.0],
                                        "textcolor": [0.13, 0.13, 0.15, 1.0]}}},
            "connections": []}
    assert "comment-contrast" in _rules(verify_spec(spec))


def test_comment_contrast_clean_and_single_attr_skipped():
    ok = {"objects": {"c": {"type": "comment", "text": "note",
                            "attrs": {"bgcolor": [0.13, 0.13, 0.15, 1.0],
                                      "textcolor": [0.92, 0.92, 0.92, 1.0]}}},
          "connections": []}
    assert "comment-contrast" not in _rules(verify_spec(ok))
    one = {"objects": {"c": {"type": "comment", "text": "note",
                             "attrs": {"textcolor": [0.13, 0.13, 0.15, 1.0]}}},
           "connections": []}
    assert "comment-contrast" not in _rules(verify_spec(one))


def test_comment_contrast_large_text_gets_the_lower_minimum():
    # Grey 0.4 on black is about 3.7:1: under 4.5 for ordinary text, over 3
    # for large text (18 pt and up, or 14 pt and up in bold).
    def spec(**font):
        return {"objects": {"c": {"type": "comment", "text": "note",
                                  "attrs": {"bgcolor": [0.0, 0.0, 0.0, 1.0],
                                            "textcolor": [0.4, 0.4, 0.4, 1.0],
                                            **font}}},
                "connections": []}
    assert "comment-contrast" in _rules(verify_spec(spec()))
    assert "comment-contrast" in _rules(verify_spec(spec(fontsize=14)))
    assert "comment-contrast" not in _rules(verify_spec(spec(fontsize=18)))
    assert "comment-contrast" not in _rules(verify_spec(spec(fontsize=14, fontface=1)))
    assert "comment-contrast" not in _rules(verify_spec(spec(fontsize=14, fontface=3)))


# (s) control-unlabelled ------------------------------------------------------
def test_control_unlabelled_per_control():
    spec = {"objects": {
        "near": _pres("toggle", [20, 40, 24, 24]),
        "near_lbl": _pres("comment", [20, 20, 60, 18], text="on"),
        "far": _pres("dial", [500, 400, 40, 48]),
        "self": _pres("attrui", [500, 500, 150, 22]),     # draws its own label
    }, "connections": []}
    r = verify_spec(spec)
    hits = {v["location"] for v in r["violations"] if v["rule"] == "control-unlabelled"}
    assert hits == {"far"}


def test_control_unlabelled_coarse_case_once():
    spec = {"objects": {"a": _pres("toggle", [20, 40, 24, 24]),
                        "b": _pres("dial", [80, 40, 40, 48])}, "connections": []}
    r = verify_spec(spec)
    assert [v["rule"] for v in r["violations"]].count("presented-controls-need-labels") == 1
    assert "control-unlabelled" not in _rules(r)


# (h) template-on-right-inlet -------------------------------------------------
def test_template_on_right_inlet():
    spec = {"objects": {"t": {"type": "newobj", "text": "t b i"},
                        "m": {"type": "message", "text": "dim 1 $1"},
                        "plain": {"type": "message", "text": "dim 1 5"}},
            "connections": [["t", 1, "m", 1], ["t", 1, "plain", 1]]}
    r = verify_spec(spec)
    hits = [v for v in r["violations"] if v["rule"] == "template-on-right-inlet"]
    assert len(hits) == 1 and hits[0]["location"] == "connections[0]"
    ok = {"objects": spec["objects"], "connections": [["t", 1, "m", 0]]}
    assert "template-on-right-inlet" not in _rules(verify_spec(ok))


# (l) textedit-into-template --------------------------------------------------
def test_textedit_into_template():
    base = {"te": {"type": "textedit"}, "m": {"type": "message", "text": "setcloudurl $1"},
            "route": {"type": "newobj", "text": "route text"}}
    fires = {"objects": base, "connections": [["te", 0, "m", 0]]}
    assert "textedit-into-template" in _rules(verify_spec(fires))
    mode1 = {"objects": {**base, "te": {"type": "textedit", "attrs": {"outputmode": 1}}},
             "connections": [["te", 0, "m", 0]]}
    assert "textedit-into-template" not in _rules(verify_spec(mode1))
    routed = {"objects": base, "connections": [["te", 0, "route", 0], ["route", 0, "m", 0]]}
    assert "textedit-into-template" not in _rules(verify_spec(routed))


# (m) select-float-from-ui ------------------------------------------------------
def test_select_float_from_ui():
    objs = {"d": {"type": "dial"}, "sel": {"type": "newobj", "text": "select 0.5"},
            "fz": {"type": "newobj", "text": "select 0.5 @matchfloat 1 @fuzzy 0.001"},
            "it": {"type": "newobj", "text": "select 5 @fuzzy 0.001"},
            "msg": {"type": "message", "text": "0.5"}}
    def rules(conns):
        return _rules(verify_spec({"objects": objs, "connections": conns}))
    assert "select-float-from-ui" in rules([["d", 0, "sel", 0]])
    # @fuzzy did not widen the match in Max 9.2, so it no longer silences the warning
    assert "select-float-from-ui" in rules([["d", 0, "fz", 0]])
    # an attribute's float value is not a float argument
    assert "select-float-from-ui" not in rules([["d", 0, "it", 0]])
    assert "select-float-from-ui" not in rules([["msg", 0, "sel", 0]])


# (k) script-object-declarations ----------------------------------------------
def test_script_object_declarations():
    ok = {"objects": {"ui": {"type": "jsui", "attrs": {"filename": "foo.js"}},
                      "v": {"type": "newobj", "text": "v8 x.js", "inlets": 1, "outlets": 2,
                            "outlettype": ["", ""]}}, "connections": []}
    rs = _rules(verify_spec(ok))
    assert "script-filename-missing" not in rs and "script-io-undeclared" not in rs
    bad = {"objects": {"ui": {"type": "jsui"},
                       "ui2": {"type": "newobj", "text": "jsui foo.js"},
                       "v": {"type": "newobj", "text": "v8 x.js", "inlets": 1, "outlets": 2}},
           "connections": []}
    r = verify_spec(bad)
    assert [v["rule"] for v in r["violations"]].count("script-filename-missing") == 2
    io = [v for v in r["violations"] if v["rule"] == "script-io-undeclared"]
    assert len(io) == 1 and "outlettype" in io[0]["message"]
    # native-derived specs carry neither field: rule is silent there
    assert "script-filename-missing" not in _rules(verify_spec(bad, native=True))
    # (3) a script named without @embed 1 warns; @embed 1 in the text, or a
    # synced textfile block with embed 1, satisfies it
    assert "script-not-embedded" in _rules(verify_spec(ok))
    io = {"inlets": 1, "outlets": 1, "outlettype": [""]}
    for text, attrs in (("v8 x.js @embed 1", {}), ("v8 x.js 15 @embed 1", {}),
                        ("v8 x.js", {"textfile": {"embed": 1, "text": "inlets=1;"}})):
        spec = {"objects": {"v": {"type": "newobj", "text": text, "attrs": attrs, **io}}, "connections": []}
        assert "script-not-embedded" not in _rules(verify_spec(spec)), text
    off = {"objects": {"v": {"type": "newobj", "text": "v8 x.js @embed 0", **io}}, "connections": []}
    assert "script-not-embedded" in _rules(verify_spec(off))
    assert "script-not-embedded" not in _rules(verify_spec(ok, native=True))
    # (3b) the attribute alone does not survive a Max save with the .js present:
    # a [loadmess embed 1] (or an `embed 1` message) must feed the box
    alone = {"objects": {"v": {"type": "newobj", "text": "v8 x.js @embed 1", **io}}, "connections": []}
    assert "script-embed-not-kept" in _rules(verify_spec(alone))
    fed = {"objects": {"v": {"type": "newobj", "text": "v8 x.js @embed 1", **io},
                       "lm": {"type": "newobj", "text": "loadmess embed 1"}},
           "connections": [["lm", 0, "v", 0]]}
    assert "script-embed-not-kept" not in _rules(verify_spec(fed))
    fed_msg = {"objects": {"v": {"type": "newobj", "text": "v8 x.js @embed 1", **io},
                           "m": {"type": "message", "text": "embed 1"}, "lb": {"type": "newobj", "text": "loadbang"}},
               "connections": [["lb", 0, "m", 0], ["m", 0, "v", 0]]}
    assert "script-embed-not-kept" not in _rules(verify_spec(fed_msg))


def test_script_ui_embed_and_package_exception(tmp_path):
    # a v8ui or jsui with a filename and no embed warns, like a v8 does
    for mc in ("v8ui", "jsui"):
        bare = {"objects": {"u": {"type": mc, "attrs": {"filename": "x.js"}}}, "connections": []}
        assert "script-not-embedded" in _rules(verify_spec(bare)), mc
    # attrs.embed 1, or a synced textfile with embed 1, satisfies it
    for attrs in ({"filename": "x.js", "embed": 1},
                  {"filename": "x.js", "textfile": {"embed": 1, "text": "mgraphics.init();"}}):
        spec = {"objects": {"u": {"type": "v8ui", "attrs": attrs}}, "connections": []}
        assert "script-not-embedded" not in _rules(verify_spec(spec)), attrs
    # a patch inside a package whose javascript/ folder holds the script is exempt
    pkg = tmp_path / "Some_Package"
    (pkg / "javascript").mkdir(parents=True)
    (pkg / "help").mkdir()
    (pkg / "package-info.json").write_text("{}")
    (pkg / "javascript" / "x.js").write_text("// x")
    io = {"inlets": 1, "outlets": 1, "outlettype": [""]}
    ui = {"objects": {"u": {"type": "v8ui", "attrs": {"filename": "x.js"}}}, "connections": []}
    obj = {"objects": {"v": {"type": "newobj", "text": "v8 x.js", **io}}, "connections": []}
    for spec in (ui, obj):
        assert "script-not-embedded" not in _rules(verify_spec(spec, base_dir=str(pkg / "help")))
    # ...but not when the package does not hold that script, or there is no package
    other = {"objects": {"u": {"type": "v8ui", "attrs": {"filename": "y.js"}}}, "connections": []}
    assert "script-not-embedded" in _rules(verify_spec(other, base_dir=str(pkg / "help")))
    loose = tmp_path / "loose"
    loose.mkdir()
    (loose / "x.js").write_text("// x")
    assert "script-not-embedded" in _rules(verify_spec(ui, base_dir=str(loose)))


# (o) attribute-group-incomplete ----------------------------------------------
def test_attribute_group_incomplete():
    fires = {"objects": {"m": {"type": "newobj", "text": "jit.matrix 4 char 640 360 @usedstdim 1"},
                         "w": {"type": "newobj", "text": "jit.world"}}, "connections": []}
    rs = _rules(verify_spec(fires))
    assert "attribute-group-incomplete" in rs and "attribute-required" in rs
    ok = {"objects": {"m": {"type": "newobj", "text": "jit.matrix 4 char 640 360 @usedstdim 1 "
                                                       "@dstdimstart 0 0 @dstdimend 319 179"},
                      "w": {"type": "newobj", "text": "jit.world @enable 1"}}, "connections": []}
    rs = _rules(verify_spec(ok))
    assert "attribute-group-incomplete" not in rs and "attribute-required" not in rs


# (v) kslider-demo-range ------------------------------------------------------
def test_kslider_demo_range():
    objs = {"k": {"type": "kslider"},   # defaults 36..83
            "ok": {"type": "message", "text": "chord 60 100"},
            "bad": {"type": "message", "text": "chord 100 100"},
            "tmpl": {"type": "message", "text": "set $1"}}
    conns = [["ok", 0, "k", 0], ["bad", 0, "k", 0], ["tmpl", 0, "k", 0]]
    r = verify_spec({"objects": objs, "connections": conns})
    hits = [v["location"] for v in r["violations"] if v["rule"] == "kslider-demo-range"]
    assert hits == ["bad"]


# (n) jit-matrix-fan-in was removed 2026-10-04: two matrices into one inlet
# work in Max (John, max-behavior-tests tab 4). Guard against it returning.
def test_jit_matrix_fan_in_is_not_flagged():
    objs = {"a": {"type": "newobj", "text": "jit.noise"}, "b": {"type": "newobj", "text": "jit.noise"},
            "w": {"type": "jit.pwindow"}}
    out = verify_spec({"objects": objs, "connections": [["a", 0, "w", 0], ["b", 0, "w", 0]]},
                      resolver=FakeResolver(["jit.noise"]))
    assert "jit-matrix-fan-in" not in _rules(out)


# (r) io-comment-box-missing --------------------------------------------------
def test_io_comment_box_inside_subpatcher():
    def sub(with_box):
        objs = {"in": {"type": "inlet", "pos": [50, 40], "attrs": {"comment": "in 0: bang"}},
                "out": {"type": "outlet", "pos": [50, 200], "attrs": {"comment": "out 0: int"}},
                "c": {"type": "newobj", "text": "counter", "pos": [50, 120]}}
        if with_box:
            objs["lbl_in"] = {"type": "comment", "text": "bang in", "pos": [90, 44]}
            objs["lbl_out"] = {"type": "comment", "text": "int out", "pos": [90, 204]}
        return {"objects": objs, "connections": [["in", 0, "c", 0], ["c", 0, "out", 0]]}

    def top(with_box):
        return {"objects": {"p": {"type": "newobj", "text": "p COUNT", "patcher": sub(with_box),
                                  "attrs": {"comment": "in 0: bang | out 0: int"}}},
                "connections": []}
    assert "io-comment-box-missing" not in _rules(verify_spec(top(True)))
    r = verify_spec(top(False))
    assert [v["rule"] for v in r["violations"]].count("io-comment-box-missing") == 2
    assert "io-label-missing" not in _rules(r)


# (c) cord-crosses-unrelated-box ----------------------------------------------
def test_cord_crosses_unrelated_box():
    objs = {"src": {"type": "message", "text": "plug", "pos": [100, 40]},
            "mid": {"type": "newobj", "text": "midiformat", "pos": [100, 200]},
            "dst": {"type": "newobj", "text": "vst~", "pos": [100, 400]}}
    fires = verify_spec({"objects": objs, "connections": [["src", 0, "dst", 0]]})
    hit = [v for v in fires["violations"] if v["rule"] == "cord-crosses-unrelated-box"]
    assert hit and "mid" in hit[0]["message"]
    objs2 = dict(objs, s={"type": "newobj", "text": "s VST", "pos": [100, 80]},
                 r={"type": "newobj", "text": "r VST", "pos": [100, 360]})
    ok = verify_spec({"objects": objs2, "connections": [["src", 0, "s", 0], ["r", 0, "dst", 0]]})
    assert "cord-crosses-unrelated-box" not in _rules(ok)
    beside = {"objects": {"a": {"type": "newobj", "text": "metro 500", "pos": [100, 40]},
                          "b": {"type": "newobj", "text": "counter", "pos": [100, 200]},
                          "c": {"type": "comment", "text": "clock", "pos": [300, 120]},
                          "bg": {"type": "panel", "pos": [0, 0], "size": [600, 600]}},
              "connections": [["a", 0, "b", 0]]}
    assert "cord-crosses-unrelated-box" not in _rules(verify_spec(beside))



def test_attrui_cords_are_never_sent_to_s_r():
    # An attrui must be cabled straight to its object, so neither cord rule may
    # advise an s / r pair for it: not when it crosses other boxes, and not
    # when it is long. A message box in the same place still gets the advice.
    objs = {"target": {"type": "newobj", "text": "metro 500", "pos": [100, 900]},
            "between": {"type": "newobj", "text": "print X", "pos": [100, 400]},
            "a": {"type": "attrui", "pos": [100, 40], "size": [150, 22]},
            "m": {"type": "message", "text": "interval 250", "pos": [300, 40]}}
    conns = [["a", 0, "target", 0], ["m", 0, "target", 0]]
    r = verify_spec({"objects": objs, "connections": conns})
    about_a = [v for v in r["violations"] if v["rule"] in ("cord-crosses-unrelated-box", "cord-long")
               and "a:0" in v["message"]]
    about_m = [v for v in r["violations"] if v["rule"] in ("cord-crosses-unrelated-box", "cord-long")
               and "m:0" in v["message"]]
    assert not about_a, about_a
    assert about_m, r["violations"]


def test_a_column_feeding_one_inlet_is_not_a_crossing():
    # Five stacked messages all feeding one [s NAME] under them: each cord runs
    # past its siblings by design. A box that does NOT feed that inlet, placed
    # in the column, is still reported.
    objs = {"s": {"type": "newobj", "text": "s OUT", "pos": [100, 300]}}
    conns = []
    for k in range(5):
        objs[f"m{k}"] = {"type": "message", "text": f"go {k}", "pos": [100, 40 + 23 * k]}
        conns.append([f"m{k}", 0, "s", 0])
    r = verify_spec({"objects": objs, "connections": conns})
    assert not _hits(r, "cord-crosses-unrelated-box"), r["violations"]
    objs["stray"] = {"type": "newobj", "text": "print X", "pos": [100, 200]}
    r = verify_spec({"objects": objs, "connections": conns})
    hits = _hits(r, "cord-crosses-unrelated-box")
    assert hits and all("stray" in h["message"] for h in hits), hits


def test_a_column_header_comment_is_not_a_crossing():
    # Two groups of messages share one [s OUT], with a comment naming the
    # second group between them. The shared path runs past that header by
    # design. A comment beside the column, not in it, is still reported.
    objs = {"s": {"type": "newobj", "text": "s OUT", "pos": [100, 300]},
            "head": {"type": "comment", "text": "second group", "pos": [100, 110], "size": [200, 20]}}
    conns = []
    for k, y in enumerate([40, 63, 136, 159]):
        objs[f"m{k}"] = {"type": "message", "text": f"go {k}", "pos": [100, y]}
        conns.append([f"m{k}", 0, "s", 0])
    r = verify_spec({"objects": objs, "connections": conns})
    assert not _hits(r, "cord-crosses-unrelated-box"), r["violations"]
    objs["aside"] = {"type": "comment", "text": "a note", "pos": [90, 200], "size": [200, 20]}
    hits = _hits(verify_spec({"objects": objs, "connections": conns}), "cord-crosses-unrelated-box")
    assert hits and all("aside" in h["message"] for h in hits), hits


def test_cord_port_zero_sits_at_left_edge():
    # An attrui staircase: each box 30 px right of the one above, every cord
    # dropping from its first outlet (9.5 px in from the left edge) to the
    # target's first inlet. No cord touches the attruis below it; a centre
    # port model would put every cord through them.
    objs = {"target": {"type": "newobj", "text": "abl.device.delay~", "pos": [100, 300]}}
    conns = []
    for k in range(2):
        objs[f"a{k}"] = {"type": "attrui", "pos": [100 + 30 * k, 40 + 60 * k], "size": [150, 22]}
        conns.append([f"a{k}", 0, "target", 0])
    assert "cord-crosses-unrelated-box" not in _rules(verify_spec({"objects": objs, "connections": conns}))


def test_cord_last_port_sits_at_right_edge():
    # The last outlet of a wide box is 9.5 px in from its right edge, so a box
    # under that edge is crossed even though it is far from the box's centre.
    objs = {"src": {"type": "newobj", "text": "unjoin 2", "pos": [100, 40], "size": [400, 22], "outlets": 3},
            "under": {"type": "newobj", "text": "print X", "pos": [480, 150]},
            "dst": {"type": "newobj", "text": "print Y", "pos": [480, 300]}}
    r = verify_spec({"objects": objs, "connections": [["src", 2, "dst", 0]]})
    hit = [v for v in r["violations"] if v["rule"] == "cord-crosses-unrelated-box"]
    assert hit and "under" in hit[0]["message"], r["violations"]

# (d) feeder-below-target -----------------------------------------------------
def test_feeder_below_target():
    objs = {"m": {"type": "message", "text": "1", "pos": [100, 300]},
            "metro": {"type": "newobj", "text": "metro 500", "pos": [100, 200]},
            "n": {"type": "newobj", "text": "counter", "pos": [100, 300]}}
    assert "feeder-below-target" in _rules(verify_spec({"objects": objs, "connections": [["m", 0, "metro", 0]]}))
    objs2 = dict(objs, m={"type": "message", "text": "1", "pos": [100, 100]})
    assert "feeder-below-target" not in _rules(verify_spec({"objects": objs2, "connections": [["m", 0, "metro", 0]]}))
    assert "feeder-below-target" not in _rules(verify_spec({"objects": objs, "connections": [["n", 0, "metro", 0]]}))


# (e) fanout-order ------------------------------------------------------------
def test_fanout_order():
    objs = {"t": {"type": "newobj", "text": "t i i", "pos": [200, 40]},
            "left": {"type": "newobj", "text": "print A", "pos": [100, 120]},
            "right": {"type": "newobj", "text": "print B", "pos": [300, 120]}}
    wrong = verify_spec({"objects": objs, "connections": [["t", 1, "left", 0], ["t", 0, "right", 0]]})
    assert "fanout-order" in _rules(wrong)
    right = verify_spec({"objects": objs, "connections": [["t", 0, "left", 0], ["t", 1, "right", 0]]})
    assert "fanout-order" not in _rules(right)
    same = {"objects": {"u": {"type": "newobj", "text": "unjoin 2", "pos": [100, 40]},
                        "j": {"type": "newobj", "text": "join 2", "pos": [100, 120]}},
            "connections": [["u", 0, "j", 0], ["u", 1, "j", 1]]}
    assert "fanout-order" not in _rules(verify_spec(same))


# (f) cord-too-short ----------------------------------------------------------
def test_cord_too_short():
    def spec(gap, dx=60):   # dx: a sideways cord; dx=0 is an aligned drop (exempt)
        return {"objects": {"a": {"type": "newobj", "text": "metro 500", "pos": [100, 100]},
                            "b": {"type": "newobj", "text": "counter", "pos": [100 + dx, 100 + 22 + gap]}},
                "connections": [["a", 0, "b", 0]]}
    assert "cord-too-short" in _rules(verify_spec(spec(8)))
    assert "cord-too-short" not in _rules(verify_spec(spec(40)))
    assert "cord-too-short" not in _rules(verify_spec(spec(8, dx=0)))


# (g) button-side-tap ---------------------------------------------------------
def test_button_side_tap():
    objs = {"metro": {"type": "newobj", "text": "metro 500"}, "cnt": {"type": "newobj", "text": "counter"},
            "b": {"type": "button"}}
    tap = verify_spec({"objects": objs, "connections": [["metro", 0, "cnt", 0], ["metro", 0, "b", 0]]})
    assert "button-side-tap" in _rules(tap)
    inline = verify_spec({"objects": objs, "connections": [["metro", 0, "b", 0], ["b", 0, "cnt", 0]]})
    assert "button-side-tap" not in _rules(inline)
    objs2 = dict(objs, b={"type": "button", "presentation": [10, 10, 24, 24]})
    presented = verify_spec({"objects": objs2, "connections": [["metro", 0, "cnt", 0], ["metro", 0, "b", 0]]})
    assert "button-side-tap" not in _rules(presented)


# (j) preferred-object --------------------------------------------------------
def test_preferred_object_rows_and_chains():
    for text in ("pack 0 0", "pak 0 0", "unpack 0 0", "send FOO", "receive FOO", "send~ X",
                 "receive~ X", "adc~", "dac~", "delay~ 44100"):
        r = verify_spec({"objects": {"o": {"type": "newobj", "text": text}}, "connections": []})
        assert "preferred-object" in _rules(r), text
    assert "preferred-object" not in _rules(verify_spec({"objects": {"o": {"type": "newobj", "text": "join 2"}}, "connections": []}))
    chain = {"objects": {"mf": {"type": "newobj", "text": "midiformat"}, "mo": {"type": "newobj", "text": "midiout"},
                         "vst": {"type": "newobj", "text": "vst~"}}, "connections": [["mf", 0, "mo", 0]]}
    assert "preferred-object" in _rules(verify_spec(chain))
    chain["connections"] = [["mf", 0, "vst", 0]]
    assert "preferred-object" not in _rules(verify_spec(chain))


# (p) print-needs-name --------------------------------------------------------
def test_print_needs_name():
    assert "print-needs-name" in _rules(verify_spec({"objects": {"p": {"type": "newobj", "text": "print"}}, "connections": []}))
    assert "print-needs-name" not in _rules(verify_spec({"objects": {"p": {"type": "newobj", "text": "print HELD"}}, "connections": []}))


# (q) patching-size-override --------------------------------------------------
def test_patching_size_override():
    r = verify_spec({"objects": {"t": {"type": "toggle", "size": [60, 60]},
                                 "c": {"type": "comment", "text": "x", "size": [300, 40]},
                                 "i": {"type": "inlet", "size": [40, 40]},
                                 "a": {"type": "attrui", "size": [200, 22]},
                                 "nominal": {"type": "toggle", "size": [24, 24]}}, "connections": []})
    locs = {(v["rule"], v["location"]) for v in r["violations"]}
    assert ("patching-size-override", "t") in locs
    assert ("io-box-resized", "i") in locs
    assert not any(l in ("c", "a", "nominal") for _r, l in locs if _r in ("patching-size-override", "io-box-resized"))


# (t) control-init-on-load ----------------------------------------------------
def test_control_init_on_load():
    bare = {"objects": {"n": {"type": "number"}}, "connections": []}
    assert "control-init-on-load" in _rules(verify_spec(bare))
    fed = {"objects": {"n": {"type": "number"}, "lm": {"type": "newobj", "text": "loadmess 5"}},
           "connections": [["lm", 0, "n", 0]]}
    assert "control-init-on-load" not in _rules(verify_spec(fed))
    ap = {"objects": {"n": {"type": "number"}, "ap": {"type": "newobj", "text": "autopattr"}}, "connections": []}
    assert "control-init-on-load" not in _rules(verify_spec(ap))
    live = {"objects": {"d": {"type": "live.dial"}}, "connections": []}
    assert "control-init-on-load" not in _rules(verify_spec(live))


def _init_hits(spec):
    return [v["location"] for v in verify_spec(spec)["violations"] if v["rule"] == "control-init-on-load"]


def test_control_init_bare_toggle_not_flagged():
    assert _init_hits({"objects": {"t": {"type": "toggle"}}, "connections": []}) == []


def test_control_init_number_into_argument_inlet_not_flagged():
    spec = {"objects": {"n": {"type": "number"}, "add": {"type": "newobj", "text": "+ 12"}},
            "connections": [["n", 0, "add", 1]]}
    assert _init_hits(spec) == []
    spec = {"objects": {"n": {"type": "flonum"},
                        "mk": {"type": "newobj", "text": "makenote 100 200 @repeatmode 1"}},
            "connections": [["n", 0, "mk", 2]]}
    assert _init_hits(spec) == []


def test_control_init_still_fires_without_argument():
    bare_plus = {"objects": {"n": {"type": "number"}, "add": {"type": "newobj", "text": "+"}},
                 "connections": [["n", 0, "add", 1]]}
    assert _init_hits(bare_plus) == ["n"]
    left = {"objects": {"n": {"type": "number"}, "add": {"type": "newobj", "text": "+ 12"}},
            "connections": [["n", 0, "add", 0]]}
    assert _init_hits(left) == ["n"]   # the left inlet is not set by the argument
    attr_only = {"objects": {"n": {"type": "number"},
                             "j": {"type": "newobj", "text": "join @triggers -1"}},
                 "connections": [["n", 0, "j", 1]]}
    assert _init_hits(attr_only) == ["n"]   # @triggers -1 is not a positional arg
    mixed = {"objects": {"n": {"type": "number"},
                         "add": {"type": "newobj", "text": "+ 12"},
                         "p": {"type": "newobj", "text": "print"}},
             "connections": [["n", 0, "add", 1], ["n", 0, "p", 0]]}
    assert _init_hits(mixed) == ["n"]   # not EVERY destination holds the value


# (u) declareattribute-conventions (JS scanner) --------------------------------
def test_declareattribute_conventions_scanner():
    from claude2max_verify import jsattrs
    fixture = _FIXTURES / "declareattribute-bench.js"
    findings = jsattrs.check_script(fixture)
    rules = [x["rule"] for x in findings]
    assert rules.count("attr-label-leading-word") == 1, findings        # displaymode's label
    assert rules.count("attr-style-mismatch") == 2, findings            # displaymode onoff, keycolor rgba
    assert rules.count("script-io-unlabelled") == 1, findings           # outlet 1 has no assist
    spec = {"objects": {"v": {"type": "newobj", "text": "v8 declareattribute-bench.js", "inlets": 1,
                              "outlets": 2, "outlettype": ["", ""]},
                        "ghost": {"type": "newobj", "text": "v8 missing.js", "inlets": 1, "outlets": 1,
                                  "outlettype": [""]}}, "connections": []}
    r = verify_spec(spec, base_dir=str(_FIXTURES))
    locs = {v["location"] for v in r["violations"]
            if v["rule"].startswith("attr-") or v["rule"] == "script-io-unlabelled"}
    assert locs == {"v (declareattribute-bench.js)"}
    r0 = verify_spec(spec)          # no base_dir → scanner silent
    assert not any(v["rule"].startswith("attr-") for v in r0["violations"])


# ── runner ────────────────────────────────────────────────────────────────────

# ── whole-patch layout, folded in from c2m_layout.py (2026-09-16) ──────────────
def _hits(result, rule):
    return [v for v in result["violations"] if v["rule"] == rule]


def test_patching_overlap():
    base = {"a": {"type": "newobj", "text": "metro 500", "pos": [100, 100]},
            "b": {"type": "newobj", "text": "counter", "pos": [120, 110]}}
    assert _hits(verify_spec({"objects": base, "connections": []}), "patching-overlap")
    clear = dict(base, b={"type": "newobj", "text": "counter", "pos": [100, 200]})
    assert not _hits(verify_spec({"objects": clear, "connections": []}), "patching-overlap")
    # backdrops, hidden runtime-state boxes and the spec embed are exempt
    for extra in ({"type": "panel", "pos": [0, 0], "size": [400, 400]},
                  {"type": "fpic", "pos": [0, 0], "size": [400, 400]},
                  {"type": "comment", "text": "bubble", "pos": [110, 105], "attrs": {"hidden": 1}}):
        objs = dict(clear, x=extra)
        assert not _hits(verify_spec({"objects": objs, "connections": []}), "patching-overlap"), extra
    embed = dict(clear)
    embed["obj-spec-embed"] = {"type": "text.codebox", "pos": [100, 100], "size": [200, 200]}
    assert not _hits(verify_spec({"objects": embed, "connections": []}), "patching-overlap")
    # a transparent button over its comment is a click target, not a collision
    label = {"c": {"type": "comment", "text": "start", "pos": [100, 100]},
             "btn": {"type": "button", "pos": [100, 100], "size": [60, 22],
                     "attrs": {"bgcolor": [0, 0, 0, 0]}}}
    assert not _hits(verify_spec({"objects": label, "connections": []}), "patching-overlap")


def test_presentation_overlap_skips_fpic_backdrop():
    objs = {"pic": {"type": "fpic", "presentation": [0, 0, 400, 300]},
            "t": {"type": "toggle", "presentation": [20, 20, 24, 24]},
            "l": {"type": "comment", "text": "on", "presentation": [50, 20, 40, 22]}}
    assert not _hits(verify_spec({"objects": objs, "connections": []}), "presentation-overlap")


def test_long_cord():
    def spec(dy, src_text="metro 500", outlettype=None):
        src = {"type": "newobj", "text": src_text, "pos": [100, 40]}
        if outlettype is not None:
            src["outlettype"] = outlettype
        return {"objects": {"src": src,
                            "dst": {"type": "newobj", "text": "print X", "pos": [100, 40 + dy]}},
                "connections": [["src", 0, "dst", 0]]}
    long_hit = _hits(verify_spec(spec(700)), "cord-long")
    assert long_hit and "[s NAME]" in long_hit[0]["message"]
    assert not _hits(verify_spec(spec(300)), "cord-long")
    # a receive at the source: the fix is to move it, not to add another pair
    moved = _hits(verify_spec(spec(700, "r~ SRC")), "cord-long")
    assert moved and "already a [r~]" in moved[0]["message"]
    # a signal source gets s~ / r~ and the summing caution
    sig = _hits(verify_spec(spec(700, "*~ 0.5", ["signal"])), "cord-long")
    assert sig and "[s~ NAME]" in sig[0]["message"] and "sum" in sig[0]["message"]
    # a declared non-signal outlet on a ~ object is not treated as signal
    ctl = _hits(verify_spec(spec(700, "peakamp~ 100", ["float"])), "cord-long")
    assert ctl and "[s NAME]" in ctl[0]["message"]
    # a long cord that also crosses a box is reported once, by the crossing rule
    crossing = spec(700)
    crossing["objects"]["mid"] = {"type": "newobj", "text": "midiformat", "pos": [100, 380]}
    r = verify_spec(crossing)
    assert _hits(r, "cord-crosses-unrelated-box") and not _hits(r, "cord-long")


def test_tab_window_too_small():
    # A window of tabs opens at the root's size. Tabs of 1000 x 800 need a root
    # of at least 1000 x 826; the 700 x 400 root the Butter help files had is
    # flagged, and the fitted one is not. A root with no tabs is never checked.
    def spec(w, h):
        tab = {"type": "newobj", "text": "p one", "inlets": 0, "outlets": 0, "outlettype": [], "pos": [20, 80],
               "patcher": {"width": 1000, "height": 800, "objects": {}, "connections": [],
                           "patcher_extras": {"showontab": 1}}}
        return {"width": w, "height": h, "objects": {"t": tab}, "connections": [],
                "patcher_extras": {"showontab": 0, "showrootpatcherontab": 0}}
    hit = _hits(verify_spec(spec(700, 400)), "tab-window-too-small")
    assert hit and "1000 × 826" in hit[0]["message"], hit
    assert not _hits(verify_spec(spec(1000, 826)), "tab-window-too-small")
    assert not _hits(verify_spec({"width": 300, "height": 200, "objects": {}, "connections": []}), "tab-window-too-small")


def test_off_grid_leaves_stacked_rows_alone():
    # Six boxes on a 10 px grid, then a column of three attrui stacked 1 px
    # apart under the first: the 2nd and 3rd rows are off the grid by design.
    objs = {f"m{i}": {"type": "newobj", "text": "print", "pos": [20 + 60 * i, 20], "size": [50, 22]} for i in range(6)}
    objs["a1"] = {"type": "attrui", "pos": [20, 100], "size": [200, 22]}
    objs["a2"] = {"type": "attrui", "pos": [20, 123], "size": [200, 22]}
    objs["a3"] = {"type": "attrui", "pos": [20, 146], "size": [200, 22]}
    hits = {h["location"] for h in _hits(verify_spec({"objects": objs, "connections": []}), "off-grid")}
    assert not hits & {"a1", "a2", "a3"}, hits
    # a lone box off the grid is still reported
    objs["stray"] = {"type": "newobj", "text": "print", "pos": [403, 300], "size": [50, 22]}
    hits = {h["location"] for h in _hits(verify_spec({"objects": objs, "connections": []}), "off-grid")}
    assert "stray" in hits, hits


def _help_spec(names, header=True, size=(700, 500), control=True):
    """A help file whose tabs are `names`, in order."""
    objs = {}
    for k, n in enumerate(names):
        inner = {}
        if header and n != "?":
            inner["h"] = {"type": "v8ui", "pos": [10, 10], "size": [600, 60],
                          "attrs": {"filename": "butter_comment.js"}}
        if control and n != "?":
            inner["t"] = {"type": "toggle", "pos": [20, 100]}
        text = 'p "%s"' % n if " " in n else "p %s" % n
        objs["tab%d" % k] = {"type": "newobj", "text": text, "inlets": 0, "outlets": 0, "outlettype": [],
                             "pos": [20, 20 + 30 * k],
                             "patcher": {"width": size[0], "height": size[1], "objects": inner,
                                         "connections": [], "patcher_extras": {"showontab": 1}}}
    return {"width": size[0], "height": size[1] + 26, "objects": objs, "connections": [],
            "patcher_extras": {"showontab": 0, "showrootpatcherontab": 0}}


def test_help_file_form():
    # the template's form passes, and its tabs need no presentation view
    good = verify_spec(_help_spec(["basic", "per node", "?"]))
    assert not [r for r in _rules(good) if r.startswith("help-")], _rules(good)
    assert "presentation-required" not in _rules(good)
    assert "subpatcher-label-missing" not in _rules(good)
    # basic first, ? last
    assert _hits(verify_spec(_help_spec(["dots", "basic", "?"])), "help-tab-order")
    assert _hits(verify_spec(_help_spec(["basic", "dots"])), "help-tab-order")
    # lowercase, unnumbered names
    assert _hits(verify_spec(_help_spec(["basic", "1 overview", "?"])), "help-tab-name")
    assert _hits(verify_spec(_help_spec(["basic", "Dots", "?"])), "help-tab-name")
    # a header on every tab but ?
    assert len(_hits(verify_spec(_help_spec(["basic", "dots", "?"], header=False)), "help-tab-header")) == 2
    # larger than a laptop screen
    assert _hits(verify_spec(_help_spec(["basic", "?"], size=(1530, 830))), "help-tab-too-large")
    # tabs with no `basic` are not a help file: none of this applies, and the
    # presentation rule still does
    other = verify_spec(_help_spec(["1 Key sends", "2 Notes"], header=False))
    assert not [r for r in _rules(other) if r.startswith("help-")]
    assert "presentation-required" in _rules(other)


def test_box_off_canvas():
    # presented box past the window: one WARNING for the patch, naming the size needed
    pres = {"width": 400, "height": 300,
            "objects": {"a": {"type": "toggle", "presentation": [10, 10, 24, 24]},
                        "b": {"type": "toggle", "presentation": [10, 500, 24, 24]},
                        "c": {"type": "toggle", "presentation": [600, 10, 24, 24]}},
            "connections": []}
    hit = _hits(verify_spec(pres), "box-off-canvas")
    assert len(hit) == 1 and hit[0]["severity"] == "warning" and hit[0]["location"] == "patcher"
    assert "2 box(es)" in hit[0]["message"] and "624 × 524" in hit[0]["message"]
    # the patching view of a presentation patch may scroll: not checked
    pres["objects"]["far"] = {"type": "newobj", "text": "print", "pos": [3000, 3000]}
    assert len(_hits(verify_spec(pres), "box-off-canvas")) == 1
    # no presented boxes: the patching view opens, and a miss is STYLE
    patching = {"width": 400, "height": 300,
                "objects": {"a": {"type": "newobj", "text": "print", "pos": [500, 20]}},
                "connections": []}
    hit = _hits(verify_spec(patching), "box-off-canvas")
    assert len(hit) == 1 and hit[0]["severity"] == "style"
    # converter defaults (800 × 600) apply when the spec gives no size
    inside = {"objects": {"a": {"type": "newobj", "text": "print", "pos": [700, 500]}}, "connections": []}
    assert not _hits(verify_spec(inside), "box-off-canvas")
    # a box above or left of the origin is reported as such
    neg = {"objects": {"a": {"type": "newobj", "text": "print", "pos": [-40, 20]}}, "connections": []}
    assert "left of or above" in _hits(verify_spec(neg), "box-off-canvas")[0]["message"]


def test_off_grid():
    def spec(extra_pos, n=6, step=15):
        objs = {f"b{i}": {"type": "newobj", "text": "print", "pos": [30, 30 + i * step * 4]} for i in range(n)}
        objs["odd"] = {"type": "newobj", "text": "print", "pos": extra_pos}
        return {"objects": objs, "connections": []}
    hit = _hits(verify_spec(spec([452, 90])), "off-grid")
    assert len(hit) == 1 and hit[0]["location"] == "odd" and "(450, 90)" in hit[0]["message"]
    assert not _hits(verify_spec(spec([450, 90])), "off-grid")
    # comments are offset on purpose to compensate for text padding
    objs = spec([450, 90])["objects"]
    objs["label"] = {"type": "comment", "text": "freq", "pos": [37, 23]}
    assert not _hits(verify_spec({"objects": objs, "connections": []}), "off-grid")
    # too few boxes to establish a grid, or no grid at all: silent
    assert not _hits(verify_spec(spec([452, 90], n=3)), "off-grid")
    scattered = {"objects": {f"b{i}": {"type": "newobj", "text": "print", "pos": [31 + i * 17, 43 + i * 23]}
                             for i in range(8)}, "connections": []}
    assert not _hits(verify_spec(scattered), "off-grid")


# ── nested scopes (2026-09-16) ────────────────────────────────────────────────
# Every rule runs inside every `patcher` sub-spec, with the location prefixed by
# the box-id path. Rule: CLAUDE.md > Inside a Subpatcher Is Still Max.

def _p(name, objects, connections, **kw):
    o = {"type": "newobj", "text": f"p {name}",
         "attrs": {"comment": "no ports"},
         "patcher": {"objects": objects, "connections": connections}}
    o.update(kw)
    return o


def _nested_hidden_cord_spec():
    inner = _p("INNER", {"a": {"type": "newobj", "text": "t b"},
                         "b": {"type": "newobj", "text": "print X"}},
               [["a", 0, "b", 0, {"hidden": 1}]])
    outer = _p("OUTER", {"inner": inner}, [])
    return {"objects": {"outer": outer}, "connections": []}


def test_nested_rule_reports_with_box_path():
    r = verify_spec(_nested_hidden_cord_spec())
    locs = [v["location"] for v in r["violations"] if v["rule"] == "hidden-cord"]
    assert locs == ["outer/inner/connections[0]"], locs


def test_nested_io_labels_reported_once():
    inner = _p("INNER", {"in0": {"type": "inlet"}}, [])
    outer = _p("OUTER", {"inner": inner}, [])
    r = verify_spec({"objects": {"outer": outer}, "connections": []})
    locs = [v["location"] for v in r["violations"] if v["rule"] == "io-label-missing"]
    assert locs == ["outer/inner/in0"], locs


def test_gen_subspec_not_descended():
    gen = {"type": "newobj", "text": "gen~",
           "patcher": {"objects": {"h": {"type": "newobj", "text": "history", "hidden": 1}},
                       "connections": []}}
    r = verify_spec({"objects": {"g": gen}, "connections": []})
    assert "hidden-box" not in _rules(r)
    ctl = _p("CTL", {"h": {"type": "newobj", "text": "print X", "hidden": 1}}, [])
    r = verify_spec({"objects": {"c": ctl}, "connections": []})
    assert "hidden-box" in _rules(r)   # the same box in a Max subpatcher is reported


def test_verify_patch_file_checks_nested_scopes():
    import json, os, tempfile
    m = spec2maxpat.convert_spec(_nested_hidden_cord_spec())
    with tempfile.NamedTemporaryFile("w", suffix=".maxpat", delete=False) as f:
        json.dump(m, f)
        name = f.name
    try:
        r = spec2maxpat.verify_patch_file(name, use_resolver=False)
    finally:
        os.unlink(name)
    assert r["mode"] == "embedded-spec"
    assert r["scopes_checked"] == 3, r["scopes_checked"]
    assert "outer/inner/connections[0]" in [v["location"] for v in r["violations"]]


# ── message-unverified accepts attribute names (2026-09-16) ──────────────────

def _msg_spec(text, target="abl.device.delay~"):
    return {"objects": {"m": {"type": "message", "text": text},
                        "t": {"type": "newobj", "text": target}},
            "connections": [["m", 0, "t", 0]]}


_DELAY_RESOLVER = FakeResolver(
    ["abl.device.delay~"], attrs={"abl.device.delay~": {"mix", "time"}},
    messages={"abl.device.delay~": {"clear", "signal"}})


def test_message_that_is_an_attribute_is_not_flagged():
    r = verify_spec(_msg_spec("mix 1."), resolver=_DELAY_RESOLVER)
    assert "message-unverified" not in _rules(r)


def test_message_that_is_a_method_is_not_flagged():
    r = verify_spec(_msg_spec("clear"), resolver=_DELAY_RESOLVER)
    assert "message-unverified" not in _rules(r)


def test_message_that_is_neither_still_warns():
    r = verify_spec(_msg_spec("mixx 1."), resolver=_DELAY_RESOLVER)
    assert "message-unverified" in _rules(r)


def test_message_to_object_without_refpage_unchanged():
    r = verify_spec(_msg_spec("mixx 1.", target="nosuch.thing~"),
                    resolver=FakeResolver(["nosuch.thing~"]))
    assert "message-unverified" not in _rules(r)


def _run():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    passed = failed = 0
    for fn in fns:
        try:
            fn()
            passed += 1
            print(f"  PASS  {fn.__name__}")
        except AssertionError as e:
            failed += 1
            print(f"  FAIL  {fn.__name__}: {e}")
        except Exception as e:  # noqa: BLE001
            failed += 1
            print(f"  ERROR {fn.__name__}: {e!r}")
    print(f"\n{passed} passed, {failed} failed of {len(fns)}")
    return failed == 0


if __name__ == "__main__":
    sys.exit(0 if _run() else 1)


# ── text-box-too-narrow / presentation-font-not-monospace (2026-10-08) ──────
# From a reference patch whose labels were sized by eye: "toggle" at 60 px
# wrapped as "toggl / e" in presentation, and nothing flagged it.

def _spec_hits(spec, rule):
    return [v["location"] for v in verify_spec(spec)["violations"] if v["rule"] == rule]


def test_text_box_too_narrow_presentation():
    spec = {"objects": {"l": {"type": "comment", "text": "toggle", "pos": [30, 30],
                              "presentation": [60, 30, 60, 22]}}, "connections": []}
    assert _spec_hits(spec, "text-box-too-narrow") == ["l"]          # needs 70 px
    spec["objects"]["l"]["presentation"] = [60, 30, 70, 22]
    assert _spec_hits(spec, "text-box-too-narrow") == []


def test_text_box_too_narrow_patching_and_message():
    spec = {"objects": {"m": {"type": "message", "text": "0, 1 1000", "pos": [30, 30],
                              "size": [80, 22]}}, "connections": []}
    assert _spec_hits(spec, "text-box-too-narrow") == ["m"]          # needs 100 px


def test_text_box_planned_wrap_not_flagged():
    tall = {"objects": {"l": {"type": "comment", "text": "a long note that wraps",
                              "pos": [30, 30], "size": [100, 40]}}, "connections": []}
    assert _spec_hits(tall, "text-box-too-narrow") == []
    unsized = {"objects": {"l": {"type": "comment", "text": "toggle", "pos": [30, 30]}},
               "connections": []}
    assert _spec_hits(unsized, "text-box-too-narrow") == []          # converter sizes it


def test_presentation_font_not_monospace():
    spec = {"objects": {"l": {"type": "comment", "text": "toggle", "pos": [30, 30],
                              "presentation": [60, 30, 70, 22]}}, "connections": []}
    assert _spec_hits(spec, "presentation-font-not-monospace") == ["l"]
    spec["patcher_extras"] = {"default_fontname": "Menlo"}
    assert _spec_hits(spec, "presentation-font-not-monospace") == []
    spec["objects"]["l"]["attrs"] = {"fontname": "Arial"}       # a box can override back
    assert _spec_hits(spec, "presentation-font-not-monospace") == ["l"]
    spec["objects"]["l"]["attrs"] = {"fontname": "Monaco"}
    assert _spec_hits(spec, "presentation-font-not-monospace") == []


def test_unpresented_text_needs_no_monospace():
    spec = {"objects": {"l": {"type": "comment", "text": "note", "pos": [30, 30]}},
            "connections": []}
    assert _spec_hits(spec, "presentation-font-not-monospace") == []


def test_number_box_default_width_is_a_warning():
    spec = {"objects": {"n": {"type": "flonum", "pos": [30, 30]}}, "connections": []}
    sev = [v["severity"] for v in verify_spec(spec)["violations"] if v["rule"] == "number-box-default-width"]
    assert sev == ["warning"]
