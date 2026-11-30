"""Checks that the simulations still give the numbers quoted in the proposal."""

import numpy as np
import pytest

from sim import whisper_params as P
from sim import link_budget as lb
from sim import fsk_ranging as fsk
from sim import array_ambiguity as aa


def test_wavelength_and_spacing():
    assert P.LAMBDA * 100 == pytest.approx(12.30, abs=0.01)
    assert 0.6 * P.LAMBDA * 100 == pytest.approx(7.4, abs=0.05)          # A-B, A-C
    d = np.hypot(3, 3) * P.LAMBDA * 100
    assert d == pytest.approx(52.2, abs=0.2)                             # D-A


def test_pulse_schedule():
    assert P.PULSES_PER_FRAME == 12
    assert P.FRAME_RATE == pytest.approx(1000.0)
    assert P.PULSE_WIDTH * 1e6 == pytest.approx(4.17, abs=0.01)
    v_unamb = P.FRAME_RATE / 2 * P.LAMBDA / 2
    assert v_unamb == pytest.approx(30.8, abs=0.1)


def test_tones_inside_band_and_spacing():
    f1, f2, f3 = P.TONES_HZ
    assert f2 - f1 == pytest.approx(2e6)
    assert f3 - f1 == pytest.approx(26e6)
    for f in P.TONES_HZ:
        assert P.BAND_HZ[0] < f < P.BAND_HZ[1]


def test_link_budget_matches_proposal():
    assert lb.energy_snr_db(10, 1.0) == pytest.approx(71, abs=1)
    assert lb.energy_snr_db(30, 1.0) == pytest.approx(51, abs=1)
    assert lb.energy_snr_db(30, 0.01) == pytest.approx(31, abs=1)
    assert lb.detection_range_m(0.01) == pytest.approx(85, abs=5)


def test_fsk_precision_matches_theory():
    err = fsk.run(30, trials=200)
    f = P.TONES_HZ
    assert err[:, 0].std() == pytest.approx(fsk.sigma_r_theory(f[1] - f[0], 30), rel=0.2)
    assert err[:, 1].std() == pytest.approx(fsk.sigma_r_theory(f[2] - f[0], 30), rel=0.2)
    assert abs(np.median(err[:, 1])) < 0.01


def test_pulse_time_correction_removes_bias():
    biased = fsk.run(40, trials=50, v=15.0, use_true_times=False)
    fixed = fsk.run(40, trials=50, v=15.0, use_true_times=True)
    assert abs(np.median(biased[:, 0])) > 1.0
    assert abs(np.median(fixed[:, 0])) < 0.05


def test_regular_4_lambda_layout_is_ambiguous():
    r = aa.monte_carlo(P.LAYOUT_2X2_4L, 30, trials=60, step=0.008)
    assert r.gross_rate > 0.8


def test_l_shape_layout_is_unambiguous():
    r = aa.monte_carlo(P.LAYOUT_L_SHAPE, 30, trials=60, step=0.008)
    assert r.gross_rate < 0.05
