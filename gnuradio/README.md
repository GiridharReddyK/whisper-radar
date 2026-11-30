# GNU Radio flowgraphs and blocks (plan)

Owner: K Prashanth. Status: planned for December 2026 – March 2027. Code will be added here as an out-of-tree module (`gr-whisper`).

## USRP set-up

- USRP N310, UHD 4, GNU Radio 3.10, 10 GbE.
- LO fixed at 2437.000 MHz for TX and all RX channels; tones set digitally.
- Timed commands schedule each pulse; front-panel GPIO sends the STROBE to the switch board and reads back STATE[2:0].

## Planned blocks

| Block | Mode | Function |
|---|---|---|
| `pulse_source` | Whisper | timed gated-CW bursts on f1–f3 with stream tags (tone, TX state) |
| `pulse_integrator` | Whisper | one complex sample per pulse per channel |
| `frame_assembler` | Whisper | builds the tone × TX state × RX × slow-time cube for a CPI |
| `leakage_canceller` | Whisper | loopback-referenced subtraction and zero-Doppler suppression |
| `doppler_cfar` | Whisper | Doppler FFT and CA-CFAR |
| `fsk_range` | Whisper | close-pair range, wide-pair refinement with pulse-time correction |
| `packet_detector` | Listen | 802.11 short-training-field detection (no decoding) |
| `array_aoa` | both | covariance and 2-D beamscan or MUSIC on the calibrated array model |
| `spectrum_survey` | both | occupancy map, slice choice, listen-before-talk |
| `sigmf_recorder` | both | raw IQ with state annotations |

## Flowgraphs

- `survey.grc`: wideband occupancy survey of 2400–2483.5 MHz.
- `listen.grc`: Listen mode on four channels.
- `whisper.grc`: Whisper mode with the switch board.
- `cabled_ranging.grc`: end-January baseline on coax delay lines.
