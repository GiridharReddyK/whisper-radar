"""Angle ambiguity of four-antenna layouts at 2.437 GHz.

Compares the rejected regular 2x2 layout at 4 lambda spacing with the
L-shaped layout used by Whisper. For one far-field emitter at a random
direction inside the field of view, a maximum-likelihood (beamscan) search
over direction cosines (u, v) estimates the angle. A "gross error" is an
estimate more than 0.05 (in u or v) from the truth, i.e. a wrong lobe.

Run:  python -m sim.array_ambiguity            (full run, saves a figure)
      python -m sim.array_ambiguity --quick    (fewer trials)
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from . import whisper_params as P

U_MAX = np.sin(np.radians(P.FOV_AZ_DEG))
V_MAX = np.sin(np.radians(P.FOV_EL_DEG))


@dataclass
class AngleResult:
    snr_db: float
    gross_rate: float
    rms_az_deg: float
    rms_el_deg: float


def search_grid(step: float = 0.004):
    """Direction-cosine grid covering the field of view."""
    u = np.arange(-U_MAX, U_MAX + 1e-12, step)
    v = np.arange(-V_MAX, V_MAX + 1e-12, step)
    uu, vv = np.meshgrid(u, v)
    return uu.ravel(), vv.ravel()


def steering(pos_wl: np.ndarray, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Array response, shape (n_elements, n_directions). Positions in wavelengths."""
    pos = np.asarray(pos_wl, float)
    return np.exp(1j * 2 * np.pi * (np.outer(pos[:, 0], u) + np.outer(pos[:, 1], v)))


def monte_carlo(layout, snr_db: float, trials: int = 400, step: float = 0.004,
                seed: int = 1) -> AngleResult:
    """Gross-error rate and RMS angle error for one emitter at per-element SNR."""
    rng = np.random.default_rng(seed)
    pos = np.asarray(layout, float)
    gu, gv = search_grid(step)
    a_grid = steering(pos, gu, gv)
    noise_amp = 10 ** (-snr_db / 20)
    gross, err_az, err_el = 0, [], []
    for _ in range(trials):
        u0 = rng.uniform(-0.9 * U_MAX, 0.9 * U_MAX)
        v0 = rng.uniform(-0.9 * V_MAX, 0.9 * V_MAX)
        x = steering(pos, np.array([u0]), np.array([v0]))[:, 0]
        x = x + noise_amp * (rng.standard_normal(len(pos))
                             + 1j * rng.standard_normal(len(pos))) / np.sqrt(2)
        k = np.argmax(np.abs(a_grid.conj().T @ x))
        du, dv = gu[k] - u0, gv[k] - v0
        if np.hypot(du, dv) > 0.05:
            gross += 1
        else:
            err_az.append(np.degrees(np.arcsin(np.clip(u0 + du, -1, 1)) - np.arcsin(u0)))
            err_el.append(np.degrees(np.arcsin(np.clip(v0 + dv, -1, 1)) - np.arcsin(v0)))
    rms = lambda e: float(np.sqrt(np.mean(np.square(e)))) if e else float("nan")
    return AngleResult(snr_db, gross / trials, rms(err_az), rms(err_el))


def array_factor_map(layout, n: int = 401):
    """|array factor| over the visible (u, v) region for a broadside beam."""
    u = np.linspace(-1, 1, n)
    uu, vv = np.meshgrid(u, u)
    af = np.abs(steering(np.asarray(layout), uu.ravel(), vv.ravel()).sum(0)) / len(layout)
    af = af.reshape(uu.shape)
    af[uu ** 2 + vv ** 2 > 1] = np.nan
    return u, af


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--quick", action="store_true", help="100 trials, coarser grid")
    ap.add_argument("--no-plot", action="store_true")
    args = ap.parse_args(argv)
    trials, step = (100, 0.008) if args.quick else (400, 0.004)

    layouts = {"2x2 at 4 lambda (rejected)": P.LAYOUT_2X2_4L,
               "L-shape (Whisper)": P.LAYOUT_L_SHAPE}
    snrs = (10, 15, 20, 25, 30)
    results = {}
    print(f"lambda = {P.LAMBDA * 100:.2f} cm; FOV +/-{P.FOV_AZ_DEG:.0f} az, "
          f"+/-{P.FOV_EL_DEG:.0f} el; {trials} trials per point\n")
    print(f"{'layout':28s} {'SNR dB':>6s} {'gross':>7s} {'rms az':>8s} {'rms el':>8s}")
    for name, lay in layouts.items():
        results[name] = [monte_carlo(lay, s, trials, step) for s in snrs]
        for r in results[name]:
            print(f"{name:28s} {r.snr_db:6.0f} {r.gross_rate:7.2f} "
                  f"{r.rms_az_deg:7.2f}° {r.rms_el_deg:7.2f}°")
    if args.no_plot:
        return results

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(1, 3, figsize=(11, 3.4), constrained_layout=True)
    for name, res in results.items():
        ax[0].plot(snrs, [100 * r.gross_rate for r in res], "o-", label=name)
    ax[0].set_xlabel("SNR per antenna (dB)")
    ax[0].set_ylabel("Wrong-lobe estimates (%)")
    ax[0].set_title("Angle ambiguity, one emitter")
    ax[0].grid(alpha=0.3)
    ax[0].legend(fontsize=8)
    for i, (name, lay) in enumerate(layouts.items(), start=1):
        u, af = array_factor_map(lay)
        im = ax[i].imshow(20 * np.log10(af + 1e-6), extent=(-1, 1, -1, 1), origin="lower",
                          vmin=-20, vmax=0, cmap="viridis")
        ax[i].set_title(f"Array factor, {name}", fontsize=9)
        ax[i].set_xlabel("u (azimuth)")
        ax[i].set_ylabel("v (elevation)")
    fig.colorbar(im, ax=ax[1:], label="dB", shrink=0.85)
    out = Path(__file__).resolve().parents[1] / "docs" / "figures" / "sim-array-ambiguity.png"
    fig.savefig(out, dpi=160)
    print(f"\nsaved {out}")
    return results


if __name__ == "__main__":
    main()
