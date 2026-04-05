#!/usr/bin/env python3
"""
calculate_ratios.py
-------------------
Compute key financial ratios for Vietnam stock analysis.

Usage:
    python calculate_ratios.py --input financials.json
    python calculate_ratios.py --interactive

Input JSON format:
{
  "ticker": "VCB",
  "period": "2024",
  "income_statement": {
    "revenue": 55200,          # VND billion
    "gross_profit": 42000,
    "ebit": 37800,
    "ebitda": 40200,
    "interest_expense": 2100,
    "pbt": 35700,
    "net_profit": 27500,
    "shares_outstanding": 3564  # millions
  },
  "balance_sheet": {
    "total_assets": 1800000,
    "total_equity": 180000,
    "total_debt": 120000,
    "cash": 45000,
    "current_assets": 450000,
    "current_liabilities": 380000,
    "inventory": 0,            # 0 for banks
    "receivables": 35000
  },
  "cash_flow": {
    "cfo": 32000,
    "capex": 4500,
    "free_cash_flow": 27500    # or computed as cfo - capex
  },
  "market_data": {
    "price": 89500,            # VND per share (current price)
    "market_cap": 318000       # VND billion
  }
}
"""

import json
import sys
import argparse
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class FinancialRatios:
    ticker: str
    period: str
    # Profitability
    gross_margin: Optional[float] = None
    ebit_margin: Optional[float] = None
    ebitda_margin: Optional[float] = None
    net_margin: Optional[float] = None
    roe: Optional[float] = None
    roa: Optional[float] = None
    # Valuation
    pe: Optional[float] = None
    pb: Optional[float] = None
    ev_ebitda: Optional[float] = None
    ps: Optional[float] = None
    earnings_yield: Optional[float] = None
    # Leverage
    debt_equity: Optional[float] = None
    net_debt_ebitda: Optional[float] = None
    interest_coverage: Optional[float] = None
    current_ratio: Optional[float] = None
    # Efficiency
    asset_turnover: Optional[float] = None
    receivable_days: Optional[float] = None
    inventory_days: Optional[float] = None
    # Cash Flow
    fcf_yield: Optional[float] = None
    cfo_to_net_income: Optional[float] = None
    # Per Share
    eps: Optional[float] = None
    bvps: Optional[float] = None


def safe_div(numerator, denominator, default=None):
    """Safe division returning default if denominator is zero or None."""
    if denominator is None or denominator == 0:
        return default
    if numerator is None:
        return default
    return numerator / denominator


