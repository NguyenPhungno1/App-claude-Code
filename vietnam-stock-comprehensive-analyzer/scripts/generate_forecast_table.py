#!/usr/bin/env python3
"""
generate_forecast_table.py
--------------------------
Generate 3-scenario (Base/Best/Worst) × 3-year earnings forecast tables
for Vietnam stock analysis.

Usage:
    python generate_forecast_table.py --input forecast_config.json
    python generate_forecast_table.py  # uses demo config

Config JSON format:
{
  "ticker": "VCB",
  "base_year": 2024,
  "actual": {
    "revenue": 55200,     # VND billion
    "net_profit": 27500,
    "eps": 7720,          # VND
    "gross_margin": 0.761,
    "net_margin": 0.498,
    "shares_outstanding": 3564  # millions
  },
  "scenarios": {
    "base": {
      "revenue_growth": [0.15, 0.14, 0.13],   # Y+1, Y+2, Y+3
      "net_margin": [0.498, 0.502, 0.505],
      "description": "Tín dụng tăng 14-15%; NIM ổn định; COR bình thường hóa"
    },
    "best": {
      "revenue_growth": [0.18, 0.17, 0.15],
      "net_margin": [0.510, 0.515, 0.520],
      "description": "Tăng trưởng mạnh; NIM cải thiện; nâng hạng thị trường"
    },
    "worst": {
      "revenue_growth": [0.10, 0.09, 0.08],
      "net_margin": [0.470, 0.465, 0.460],
      "description": "Tín dụng thắt chặt; NIM thu hẹp; nợ xấu tăng"
    }
  },
  "probability": {"base": 0.55, "best": 0.25, "worst": 0.20}
}
"""

import json
import argparse
from typing import Dict, List


def project_scenario(
    actual: dict,
    growth_rates: List[float],
    net_margins: List[float],
    base_year: int,
) -> List[dict]:
    """
    Project financials for n years forward.
    Returns list of dicts for each forecast year.
    """
    years = []
    prev_rev = actual["revenue"]
    shares = actual.get("shares_outstanding", 1000)  # millions

    for i, (g, nm) in enumerate(zip(growth_rates, net_margins)):
        year = base_year + i + 1
        revenue = prev_rev * (1 + g)
        net_profit = revenue * nm
        eps = (net_profit * 1e9) / (shares * 1e6)  # VND per share

        years.append(
            {
                "year": year,
                "revenue": revenue,
                "revenue_growth": g,
                "net_margin": nm,
                "net_profit": net_profit,
                "eps": eps,
            }
        )
        prev_rev = revenue

    return years


def calc_cagr(start_value: float, end_value: float, periods: int) -> float:
    """Calculate Compound Annual Growth Rate."""
    if start_value <= 0 or end_value <= 0 or periods <= 0:
        return 0.0
    return (end_value / start_value) ** (1 / periods) - 1


def weighted_target(
    scenarios: Dict[str, List[dict]],
    probabilities: Dict[str, float],
    year_index: int = 0,  # 0 = Y+1
    pe_multiple: float = 12.0,
) -> float:
    """Compute probability-weighted EPS and implied target price."""
    weighted_eps = 0.0
    for scenario_name, years in scenarios.items():
        prob = probabilities.get(scenario_name, 0)
        eps = years[year_index]["eps"]
        weighted_eps += prob * eps
    return weighted_eps * pe_multiple


def format_number(value: float, fmt: str = "bn") -> str:
    """Format numbers for display."""
    if fmt == "bn":
        return f"{value:,.0f}"
    elif fmt == "pct":
        return f"{value * 100:.1f}%"
    elif fmt == "vnd":
        return f"{value:,.0f}"
    return str(value)


