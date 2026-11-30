"""Range from tone phase (FSK ranging) with the Whisper pulse schedule.

A moving point target is observed on three tones (f1, f1 + 2 MHz,
f1 + 26 MHz) sent in different pulses of each 1 kHz frame. For each tone
the Doppler frequency is estimated (zero-padded FFT), and the phase is
evaluated at a common reference time (the centre of the CPI) using the true
pulse times. The estimate is therefore the range at the CPI centre. The
close pair gives a coarse range that unwraps the fine (wide) pair.

The script compares the measured range spread with
    sigma_R = c / (4 pi delta_f sqrt(SNR)),  SNR = post-integration SNR per tone,
and shows the bias that appears if the pulse-time offsets between tones are
ignored.

Run:  python -m sim.fsk_ranging            (saves a figure)
      python -m sim.fsk_ranging --quick
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from . import whisper_params as P


def pulse_times(n_frames: int):
    """Times of the D-state pulses for each tone. The frame is 4 TX states x 3 tones;
    D transmits in slots 9, 10, 11 (tones 0, 1, 2)."""
    t_pri = 1 / P.PRF
    frame = np.arange(n_frames) / P.FRAME_RATE
    slots = (9, 10, 11)
    return [frame + s * t_pri for s in slots]


def simulate(r0: float, v: float, snr_pulse_db: float, rng, n_frames: int = 100):
    """Complex per-pulse samples for each tone. Range R(t) = r0 + v t (monostatic model)."""
    amp_noise = 10 ** (-snr_pulse_db / 20)
    out = []
    for f, t in zip(P.TONES_HZ, pulse_times(n_frames)):
        phase = -4 * np.pi * f * (r0 + v * t) / P.C
        noise = amp_noise * (rng.standard_normal(t.size) + 1j * rng.standard_normal(t.size)) / np.sqrt(2)
        out.append(np.exp(1j * phase) + noise)
    return out


def reference_time(n_frames: int) -> float:
    """Common phase reference: centre of the CPI (middle D-state slot)."""
    return (n_frames - 1) / 2 / P.FRAME_RATE + 10 / P.PRF


def tone_phase(x: np.ndarray, t: np.ndarray, t_ref: float, use_true_times: bool = True,
               pad: int = 16) -> float:
    """Doppler-compensated phase of one tone at the reference time t_ref."""
    n = x.size
    spec = np.fft.fft(x, pad * n)
    freqs = np.fft.fftfreq(pad * n, d=1 / P.FRAME_RATE)
    fd = freqs[np.argmax(np.abs(spec))]
    # Ignoring the slot offset of each tone inside the frame is the error we demonstrate.
    tt = t if use_true_times else np.arange(n) / P.FRAME_RATE + 10 / P.PRF
    return float(np.angle(np.sum(x * np.exp(-1j * 2 * np.pi * fd * (tt - t_ref)))))


def estimate_range(samples, n_frames: int = 100, use_true_times: bool = True) -> tuple[float, float]:
    """Returns (coarse range from the 2 MHz pair, fine range from the 26 MHz pair, unwrapped)."""
    times = pulse_times(n_frames)
    t_ref = reference_time(n_frames)
    ph = [tone_phase(x, t, t_ref, use_true_times) for x, t in zip(samples, times)]
    f = P.TONES_HZ
    df_close, df_wide = f[1] - f[0], f[2] - f[0]
    dphi_close = np.mod(-(ph[1] - ph[0]), 2 * np.pi)
    r_close = P.C * dphi_close / (4 * np.pi * df_close)
    r_ua_wide = P.C / (2 * df_wide)
    dphi_wide = np.mod(-(ph[2] - ph[0]), 2 * np.pi)
    r_wide_frac = P.C * dphi_wide / (4 * np.pi * df_wide)
    k = np.round((r_close - r_wide_frac) / r_ua_wide)
    return float(r_close), float(r_wide_frac + k * r_ua_wide)


def sigma_r_theory(delta_f: float, snr_int_db: float) -> float:
    return P.C / (4 * np.pi * delta_f * np.sqrt(10 ** (snr_int_db / 10)))


def run(snr_int_db: float, trials: int, r0: float = 12.3, v: float = 1.5, seed: int = 2,
        use_true_times: bool = True):
    rng = np.random.default_rng(seed)
    n_frames = int(round(P.CPI * P.FRAME_RATE))
    snr_pulse_db = snr_int_db - 10 * np.log10(n_frames)
    est = np.array([estimate_range(simulate(r0, v, snr_pulse_db, rng, n_frames), n_frames,
                                   use_true_times) for _ in range(trials)])
    truth = r0 + v * reference_time(n_frames)
    return est - truth  # range errors; columns: coarse, fine


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--no-plot", action="store_true")
    args = ap.parse_args(argv)
    trials = 200 if args.quick else 1000
    f = P.TONES_HZ
    print(f"Tones: {[x / 1e6 for x in f]} MHz; frame rate {P.FRAME_RATE:.0f} Hz; "
          f"CPI {P.CPI} s\n")
    for df in (f[1] - f[0], f[2] - f[0]):
        print(f"delta_f = {df / 1e6:4.0f} MHz: unambiguous range {P.C / (2 * df):6.2f} m, "
              f"sigma_R at 30 dB = {100 * sigma_r_theory(df, 30):5.1f} cm")
    r0, v = 12.3, 1.5
    print(f"\nTarget at {r0} m, {v} m/s. Monte Carlo, {trials} trials (errors vs range at CPI centre):")
    print(f"{'SNR dB':>6s} {'coarse std':>11s} {'theory':>8s} {'fine std':>9s} {'theory':>8s} {'fine bias':>9s}")
    rows = []
    for snr in (20, 25, 30, 40):
        err = run(snr, trials, r0, v)
        rows.append((snr, err[:, 0].std(), err[:, 1].std()))
        print(f"{snr:6.0f} {100 * err[:, 0].std():9.1f}cm {100 * sigma_r_theory(f[1] - f[0], snr):6.1f}cm "
              f"{100 * err[:, 1].std():7.2f}cm {100 * sigma_r_theory(f[2] - f[0], snr):6.2f}cm "
              f"{100 * np.median(err[:, 1]):7.2f}cm")
    bad = run(40, 200, r0, v=15.0, use_true_times=False)
    good = run(40, 200, r0, v=15.0, use_true_times=True)
    print(f"\nDrone at 15 m/s, 40 dB: coarse-range bias without pulse-time correction "
          f"{np.median(bad[:, 0]):+.2f} m; with correction {np.median(good[:, 0]):+.3f} m")
    if args.no_plot:
        return rows

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    snr_axis = np.linspace(15, 45, 50)
    fig, ax = plt.subplots(figsize=(5.2, 3.4), constrained_layout=True)
    for df, lab, col in ((f[1] - f[0], "2 MHz pair", "C0"), (f[2] - f[0], "26 MHz pair", "C1")):
        ax.semilogy(snr_axis, [100 * sigma_r_theory(df, s) for s in snr_axis], color=col, label=f"{lab}, theory")
    ax.semilogy([r[0] for r in rows], [100 * r[1] for r in rows], "o", color="C0", label="2 MHz, simulated")
    ax.semilogy([r[0] for r in rows], [100 * r[2] for r in rows], "s", color="C1", label="26 MHz, simulated")
    ax.set_xlabel("Post-integration SNR per tone (dB)")
    ax.set_ylabel("Range standard deviation (cm)")
    ax.set_title("FSK ranging precision")
    ax.grid(alpha=0.3, which="both")
    ax.legend(fontsize=8)
    out = Path(__file__).resolve().parents[1] / "docs" / "figures" / "sim-fsk-ranging.png"
    fig.savefig(out, dpi=160)
    print(f"saved {out}")
    return rows


if __name__ == "__main__":
    main()
