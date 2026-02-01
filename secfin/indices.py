"""
Stock index constituents - S&P 500, NASDAQ 100, Russell 2000.
"""

import requests
from typing import List, Dict, Optional
import time


class IndexProvider:
    """
    Fetches constituent lists for major stock indices.

    Uses Wikipedia and other public sources for index compositions.
    """

    SP500_URL = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
    NASDAQ100_URL = "https://en.wikipedia.org/wiki/Nasdaq-100"

    def __init__(self, user_agent: str = "secfin/0.1.0"):
        self._session = requests.Session()
        self._session.headers.update({"User-Agent": user_agent})
        self._cache: Dict[str, List[str]] = {}

    def _fetch_wikipedia_table(self, url: str, table_index: int = 0) -> List[Dict]:
        """Fetch and parse a Wikipedia table."""
        try:
            import pandas as pd
            tables = pd.read_html(url)
            if tables and len(tables) > table_index:
                return tables[table_index].to_dict('records')
        except Exception:
            pass
        return []

    def get_sp500(self) -> List[str]:
        """
        Get S&P 500 constituent tickers.

        Returns
        -------
        list[str]
            List of ~500 ticker symbols
        """
        if "sp500" in self._cache:
            return self._cache["sp500"]

        try:
            import pandas as pd
            tables = pd.read_html(self.SP500_URL)
            if tables:
                df = tables[0]
                # Column name varies - try common names
                for col in ["Symbol", "Ticker", "Ticker symbol"]:
                    if col in df.columns:
                        tickers = df[col].tolist()
                        # Clean up tickers (remove dots, etc.)
                        tickers = [t.replace(".", "-") for t in tickers if isinstance(t, str)]
                        self._cache["sp500"] = tickers
                        return tickers
        except Exception:
            pass

        return []

    def get_nasdaq100(self) -> List[str]:
        """
        Get NASDAQ 100 constituent tickers.

        Returns
        -------
        list[str]
            List of ~100 ticker symbols
        """
        if "nasdaq100" in self._cache:
            return self._cache["nasdaq100"]

        try:
            import pandas as pd
            tables = pd.read_html(self.NASDAQ100_URL)
            # NASDAQ 100 table is usually the 4th or 5th table
            for table in tables:
                if "Ticker" in table.columns or "Symbol" in table.columns:
                    col = "Ticker" if "Ticker" in table.columns else "Symbol"
                    tickers = table[col].tolist()
                    tickers = [t.replace(".", "-") for t in tickers if isinstance(t, str)]
                    if len(tickers) >= 90:  # Should be ~100
                        self._cache["nasdaq100"] = tickers
                        return tickers
        except Exception:
            pass

        return []

    def get_russell2000(self) -> List[str]:
        """
        Get Russell 2000 constituent tickers.

        Note: Russell 2000 is harder to get - we use a curated list
        or fetch from alternative sources.

        Returns
        -------
        list[str]
            List of ~2000 ticker symbols
        """
        if "russell2000" in self._cache:
            return self._cache["russell2000"]

        # Russell 2000 is not easily available from Wikipedia
        # We'll use the SEC's company tickers and filter by market cap
        # For now, return empty - user can provide their own list
        return []

    def get_index(self, index_name: str) -> List[str]:
        """
        Get constituents for a named index.

        Parameters
        ----------
        index_name : str
            One of: "sp500", "nasdaq100", "russell2000"

        Returns
        -------
        list[str]
            List of ticker symbols
        """
        index_name = index_name.lower().replace(" ", "").replace("&", "")

        if index_name in ("sp500", "s&p500", "spx"):
            return self.get_sp500()
        elif index_name in ("nasdaq100", "ndx", "qqq"):
            return self.get_nasdaq100()
        elif index_name in ("russell2000", "rut", "iwm"):
            return self.get_russell2000()
        else:
            raise ValueError(f"Unknown index: {index_name}")


# Hard-coded fallback lists in case Wikipedia scraping fails