def generate_markdown_table(
    actual: dict,
    scenarios: Dict[str, List[dict]],
    probabilities: Dict[str, float],
    base_year: int,
    scenario_descriptions: Dict[str, str],
) -> str:
    """Generate the full Markdown forecast table."""
    years_range = [base_year + i + 1 for i in range(3)]

    md = "## 📉 Earnings & Profit Forecast (3 Scenarios × 3 Years)\n\n"
    md += f"*(Tất cả số liệu doanh thu và lợi nhuận tính bằng tỷ VND; EPS tính bằng VND)*\n\n"

    # ── Scenario descriptions ──
    md += "### Scenario Assumptions\n\n"
    for name, desc in scenario_descriptions.items():
        prob = probabilities.get(name, 0)
        label = {"base": "🔵 Base", "best": "🟢 Best", "worst": "🔴 Worst"}.get(name, name)
        md += f"- **{label} ({prob*100:.0f}%)**: {desc}\n"
    md += "\n"

    # ── Net Revenue Table ──
    md += "### Net Revenue Forecast (VND tỷ)\n\n"
    header = "| Scenario | " + f"Y0 ({base_year}) | " + " | ".join(f"Y+{i+1} ({y})" for i, y in enumerate(years_range)) + " | 3Y CAGR |\n"
    md += header
    md += "|---|" + "---|" * (len(years_range) + 2) + "\n"

    for name, years in scenarios.items():
        label = {"base": "Base 🔵", "best": "Best 🟢", "worst": "Worst 🔴"}.get(name, name)
        cagr = calc_cagr(actual["revenue"], years[-1]["revenue"], 3)
        row = f"| {label} | {format_number(actual['revenue'], 'bn')} | "
        row += " | ".join(format_number(y["revenue"], "bn") for y in years)
        row += f" | **{format_number(cagr, 'pct')}** |\n"
        md += row

    # ── Net Profit Table ──
    md += "\n### Net Profit Forecast (VND tỷ)\n\n"
    md += header.replace("Net Revenue", "Net Profit")
    md += "|---|" + "---|" * (len(years_range) + 2) + "\n"

    for name, years in scenarios.items():
        label = {"base": "Base 🔵", "best": "Best 🟢", "worst": "Worst 🔴"}.get(name, name)
        cagr = calc_cagr(actual["net_profit"], years[-1]["net_profit"], 3)
        row = f"| {label} | {format_number(actual['net_profit'], 'bn')} | "
        row += " | ".join(format_number(y["net_profit"], "bn") for y in years)
        row += f" | **{format_number(cagr, 'pct')}** |\n"
        md += row

    # ── EPS Table ──
    md += "\n### EPS Forecast (VND per share)\n\n"
    md += header.replace("Net Revenue", "EPS")
    md += "|---|" + "---|" * (len(years_range) + 2) + "\n"

    for name, years in scenarios.items():
        label = {"base": "Base 🔵", "best": "Best 🟢", "worst": "Worst 🔴"}.get(name, name)
        cagr = calc_cagr(actual["eps"], years[-1]["eps"], 3)
        row = f"| {label} | {format_number(actual['eps'], 'vnd')} | "
        row += " | ".join(format_number(y["eps"], "vnd") for y in years)
        row += f" | **{format_number(cagr, 'pct')}** |\n"
        md += row

    # ── Margin Table ──
    md += "\n### Net Margin Forecast\n\n"
    md += header.replace("Net Revenue", "Net Margin")
    md += "|---|" + "---|" * (len(years_range) + 2) + "\n"

    for name, years in scenarios.items():
        label = {"base": "Base 🔵", "best": "Best 🟢", "worst": "Worst 🔴"}.get(name, name)
        row = f"| {label} | {format_number(actual.get('net_margin', 0), 'pct')} | "
        row += " | ".join(format_number(y["net_margin"], "pct") for y in years)
        row += " | — |\n"
        md += row

    # ── Weighted Target ──
    md += "\n### Probability-Weighted Implied Target (Y+1)\n\n"
    for pe in [10, 12, 14]:
        target_price = weighted_target(scenarios, probabilities, year_index=0, pe_multiple=pe)
        md += f"- At **{pe}x P/E**: Implied target = **{target_price:,.0f} VND**\n"

    md += "\n> *See `references/forecasting-methodology.md` for full methodology and assumptions.*\n"
    return md


def main():
    parser = argparse.ArgumentParser(description="Generate earnings forecast table")
    parser.add_argument("--input", "-i", help="Path to JSON config file")
    parser.add_argument("--output", "-o", help="Output markdown file path")
    args = parser.parse_args()

    if args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            config = json.load(f)
    else:
        # Demo — VCB-like
        config = {
            "ticker": "VCB",
            "base_year": 2024,
            "actual": {
                "revenue": 55200,
                "net_profit": 27500,
                "eps": 7720,
                "net_margin": 0.498,
                "shares_outstanding": 3564,
            },
            "scenarios": {
                "base": {
                    "revenue_growth": [0.15, 0.145, 0.13],
                    "net_margin": [0.498, 0.502, 0.505],
                    "description": "Tín dụng tăng 13-15%/năm; NIM ổn định; COR bình thường hóa về 0.7-0.8%",
                },
                "best": {
                    "revenue_growth": [0.18, 0.17, 0.15],
                    "net_margin": [0.510, 0.515, 0.520],
                    "description": "Nâng hạng FTSE → vốn ngoại; tăng trưởng bancassurance; NIM cải thiện",
                },
                "worst": {
                    "revenue_growth": [0.10, 0.09, 0.08],
                    "net_margin": [0.470, 0.460, 0.455],
                    "description": "SBV siết tín dụng; NPL tăng từ real estate; NIM thu hẹp do cạnh tranh tiền gửi",
                },
            },
            "probability": {"base": 0.55, "best": 0.25, "worst": 0.20},
        }

    actual = config["actual"]
    base_year = config["base_year"]
    probabilities = config.get("probability", {"base": 0.5, "best": 0.25, "worst": 0.25})

    # Project scenarios
    projected = {}
    descriptions = {}
    for name, sc in config["scenarios"].items():
        projected[name] = project_scenario(
            actual, sc["revenue_growth"], sc["net_margin"], base_year
        )
        descriptions[name] = sc.get("description", "")

    md = generate_markdown_table(actual, projected, probabilities, base_year, descriptions)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(md)
        print(f"Forecast table written to {args.output}")
    else:
        print(md)


if __name__ == "__main__":
    main()
