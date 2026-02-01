"""
Shared test fixtures for secfin tests.
"""

import pytest
from secfin import SECClient
from secfin.financials import FinancialMetric, IncomeStatement, BalanceSheet, CashFlow
from secfin.earnings import EarningsDate, EarningsCalendar


# Test user agent for all tests
TEST_USER_AGENT = "TestApp test@example.com"


@pytest.fixture
def client():
    """Create a test SECClient instance."""
    return SECClient(TEST_USER_AGENT)


@pytest.fixture
def sample_financial_metric():
    """Create a sample FinancialMetric with test data."""
    return FinancialMetric(
        name="revenue",
        label="Revenue",
        values=[
            {"end": "2023-12-31", "val": 100000000, "filed": "2024-02-15"},
            {"end": "2022-12-31", "val": 90000000, "filed": "2023-02-15"},
            {"end": "2021-12-31", "val": 80000000, "filed": "2022-02-15"},
        ]
    )


@pytest.fixture
def empty_financial_metric():
    """Create an empty FinancialMetric."""
    return FinancialMetric(name="empty", label="Empty", values=[])


@pytest.fixture
def sample_income_statement(sample_financial_metric):
    """Create a sample IncomeStatement with test data."""
    stmt = IncomeStatement()
    stmt.revenue = sample_financial_metric
    stmt.net_income = FinancialMetric(
        name="net_income",
        label="Net Income",
        values=[
            {"end": "2023-12-31", "val": 20000000},
            {"end": "2022-12-31", "val": 18000000},
        ]
    )
    return stmt


@pytest.fixture
def sample_balance_sheet():
    """Create a sample BalanceSheet with test data."""
    stmt = BalanceSheet()
    stmt.total_assets = FinancialMetric(
        name="total_assets",
        label="Total Assets",
        values=[
            {"end": "2023-12-31", "val": 500000000},
            {"end": "2022-12-31", "val": 450000000},
        ]
    )
    stmt.cash = FinancialMetric(
        name="cash",
        label="Cash",
        values=[
            {"end": "2023-12-31", "val": 50000000},
            {"end": "2022-12-31", "val": 40000000},
        ]
    )
    return stmt


@pytest.fixture
def sample_cash_flow():
    """Create a sample CashFlow with test data."""
    stmt = CashFlow()
    stmt.operating_cash_flow = FinancialMetric(
        name="operating_cash_flow",
        label="Operating Cash Flow",
        values=[
            {"end": "2023-12-31", "val": 30000000},
            {"end": "2022-12-31", "val": 25000000},
        ]
    )
    stmt.free_cash_flow = FinancialMetric(
        name="free_cash_flow",
        label="Free Cash Flow",
        values=[
            {"end": "2023-12-31", "val": 15000000},
            {"end": "2022-12-31", "val": 12000000},
        ]
    )
    return stmt


@pytest.fixture
def sample_earnings_dates():
    """Create sample earnings dates."""
    return [
        EarningsDate(
            date="2024-01-30",
            period_end="2023-12-31",
            form_type="10-K",
            fiscal_year=2023,
            fiscal_quarter="FY"
        ),
        EarningsDate(
            date="2023-10-30",
            period_end="2023-09-30",
            form_type="10-Q",
            fiscal_year=2024,
            fiscal_quarter="Q3"
        ),
        EarningsDate(
            date="2023-07-30",
            period_end="2023-06-30",
            form_type="10-Q",
            fiscal_year=2024,
            fiscal_quarter="Q2"
        ),
        EarningsDate(
            date="2023-04-30",
            period_end="2023-03-31",
            form_type="10-Q",
            fiscal_year=2024,
            fiscal_quarter="Q1"
        ),
    ]


@pytest.fixture
def sample_earnings_calendar(sample_earnings_dates):
    """Create a sample EarningsCalendar."""
    return EarningsCalendar(
        ticker="TEST",
        company_name="Test Company Inc.",
        historical=sample_earnings_dates,
        fiscal_year_end="December"
    )


@pytest.fixture
def mock_company_facts():
    """Create mock SEC company facts response."""
    return {
        "cik": 320193,
        "entityName": "Test Company Inc.",
        "facts": {
            "us-gaap": {
                "Revenues": {
                    "label": "Revenues",
                    "units": {
                        "USD": [
                            {
                                "end": "2023-12-31",
                                "val": 100000000,
                                "accn": "0000320193-24-000001",
                                "fy": 2023,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2024-02-15",
                            },
                            {
                                "end": "2023-09-30",
                                "val": 25000000,
                                "accn": "0000320193-23-000003",
                                "fy": 2024,
                                "fp": "Q3",
                                "form": "10-Q",
                                "filed": "2023-10-30",
                            },
                        ]
                    }
                },
                "NetIncomeLoss": {
                    "label": "Net Income",
                    "units": {
                        "USD": [
                            {
                                "end": "2023-12-31",
                                "val": 20000000,
                                "fy": 2023,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2024-02-15",
                            },
                        ]
                    }
                },
                "Assets": {
                    "label": "Assets",
                    "units": {
                        "USD": [
                            {
                                "end": "2023-12-31",
                                "val": 500000000,
                                "fy": 2023,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2024-02-15",
                            },
                        ]
                    }
                },
            }
        }
    }