SP500_TICKERS = [
    "AAPL", "ABBV", "ABT", "ACN", "ADBE", "ADI", "ADM", "ADP", "ADSK", "AEE",
    "AEP", "AES", "AFL", "AIG", "AIZ", "AJG", "AKAM", "ALB", "ALGN", "ALL",
    "ALLE", "AMAT", "AMCR", "AMD", "AME", "AMGN", "AMP", "AMT", "AMZN", "ANET",
    "ANSS", "AON", "AOS", "APA", "APD", "APH", "APTV", "ARE", "ATO", "AVB",
    "AVGO", "AVY", "AWK", "AXON", "AXP", "AZO", "BA", "BAC", "BALL", "BAX",
    "BBWI", "BBY", "BDX", "BEN", "BF-B", "BG", "BIIB", "BIO", "BK", "BKNG",
    "BKR", "BLDR", "BLK", "BMY", "BR", "BRK-B", "BRO", "BSX", "BWA", "BX",
    "BXP", "C", "CAG", "CAH", "CARR", "CAT", "CB", "CBOE", "CBRE", "CCI",
    "CCL", "CDNS", "CDW", "CE", "CEG", "CF", "CFG", "CHD", "CHRW", "CHTR",
    "CI", "CINF", "CL", "CLX", "CMA", "CMCSA", "CME", "CMG", "CMI", "CMS",
    "CNC", "CNP", "COF", "COO", "COP", "COR", "COST", "CPAY", "CPB", "CPRT",
    "CPT", "CRL", "CRM", "CSCO", "CSGP", "CSX", "CTAS", "CTLT", "CTRA", "CTSH",
    "CTVA", "CVS", "CVX", "CZR", "D", "DAL", "DD", "DE", "DECK", "DFS",
    "DG", "DGX", "DHI", "DHR", "DIS", "DLR", "DLTR", "DOC", "DOV", "DOW",
    "DPZ", "DRI", "DTE", "DUK", "DVA", "DVN", "DXCM", "EA", "EBAY", "ECL",
    "ED", "EFX", "EG", "EIX", "EL", "ELV", "EMN", "EMR", "ENPH", "EOG",
    "EPAM", "EQIX", "EQR", "EQT", "ES", "ESS", "ETN", "ETR", "ETSY", "EVRG",
    "EW", "EXC", "EXPD", "EXPE", "EXR", "F", "FANG", "FAST", "FCX", "FDS",
    "FDX", "FE", "FFIV", "FI", "FICO", "FIS", "FITB", "FLT", "FMC", "FOX",
    "FOXA", "FRT", "FSLR", "FTNT", "FTV", "GD", "GDDY", "GE", "GEHC", "GEN",
    "GILD", "GIS", "GL", "GLW", "GM", "GNRC", "GOOG", "GOOGL", "GPC", "GPN",
    "GRMN", "GS", "GWW", "HAL", "HAS", "HBAN", "HCA", "HD", "HES", "HIG",
    "HII", "HLT", "HOLX", "HON", "HPE", "HPQ", "HRL", "HSIC", "HST", "HSY",
    "HUBB", "HUM", "HWM", "IBM", "ICE", "IDXX", "IEX", "IFF", "ILMN", "INCY",
    "INTC", "INTU", "INVH", "IP", "IPG", "IQV", "IR", "IRM", "ISRG", "IT",
    "ITW", "IVZ", "J", "JBHT", "JBL", "JCI", "JKHY", "JNJ", "JNPR", "JPM",
    "K", "KDP", "KEY", "KEYS", "KHC", "KIM", "KLAC", "KMB", "KMI", "KMX",
    "KO", "KR", "KVUE", "L", "LDOS", "LEN", "LH", "LHX", "LIN", "LKQ",
    "LLY", "LMT", "LNT", "LOW", "LRCX", "LULU", "LUV", "LVS", "LW", "LYB",
    "LYV", "MA", "MAA", "MAR", "MAS", "MCD", "MCHP", "MCK", "MCO", "MDLZ",
    "MDT", "MET", "META", "MGM", "MHK", "MKC", "MKTX", "MLM", "MMC", "MMM",
    "MNST", "MO", "MOH", "MOS", "MPC", "MPWR", "MRK", "MRNA", "MRO", "MS",
    "MSCI", "MSFT", "MSI", "MTB", "MTCH", "MTD", "MU", "NCLH", "NDAQ", "NDSN",
    "NEE", "NEM", "NFLX", "NI", "NKE", "NOC", "NOW", "NRG", "NSC", "NTAP",
    "NTRS", "NUE", "NVDA", "NVR", "NWS", "NWSA", "NXPI", "O", "ODFL", "OKE",
    "OMC", "ON", "ORCL", "ORLY", "OTIS", "OXY", "PANW", "PARA", "PAYC", "PAYX",
    "PCAR", "PCG", "PEG", "PEP", "PFE", "PFG", "PG", "PGR", "PH", "PHM",
    "PKG", "PLD", "PM", "PNC", "PNR", "PNW", "PODD", "POOL", "PPG", "PPL",
    "PRU", "PSA", "PSX", "PTC", "PWR", "PXD", "PYPL", "QCOM", "QRVO", "RCL",
    "REG", "REGN", "RF", "RJF", "RL", "RMD", "ROK", "ROL", "ROP", "ROST",
    "RSG", "RTX", "RVTY", "SBAC", "SBUX", "SCHW", "SHW", "SJM", "SLB", "SMCI",
    "SNA", "SNPS", "SO", "SOLV", "SPG", "SPGI", "SRE", "STE", "STLD", "STT",
    "STX", "STZ", "SWK", "SWKS", "SYF", "SYK", "SYY", "T", "TAP", "TDG",
    "TDY", "TECH", "TEL", "TER", "TFC", "TFX", "TGT", "TJX", "TMO", "TMUS",
    "TPR", "TRGP", "TRMB", "TROW", "TRV", "TSCO", "TSLA", "TSN", "TT", "TTWO",
    "TXN", "TXT", "TYL", "UAL", "UBER", "UDR", "UHS", "ULTA", "UNH", "UNP",
    "UPS", "URI", "USB", "V", "VFC", "VICI", "VLO", "VLTO", "VMC", "VRSK",
    "VRSN", "VRTX", "VST", "VTR", "VTRS", "VZ", "WAB", "WAT", "WBA", "WBD",
    "WDC", "WEC", "WELL", "WFC", "WM", "WMB", "WMT", "WRB", "WST", "WTW",
    "WY", "WYNN", "XEL", "XOM", "XYL", "YUM", "ZBH", "ZBRA", "ZTS"
]

