"""tools/attrui_layout.py: cords from a column of controls into one inlet.

A column whose line is directly over the inlet runs its cords straight down,
and a row beside it joins that line with no bend at the bottom. A column off
to the side keeps the bend that brings its line across to the inlet.
(John, 2026-10-03: "omit the lower bend — just route them to join the
vertical stack of cords".)
"""
import json, subprocess, sys, tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "tools" / "attrui_layout.py"


def box(i, cls, x, y, w=60, h=22, text=""):
    return {"box": {"id": i, "maxclass": cls, "text": text, "numinlets": 2, "numoutlets": 1,
                    "patching_rect": [x, y, w, h]}}


def line(a, b):
    return {"patchline": {"source": [a, 0], "destination": [b, 0]}}


def run(column_x):
    """Three message boxes stacked at column_x, a fourth beside the first, all
    into one object at x 20. Returns {source id: midpoints} after the tool."""
    boxes = [box("m1", "message", column_x, 20, text="a"), box("m2", "message", column_x, 43, text="b"),
             box("m3", "message", column_x, 66, text="c"), box("r1", "message", column_x + 70, 20, text="d"),
             box("dest", "newobj", 20, 200, 200, 22, "print")]
    P = {"patcher": {"boxes": boxes, "lines": [line(s, "dest") for s in ("m1", "m2", "m3", "r1")]}}
    with tempfile.NamedTemporaryFile("w", suffix=".maxpat", delete=False) as f:
        json.dump(P, f)
    subprocess.run([sys.executable, str(TOOL), "--messages", f.name], check=True, capture_output=True)
    out = json.load(open(f.name))["patcher"]["lines"]
    return {l["patchline"]["source"][0]: l["patchline"].get("midpoints") for l in out}


def test_column_over_the_inlet_runs_straight():
    m = run(20)
    assert m["m1"] == [] and m["m2"] == [] and m["m3"] == [], m
    # the row's cord goes along the gap under it to the column's line, then
    # straight down: its last point is on the inlet's x, at the gap's height
    # (box x 20 + the 9.5 px port inset Max 9's saved cords show)
    assert len(m["r1"]) == 4 and m["r1"][2] == 29.5, m["r1"]


def test_column_beside_the_inlet_keeps_its_bend():
    m = run(320)
    assert all(len(m[k]) == 4 for k in ("m1", "m2", "m3")), m
    assert len(m["r1"]) == 8, m["r1"]


def test_a_heading_between_rows_is_set_in_clear_of_the_line():
    boxes = [box("m1", "message", 20, 20, text="a"), box("h", "comment", 20, 50, 200, 20, "heading"),
             box("m2", "message", 20, 76, text="b"), box("dest", "newobj", 20, 200, 200, 22, "print")]
    P = {"patcher": {"boxes": boxes, "lines": [line(s, "dest") for s in ("m1", "m2")]}}
    with tempfile.NamedTemporaryFile("w", suffix=".maxpat", delete=False) as f:
        json.dump(P, f)
    subprocess.run([sys.executable, str(TOOL), "--messages", f.name], check=True, capture_output=True)
    out = {b["box"]["id"]: b["box"]["patching_rect"] for b in json.load(open(f.name))["patcher"]["boxes"]}
    assert out["h"][0] >= 20 + 12, out["h"]


def test_a_label_beside_a_row_moves_with_it():
    boxes = [box("m1", "message", 20, 20, text="a"), box("m2", "message", 90, 20, text="b"),
             box("l", "comment", 160, 20, 100, 20, "label"),
             box("m3", "message", 20, 80, text="c"), box("l3", "comment", 90, 80, 100, 20, "label 3"),
             box("dest", "newobj", 20, 300, 200, 22, "print")]
    P = {"patcher": {"boxes": boxes, "lines": [line(s, "dest") for s in ("m1", "m2", "m3")]}}
    with tempfile.NamedTemporaryFile("w", suffix=".maxpat", delete=False) as f:
        json.dump(P, f)
    subprocess.run([sys.executable, str(TOOL), "--messages", f.name], check=True, capture_output=True)
    out = {b["box"]["id"]: b["box"]["patching_rect"] for b in json.load(open(f.name))["patcher"]["boxes"]}
    assert out["m3"][1] != 80, "the column was not restacked"
    assert out["l3"][1] == out["m3"][1], (out["l3"], out["m3"])
    assert out["l"][1] == out["m1"][1], (out["l"], out["m1"])


def test_a_right_justified_label_left_of_a_row_moves_with_it():
    # help-file rule 21: labels on a jagged stack sit on its left, right-justified
    left = box("l3", "comment", 20, 80, 100, 20, "label 3"); left["box"]["textjustification"] = 2
    plain = box("p", "comment", 20, 120, 100, 20, "not a label")   # left-justified: stays
    boxes = [box("m1", "message", 128, 20, text="a"), box("m3", "message", 128, 80, text="c"), left,
             box("m4", "message", 128, 120, text="d"), plain,
             box("dest", "newobj", 20, 300, 200, 22, "print")]
    P = {"patcher": {"boxes": boxes, "lines": [line(s, "dest") for s in ("m1", "m3", "m4")]}}
    with tempfile.NamedTemporaryFile("w", suffix=".maxpat", delete=False) as f:
        json.dump(P, f)
    subprocess.run([sys.executable, str(TOOL), "--messages", f.name], check=True, capture_output=True)
    out = {b["box"]["id"]: b["box"]["patching_rect"] for b in json.load(open(f.name))["patcher"]["boxes"]}
    assert out["m3"][1] != 80, "the column was not restacked"
    assert out["l3"][1] == out["m3"][1], (out["l3"], out["m3"])
    assert out["p"][1] == 120, out["p"]


