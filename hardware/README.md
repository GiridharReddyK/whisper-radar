# Hardware: switch board, antennas and jig

Owners: Kartik Rathod (switch-board PCB, antennas), Ishan Rathod (jig and mounts).
Status: requirements fixed for the December 2026 design; KiCad and CAD files will be added here.

## Switch board

### Function

- Route the single USRP transmit output (TX0) to any one of four antennas.
- Route each antenna to its own USRP receive channel (RX0–RX3).
- Give each receive channel the option of a calibration (CAL) bus that carries a coupled sample of the transmit pulse.
- Step through a stored state table, pulse by pulse, on a strobe from the USRP GPIO.

### Blocks

| Block | Qty | Notes |
|---|---|---|
| T/R SPDT, absorptive | 4 | one per antenna; common port to the antenna |
| TX SP4T, absorptive | 1 | from the coupler to the four T/R switches |
| RX/CAL SPDT, absorptive | 4 | one per receive channel: antenna path or CAL bus |
| Directional coupler, −20 dB | 1 | on the TX line, before the SP4T |
| 1:4 splitter | 1 | coupled port → CAL bus, with pads to set the CAL level |
| RP2040 | 1 | PIO state machine, USB to host |
| Level shifting / buffers | as needed | check the USRP GPIO voltage (3.3 V expected) |

Candidate switch parts, to be confirmed in the December review: ADI ADRF5040 (SP4T, absorptive) and an absorptive SPDT rated to at least 2.5 GHz. For the first bring-up we use connectorised Mini-Circuits ZSWA-4-30DR+ modules. Order the evaluation boards early: about 10 weeks lead time was quoted in November 2026.

### Requirements

| Parameter | Target |
|---|---|
| Frequency | 2400–2483.5 MHz |
| Insertion loss, antenna to USRP port | < 3 dB |
| Isolation, TX path to any RX path | > 35 dB per switch tree |
| Phase match between the four RX paths | calibrated; drift < 5° over a session |
| Settling time | < 10 µs (gap between pulses is 79 µs) |
| Default state at power-up | LISTEN with TX inhibited |

### State table

TR = T/R switch (0 = receive, 1 = transmit). RS = RX/CAL switch (0 = antenna, 1 = CAL bus). SP4T selects the transmitting antenna.

| State | TR A B C D | RS 0 1 2 3 | SP4T | Use |
|---|---|---|---|---|
| LISTEN | 0 0 0 0 | 0 0 0 0 | – | Listen mode |
| CAL | 0 0 0 0 | 1 1 1 1 | any | all four RX see the same TX sample (antennas not driven) |
| TX_A | 1 0 0 0 | 1 0 0 0 | A | A transmits (reduced power); RX0 records loopback |
| TX_B | 0 1 0 0 | 0 1 0 0 | B | B transmits (reduced power); RX1 records loopback |
| TX_C | 0 0 1 0 | 0 0 1 0 | C | C transmits (reduced power); RX2 records loopback |
| TX_D | 0 0 0 1 | 0 0 0 1 | D | D transmits (main); RX3 records loopback |
| INHIBIT | 0 0 0 0 | 0 0 0 0 | – | TX output sees only absorptive terminations |

A Whisper frame is 12 pulses: TX_A, TX_B, TX_C, TX_D, each on tones f1, f2, f3 (the order is set by the host).

### Control lines

| Signal | Direction | Notes |
|---|---|---|
| TR[3:0], RS[3:0], SP4T[1:0] | RP2040 → switches | 10 lines |
| STROBE | USRP GPIO → RP2040 | rising edge = go to next state |
| STATE[2:0] | RP2040 → USRP GPIO | current state index, logged with each pulse |
| USB | RP2040 ↔ host | table upload, arm/disarm, status, TX inhibit |

## Antennas

- Four identical 2.4 GHz antennas (patch or similar), designed and fabricated by the team.
- Return loss better than 10 dB over 2400–2483.5 MHz, measured on a VNA that covers 2.4 GHz.
- Gain about 6 dBi (used in the link budget); measure it and update `sim/whisper_params.py`.
- Same polarisation for all four.

## Jig

Front view, positions of the antenna phase centres:

| Antenna | x (cm) | y (cm) |
|---|---|---|
| A | 0 | 0 |
| B | 7.4 | 0 |
| C | 0 | 7.4 |
| D | 36.9 | 36.9 |

- Position tolerance ±1 mm; all antennas in one plane, facing the same way.
- RF absorber between D and the A–B–C cluster.
- Tripod mount with a level and a compass reference for azimuth.
- Space for the USRP close to the switch board, with short, equal-length cables to the antennas.
