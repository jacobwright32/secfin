# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-02-01

### Added

- Initial release
- `SECClient` - HTTP client for SEC EDGAR API with rate limiting
- `Company` - High-level class for accessing company financial data
- Financial statements:
  - `IncomeStatement` - Revenue, Gross Profit, Operating Income, Net Income, EPS
  - `BalanceSheet` - Assets, Liabilities, Equity, Cash, Debt
  - `CashFlow` - Operating, Investing, Financing cash flows
- `BatchFetcher` - Bulk fetching for multiple companies
  - `fetch_sp500()` - Fetch all S&P 500 companies
  - `fetch_nasdaq100()` - Fetch all NASDAQ 100 companies
  - `fetch_russell2000()` - Fetch Russell 2000 (requires ticker list)
  - `fetch_tickers()` - Fetch custom list of tickers
- `EarningsCalendar` - Historical and estimated future earnings dates
- DataFrame export for all financial data
- Progress tracking callbacks for batch operations
- Index constituent lists (S&P 500, NASDAQ 100)
