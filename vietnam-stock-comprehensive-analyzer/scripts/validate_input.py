#!/usr/bin/env python3
"""
validate_input.py
-----------------
Validate and sanitize user-supplied financial data before analysis.
Checks for missing fields, out-of-range values, and data consistency.

Usage:
    python validate_input.py --input data.json
    python validate_input.py --interactive
"""

import json
import argparse
import sys
from dataclasses import dataclass, field
from typing import List, Optional, Any


@dataclass
class ValidationIssue:
    severity: str  # "ERROR" | "WARNING" | "INFO"
    field: str
    message: str


@dataclass
class ValidationResult:
    is_valid: bool
    issues: List[ValidationIssue] = field(default_factory=list)

    def errors(self):
        return [i for i in self.issues if i.severity == "ERROR"]

    def warnings(self):
        return [i for i in self.issues if i.severity == "WARNING"]

    def print_report(self):
        if not self.issues:
            print("✅ Validation passed — no issues found.")
            return

        errors = self.errors()
        warnings = self.warnings()
        infos = [i for i in self.issues if i.severity == "INFO"]

        if errors:
            print(f"\n❌ ERRORS ({len(errors)}) — Must fix before analysis:")
            for e in errors:
                print(f"  [{e.field}] {e.message}")

        if warnings:
            print(f"\n⚠️  WARNINGS ({len(warnings)}) — Review recommended:")
            for w in warnings:
                print(f"  [{w.field}] {w.message}")

        if infos:
            print(f"\nℹ️  INFO ({len(infos)}):")
            for i in infos:
                print(f"  [{i.field}] {i.message}")

        print(f"\n{'✅ Valid (with warnings)' if not errors else '❌ Invalid — fix errors above'}")


def add_issue(result: ValidationResult, severity: str, field: str, msg: str):
    result.issues.append(ValidationIssue(severity=severity, field=field, message=msg))
    if severity == "ERROR":
        result.is_valid = False


def get_nested(data: dict, *keys) -> Optional[Any]:
    """Safely get nested dict value."""
    current = data
    for key in keys:
        if not isinstance(current, dict) or key not in current:
            return None
        current = current[key]
    return current


def validate_ticker(data: dict, result: ValidationResult):
    ticker = data.get("ticker")
    if not ticker:
        add_issue(result, "ERROR", "ticker", "Ticker symbol is required")
        return
    if not isinstance(ticker, str):
        add_issue(result, "ERROR", "ticker", "Ticker must be a string")
        return
    if len(ticker) > 10:
        add_issue(result, "WARNING", "ticker", f"Ticker '{ticker}' seems long — verify")
    ticker_upper = ticker.upper()
    if ticker != ticker_upper:
        add_issue(result, "INFO", "ticker", f"Ticker should be uppercase: '{ticker_upper}'")


def validate_income_statement(data: dict, result: ValidationResult):
    inc = data.get("income_statement")
    if not inc:
        add_issue(result, "WARNING", "income_statement", "No income statement data provided — fundamental analysis will be limited")
        return

    required = ["revenue", "net_profit"]
    for field_name in required:
        if inc.get(field_name) is None:
            add_issue(result, "ERROR", f"income_statement.{field_name}", f"'{field_name}' is required for ratio calculation")

    revenue = inc.get("revenue", 0)
    net_profit = inc.get("net_profit")
    gross_profit = inc.get("gross_profit")
    ebit = inc.get("ebit")
    shares = inc.get("shares_outstanding")

    # Sanity checks
    if revenue is not None and revenue <= 0:
        add_issue(result, "ERROR", "income_statement.revenue", "Revenue must be positive")

    if net_profit is not None and gross_profit is not None:
        if net_profit > gross_profit:
            add_issue(result, "WARNING", "income_statement",
                      f"Net profit ({net_profit:,.0f}) > Gross profit ({gross_profit:,.0f}) — unusual, verify data")

    if revenue and net_profit is not None:
        margin = net_profit / revenue
        if margin > 0.80:
            add_issue(result, "WARNING", "income_statement.net_margin",
                      f"Net margin {margin:.1%} > 80% — extremely high, verify (banks may have different revenue definition)")
        if margin < -0.50:
            add_issue(result, "WARNING", "income_statement.net_margin",
                      f"Net margin {margin:.1%} < -50% — large losses, ensure this is correct")

    if shares is not None and shares <= 0:
        add_issue(result, "ERROR", "income_statement.shares_outstanding", "Shares outstanding must be positive")

    if ebit is not None and ebit > (gross_profit or float('inf')):
        add_issue(result, "WARNING", "income_statement.ebit",
                  "EBIT > Gross Profit is unusual — verify OPEX data")


