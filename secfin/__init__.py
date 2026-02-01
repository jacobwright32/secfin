"""
secfin - Fetch company financial records from SEC EDGAR
"""

__version__ = "0.2.0"

from .client import SECClient
from .company import Company
from .financials import IncomeStatement, BalanceSheet, CashFlow, FinancialMetric
from .batch import BatchFetcher
from .indices import IndexProvider, SP500_TICKERS, NASDAQ100_TICKERS
from .earnings import EarningsCalendar, EarningsDate
from .cache import DiskCache
from .async_batch import AsyncBatchFetcher, run_async_fetch

__all__ = [
    "SECClient",
    "Company",
    "IncomeStatement",
    "BalanceSheet",
    "CashFlow",
    "FinancialMetric",
    "BatchFetcher",
    "IndexProvider",
    "SP500_TICKERS",
    "NASDAQ100_TICKERS",
    "EarningsCalendar",
    "EarningsDate",
    "DiskCache",
    "AsyncBatchFetcher",
    "run_async_fetch",
]
