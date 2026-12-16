"""Virtual FAT for the control logic. Run: python -m pytest -v"""
from datetime import date

import pytest

from line_sim.model import (MDState, MetalDetectorReject, ProductRecipe, StabilityFilter,
                            WeighMode, WeighResult, classify, gs1_128_label, gs1_check_digit,
                            make_gtin14)

CATCH = ProductRecipe("1001", "Striploin", "0062000012345", WeighMode.CATCH, 850, min_g=18_000, max_g=32_000)
FIXED = ProductRecipe("2001", "Ground 1kg", "0062000067890", WeighMode.FIXED, 25, nominal_g=1000, tolerance_g=15)


# --- FAT-01..04 checkweigher ------------------------------------------------
@pytest.mark.parametrize("net,expected", [
    (17_999, WeighResult.UNDER), (18_000, WeighResult.ACCEPT),
    (32_000, WeighResult.ACCEPT), (32_001, WeighResult.OVER)])
def test_catch_weight_limits(net, expected):
    assert classify(net, True, CATCH) == expected


@pytest.mark.parametrize("net,expected", [(984, WeighResult.UNDER), (985, WeighResult.ACCEPT), (1100, WeighResult.ACCEPT)])
def test_fixed_weight_tolerance(net, expected):
    assert classify(net, True, FIXED) == expected


def test_unstable_reading_is_never_accepted():
    assert classify(25_000, False, CATCH) == WeighResult.UNSTABLE


def test_stability_filter():
    f = StabilityFilter(band_g=20, samples=5)
    assert not any(f.update(w) for w in [1000, 1050, 990, 1010])
    assert [f.update(w) for w in [1005, 1004, 1006, 1003, 1005]][-1]


# --- FAT-05..08 metal detector ---------------------------------------------
def run_md(md, steps, detect_at=(), confirm_at=(), healthy=True):
    fired = []
    for i in range(steps):
        if md.step(1, i in detect_at, i in confirm_at, healthy):
            fired.append(i)
    return fired


def test_reject_fires_at_tracked_distance():
    md = MetalDetectorReject(distance_pulses=10, confirm_window_pulses=5)
    fired = run_md(md, 30, detect_at={2}, confirm_at={13})
    assert fired == [12] and md.state == MDState.RUN and md.rejects_confirmed == 1


def test_missing_confirmation_stops_line():
    md = MetalDetectorReject(distance_pulses=10, confirm_window_pulses=5)
    run_md(md, 30, detect_at={2})
    assert md.state == MDState.FAULT and "not confirmed" in md.fault_text


def test_two_contaminated_packs_both_rejected():
    md = MetalDetectorReject(distance_pulses=10, confirm_window_pulses=5)
    fired = run_md(md, 40, detect_at={2, 5}, confirm_at={13, 16})
    assert fired == [12, 15] and md.state == MDState.RUN


def test_lost_healthy_signal_is_fail_safe():
    md = MetalDetectorReject()
    run_md(md, 3, healthy=False)
    assert md.state == MDState.FAULT


# --- FAT-09..10 traceability label ------------------------------------------
def test_gs1_check_digit_known_value():
    # GS1 example: 629104150021 -> check digit 3
    assert gs1_check_digit("629104150021") == 3
    assert make_gtin14("0062000012345")[-1] == str(gs1_check_digit("0062000012345"))


def test_gs1_label_weight_encoding():
    lab = gs1_128_label("0062000012345", 27_354, date(2026, 12, 15), "000125")
    assert "(3102)002735" in lab["hri"] and "(13)261215" in lab["hri"] and lab["hri"].endswith("(21)000125")
