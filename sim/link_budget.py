"""Energy SNR of Whisper mode for a person and a small drone.

Radar equation with the assumptions in sim/whisper_params.py:
25 mW peak EIRP, 6 dBi receive antennas, 8 dB noise figure, 3 receive
channels combined, 5 % duty, 0.1 s CPI, 6 dB total losses.

Run:  python -m sim.link_budget
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from . import whisper_params as P


def received_power_w(r_m, rcs_m2):
    """Peak echo power at one receive antenna."""
    gr = 10 ** (P.RX_GAIN_DBI / 10)
    return P.EIRP_W * gr * P.LAMBDA ** 2 * rcs_m2 / ((4 * np.pi) ** 3 * np.asarray(r_m, float) ** 4)


def energy_snr_db(r_m, rcs_m2):
    """SNR after coherent integration over one CPI, combined over N_RX channels."""
    energy = received_power_w(r_m, rcs_m2) * P.CPI * P.DUTY
    n0 = P.K_BOLTZMANN * P.T0 * 10 ** (P.NOISE_FIGURE_DB / 10)
    return 10 * np.log10(energy / n0) + 10 * np.log10(P.N_RX) - P.LOSSES_DB


def detection_range_m(rcs_m2, threshold_db=P.DETECTION_SNR_DB):
    """Range where the energy SNR falls to the threshold (40 dB per decade)."""
    snr_1m = energy_snr_db(1.0, rcs_m2)
    return 10 ** ((snr_1m - threshold_db) / 40)


TARGETS = {"person (1 m^2)": 1.0, "small drone (0.01 m^2)": 0.01}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--no-plot", action="store_true")
    args = ap.parse_args(argv)
    print(f"{'target':24s} {'range':>6s} {'echo':>9s} {'energy SNR':>11s}")
    for name, rcs in TARGETS.items():
        for r in (10, 30, 100):
            pr = 10 * np.log10(received_power_w(r, rcs) * 1e3)
            print(f"{name:24s} {r:5d}m {pr:7.1f}dBm {energy_snr_db(r, rcs):9.1f}dB")
        print(f"{'':24s} detection range at {P.DETECTION_SNR_DB:.0f} dB: "
              f"{detection_range_m(rcs):.0f} m (free space)")
    if args.no_plot:
        return
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    r = np.logspace(0.3, 2.5, 200)
    fig, ax = plt.subplots(figsize=(5.2, 3.4), constrained_layout=True)
    for name, rcs in TARGETS.items():
        ax.semilogx(r, energy_snr_db(r, rcs), label=name)
    ax.axhline(P.DETECTION_SNR_DB, color="k", ls="--", lw=0.8, label=f"{P.DETECTION_SNR_DB:.0f} dB threshold")
    ax.set_xlabel("Range (m)")
    ax.set_ylabel("Energy SNR (dB)")
    ax.set_title("Whisper link budget, 25 mW EIRP, 0.1 s CPI")
    ax.grid(alpha=0.3, which="both")
    ax.legend(fontsize=8)
    out = Path(__file__).resolve().parents[1] / "docs" / "figures" / "sim-link-budget.png"
    fig.savefig(out, dpi=160)
    print(f"saved {out}")


if __name__ == "__main__":
    main()
