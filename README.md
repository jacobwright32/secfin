# secfin

[![PyPI version](https://badge.fury.io/py/secfin.svg)](https://pypi.org/project/secfin/)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Downloads](https://static.pepy.tech/badge/secfin)](https://pepy.tech/project/secfin)

**Free financial data for Python.** Fetch income statements, balance sheets, and cash flow statements for any US public company directly from SEC EDGAR.

No API keys. No subscriptions. Just `pip install secfin`.

## Why secfin?

- **100% Free** - Uses SEC's public EDGAR API (no API keys required)
- **Complete Financial Statements** - Income Statement, Balance Sheet, Cash Flow
- **Built-in Analytics** - TTM, growth rates, CAGR, margins, ratios
- **Batch Processing** - Fetch entire indices (S&P 500, NASDAQ 100)
- **Async Support** - Fast concurrent fetching for large datasets
- **Smart Caching** - Automatic disk caching to reduce API calls
- **Pandas Integration** - Export everything to DataFrames

## Installation

```bash
pip install secfin
```

## Quick Start

```python
from secfin import SECClient, Company

# Initialize client (SEC requires User-Agent with contact info)
client = SECClient("MyApp contact@email.com")

# Get Apple's financials
company = Company("AAPL", client)

# Income Statement
income = company.get_income_statement()
print(f"Revenue: ${income.revenue.latest()['val']:,.0f}")
print(f"Net Income: ${income.net_income.latest()['val']:,.0f}")
print(f"Net Margin: {income.net_margin():.1%}")

# Balance Sheet
balance = company.get_balance_sheet()
print(f"Total Assets: ${balance.total_assets.latest()['val']:,.0f}")
print(f"Current Ratio: {balance.current_ratio():.2f}")

# Cash Flow
cashflow = company.get_cash_flow()
print(f"Free Cash Flow: ${cashflow.free_cash_flow.latest()['val']:,.0f}")
```

**Output:**
```
Revenue: $383,285,000,000
Net Income: $96,995,000,000
Net Margin: 25.3%
Total Assets: $352,583,000,000
Current Ratio: 0.99
Free Cash Flow: $99,584,000,000
```

## Features

### Financial Statements

| Statement | Metrics |
|-----------|---------|
| **Income Statement** | Revenue, Cost of Revenue, Gross Profit, R&D, SG&A, Operating Income, Net Income, EPS, Shares Outstanding |
| **Balance Sheet** | Total Assets, Current Assets, Total Liabilities, Current Liabilities, Equity, Cash, Inventory, Debt |
| **Cash Flow** | Operating, Investing, Financing Cash Flows, CapEx, Dividends, Free Cash Flow |

### Financial Analytics

```python
income = company.get_income_statement()

# Trailing Twelve Months
ttm_revenue = income.revenue.ttm()

# Year-over-Year Growth
yoy_growth = income.revenue.growth()  # Returns decimal (0.1 = 10%)

# 5-Year CAGR
cagr = income.revenue.cagr(years=5)

# Profitability Margins
gross_margin = income.gross_margin()
operating_margin = income.operating_margin()
net_margin = income.net_margin()

# Balance Sheet Ratios
balance = company.get_balance_sheet()
current_ratio = balance.current_ratio()
debt_to_equity = balance.debt_to_equity()
```

### Batch Fetching

Fetch financials for entire indices:

```python
from secfin import SECClient, BatchFetcher

client = SECClient("MyApp contact@email.com")
fetcher = BatchFetcher(client)

# Fetch all S&P 500 companies
results = fetcher.fetch_sp500()

# Export to DataFrame
df = fetcher.summary_dataframe(results)
print(df[['ticker', 'name', 'revenue', 'net_income']].head())
```

### Async Batch Fetching

3-5x faster for large ticker lists:

```python
from secfin import SECClient, run_async_fetch

client = SECClient("MyApp contact@email.com")
results = run_async_fetch(client, ["AAPL", "MSFT", "GOOGL", "AMZN", "META"])
```

### Earnings Calendar

```python
# Last earnings
last = company.last_earnings()
print(f"Last Filing: {last['date']} ({last['form_type']})")

# Next earnings (estimated)
next_e = company.next_earnings()
print(f"Next Expected: {next_e['date']}")

# Historical earnings dates
history = company.earnings_history(limit=10)
```

### Export to Pandas

```python
# Full historical data as DataFrame
df = company.get_income_statement().to_dataframe()

# Company summary
summary = company.summary()
```

## Annual vs Quarterly Data

```python
# Annual data (10-K filings)
annual = company.get_income_statement(period="annual")

# Quarterly data (10-Q filings)
quarterly = company.get_income_statement(period="quarterly")

# Calculate TTM from quarterly data
ttm_revenue = quarterly.revenue.ttm()
```

## Caching

Responses are cached locally (default: 24 hours) to reduce API calls:

```python
# Custom cache TTL (1 hour)
client = SECClient("MyApp contact@email.com", cache_ttl=3600)

# Disable caching
client = SECClient("MyApp contact@email.com", cache_enabled=False)

# Clear cache
client.clear_cache()

# View cache stats
print(client.cache_stats())
# {'files': 10, 'size_bytes': 5000000, 'size_mb': 4.77}
```

## Rate Limiting

The client automatically respects SEC's rate limit (10 requests/second). No configuration needed.

## Available Indices

| Index | Method | Companies |
|-------|--------|-----------|
| S&P 500 | `fetch_sp500()` | ~500 |
| NASDAQ 100 | `fetch_nasdaq100()` | ~100 |
| Russell 2000 | `fetch_russell2000(tickers)` | ~2000 (requires ticker list) |

## Requirements

- Python 3.9+
- requests
- pandas
- aiohttp (for async fetching)

## Data Source

All data comes from the [SEC EDGAR](https://www.sec.gov/edgar/searchedgar/companysearch) database via their public API. The SEC requires a User-Agent header with contact information for all API requests.

## License

MIT

## Links

- [PyPI](https://pypi.org/project/secfin/)
- [GitHub](https://github.com/jacobwright32/secfin)
- [SEC EDGAR API Documentation](https://www.sec.gov/edgar/sec-api-documentation)
