# Test plan

Every result is compared with an independent reference and published with the raw data.

| # | What we measure | Target | Reference and method |
|---|---|---|---|
| T1 | Range by tone phase, cabled (end-January baseline) | error < 10 cm | Coax delay lines of known length through a splitter; attenuators |
| T2 | Switch board | isolation > 35 dB, insertion loss < 3 dB, settling < 10 µs | VNA on every path; USRP loopback for timing |
| T3 | Bearing of a Wi-Fi emitter (Listen) | < 5° RMS within ±45° | Phone hotspot at tape-surveyed grid points |
| T4 | Range and angle of a real target (Whisper) | < 0.5 m and < 5° RMS, line of sight | Corner reflector and person at 2–20 m; laser rangefinder; surveyed points |
| T5 | Radial speed and micro-Doppler | blade-tip speed within 5 % | Fan and propeller rig at known RPM (tachometer) |
| T6 | Drone detection, outdoor | detected in ≥ 90 % of CPIs at 30 m, P_FA = 10⁻⁴ | Nano drone with onboard GPS log |
| T7 | Coexistence | change within the radar-off run-to-run spread | iperf3 Wi-Fi link, Bluetooth counter, spectrum captures |
| T8 | Real-time operation | ≥ 10 updates/s | Live display with logged latency |

## T1: cabled FSK ranging (end-January baseline)

1. Connect USRP TX0 → 30 dB attenuator → 2-way splitter. Port 1 → RX0 (reference). Port 2 → coax delay line → attenuator → RX1.
2. Use delay lines of three known lengths (for example 1 m, 3 m, 10 m). Measure each line's electrical length on the VNA first.
3. Send the three tones with the normal schedule. Estimate range from the close and wide pairs.
4. Compare with half the VNA-measured electrical length difference. Report error, spread and the tone frequencies used.

## T3: Listen-mode bearing

1. Survey the grid points with tape (and laser for distance).
2. Place a phone hotspot on a tripod at each point; record 30 s per point.
3. Report azimuth and elevation errors (RMS, worst case) and the number of packets used.

## T7: coexistence

1. Set up our own access point and client on channel 1 or 6 at a fixed distance from the radar.
2. Run iperf3 for 60 s, five times, radar off. Record throughput and retry counts from the AP or client logs.
3. Repeat with the radar on (normal schedule).
4. Count Bluetooth advertising packets from a test beacon with a receiver, radar off and on.
5. Record spectrum captures during both cases.
6. Pass if the radar-on values lie within the radar-off run-to-run spread.

## Data recording

- Raw IQ as SigMF recordings with switch-state, tone and TX-state annotations.
- Ground truth (positions, GPS logs, RPM) stored next to each recording.
- A short log per session: date, venue, survey result, tones used, power, people present.