def calculate_ratios(data: dict) -> FinancialRatios:
    """Calculate all financial ratios from input data dict."""
    ticker = data.get("ticker", "UNKNOWN")
    period = data.get("period", "N/A")
    inc = data.get("income_statement", {})
    bal = data.get("balance_sheet", {})
    cf = data.get("cash_flow", {})
    mkt = data.get("market_data", {})

    ratios = FinancialRatios(ticker=ticker, period=period)

    rev = inc.get("revenue")
    gp = inc.get("gross_profit")
    ebit = inc.get("ebit")
    ebitda = inc.get("ebitda")
    interest = inc.get("interest_expense", 0)
    np_ = inc.get("net_profit")
    shares = inc.get("shares_outstanding")  # millions

    total_assets = bal.get("total_assets")
    total_equity = bal.get("total_equity")
    total_debt = bal.get("total_debt", 0)
    cash = bal.get("cash", 0)
    curr_assets = bal.get("current_assets")
    curr_liab = bal.get("current_liabilities")
    inventory = bal.get("inventory", 0)
    receivables = bal.get("receivables", 0)

    cfo = cf.get("cfo")
    capex = cf.get("capex", 0)
    fcf = cf.get("free_cash_flow") or (
        (cfo - capex) if cfo is not None else None
    )

    price = mkt.get("price")        # VND per share
    market_cap = mkt.get("market_cap")

    # --- Profitability ---
    ratios.gross_margin = safe_div(gp, rev)
    ratios.ebit_margin = safe_div(ebit, rev)
    ratios.ebitda_margin = safe_div(ebitda, rev)
    ratios.net_margin = safe_div(np_, rev)
    ratios.roe = safe_div(np_, total_equity)
    ratios.roa = safe_div(np_, total_assets)

    # --- Per Share ---
    shares_units = (shares * 1e6) if shares else None  # convert M to units
    # Convert np_ from VND billion to VND: np_ * 1e9
    ratios.eps = safe_div((np_ * 1e9) if np_ else None, shares_units)
    # bvps: total_equity (VND bn) * 1e9 / shares_units
    ratios.bvps = safe_div(
        (total_equity * 1e9) if total_equity else None, shares_units
    )

    # --- Valuation ---
    eps_vnd = ratios.eps
    ratios.pe = safe_div(price, eps_vnd) if eps_vnd and eps_vnd > 0 else None
    ratios.earnings_yield = safe_div(1, ratios.pe) if ratios.pe else None

    bvps_vnd = ratios.bvps
    ratios.pb = safe_div(price, bvps_vnd) if bvps_vnd and bvps_vnd > 0 else None

    # EV = Market Cap (bn) + Net Debt (bn)
    net_debt = total_debt - cash if total_debt is not None else None
    ev = (market_cap + net_debt) if market_cap and net_debt is not None else None
    ratios.ev_ebitda = safe_div(ev, ebitda)

    # P/S: market_cap / revenue (both in VND bn)
    ratios.ps = safe_div(market_cap, rev)

    # --- Leverage ---
    ratios.debt_equity = safe_div(total_debt, total_equity)
    ratios.net_debt_ebitda = safe_div(net_debt, ebitda)
    ratios.interest_coverage = safe_div(ebit, interest) if interest and interest > 0 else None
    ratios.current_ratio = safe_div(curr_assets, curr_liab)

    # --- Efficiency ---
    ratios.asset_turnover = safe_div(rev, total_assets)
    # Receivable days = receivables / (revenue / 365)
    ratios.receivable_days = safe_div(receivables * 365, rev)
    # Inventory days = inventory / (COGS / 365); COGS = rev - gp
    cogs = (rev - gp) if rev and gp else None
    ratios.inventory_days = safe_div(inventory * 365, cogs) if cogs and cogs > 0 else None

    # --- Cash Flow ---
    # FCF yield = FCF / Market Cap
    ratios.fcf_yield = safe_div(fcf, market_cap)
    ratios.cfo_to_net_income = safe_div(cfo, np_)

    return ratios


def format_ratio(value, fmt="pct", label=""):
    """Format a ratio value for display."""
    if value is None:
        return "N/A"
    if fmt == "pct":
        return f"{value * 100:.1f}%"
    elif fmt == "x":
        return f"{value:.1f}x"
    elif fmt == "vnd":
        return f"{value:,.0f} VND"
    elif fmt == "days":
        return f"{value:.0f} days"
    return f"{value:.2f}"


def print_report(ratios: FinancialRatios):
    """Print formatted ratio report."""
    print(f"\n{'='*60}")
    print(f"  FINANCIAL RATIOS: {ratios.ticker} | Period: {ratios.period}")
    print(f"{'='*60}")

    print("\n📈 PROFITABILITY")
    print(f"  Gross Margin       : {format_ratio(ratios.gross_margin, 'pct')}")
    print(f"  EBIT Margin        : {format_ratio(ratios.ebit_margin, 'pct')}")
    print(f"  EBITDA Margin      : {format_ratio(ratios.ebitda_margin, 'pct')}")
    print(f"  Net Profit Margin  : {format_ratio(ratios.net_margin, 'pct')}")
    print(f"  ROE                : {format_ratio(ratios.roe, 'pct')}")
    print(f"  ROA                : {format_ratio(ratios.roa, 'pct')}")

    print("\n💰 VALUATION")
    print(f"  EPS                : {format_ratio(ratios.eps, 'vnd')}")
    print(f"  BVPS               : {format_ratio(ratios.bvps, 'vnd')}")
    print(f"  P/E                : {format_ratio(ratios.pe, 'x')}")
    print(f"  P/B                : {format_ratio(ratios.pb, 'x')}")
    print(f"  EV/EBITDA          : {format_ratio(ratios.ev_ebitda, 'x')}")
    print(f"  P/S                : {format_ratio(ratios.ps, 'x')}")
    print(f"  Earnings Yield     : {format_ratio(ratios.earnings_yield, 'pct')}")

    print("\n🏦 LEVERAGE")
    print(f"  Debt/Equity        : {format_ratio(ratios.debt_equity, 'x')}")
    print(f"  Net Debt/EBITDA    : {format_ratio(ratios.net_debt_ebitda, 'x')}")
    print(f"  Interest Coverage  : {format_ratio(ratios.interest_coverage, 'x')}")
    print(f"  Current Ratio      : {format_ratio(ratios.current_ratio, 'x')}")

    print("\n⚙️  EFFICIENCY")
    print(f"  Asset Turnover     : {format_ratio(ratios.asset_turnover, 'x')}")
    print(f"  Receivable Days    : {format_ratio(ratios.receivable_days, 'days')}")
    print(f"  Inventory Days     : {format_ratio(ratios.inventory_days, 'days')}")

    print("\n💵 CASH FLOW")
    print(f"  FCF Yield          : {format_ratio(ratios.fcf_yield, 'pct')}")
    print(f"  CFO / Net Income   : {format_ratio(ratios.cfo_to_net_income, 'x')}")
    print(f"{'='*60}\n")


