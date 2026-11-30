"""Shared parameters for the Whisper simulations.

Every number quoted in the proposal is computed from these values, so a
change here is the single place to update the design.
"""

C = 299_792_458.0               # speed of light, m/s

# RF plan
F_LO = 2437.000e6               # fixed LO: centre of Wi-Fi channel 6 (OFDM DC null), Hz
LAMBDA = C / F_LO               # wavelength at the LO, m (about 12.30 cm)
TONES_HZ = (2421.8e6, 2423.8e6, 2447.8e6)   # f1, f2 = f1 + 2 MHz, f3 = f1 + 26 MHz
BAND_HZ = (2400.0e6, 2483.5e6)  # licence-exempt band in India (G.S.R. 1047(E))

# Pulse schedule (Whisper mode)
PRF = 12e3                      # pulse repetition frequency, Hz
DUTY = 0.05                     # pulse duty cycle
PULSE_WIDTH = DUTY / PRF        # about 4.17 us
TX_STATES = 4                   # antennas A-D take turns as transmitter
PULSES_PER_FRAME = TX_STATES * len(TONES_HZ)   # 12
FRAME_RATE = PRF / PULSES_PER_FRAME            # 1 kHz
CPI = 0.1                       # coherent processing interval, s

# Antenna layouts in wavelengths (x = azimuth axis, y = elevation axis)
LAYOUT_L_SHAPE = ((0.0, 0.0), (0.6, 0.0), (0.0, 0.6), (3.0, 3.0))   # A, B, C, D
LAYOUT_2X2_4L = ((0.0, 0.0), (4.0, 0.0), (0.0, 4.0), (4.0, 4.0))    # rejected design

# Field of view used in the angle simulations
FOV_AZ_DEG = 50.0
FOV_EL_DEG = 30.0

# Link-budget assumptions (see docs/design.md)
EIRP_W = 0.025                  # peak EIRP, W (25 mW limit)
RX_GAIN_DBI = 6.0               # fabricated patch antennas, assumed
NOISE_FIGURE_DB = 8.0           # USRP receive chain, assumed
N_RX = 3                        # receive channels combined (1 TX / 3 RX)
LOSSES_DB = 6.0                 # switch, cable and processing losses, total
DETECTION_SNR_DB = 13.0         # threshold used for the detection-range estimate
T0 = 290.0                      # reference noise temperature, K
K_BOLTZMANN = 1.380649e-23
