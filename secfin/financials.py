"""
Financial statement data classes.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import pandas as pd


@dataclass
class FinancialMetric:
    """A single financial metric with historical values."""
    name: str
    label: str
    values: List[Dict[str, Any]] = field(default_factory=list)

    def _sorted_values(self) -> List[Dict[str, Any]]:
        """Get values sorted by date descending (most recent first)."""
        return sorted(self.values, key=lambda x: x.get("end", ""), reverse=True)

    def latest(self) -> Optional[Dict[str, Any]]:
        """Get the most recent value."""
        if not self.values:
            return None
        sorted_vals = self._sorted_values()
        return sorted_vals[0] if sorted_vals else None

    def to_series(self) -> pd.Series:
        """Convert to pandas Series indexed by date."""
        if not self.values:
            return pd.Series(dtype=float)
        data = {v.get("end"): v.get("val") for v in self.values if v.get("end")}
        return pd.Series(data, name=self.name).sort_index()

    def ttm(self) -> Optional[float]:
        """
        Calculate Trailing Twelve Months (TTM) value.

        Sums the last 4 quarterly values to get an annualized figure.
        For balance sheet items (point-in-time), returns the latest value.

        Returns
        -------
        float or None
            TTM value, or None if insufficient data
        """
        if len(self.values) < 4:
            return None

        sorted_vals = self._sorted_values()

        # Get the 4 most recent values
        recent_four = sorted_vals[:4]

        # Check if these span roughly a year (allow some flexibility)
        try:
            dates = [datetime.strptime(v["end"], "%Y-%m-%d") for v in recent_four]
            date_range = (dates[0] - dates[-1]).days

            # If range is less than 270 days, these might be from same period
            # If range is more than 450 days, we're missing quarters
            if date_range < 270 or date_range > 450:
                # Likely annual data or incomplete - return latest
                latest = self.latest()
                return latest.get("val") if latest else None

        except (ValueError, KeyError):
            pass

        return sum(v.get("val", 0) for v in recent_four)

    def growth(self, periods: int = 1) -> Optional[float]:
        """
        Calculate year-over-year growth rate.

        Parameters
        ----------
        periods : int, default=1
            Number of periods back to compare (1 = YoY for annual data)

        Returns
        -------
        float or None
            Growth rate as decimal (0.1 = 10% growth), or None if insufficient data
        """
        sorted_vals = self._sorted_values()

        if len(sorted_vals) < periods + 1:
            return None

        current = sorted_vals[0].get("val")
        previous = sorted_vals[periods].get("val")

        if current is None or previous is None or previous == 0:
            return None

        return (current - previous) / abs(previous)

    def growth_rate(self) -> Optional[float]:
        """Alias for growth(). Returns YoY growth rate."""
        return self.growth(periods=1)

    def cagr(self, years: int = 5) -> Optional[float]:
        """
        Calculate Compound Annual Growth Rate.

        Parameters
        ----------
        years : int, default=5
            Number of years for CAGR calculation

        Returns
        -------
        float or None
            CAGR as decimal (0.1 = 10% CAGR), or None if insufficient data
        """
        sorted_vals = self._sorted_values()

        if len(sorted_vals) < years + 1:
            return None

        current = sorted_vals[0].get("val")
        past = sorted_vals[years].get("val")

        if current is None or past is None or past <= 0 or current <= 0:
            return None

        return (current / past) ** (1 / years) - 1

    def history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get historical values sorted by date (most recent first).

        Parameters
        ----------
        limit : int, default=10
            Maximum number of values to return

        Returns
        -------
        list[dict]
            List of historical values
        """
        return self._sorted_values()[:limit]

    def range(self, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """
        Get values within a date range.

        Parameters
        ----------
        start_date : str
            Start date (YYYY-MM-DD)
        end_date : str
            End date (YYYY-MM-DD)

        Returns
        -------
        list[dict]
            Values within the date range
        """
        return [
            v for v in self.values
            if v.get("end") and start_date <= v["end"] <= end_date
        ]

    def average(self, periods: int = 4) -> Optional[float]:
        """
        Calculate average of recent values.

        Parameters
        ----------
        periods : int, default=4
            Number of periods to average

        Returns
        -------
        float or None
            Average value, or None if insufficient data
        """
        sorted_vals = self._sorted_values()

        if len(sorted_vals) < periods:
            return None

        values = [v.get("val", 0) for v in sorted_vals[:periods]]
        return sum(values) / len(values)


@dataclass
class IncomeStatement:
    """
    Income Statement financial data.

    Attributes contain lists of historical values with date and amount.
    """
    revenue: FinancialMetric = field(default_factory=lambda: FinancialMetric("revenue", "Revenue"))
    cost_of_revenue: FinancialMetric = field(default_factory=lambda: FinancialMetric("cost_of_revenue", "Cost of Revenue"))
    gross_profit: FinancialMetric = field(default_factory=lambda: FinancialMetric("gross_profit", "Gross Profit"))
    research_and_development: FinancialMetric = field(default_factory=lambda: FinancialMetric("research_and_development", "R&D Expenses"))
    selling_general_admin: FinancialMetric = field(default_factory=lambda: FinancialMetric("selling_general_admin", "SG&A Expenses"))
    operating_expenses: FinancialMetric = field(default_factory=lambda: FinancialMetric("operating_expenses", "Operating Expenses"))
    operating_income: FinancialMetric = field(default_factory=lambda: FinancialMetric("operating_income", "Operating Income"))
    interest_expense: FinancialMetric = field(default_factory=lambda: FinancialMetric("interest_expense", "Interest Expense"))
    income_tax_expense: FinancialMetric = field(default_factory=lambda: FinancialMetric("income_tax_expense", "Income Tax Expense"))
    net_income: FinancialMetric = field(default_factory=lambda: FinancialMetric("net_income", "Net Income"))
    eps_basic: FinancialMetric = field(default_factory=lambda: FinancialMetric("eps_basic", "EPS (Basic)"))
    eps_diluted: FinancialMetric = field(default_factory=lambda: FinancialMetric("eps_diluted", "EPS (Diluted)"))
    shares_outstanding: FinancialMetric = field(default_factory=lambda: FinancialMetric("shares_outstanding", "Shares Outstanding"))

    def to_dataframe(self) -> pd.DataFrame:
        """Convert to pandas DataFrame with dates as index."""
        metrics = [
            self.revenue, self.cost_of_revenue, self.gross_profit,
            self.research_and_development, self.selling_general_admin,
            self.operating_expenses, self.operating_income,
            self.interest_expense, self.income_tax_expense,
            self.net_income, self.eps_basic, self.eps_diluted,
            self.shares_outstanding
        ]
        series_list = [m.to_series() for m in metrics if m.values]
        if not series_list:
            return pd.DataFrame()
        df = pd.concat(series_list, axis=1)
        df.index = pd.to_datetime(df.index)
        return df.sort_index()

    def summary(self) -> Dict[str, Any]:
        """Get a summary of the latest values."""
        return {
            "revenue": self.revenue.latest(),
            "gross_profit": self.gross_profit.latest(),
            "operating_income": self.operating_income.latest(),
            "net_income": self.net_income.latest(),
            "eps_diluted": self.eps_diluted.latest(),
            "shares_outstanding": self.shares_outstanding.latest(),
        }

    def gross_margin(self) -> Optional[float]:
        """Calculate gross margin (gross profit / revenue)."""
        gp = self.gross_profit.latest()
        rev = self.revenue.latest()
        if gp and rev and rev.get("val", 0) != 0:
            return gp.get("val", 0) / rev.get("val")
        return None

    def operating_margin(self) -> Optional[float]:
        """Calculate operating margin (operating income / revenue)."""
        oi = self.operating_income.latest()
        rev = self.revenue.latest()
        if oi and rev and rev.get("val", 0) != 0:
            return oi.get("val", 0) / rev.get("val")
        return None

    def net_margin(self) -> Optional[float]:
        """Calculate net margin (net income / revenue)."""
        ni = self.net_income.latest()
        rev = self.revenue.latest()
        if ni and rev and rev.get("val", 0) != 0:
            return ni.get("val", 0) / rev.get("val")
        return None


@dataclass
class BalanceSheet:
    """
    Balance Sheet financial data.
    """
    total_assets: FinancialMetric = field(default_factory=lambda: FinancialMetric("total_assets", "Total Assets"))
    current_assets: FinancialMetric = field(default_factory=lambda: FinancialMetric("current_assets", "Current Assets"))
    total_liabilities: FinancialMetric = field(default_factory=lambda: FinancialMetric("total_liabilities", "Total Liabilities"))
    current_liabilities: FinancialMetric = field(default_factory=lambda: FinancialMetric("current_liabilities", "Current Liabilities"))
    stockholders_equity: FinancialMetric = field(default_factory=lambda: FinancialMetric("stockholders_equity", "Stockholders Equity"))
    cash: FinancialMetric = field(default_factory=lambda: FinancialMetric("cash", "Cash and Equivalents"))
    inventory: FinancialMetric = field(default_factory=lambda: FinancialMetric("inventory", "Inventory"))
    accounts_receivable: FinancialMetric = field(default_factory=lambda: FinancialMetric("accounts_receivable", "Accounts Receivable"))
    long_term_debt: FinancialMetric = field(default_factory=lambda: FinancialMetric("long_term_debt", "Long-term Debt"))
    short_term_debt: FinancialMetric = field(default_factory=lambda: FinancialMetric("short_term_debt", "Short-term Debt"))

    def to_dataframe(self) -> pd.DataFrame:
        """Convert to pandas DataFrame with dates as index."""
        metrics = [
            self.total_assets, self.current_assets, self.total_liabilities,
            self.current_liabilities, self.stockholders_equity, self.cash,
            self.inventory, self.accounts_receivable, self.long_term_debt,
            self.short_term_debt
        ]
        series_list = [m.to_series() for m in metrics if m.values]
        if not series_list:
            return pd.DataFrame()
        df = pd.concat(series_list, axis=1)
        df.index = pd.to_datetime(df.index)
        return df.sort_index()

    def summary(self) -> Dict[str, Any]:
        """Get a summary of the latest values."""
        return {
            "total_assets": self.total_assets.latest(),
            "total_liabilities": self.total_liabilities.latest(),
            "stockholders_equity": self.stockholders_equity.latest(),
            "cash": self.cash.latest(),
            "long_term_debt": self.long_term_debt.latest(),
        }

    def current_ratio(self) -> Optional[float]:
        """Calculate current ratio (current assets / current liabilities)."""
        ca = self.current_assets.latest()
        cl = self.current_liabilities.latest()
        if ca and cl and cl.get("val", 0) != 0:
            return ca.get("val", 0) / cl.get("val")
        return None

    def debt_to_equity(self) -> Optional[float]:
        """Calculate debt-to-equity ratio (total liabilities / stockholders equity)."""
        tl = self.total_liabilities.latest()
        eq = self.stockholders_equity.latest()
        if tl and eq and eq.get("val", 0) != 0:
            return tl.get("val", 0) / eq.get("val")
        return None

    def debt_ratio(self) -> Optional[float]:
        """Calculate debt ratio (total liabilities / total assets)."""
        tl = self.total_liabilities.latest()
        ta = self.total_assets.latest()
        if tl and ta and ta.get("val", 0) != 0:
            return tl.get("val", 0) / ta.get("val")
        return None


@dataclass
class CashFlow:
    """
    Cash Flow Statement financial data.
    """
    operating_cash_flow: FinancialMetric = field(default_factory=lambda: FinancialMetric("operating_cash_flow", "Operating Cash Flow"))
    investing_cash_flow: FinancialMetric = field(default_factory=lambda: FinancialMetric("investing_cash_flow", "Investing Cash Flow"))
    financing_cash_flow: FinancialMetric = field(default_factory=lambda: FinancialMetric("financing_cash_flow", "Financing Cash Flow"))
    capital_expenditures: FinancialMetric = field(default_factory=lambda: FinancialMetric("capital_expenditures", "Capital Expenditures"))
    dividends_paid: FinancialMetric = field(default_factory=lambda: FinancialMetric("dividends_paid", "Dividends Paid"))
    free_cash_flow: FinancialMetric = field(default_factory=lambda: FinancialMetric("free_cash_flow", "Free Cash Flow"))

    def to_dataframe(self) -> pd.DataFrame:
        """Convert to pandas DataFrame with dates as index."""
        metrics = [
            self.operating_cash_flow, self.investing_cash_flow,
            self.financing_cash_flow, self.capital_expenditures,
            self.dividends_paid, self.free_cash_flow
        ]
        series_list = [m.to_series() for m in metrics if m.values]
        if not series_list:
            return pd.DataFrame()
        df = pd.concat(series_list, axis=1)
        df.index = pd.to_datetime(df.index)
        return df.sort_index()

    def summary(self) -> Dict[str, Any]:
        """Get a summary of the latest values."""
        return {
            "operating_cash_flow": self.operating_cash_flow.latest(),
            "investing_cash_flow": self.investing_cash_flow.latest(),
            "financing_cash_flow": self.financing_cash_flow.latest(),
            "free_cash_flow": self.free_cash_flow.latest(),
        }