def validate_balance_sheet(data: dict, result: ValidationResult):
    bal = data.get("balance_sheet")
    if not bal:
        add_issue(result, "WARNING", "balance_sheet", "No balance sheet data — leverage ratios cannot be computed")
        return

    total_assets = bal.get("total_assets")
    total_equity = bal.get("total_equity")
    total_debt = bal.get("total_debt", 0)
    cash = bal.get("cash", 0)

    if total_assets is not None and total_assets <= 0:
        add_issue(result, "ERROR", "balance_sheet.total_assets", "Total assets must be positive")

    if total_equity is not None and total_equity <= 0:
        add_issue(result, "WARNING", "balance_sheet.total_equity",
                  "Negative or zero equity — company may be technically insolvent; verify")

    # Basic accounting check: Assets ≈ Liabilities + Equity
    if total_assets and total_equity and total_debt:
        implied_liab = total_assets - total_equity
        if abs(implied_liab - total_debt) / total_assets > 0.30:
            add_issue(result, "WARNING", "balance_sheet",
                      f"Balance sheet may not balance: Assets={total_assets:,.0f}, Equity={total_equity:,.0f}, "
                      f"Debt={total_debt:,.0f}. Verify other liabilities are included.")

    if cash and total_assets and cash > total_assets:
        add_issue(result, "ERROR", "balance_sheet.cash", "Cash cannot exceed total assets")


def validate_market_data(data: dict, result: ValidationResult):
    mkt = data.get("market_data")
    if not mkt:
        add_issue(result, "WARNING", "market_data", "No market data — valuation ratios (P/E, P/B) cannot be computed")
        return

    price = mkt.get("price")
    market_cap = mkt.get("market_cap")

    if price is not None and price <= 0:
        add_issue(result, "ERROR", "market_data.price", "Stock price must be positive")

    if market_cap is not None and market_cap <= 0:
        add_issue(result, "ERROR", "market_data.market_cap", "Market cap must be positive")

    # Cross-check price vs market cap
    shares = get_nested(data, "income_statement", "shares_outstanding")
    if price and market_cap and shares:
        implied_cap = price * shares / 1e3  # shares in millions, price in VND → VND bn
        ratio = abs(implied_cap - market_cap) / market_cap
        if ratio > 0.10:
            add_issue(result, "WARNING", "market_data",
                      f"Market cap ({market_cap:,.0f} tỷ) vs implied cap from price×shares "
                      f"({implied_cap:,.0f} tỷ) differ by {ratio:.1%} — check shares outstanding unit (millions?)")


def validate_cash_flow(data: dict, result: ValidationResult):
    cf = data.get("cash_flow")
    if not cf:
        add_issue(result, "INFO", "cash_flow", "No cash flow data — FCF yield cannot be computed")
        return

    cfo = cf.get("cfo")
    capex = cf.get("capex", 0)
    fcf_stated = cf.get("free_cash_flow")

    if cfo is not None and fcf_stated is not None and capex is not None:
        fcf_computed = cfo - capex
        if abs(fcf_computed - fcf_stated) > max(abs(fcf_stated) * 0.05, 1):
            add_issue(result, "WARNING", "cash_flow.free_cash_flow",
                      f"FCF stated ({fcf_stated:,.0f}) differs from CFO - CAPEX ({fcf_computed:,.0f}) — using computed value")

    # Verify CFO sign — extreme negative CFO for profitable companies
    net_profit = get_nested(data, "income_statement", "net_profit")
    if cfo is not None and net_profit and net_profit > 0 and cfo < -net_profit:
        add_issue(result, "WARNING", "cash_flow.cfo",
                  "CFO is significantly negative despite positive net profit — verify working capital movements")


def validate_data(data: dict) -> ValidationResult:
    """Run all validation checks."""
    result = ValidationResult(is_valid=True)

    if not isinstance(data, dict):
        add_issue(result, "ERROR", "root", "Input must be a JSON object")
        return result

    validate_ticker(data, result)
    validate_income_statement(data, result)
    validate_balance_sheet(data, result)
    validate_market_data(data, result)
    validate_cash_flow(data, result)

    # Period check
    period = data.get("period")
    if not period:
        add_issue(result, "INFO", "period", "No period specified — add 'period' field (e.g., '2024', 'Q3/2024')")

    return result


def main():
    parser = argparse.ArgumentParser(description="Validate financial data for Vietnam stock analysis")
    parser.add_argument("--input", "-i", help="Path to JSON input file")
    parser.add_argument("--demo", action="store_true", help="Run with demo data containing intentional issues")
    args = parser.parse_args()

    if args.demo:
        # Intentionally flawed data for demo
        data = {
            "ticker": "vcb",           # lowercase — INFO
            "period": "2024",
            "income_statement": {
                "revenue": 55200,
                "gross_profit": 20000,
                "net_profit": 27500,   # net > gross — WARNING
                "shares_outstanding": 3564,
            },
            "balance_sheet": {
                "total_assets": 1800000,
                "total_equity": 180000,
                "total_debt": 120000,
                "cash": 1900000,       # cash > assets — ERROR
            },
            "market_data": {
                "price": 89500,
                "market_cap": 100,     # way too small — WARNING
            },
        }
    elif args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        print("Provide --input <file.json> or use --demo to test with sample data.")
        parser.print_help()
        sys.exit(0)

    result = validate_data(data)
    result.print_report()

    sys.exit(0 if result.is_valid else 1)


if __name__ == "__main__":
    main()
