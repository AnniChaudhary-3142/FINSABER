"""Nifty sectoral index constituent lists used for the Indian baseline runs.

These lists reflect a recent constituent snapshot. Constituents are rebalanced
periodically by NSE; refresh them from
https://www.niftyindices.com/indices/equity/sectoral-indices when needed.

All tickers use the yfinance NSE suffix `.NS`.
"""

NIFTY_SECTORS = {
    "nifty_it": [
        "TCS.NS", "INFY.NS", "HCLTECH.NS", "WIPRO.NS", "TECHM.NS",
        "LTIM.NS", "PERSISTENT.NS", "COFORGE.NS", "MPHASIS.NS", "OFSS.NS",
    ],
    "nifty_bank": [
        "HDFCBANK.NS", "ICICIBANK.NS", "SBIN.NS", "AXISBANK.NS", "KOTAKBANK.NS",
        "INDUSINDBK.NS", "BANKBARODA.NS", "PNB.NS", "FEDERALBNK.NS", "IDFCFIRSTB.NS",
        "AUBANK.NS", "BANDHANBNK.NS",
    ],
    "nifty_auto": [
        "MARUTI.NS", "M&M.NS", "TATAMOTORS.NS", "BAJAJ-AUTO.NS", "EICHERMOT.NS",
        "HEROMOTOCO.NS", "TVSMOTOR.NS", "ASHOKLEY.NS", "BOSCHLTD.NS", "MRF.NS",
        "BALKRISIND.NS", "EXIDEIND.NS", "TIINDIA.NS",
    ],
    "nifty_pharma": [
        "SUNPHARMA.NS", "DRREDDY.NS", "CIPLA.NS", "DIVISLAB.NS", "LUPIN.NS",
        "AUROPHARMA.NS", "TORNTPHARM.NS", "ALKEM.NS", "ZYDUSLIFE.NS", "BIOCON.NS",
        "GLAND.NS", "IPCALAB.NS", "ABBOTINDIA.NS",
    ],
    "nifty_fmcg": [
        "HINDUNILVR.NS", "ITC.NS", "NESTLEIND.NS", "BRITANNIA.NS", "DABUR.NS",
        "MARICO.NS", "GODREJCP.NS", "COLPAL.NS", "TATACONSUM.NS", "VBL.NS",
        "UBL.NS", "EMAMILTD.NS", "RADICO.NS",
    ],
    "nifty_metal": [
        "TATASTEEL.NS", "JSWSTEEL.NS", "HINDALCO.NS", "VEDL.NS", "COALINDIA.NS",
        "JINDALSTEL.NS", "SAIL.NS", "NMDC.NS", "APLAPOLLO.NS", "HINDZINC.NS",
        "NATIONALUM.NS", "RATNAMANI.NS",
    ],
    "nifty_realty": [
        "DLF.NS", "GODREJPROP.NS", "OBEROIRLTY.NS", "PRESTIGE.NS", "BRIGADE.NS",
        "PHOENIXLTD.NS", "SOBHA.NS", "MAHLIFE.NS", "SUNTECK.NS",
    ],
    "nifty_energy": [
        "RELIANCE.NS", "ONGC.NS", "NTPC.NS", "POWERGRID.NS", "IOC.NS",
        "BPCL.NS", "GAIL.NS", "TATAPOWER.NS", "ADANIGREEN.NS", "ADANIPOWER.NS",
    ],
    "nifty_finserv": [
        "HDFCBANK.NS", "ICICIBANK.NS", "AXISBANK.NS", "SBIN.NS", "KOTAKBANK.NS",
        "BAJFINANCE.NS", "BAJAJFINSV.NS", "HDFCLIFE.NS", "SBILIFE.NS", "ICICIPRULI.NS",
        "ICICIGI.NS", "SBICARD.NS", "CHOLAFIN.NS", "MUTHOOTFIN.NS", "PFC.NS",
        "RECLTD.NS",
    ],
    "nifty_media": [
        "ZEEL.NS", "SUNTV.NS", "PVRINOX.NS", "TIPSINDLTD.NS", "SAREGAMA.NS",
        "NETWORK18.NS", "TV18BRDCST.NS", "DISHTV.NS",
    ],
}