def _lay_out(P):
    with tempfile.NamedTemporaryFile("w", suffix=".maxpat", delete=False) as f:
        json.dump(P, f)
    subprocess.run([sys.executable, str(TOOL), "--messages", f.name], check=True, capture_output=True)
    return json.load(open(f.name))


def test_a_rerun_restacks_a_column_whose_heading_it_set_in():
    # The first run sets the heading in by HEAD_INDENT. A box at the top then
    # shrinks (a message widened to fewer lines). The second run must still
    # count the indented heading as the column's and restack, not refuse.
    boxes = [box("m0", "message", 20, 20, 60, 37, "a"), box("m1", "message", 20, 70, text="b"),
             box("h", "comment", 20, 100, 200, 20, "heading"),
             box("m2", "message", 20, 126, text="c"), box("dest", "newobj", 20, 300, 200, 22, "print")]
    P = _lay_out({"patcher": {"boxes": boxes, "lines": [line(s, "dest") for s in ("m0", "m1", "m2")]}})
    out = {b["box"]["id"]: b["box"]["patching_rect"] for b in P["patcher"]["boxes"]}
    assert out["h"][0] > 20, out["h"]                      # set in by the first run
    before = {k: out[k][1] for k in ("m1", "h", "m2")}
    out["m0"][3] = 22                                       # m0 is now one line
    P = _lay_out(P)
    out = {b["box"]["id"]: b["box"]["patching_rect"] for b in P["patcher"]["boxes"]}
    for k in ("m1", "h", "m2"):
        assert out[k][1] < before[k], (k, out[k], before[k])


def test_a_long_one_line_message_gets_the_text_gap():
    # A sentence-long message is its own item to read, like a multi-line one.
    boxes = [box("m1", "message", 20, 20, 400, 22, "set a long sentence"),
             box("m2", "message", 20, 43, 400, 22, "set another long sentence"),
             box("s1", "message", 20, 100, 40, 22, "a"), box("s2", "message", 20, 123, 40, 22, "b"),
             box("dest", "newobj", 20, 300, 200, 22, "print")]
    P = _lay_out({"patcher": {"boxes": boxes, "lines": [line(s, "dest") for s in ("m1", "m2", "s1", "s2")]}})
    out = {b["box"]["id"]: b["box"]["patching_rect"] for b in P["patcher"]["boxes"]}
    assert out["m2"][1] - (out["m1"][1] + 22) == 8, (out["m1"], out["m2"])
    assert out["s2"][1] - (out["s1"][1] + 22) == 1, (out["s1"], out["s2"])


def run_into_inlet(column_x, inlet, dest_w=160, n_inlets=2):
    """Two message boxes stacked at column_x, both into one inlet of a box at
    x 20, dest_w wide. Returns the midpoints of the first message's cord."""
    boxes = [box("m1", "message", column_x, 20, text="a"), box("m2", "message", column_x, 43, text="b"),
             {"box": {"id": "dest", "maxclass": "newobj", "text": "butter.pcm~", "numinlets": n_inlets, "numoutlets": 1,
                      "patching_rect": [20, 200, dest_w, 22]}}]
    lines = [{"patchline": {"source": [s, 0], "destination": ["dest", inlet]}} for s in ("m1", "m2")]
    P = {"patcher": {"boxes": boxes, "lines": lines}}
    with tempfile.NamedTemporaryFile("w", suffix=".maxpat", delete=False) as f:
        json.dump(P, f)
    subprocess.run([sys.executable, str(TOOL), "--messages", f.name], check=True, capture_output=True)
    out = json.load(open(f.name))["patcher"]["lines"]
    return {l["patchline"]["source"][0]: l["patchline"].get("midpoints") for l in out}


def test_a_column_into_a_right_inlet_runs_to_that_inlet():
    # a 160 px box has its second port 9.5 px in from its right end: x 20 + 160 - 9.5 = 170.5,
    # not over the first port at 29.5 (found 2026-10-16 on the butter.pcm~ help file)
    m = run_into_inlet(320, 1)
    assert m["m1"][2] == 170.5 and m["m2"][2] == 170.5, m
    assert m["m1"][3] == m["m1"][1] == m["m2"][1], m


def test_a_column_over_a_right_inlet_runs_straight():
    m = run_into_inlet(161, 1)
    assert m["m1"] == [] and m["m2"] == [], m


def test_a_middle_inlet_is_found_by_its_spacing():
    # three inlets on a 200 px box: ports at 9.5, 100, 190.5
    m = run_into_inlet(320, 1, dest_w=200, n_inlets=3)
    assert m["m1"][2] == 20 + 100, m