NASDAQ100_TICKERS = [
    "AAPL", "ABNB", "ADBE", "ADI", "ADP", "ADSK", "AEP", "AMAT", "AMD", "AMGN",
    "AMZN", "ANSS", "ARM", "ASML", "AVGO", "AZN", "BIIB", "BKNG", "BKR", "CDNS",
    "CDW", "CEG", "CHTR", "CMCSA", "COST", "CPRT", "CRWD", "CSCO", "CSGP", "CSX",
    "CTAS", "CTSH", "DDOG", "DLTR", "DXCM", "EA", "EXC", "FANG", "FAST", "FTNT",
    "GEHC", "GFS", "GILD", "GOOG", "GOOGL", "HON", "IDXX", "ILMN", "INTC", "INTU",
    "ISRG", "KDP", "KHC", "KLAC", "LIN", "LRCX", "LULU", "MAR", "MCHP", "MDB",
    "MDLZ", "MELI", "META", "MNST", "MRNA", "MRVL", "MSFT", "MU", "NFLX", "NVDA",
    "NXPI", "ODFL", "ON", "ORLY", "PANW", "PAYX", "PCAR", "PDD", "PEP", "PYPL",
    "QCOM", "REGN", "ROP", "ROST", "SBUX", "SMCI", "SNPS", "SPLK", "TEAM", "TMUS",
    "TSLA", "TTD", "TTWO", "TXN", "VRSK", "VRTX", "WBD", "WDAY", "XEL", "ZS"
]
