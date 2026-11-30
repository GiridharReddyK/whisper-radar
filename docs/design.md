# Whisper design notes

Status: proposal stage, November 2026. Numbers come from [`sim/`](../sim/) unless stated.

## 1. Operating cycle

Whisper is passive-first.

1. **Survey** (start of session): record occupancy of all Wi-Fi channels in 2400–2483.5 MHz and pick the clean slices.
2. **Listen** (default): all four antennas receive; Wi-Fi emitters are located in azimuth and elevation.
3. **Whisper** (interleaved, default 20 % of frames): listen-before-talk in the chosen slices, then one 0.1 s active CPI. A Whisper frame can also be requested to range an emitter found in Listen mode.
4. **Fusion**: an emitter that also reflects the pulses gets direction from Listen and range from Whisper.

## 2. Waveform

| Parameter | Value | Reason |
|---|---|---|
| LO | 2437.000 MHz, fixed | Wi-Fi channel 6 centre (OFDM DC null), so LO leakage falls on a null; fixed LO keeps phase coherent |
| Tones | f1 ≈ 2421.8, f2 = f1 + 2, f3 = f1 + 26 MHz | f1, f2 in the ch 1–6 gap; f3 in the ch 6–11 gap; final values from the survey |
| Clean slices (ch 1/6/11 in use) | ≈ 2421.5–2424 and 2446–2448.5 MHz | clear of BLE advertising ch 38 (2426 MHz) and Zigbee ch 15/20 (2425/2450 MHz) |
| Pulse width | 4.17 µs (gated CW, raised-cosine edges) | about 0.5 MHz occupied bandwidth |
| PRF | 12 kHz, 5 % duty | |
| Frame | 12 pulses = 4 TX states × 3 tones | frame rate 1 kHz |
| Unambiguous radial speed | ±30.8 m/s | walking 1.5 m/s → 24 Hz; drone 15 m/s → 244 Hz |
| CPI | 0.1 s | 10 Hz Doppler bins = 0.62 m/s |
| Micro-Doppler mode | one tone, one TX state, 12 kHz | ±6 kHz, for propeller tips |
| Peak EIRP | ≤ 25 mW | average 1.25 mW during active frames |

Transmit and receive use different antennas, so the receiver records during the pulse. Echoes from 2–30 m arrive within 200 ns, so each pulse is integrated to one complex sample per receive channel. The data cube per CPI is tone × TX state × RX channel × slow time.

## 3. Range from tone phase (FSK ranging)

For a target in one Doppler cell, with tones Δf apart:

```
R = c Δφ / (4π Δf)        R_ua = c / (2 Δf)        σ_R ≈ c / (4π Δf √SNR)
```

SNR is the post-integration SNR per tone.

| Pair | Δf | R_ua | σ_R at 30 dB |
|---|---|---|---|
| close (f1, f2) | 2 MHz | 75 m | 38 cm |
| wide (f1, f3) | 26 MHz | 5.8 m | 2.9 cm |

- The close pair unwraps the wide pair. This needs σ_R(close) well below R_ua(wide)/2 = 2.9 m, i.e. **at least about 25 dB per tone**. Below that the wide-pair estimate occasionally jumps by 5.8 m (see `sim/fsk_ranging.py`, 20 dB row).
- Tones are sent in different pulses, so each tone's phase must be referred to a common time using the measured Doppler and the **true pulse times**. Ignoring the 83 µs slot offset biases the range of a 15 m/s drone by about 1.5 m.
- R is half the TX–target–RX path; antenna offsets are corrected from the known geometry.
- Limits: one target per Doppler cell; indoor multipath.

## 4. Antenna layout

| Antenna | Position (cm) | Position (λ) | Role |
|---|---|---|---|
| A | (0, 0) | (0, 0) | receive (transmit in rotation) |
| B | (7.4, 0) | (0.6, 0) | receive (transmit in rotation) |
| C | (0, 7.4) | (0, 0.6) | receive (transmit in rotation) |
| D | (36.9, 36.9) | (3, 3) | **main transmitter** |

x is azimuth, y is elevation, front view. λ = 12.30 cm at 2437 MHz.

Why not a regular 2×2 at 4λ: its array factor repeats every λ/d = 0.25 in direction cosine (about 14°), so a single emitter is placed in a wrong lobe in ~96 % of trials even at 30 dB. A search over four-element layouts with all spacings ≥ 1λ also failed (peak sidelobes within ~1 dB of the main lobe). One short baseline per axis is needed, so B and C are at 0.6λ.

Simulated (one emitter, field of view ±50° az, ±30° el):

| SNR per antenna | 2×2 at 4λ: wrong lobe | L-shape: wrong lobe | L-shape: RMS error (az / el) |
|---|---|---|---|
| 15 dB | 97 % | 15 % | 1.2° / 1.0° |
| 20 dB | 97 % | 1 % | 0.8° / 0.8° |
| 30 dB | 96 % | 0 % | 0.3° / 0.3° |

Errors exclude calibration and multipath. D is ~47–52 cm (≈4λ) from the others: about 34 dB free-space path loss, plus antenna pattern and an absorber between D and the cluster.

**Four-state rotation.** Each antenna transmits in turn (D at full power, A–C at reduced power because they are only 7.4 cm from their neighbours). This gives 12 TX–RX measurements on 6 distinct virtual positions (MIMO virtual array); the two reciprocal measurements of each pair (i→j and j→i) check the path calibration.

## 5. Switch board

See [`hardware/README.md`](../hardware/README.md) for the state table and requirements. In short: absorptive T/R SPDT per antenna, TX SP4T, RX/CAL SPDT per channel, −20 dB coupler and 1:4 splitter feeding a calibration bus, RP2040 PIO stepping a state table on each USRP GPIO strobe.

## 6. Processing

**Listen:** packet detection on the 802.11 short training field (autocorrelation) → 4×4 covariance over the packet → 2-D beamscan or MUSIC on the calibrated array model → bearing per channel, clustered over time. Only RF phase and amplitude are used.

**Whisper:** per-pulse integration → loopback-referenced leakage subtraction → zero-Doppler suppression (walls, leakage) → Doppler FFT per tone, TX state and RX channel → CA-CFAR → for each detected Doppler cell: FSK range (close pair, then wide pair) and angle from the array → tracker → display.

## 7. Calibration

- Start of session: inject the coupled TX sample into all four RX channels through the calibration bus; measure static gain and phase offsets.
- Every pulse: the transmitting antenna's RX channel records the loopback, which tracks TX phase and amplitude.
- Check: a reference emitter (signal generator) at a surveyed point in the far field.
- Cabled: FSK ranging on coax delay lines of known length (end-January baseline).

## 8. Link budget

Assumptions: 25 mW peak EIRP, 6 dBi receive antennas, 8 dB noise figure, 3 receive channels combined, 5 % duty, 0.1 s CPI, 6 dB total losses.

| Target | 10 m | 30 m | 100 m | Range at 13 dB |
|---|---|---|---|---|
| Person, 1 m² | 71 dB | 51 dB | 31 dB | ~270 m (free space) |
| Small drone, 0.01 m² | 51 dB | 31 dB | 11 dB | ~87 m (free space) |

No external LNA is needed at these ranges. Real limits will be leakage residue, clutter and multipath, not thermal noise.

## 9. Data

Raw IQ captures will be stored as [SigMF](https://github.com/sigmf/SigMF) recordings (`.sigmf-data` + `.sigmf-meta`) with the switch-state index, tone and TX state as annotations, and published with the results.
