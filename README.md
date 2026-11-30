# Whisper: a passive-first, spectrum-aware 2.4 GHz radar on one USRP

**Team GuardBand**, entry for the IEEE RadarConf'27 Radar Challenge (Emerson/NI USRP), Bengaluru, May 2027.
Theme: open topic (combines themes 5.1, 5.2 and 5.4). Software: GNU Radio.

Whisper is a fixed-site 2.4 GHz sensor built from one USRP N310, four antennas and a small RP2040-controlled antenna switch board.

- **Listen mode (passive):** the four antennas receive Wi-Fi packets and give the azimuth and elevation of each emitter (phone hotspot, access point, drone video link) from the phase difference between antennas. No packet is decoded.
- **Whisper mode (active):** for silent targets (a walking person, a drone with its link off), the radar sends short, low-duty pulses at 25 mW peak EIRP **only in the vacant gaps between occupied Wi-Fi channels**. Doppler separates moving targets from walls and leakage, range comes from the phase difference between tones (FSK ranging), and angle comes from the array.

Active frames are interleaved with listening (default 20 % of frames, about 1 % average air-time), and every frame is preceded by listen-before-talk.

![System block diagram](docs/figures/fig1-block-diagram.png)

## Key numbers

| Item | Value |
|---|---|
| Band | 2400–2483.5 MHz (licence-exempt in India, G.S.R. 1047(E), ≤25 mW EIRP, non-interference basis) |
| LO | fixed at 2437.000 MHz (Wi-Fi channel 6 centre, OFDM DC null) |
| Tones | f1 ≈ 2421.8 MHz, f2 = f1 + 2 MHz, f3 = f1 + 26 MHz (chosen from the site survey) |
| Pulses | 4.2 µs, PRF 12 kHz, 5 % duty; 12 pulses per frame (4 TX states × 3 tones) |
| Doppler | frame rate 1 kHz → ±30.8 m/s unambiguous; 0.1 s CPI → 0.62 m/s resolution |
| Range (FSK) | 2 MHz pair: 75 m unambiguous, 38 cm σ at 30 dB; 26 MHz pair: 5.8 m unambiguous, 2.9 cm σ |
| Angle | L-shaped array: 1 % wrong-lobe estimates at 20 dB SNR, none at 30 dB, ≈0.3° RMS at 30 dB (simulated) |
| Link budget | person (1 m²): 71 / 51 / 31 dB at 10 / 30 / 100 m; small drone (0.01 m²): 51 / 31 / 11 dB |

All numbers are reproduced by the scripts in [`sim/`](sim/).

## Spectrum plan and antenna layout

![Spectrum plan](docs/figures/fig2a-spectrum-plan.png)

Grey: Wi-Fi channels 1, 6, 11 (typical spectra). Blue: Bluetooth advertising channels. Violet: Zigbee channels 15 and 20. Green: clean slices. Red: Whisper tones.

![Antenna layout](docs/figures/fig2b-antenna-layout.png)

A regular 2×2 array at 4λ spacing picks a wrong grating lobe in about 96 % of trials, so we use an L-shape: B and C are 0.6λ (7.4 cm) from A, and D, the main transmitter, is about 4λ (47–52 cm) from all three.

![Angle ambiguity simulation](docs/figures/sim-array-ambiguity.png)

## Repository layout

```
proposal/        Challenge proposal (LaTeX, IEEE format) and TikZ figure sources
docs/            Design notes, spectrum and safety rules, test plan, figures
sim/             Python simulations behind every number in the proposal
tests/           Checks that the simulations still give those numbers
hardware/        Switch board, antennas and jig: requirements and state table (KiCad to follow)
firmware/        RP2040 switch-controller plan (code to follow)
gnuradio/        GNU Radio flowgraphs and blocks plan (code to follow)
```

## Quick start

```bash
pip install -r sim/requirements.txt
python -m pytest -q                 # checks the proposal numbers
python -m sim.link_budget           # link budget table and plot
python -m sim.fsk_ranging           # FSK ranging precision and Doppler correction
python -m sim.array_ambiguity       # angle ambiguity: 2x2 at 4 lambda vs L-shape
```

To build the proposal PDF, see [`proposal/README.md`](proposal/README.md).

## Status and plan

| Month | Plan |
|---|---|
| Dec 2026 | Site survey; simulations; switch-board schematic, layout and part orders |
| Jan 2027 | Kit arrives; timed pulses and GPIO; cabled FSK ranging check (end-January baseline) |
| Feb 2027 | Switch board and antennas measured; Listen mode; Whisper mode with Doppler and FSK range |
| Mar 2027 | Array calibration, four-state rotation, passive–active switching, coexistence tests |
| Apr 2027 | Interim review, drone trial, stretch goals, final video and poster |
| May 2027 | Live demo at RadarConf'27, Bengaluru |

Current status: **proposal stage** (November 2026).

## Spectrum etiquette

We are amateur radio operators and treat non-interference as a hard rule. In short: pulses only, never on an occupied channel, survey first, listen-before-talk before every frame, cabled tests first, no jamming of any kind over the air, and identify → stop → report → fix if we ever cause interference. Details: [`docs/spectrum-and-safety.md`](docs/spectrum-and-safety.md).

## Team GuardBand

| Name | Role | Call sign |
|---|---|---|
| K Giridhar Reddy | Simulation, system architecture | VU2TIO |
| Kartik Rathod | Antennas, switch-board PCB | VU36KR |
| Ishan Rathod | Mechanical system design | SWL |
| K Prashanth | GNU Radio, software architecture | VU3JMT |
| Sanjay NS (team lead) | On-air verification, RF compliance; hardware and lab safety | VU33SV |

## Licence

Code: [MIT](LICENSE). Documentation, figures, proposal text and datasets: [CC BY 4.0](LICENSE-docs.md).
