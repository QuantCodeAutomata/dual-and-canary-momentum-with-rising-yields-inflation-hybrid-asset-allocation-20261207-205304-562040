"""All experiment parameters (module-level variables)."""

# --- Data ---
DATA_START_DATE = "1969-12-01"  # first month needed for 12-month momentum (paper Sec. 2: data from Dec 1969)
DATA_END_DATE = "2022-12-31"  # last month of the sample (paper Sec. 2: until Dec 2022)
PANEL_START = "1969-12"  # first month-end of the total-return panel
PANEL_END = "2022-12"  # last month-end of the total-return panel

# --- Proxy construction (the paper does not specify its pre-ETF index data) ---
MATURITY_IEF = 7.5  # years; constant maturity of the 7-10y Treasury proxy (ETF definition)
MATURITY_TLT = 25.0  # years; constant maturity of the 20y+ Treasury proxy (ETF definition)
MATURITY_LQD = 10.0  # years; duration-like maturity of the investment-grade bond proxy (not specified in the paper)
MATURITY_BND = 6.0  # years; maturity of the total-bond-market proxy (not specified in the paper)
MATURITY_TIP = 7.5  # years; duration-like maturity of the synthetic TIPS proxy (not specified in the paper)
TIPS_PRICE_BETA = 0.76  # sensitivity of TIPS price changes to nominal par-bond price changes; OLS on live TIP returns Dec 2003-Dec 2022 (not specified in the paper)
EXPECTED_INFLATION_MONTHS = 60  # months of trailing CPI trend used as expected inflation in the TIPS proxy (not specified in the paper)

# --- Strategy parameters common to all experiments ---
TC = 0.001  # one-way transaction cost per unit of traded value (paper Sec. 4: 0.1%)
SIGNAL_START = "1970-12"  # first signal month-end (paper: FS = Dec 70 - Dec 22)
SIGNAL_END = "2022-12"  # last signal month-end (paper: FS = Dec 70 - Dec 22)

# --- Reporting periods (paper Sec. 2 figure tables): month-end equity points (start, stop) ---
PERIODS = {
    "R1": ("2021-12", "2022-12"),  # last year
    "R10": ("2012-12", "2022-12"),  # last 10 years
    "R20": ("2002-12", "2022-12"),  # last 20 years
    "P32": ("1970-12", "2002-12"),  # first 32 years
    "FS": ("1970-12", "2022-12"),  # full sample
}

# --- Universes (paper Figs 1, 2, 6, 8-12) ---
SEL_O_12 = ["SPY", "QQQ", "IWM", "VGK", "EWJ", "VWO", "VNQ", "DBC", "GLD", "IEF", "TLT", "LQD"]  # Fig 1, Fig 10 (NO=12)
SEL_O_8 = ["SPY", "IWM", "VWO", "VEA", "VNQ", "DBC", "IEF", "TLT"]  # Figs 2 and 6 (NO=8)
SEL_O_16 = ["SPY", "QQQ", "IWM", "IWD", "VGK", "EWJ", "VWO", "SCZ", "VNQ", "REM", "DBC", "GLD", "IEF", "TLT", "HYG", "LQD"]  # Fig 9 (NO=16)
SEL_O_4 = ["SPY", "VEA", "VNQ", "IEF"]  # Fig 11 (NO=4)
SEL_D_HAA = ["BIL", "IEF"]  # Fig 6: defensive universe (ND=2, TD=1)
SEL_D_CASH = ["BIL"]  # Figs 1, 2: BIL as the only defensive asset
CANARY_HAA = "TIP"  # Fig 6: canary universe (NP=1)
BAA_SEL_O = ["SPY", "QQQ", "IWM", "VGK", "EWJ", "VWO", "VNQ", "DBC", "GLD", "TLT", "HYG", "LQD"]  # Fig 8
BAA_SEL_D = ["DBC", "BIL", "IEF", "TLT", "LQD", "BND", "TIP"]  # Fig 8
BAA_SEL_P = ["SPY", "VWO", "VEA", "BND"]  # Fig 8: canary universe
BAA_TOP_O = 6  # Fig 8: TO
BAA_TOP_D = 3  # Fig 8: TD
BAA_SMA_MONTHS = 12  # Fig 8: L=12 (SMA(12) with maximum lag 12 months, footnote 6)
CASH_ASSET = "BIL"  # defensive replacement asset in BAA (Sec. 4)
BAA_OFFENSE_ABS_REPLACE = True  # replace offensive assets with momentum below BIL's (BAA mechanics are not given in the HAA paper)

# --- TopX selections (paper Secs. 2, 4, 5: TopX = NO/2, Top4 in Figs 1-2) ---
TOP_N_12_DUAL = 4  # TO of Fig 1: Top4 out of the 12-asset universe
TOP_N_8 = 4  # TO of Figs 2 and 6 (NO=8)
TOP_N_16 = 8  # TO of Fig 9 (NO=16)
TOP_N_12 = 6  # TO of Fig 10 (NO=12)
TOP_N_4 = 2  # TO of Fig 11 (NO=4)
TOP_N_1 = 1  # TO of Figs 12, 14, 15 (HAA-Simple, NO=1)
SMA_MONTHS_SIMPLE = 10  # months of the SMA filter in the HAA-Simple variant (paper Sec. 6, footnote 11)
SEL_O_HAA2 = ["SPY", "IEF"]  # HAA-2 variant (paper Sec. 6, footnote 9): risky SPY and IEF, Top1
SEL_O_QQQ = ["QQQ"]  # HAA-1 with QQQ instead of SPY (paper Sec. 6, footnote 10)
