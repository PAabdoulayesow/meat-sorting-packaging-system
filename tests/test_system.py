"""System-level FAT: vision, sortation, hydraulic dumper, blending, GS1, traceability."""
import sqlite3

import pytest

from plant_sim import gs1
from plant_sim.blend import blended_cl, pearson_square
from plant_sim.dumper import ComboDumper, DumperInputs
from plant_sim.plant import run
from plant_sim.sortation import END_LANE, Sorter
from plant_sim.trace import backward, forward
from vision import grading, label_check
from vision.synth import box_top_image, ribeye_image


# ---------------- vision: cut grading (FAB-VIS-01) ----------------
@pytest.mark.parametrize("marb,grade", [(0.01, "A"), (0.03, "AA"), (0.06, "AAA"), (0.12, "Prime")])
def test_grading_marbling_classes(marb, grade):
    for seed in range(3):
        r = grading.measure(ribeye_image(marb, rea_cm2=80, seed=seed))
        assert r.ok and r.grade == grade


def test_grading_area_accuracy_within_3pct():
    for area in (70, 85, 100):
        r = grading.measure(ribeye_image(0.05, rea_cm2=area, seed=area))
        assert abs(r.rea_cm2 - area) / area < 0.03


def test_grading_empty_image_is_not_graded():
    import numpy as np
    assert not grading.measure(np.zeros((480, 640, 3), np.uint8)).ok


# ---------------- vision: label verification (PK1-VIS-01) ----------------
@pytest.mark.parametrize("kw,code", [({}, 0), ({"label": False}, 1), ({"angle_deg": 12}, 2),
                                     ({"offset_px": 150}, 3), ({"barcode": False}, 4), ({"angle_deg": 3}, 0)])
def test_label_check_codes(kw, code):
    assert label_check.inspect(box_top_image(**kw)).code == code


# ---------------- sortation (SRT) ----------------
def run_box(s, box, product, confirm=True):
    s.scan(box, product)
    for _ in range(400):
        fired = s.step(25.0)
        if fired and confirm:
            s.step(0.0, {ln: True for ln in fired})
        if box in s.sorted or s.alarms or "NOREAD" in s.sorted:
            break


def test_box_goes_to_its_lane():
    s = Sorter({"RIBEYE": 1, "BRISKET": 4})
    run_box(s, "B1", "RIBEYE"); run_box(s, "B2", "BRISKET")
    assert s.sorted == {"B1": 1, "B2": 4}


def test_noread_and_unknown_product_go_to_end_lane():
    s1, s2 = Sorter({"RIBEYE": 1}), Sorter({"RIBEYE": 1})
    run_box(s1, None, "RIBEYE"); run_box(s2, "B9", "UNKNOWN")
    assert s1.sorted == {"NOREAD": END_LANE} and s2.sorted == {"B9": END_LANE}


def test_missing_lane_confirmation_raises_missort():
    s = Sorter({"RIBEYE": 2})
    run_box(s, "B1", "RIBEYE", confirm=False)
    assert s.alarms and "MISSORT" in s.alarms[0]


# ---------------- hydraulic combo dumper (TRM-DMP-01) ----------------
def cycle(d, **override):
    i = DumperInputs(start=True)
    for k, v in override.items():
        setattr(i, k, v)
    return d, i


def test_dumper_full_cycle():
    d = ComboDumper()
    i = DumperInputs(start=True)
    d.scan(i); assert d.step == 1
    i.start, i.clamp_bar = False, 110; d.scan(i); assert d.step == 2
    i.ls_down, i.ls_up = False, True; d.scan(i); assert d.step == 3
    for _ in range(31): d.scan(i)
    assert d.step == 4
    i.ls_up, i.ls_down = False, True; d.scan(i); assert d.step == 5
    i.clamp_bar = 0; d.scan(i); assert d.step == 0


def test_dumper_will_not_start_with_guard_open_or_no_bin():
    for bad in ({"guard_closed": False}, {"bin_present": False}, {"system_bar": 50}):
        d, i = cycle(ComboDumper(), **bad)
        d.scan(i)
        assert d.step == 0


def test_guard_opened_during_lift_stops_and_holds():
    d = ComboDumper(); i = DumperInputs(start=True)
    d.scan(i); i.clamp_bar = 110; d.scan(i); assert d.step == 2
    i.guard_closed = False
    o = d.scan(i)
    assert d.step == 9 and not (o.lift_up or o.lift_down) and "guard" in d.fault


def test_clamp_pressure_loss_while_raised_stops():
    d = ComboDumper(); i = DumperInputs(start=True)
    d.scan(i); i.clamp_bar = 110; d.scan(i)
    i.clamp_bar = 40; d.scan(i)
    assert d.step == 9 and "clamp" in d.fault


# ---------------- blending, GS1 ----------------
def test_pearson_square_reaches_target():
    fat, lean = pearson_square(50, 90, 81, 1000)
    assert (fat, lean) == (225.0, 775.0) and blended_cl([(fat, 50), (lean, 90)]) == 81.0


def test_sscc_and_gtin_check_digits():
    sscc = gs1.sscc18(1)
    assert len(sscc) == 18 and int(sscc[-1]) == gs1.check_digit(sscc[:-1])
    assert gs1.check_digit("629104150021") == 3


# ---------------- end-to-end traceability ----------------
@pytest.fixture(scope="module")
def db(tmp_path_factory):
    path = tmp_path_factory.mktemp("mes") / "plant.db"
    run(12, path)
    return sqlite3.connect(path)


def test_every_shipped_box_is_on_a_pallet_and_traceable(db):
    orphans = db.execute("SELECT COUNT(*) FROM box WHERE md_result='PASS' AND pallet IS NULL").fetchone()[0]
    assert orphans == 0
    serial = db.execute("SELECT serial FROM box WHERE md_result='PASS' LIMIT 1").fetchone()[0]
    assert backward(db, serial)["carcasses"]


def test_metal_rejected_boxes_never_shipped(db):
    assert db.execute("SELECT COUNT(*) FROM box WHERE md_result='REJECT' AND pallet IS NOT NULL").fetchone()[0] == 0


def test_forward_trace_finds_customers(db):
    cid = db.execute("SELECT carcass_id FROM carcass_in LIMIT 1").fetchone()[0]
    f = forward(db, cid)
    assert f["boxes"] > 0 and f["customers"]
