# RP2040 switch-controller firmware (plan)

Status: planned for December 2026 – January 2027. Code will be added here.

## Behaviour

- **Power-up:** drive the INHIBIT state (all T/R switches to receive). The USRP transmit output then sees only absorptive terminations.
- **Arm:** the host uploads a state table (up to 64 entries of TR[3:0], RS[3:0], SP4T[1:0]) over USB, then arms.
- **Run:** a PIO state machine waits for the STROBE rising edge from the USRP GPIO and drives the next table entry to the 10 switch lines; DMA keeps the PIO FIFO fed. It also drives STATE[2:0] back to the USRP so each pulse is tagged.
- **Timing:** PIO reacts within a few clock cycles of the strobe; switch settling (< 10 µs) must end before the next pulse (79 µs gap).
- **Safety:** a watchdog returns to INHIBIT if strobes stop or USB asks for it. Disarm always returns to INHIBIT.

## USB commands (CDC serial, text)

| Command | Action |
|---|---|
| `TABLE <n> <hex words>` | load a state table |
| `ARM` / `DISARM` | start / stop following strobes |
| `STATE <name>` | force LISTEN, CAL or INHIBIT |
| `STATUS` | armed flag, table length, strobe count, last state |
| `INHIBIT` | immediate TX inhibit |

## Build

C with the Raspberry Pi Pico SDK (PIO assembler for the strobe program).
