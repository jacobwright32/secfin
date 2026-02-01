"""
Async batch processing for fetching financials for multiple companies.
"""

import asyncio
import aiohttp
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass

from .client import SECClient
from .company import Company
from .indices import SP500_TICKERS, NASDAQ100_TICKERS


@dataclass
class AsyncFetchResult:
    """Result of an async fetch operation."""
    ticker: str
    name: Optional[str]
    cik: Optional[str]
    income_statement: Any
    balance_sheet: Any
    cash_flow: Any
    status: str  # "success" or "error"
    error: Optional[str]


class AsyncBatchFetcher:
    """
    Async batch fetcher for improved performance with large ticker lists.

    Uses asyncio and aiohttp for concurrent requests while respecting
    SEC rate limits.

    Parameters
    ----------
    client : SECClient
        SEC API client instance (used for configuration)
    max_concurrent : int, default=5
        Maximum concurrent requests (keep low for rate limits)
    on_progress : callable, optional
        Callback function(current, total, ticker, status)
    on_error : callable, optional
        Callback function(ticker, error)

    Examples
    --------
    >>> import asyncio
    >>> client = SECClient("MyApp contact@email.com")
    >>> fetcher = AsyncBatchFetcher(client)
    >>> results = asyncio.run(fetcher.fetch_tickers(["AAPL", "MSFT", "GOOGL"]))
    """

    BASE_URL = "https://data.sec.gov"

    def __init__(
        self,
        client: SECClient,
        max_concurrent: int = 5,
        on_progress: Optional[Callable] = None,
        on_error: Optional[Callable] = None,
    ):
        self.client = client
        self.max_concurrent = max_concurrent
        self.on_progress = on_progress or self._default_progress
        self.on_error = on_error or self._default_error
        self._semaphore: Optional[asyncio.Semaphore] = None
        self._progress_lock: Optional[asyncio.Lock] = None
        self._current_count = 0
        self._total_count = 0

    def _default_progress(self, current: int, total: int, ticker: str, status: str):
        """Default progress callback."""
        pct = (current / total) * 100
        print(f"[{current}/{total}] ({pct:.1f}%) {ticker}: {status}")

    def _default_error(self, ticker: str, error: Exception):
        """Default error callback."""
        print(f"ERROR {ticker}: {error}")

    async def _fetch_company_facts(
        self,
        session: aiohttp.ClientSession,
        cik: str
    ) -> dict:
        """Fetch company facts from SEC API."""
        cik_padded = cik.zfill(10)
        url = f"{self.BASE_URL}/api/xbrl/companyfacts/CIK{cik_padded}.json"

        # Check cache first
        cached = self.client._cache.get(url)
        if cached is not None:
            return cached

        async with self._semaphore:
            # Rate limiting delay
            await asyncio.sleep(self.client.rate_limit)

            async with session.get(url) as response:
                response.raise_for_status()
                data = await response.json()

                # Cache the response
                self.client._cache.set(url, data)

                return data

    async def _fetch_single(
        self,
        session: aiohttp.ClientSession,
        ticker: str,
        period: str = "annual"
    ) -> AsyncFetchResult:
        """Fetch financials for a single company."""
        from .parser import parse_income_statement, parse_balance_sheet, parse_cash_flow

        try:
            # Get CIK (use sync client's mapping)
            cik = self.client.get_cik(ticker)

            # Fetch facts
            facts = await self._fetch_company_facts(session, cik)

            # Parse financial statements
            income = parse_income_statement(facts, period)
            balance = parse_balance_sheet(facts, period)
            cashflow = parse_cash_flow(facts, period)

            result = AsyncFetchResult(
                ticker=ticker,
                name=facts.get("entityName"),
                cik=cik,
                income_statement=income,
                balance_sheet=balance,
                cash_flow=cashflow,
                status="success",
                error=None
            )

        except Exception as e:
            result = AsyncFetchResult(
                ticker=ticker,
                name=None,
                cik=None,
                income_statement=None,
                balance_sheet=None,
                cash_flow=None,
                status="error",
                error=str(e)
            )
            self.on_error(ticker, e)

        # Update progress
        async with self._progress_lock:
            self._current_count += 1
            status = "OK" if result.status == "success" else f"FAILED: {result.error}"
            self.on_progress(self._current_count, self._total_count, ticker, status)

        return result

    async def fetch_tickers(
        self,
        tickers: List[str],
        period: str = "annual"
    ) -> Dict[str, AsyncFetchResult]:
        """
        Fetch financials for a list of tickers asynchronously.

        Parameters
        ----------
        tickers : list[str]
            List of ticker symbols
        period : str
            "annual" or "quarterly"

        Returns
        -------
        dict
            Dictionary mapping ticker to AsyncFetchResult
        """
        self._semaphore = asyncio.Semaphore(self.max_concurrent)
        self._progress_lock = asyncio.Lock()
        self._current_count = 0
        self._total_count = len(tickers)

        headers = {
            "User-Agent": self.client.user_agent,
            "Accept": "application/json",
        }

        async with aiohttp.ClientSession(headers=headers) as session:
            tasks = [
                self._fetch_single(session, ticker, period)
                for ticker in tickers
            ]
            results = await asyncio.gather(*tasks)

        return {r.ticker: r for r in results}

    async def fetch_sp500(self, period: str = "annual") -> Dict[str, AsyncFetchResult]:
        """Fetch financials for all S&P 500 companies."""
        return await self.fetch_tickers(SP500_TICKERS, period)

    async def fetch_nasdaq100(self, period: str = "annual") -> Dict[str, AsyncFetchResult]:
        """Fetch financials for all NASDAQ 100 companies."""
        return await self.fetch_tickers(NASDAQ100_TICKERS, period)

    def to_dict(self, result: AsyncFetchResult) -> Dict[str, Any]:
        """Convert AsyncFetchResult to dictionary format."""
        return {
            "ticker": result.ticker,
            "name": result.name,
            "cik": result.cik,
            "income_statement": result.income_statement,
            "balance_sheet": result.balance_sheet,
            "cash_flow": result.cash_flow,
            "status": result.status,
            "error": result.error,
        }


def run_async_fetch(
    client: SECClient,
    tickers: List[str],
    period: str = "annual",
    max_concurrent: int = 5,
    on_progress: Optional[Callable] = None
) -> Dict[str, Dict[str, Any]]:
    """
    Convenience function to run async fetch synchronously.

    Parameters
    ----------
    client : SECClient
        SEC API client
    tickers : list[str]
        List of ticker symbols
    period : str
        "annual" or "quarterly"
    max_concurrent : int
        Maximum concurrent requests
    on_progress : callable, optional
        Progress callback

    Returns
    -------
    dict
        Dictionary mapping ticker to financial data

    Examples
    --------
    >>> from secfin import SECClient
    >>> from secfin.async_batch import run_async_fetch
    >>> client = SECClient("MyApp contact@email.com")
    >>> results = run_async_fetch(client, ["AAPL", "MSFT", "GOOGL"])
    """
    fetcher = AsyncBatchFetcher(
        client,
        max_concurrent=max_concurrent,
        on_progress=on_progress
    )

    results = asyncio.run(fetcher.fetch_tickers(tickers, period))

    # Convert to dict format
    return {ticker: fetcher.to_dict(result) for ticker, result in results.items()}
