# Spectrum use and safety rules

These rules apply to every member and every test. The team lead (Sanjay NS) is responsible for the loaned hardware and lab safety.

## Legal basis

- India, 2400–2483.5 MHz: licence-exempt for radiodetermination devices up to **25 mW EIRP**, on a non-interference basis (G.S.R. 1047(E), 18 October 2018).
- Nothing is transmitted below 2400 MHz (LTE band 40) or above 2483.5 MHz (NavIC S-band at 2492.028 MHz, medical implants).
- Drones are flown only at permitted sites under the Drone Rules, 2021.

## Transmit rules

1. Pulses only. No CW, no FMCW sweeps.
2. Peak EIRP ≤ 25 mW, set from the measured antenna gain and path loss and checked with a calibrated receiver.
3. Never on an occupied Wi-Fi channel. Tones go only in clean slices between channels, away from Bluetooth advertising (2402, 2426, 2480 MHz) and Zigbee channels in use.
4. Survey at the start of every session; listen-before-talk before every active frame. Busy slice → move or skip the frame.
5. Default active share 20 % of frames (about 1 % average air-time).
6. Hardware TX-inhibit: the RP2040 can force all T/R switches to receive, so the transmit output only sees absorptive terminations.
7. No jamming or deception signals over the air, ever. Any such work is cabled or shielded only.

## If we cause interference

**Identify → stop → report → fix.** Stop transmitting at once, tell the venue, find the cause (spectrum capture), fix it, and log what happened before transmitting again.

## Privacy

- Listen mode uses only RF phase and amplitude. No packet is demodulated.
- No MAC addresses, SSIDs or payloads are stored.
- Emitters tracked in tests are the team's own devices; people in tests are team members or volunteers who agree.
- Published datasets contain only our own test devices and consenting people.

## Lab safety

- Every switch, calibration and ranging test starts **cabled**, with attenuators sized so the USRP input stays well below its maximum rated level.
- Over-the-air tests start at reduced power.
- ESD precautions when handling the USRP and the switch board.
- Use a 50 Ω termination on any unused TX port.
- Battery and propeller safety for drone and propeller-rig tests: guards fitted, people outside the propeller plane.

## Coexistence evidence we will publish

- Wi-Fi throughput (iperf3) and retry counts from our own test access point and client, radar off and on.
- Bluetooth packet counts, radar off and on.
- Spectrum captures showing transmit only in the chosen slices, and the transmit duty cycle.
