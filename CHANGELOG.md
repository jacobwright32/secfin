# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-02-01

### Added

- **Comprehensive NumPy-style Documentation**: All modules, classes, and functions
  now have extensive documentation following NumPy docstring conventions
- **Financial Metrics Guide**: Added detailed explanations of all financial metrics
  including their formulas, interpretation, and typical use cases
- **Module-level Documentation**: Each module includes overview, examples, and
  cross-references to related components

### Changed

- Status upgraded from Alpha to Production/Stable
- All public APIs are now fully documented with Parameters, Returns, Examples, and Notes
- Improved code organization with clearer structure and consistent style

### Documentation Highlights

- **financials.py**: 115+ line module docstring with complete Financial Metrics Guide
- **client.py**: Full SECClient documentation with all methods documented
- **company.py**: Comprehensive Company class docs with usage patterns
- **batch.py/async_batch.py**: Complete batch processing documentation
- **cache.py**: Disk caching with TTL management docs
- **earnings.py**: Earnings calendar and estimation docs
- **parser.py**: XBRL parsing and concept mapping documentation

## [0.2.0] - 2026-02-01

### Added

- **Disk Caching**: Automatic caching of SEC API responses (24-hour TTL default)
  - `cache_enabled`, `cache_ttl`, `cache_dir` parameters on `SECClient`
  - `clear_cache()` and `cache_stats()` methods
- **TTM Calculations**: `metric.ttm()` for trailing twelve months values
- **Growth Calculations**:
  - `metric.growth()` for year-over-year growth
  - `metric.cagr(years)` for compound annual growth rate
- **Financial Ratios**:
  - `IncomeStatement`: `gross_margin()`, `operating_margin()`, `net_margin()`
  - `BalanceSheet`: `current_ratio()`, `debt_to_equity()`, `debt_ratio()`
- **New Financial Metrics**:
  - R&D Expenses (`research_and_development`)
  - SG&A Expenses (`selling_general_admin`)
  - Interest Expense (`interest_expense`)
  - Income Tax Expense (`income_tax_expense`)
  - Shares Outstanding (`shares_outstanding`)
- **Async Batch Fetching**: `AsyncBatchFetcher` and `run_async_fetch()` for concurrent requests
- **FinancialMetric Methods**: `history()`, `range()`, `average()`

### Fixed

- Free cash flow calculation now correctly handles CapEx sign
- Deduplicate values when multiple XBRL concepts map to same field

### Changed

- Removed unused imports across all modules
- `aiohttp` added as dependency for async support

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