def ratios_to_markdown(ratios: FinancialRatios) -> str:
    """Return ratios as a Markdown table."""
    rows = [
        ("**PROFITABILITY**", "", ""),
        ("Gross Margin", format_ratio(ratios.gross_margin, "pct"), ""),
        ("EBIT Margin", format_ratio(ratios.ebit_margin, "pct"), ""),
        ("Net Profit Margin", format_ratio(ratios.net_margin, "pct"), ""),
        ("ROE", format_ratio(ratios.roe, "pct"), ""),
        ("ROA", format_ratio(ratios.roa, "pct"), ""),
        ("**VALUATION**", "", ""),
        ("EPS", format_ratio(ratios.eps, "vnd"), ""),
        ("P/E", format_ratio(ratios.pe, "x"), ""),
        ("P/B", format_ratio(ratios.pb, "x"), ""),
        ("EV/EBITDA", format_ratio(ratios.ev_ebitda, "x"), ""),
        ("**LEVERAGE**", "", ""),
        ("Debt/Equity", format_ratio(ratios.debt_equity, "x"), ""),
        ("Interest Coverage", format_ratio(ratios.interest_coverage, "x"), ""),
        ("**EFFICIENCY**", "", ""),
        ("Asset Turnover", format_ratio(ratios.asset_turnover, "x"), ""),
        ("Receivable Days", format_ratio(ratios.receivable_days, "days"), ""),
        ("**CASH FLOW**", "", ""),
        ("FCF Yield", format_ratio(ratios.fcf_yield, "pct"), ""),
        ("CFO/Net Income", format_ratio(ratios.cfo_to_net_income, "x"), ""),
    ]

    md = f"## Financial Ratios — {ratios.ticker} ({ratios.period})\n\n"
    md += "| Metric | Value | Benchmark |\n"
    md += "|---|---|---|\n"
    for metric, value, bench in rows:
        md += f"| {metric} | {value} | {bench} |\n"
    return md


def main():
    parser = argparse.ArgumentParser(description="Calculate financial ratios for Vietnam stocks")
    parser.add_argument("--input", "-i", help="Path to JSON input file")
    parser.add_argument("--markdown", action="store_true", help="Output as Markdown table")
    args = parser.parse_args()

    if args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        # Demo data — VCB-like example
        data = {
            "ticker": "VCB",
            "period": "2024F",
            "income_statement": {
                "revenue": 55200,
                "gross_profit": 42000,
                "ebit": 37800,
                "ebitda": 40200,
                "interest_expense": 2100,
                "pbt": 35700,
                "net_profit": 27500,
                "shares_outstanding": 3564,
            },
            "balance_sheet": {
                "total_assets": 1800000,
                "total_equity": 180000,
                "total_debt": 120000,
                "cash": 45000,
                "current_assets": 450000,
                "current_liabilities": 380000,
                "inventory": 0,
                "receivables": 35000,
            },
            "cash_flow": {"cfo": 32000, "capex": 4500},
            "market_data": {"price": 89500, "market_cap": 318000},
        }

    ratios = calculate_ratios(data)

    if args.markdown:
        print(ratios_to_markdown(ratios))
    else:
        print_report(ratios)


if __name__ == "__main__":
    main()
