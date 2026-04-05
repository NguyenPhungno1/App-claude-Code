#!/usr/bin/env python3
"""
format_report.py
----------------
Generate formatted Markdown tables and report sections for Vietnam stock analysis.
Highlights important numbers, formats VND billions, computes YoY changes.

Usage:
    python format_report.py --demo
    python format_report.py --input data.json --section all
"""

import json
import argparse
from typing import List, Dict, Optional, Any


# ── Formatting helpers ──────────────────────────────────────────────────────

def fmt_vnd_bn(value: Optional[float], bold_threshold: float = None) -> str:
    """Format VND billion with commas. Bold if above threshold."""
    if value is None:
        return "N/A"
    formatted = f"{value:,.0f}"
    if bold_threshold and abs(value) >= bold_threshold:
        return f"**{formatted}**"
    return formatted


def fmt_pct(value: Optional[float], positive_good: bool = True) -> str:
    """Format percentage. Bold and flag direction for significant moves."""
    if value is None:
        return "N/A"
    pct_str = f"{value * 100:+.1f}%"
    if abs(value) >= 0.20:  # ≥20% change → bold
        return f"**{pct_str}**"
    return pct_str


def fmt_multiple(value: Optional[float]) -> str:
    """Format a valuation multiple like P/E."""
    if value is None:
        return "N/A"
    return f"{value:.1f}x"


def fmt_price(value: Optional[float]) -> str:
    """Format a VND price per share."""
    if value is None:
        return "N/A"
    return f"{value:,.0f}"


def yoy_change(current: Optional[float], prior: Optional[float]) -> str:
    """Compute YoY % change and format it."""
    if current is None or prior is None or prior == 0:
        return "N/A"
    change = (current - prior) / abs(prior)
    return fmt_pct(change)


# ── Table builders ──────────────────────────────────────────────────────────

def build_key_metrics_table(data: dict) -> str:
    """
    Build the Key Metrics Summary table (shown at top of report).
    data keys: ticker, price, market_cap, pe, pb, roe, roa, net_margin,
               debt_equity, dividend_yield, esg_score, target_price,
               recommendation, revenue, net_profit, eps
    """
    t = data.get("ticker", "—")
    rows = [
        ("**Market Data**", ""),
        ("Current Price (VND)", fmt_price(data.get("price"))),
        ("Market Cap (VND tỷ)", fmt_vnd_bn(data.get("market_cap"))),
        ("52W High / Low", data.get("high_low_52w", "—")),
        ("Average Daily Volume", data.get("avg_volume", "—")),
        ("**Valuation**", ""),
        ("P/E (TTM)", fmt_multiple(data.get("pe"))),
        ("P/B", fmt_multiple(data.get("pb"))),
        ("EV/EBITDA", fmt_multiple(data.get("ev_ebitda"))),
        ("Dividend Yield", fmt_pct(data.get("dividend_yield"), positive_good=True)),
        ("**Profitability**", ""),
        ("ROE", fmt_pct(data.get("roe"))),
        ("ROA", fmt_pct(data.get("roa"))),
        ("Net Margin", fmt_pct(data.get("net_margin"))),
        ("Revenue (VND tỷ)", fmt_vnd_bn(data.get("revenue"))),
        ("Net Profit (VND tỷ)", fmt_vnd_bn(data.get("net_profit"))),
        ("EPS (VND)", fmt_price(data.get("eps"))),
        ("**Financial Health**", ""),
        ("Debt/Equity", fmt_multiple(data.get("debt_equity"))),
        ("Interest Coverage", fmt_multiple(data.get("interest_coverage"))),
        ("Current Ratio", fmt_multiple(data.get("current_ratio"))),
        ("**ESG**", ""),
        ("ESG Score (0-10)", str(data.get("esg_score", "—"))),
        ("ESG Risk Category", data.get("esg_risk", "—")),
        ("**Investment View**", ""),
        ("Recommendation", f"**{data.get('recommendation', '—')}**"),
        ("Target Price (VND)", f"**{fmt_price(data.get('target_price'))}**"),
        ("Upside / Downside", data.get("upside", "—")),
        ("Time Horizon", data.get("time_horizon", "12 months")),
    ]

    md = f"## 📊 Key Metrics Summary — {t}\n\n"
    md += "| Metric | Value |\n"
    md += "|---|---|\n"
    for metric, value in rows:
        md += f"| {metric} | {value} |\n"
    return md


def build_income_statement_table(
    years: List[int],
    revenues: List[Optional[float]],
    gross_profits: List[Optional[float]],
    ebitdas: List[Optional[float]],
    net_profits: List[Optional[float]],
    epss: List[Optional[float]],
) -> str:
    """Build multi-year income statement summary table."""
    n = len(years)
    header = "| Metric | " + " | ".join(str(y) for y in years) + " |\n"
    sep = "|---|" + "---|" * n + "\n"

    def row(label, values, fmt_fn):
        cells = []
        for i, v in enumerate(values):
            cell = fmt_fn(v)
            if i > 0 and values[i - 1] is not None and v is not None and values[i - 1] != 0:
                chg = (v - values[i - 1]) / abs(values[i - 1])
                cell += f" ({fmt_pct(chg)})"
            cells.append(cell)
        return f"| {label} | " + " | ".join(cells) + " |\n"

    md = "## 💰 Income Statement Summary (VND tỷ)\n\n"
    md += header + sep
    md += row("Revenue", revenues, lambda v: fmt_vnd_bn(v))
    md += row("Gross Profit", gross_profits, lambda v: fmt_vnd_bn(v))
    md += row("EBITDA", ebitdas, lambda v: fmt_vnd_bn(v))
    md += row("Net Profit", net_profits, lambda v: fmt_vnd_bn(v, bold_threshold=1000))
    md += row("EPS (VND)", epss, lambda v: fmt_price(v))
    return md


def build_peer_comparison_table(peers: List[dict]) -> str:
    """
    Build peer comparison table.
    peers: list of dicts with keys: ticker, market_cap, revenue_growth,
           gross_margin, net_margin, roe, pe, pb, debt_equity, esg_score
    """
    md = "## 🏭 Peer Comparison Table\n\n"
    md += "| Ticker | Mkt Cap (tỷ) | Rev Growth | GPM | NPM | ROE | P/E | P/B | D/E | ESG |\n"
    md += "|---|---|---|---|---|---|---|---|---|---|\n"

    for p in peers:
        row = (
            f"| **{p.get('ticker', '—')}** "
            f"| {fmt_vnd_bn(p.get('market_cap'))} "
            f"| {fmt_pct(p.get('revenue_growth'))} "
            f"| {fmt_pct(p.get('gross_margin'))} "
            f"| {fmt_pct(p.get('net_margin'))} "
            f"| {fmt_pct(p.get('roe'))} "
            f"| {fmt_multiple(p.get('pe'))} "
            f"| {fmt_multiple(p.get('pb'))} "
            f"| {fmt_multiple(p.get('debt_equity'))} "
            f"| {p.get('esg_score', '—')} |\n"
        )
        md += row
    return md


def build_swot_table(swot: dict) -> str:
    """Build SWOT analysis as a 2×2 Markdown table."""
    strengths = swot.get("strengths", [])
    weaknesses = swot.get("weaknesses", [])
    opportunities = swot.get("opportunities", [])
    threats = swot.get("threats", [])

    def bullet_list(items):
        return "<br>".join(f"• {i}" for i in items) if items else "—"

    md = "## 🔷 SWOT Analysis\n\n"
    md += "| | **Positive** | **Negative** |\n"
    md += "|---|---|---|\n"
    md += f"| **Internal** | {bullet_list(strengths)} | {bullet_list(weaknesses)} |\n"
    md += f"| **External** | {bullet_list(opportunities)} | {bullet_list(threats)} |\n"
    return md


def build_risk_matrix(risks: List[dict]) -> str:
    """
    Build risk table.
    risks: list of dicts with keys: risk, probability (H/M/L), impact (H/M/L), mitigation
    """
    md = "## ⚠️ Risk Matrix\n\n"
    md += "| Risk | Probability | Impact | Mitigation |\n"
    md += "|---|---|---|---|\n"

    priority = {"H": 3, "M": 2, "L": 1}
    sorted_risks = sorted(
        risks,
        key=lambda r: priority.get(r.get("probability", "L"), 0)
        + priority.get(r.get("impact", "L"), 0),
        reverse=True,
    )

    for r in sorted_risks:
        prob = r.get("probability", "M")
        impact = r.get("impact", "M")
        prob_fmt = f"🔴 High" if prob == "H" else f"🟡 Med" if prob == "M" else f"🟢 Low"
        impact_fmt = f"🔴 High" if impact == "H" else f"🟡 Med" if impact == "M" else f"🟢 Low"
        md += f"| {r.get('risk', '—')} | {prob_fmt} | {impact_fmt} | {r.get('mitigation', '—')} |\n"

    return md


def build_recommendation_box(rec: dict) -> str:
    """Build investment recommendation box."""
    recommendation = rec.get("recommendation", "HOLD")
    emoji = {"MUA": "✅", "BUY": "✅", "GIỮ": "⚪", "HOLD": "⚪", "BÁN": "❌", "SELL": "❌"}.get(
        recommendation.upper(), "📋"
    )

    md = "## ✅ Investment Recommendation\n\n"
    md += "```\n"
    md += f"Khuyến nghị  : {emoji} {recommendation}\n"
    md += f"Giá mục tiêu : {fmt_price(rec.get('target_price'))} VND\n"
    md += f"Upside       : {rec.get('upside', '—')}\n"
    md += f"Thời hạn     : {rec.get('time_horizon', '12 tháng')}\n"
    md += f"Độ tin cậy   : {rec.get('conviction', 'Medium')}\n"
    md += f"Phương pháp  : {rec.get('method', 'DCF + P/E')}\n"
    md += "```\n\n"
    md += f"**Catalyst chính**: {rec.get('catalysts', '—')}\n"
    return md


DISCLAIMER = """
---

> **DISCLAIMER / MIỄN TRỪ TRÁCH NHIỆM**
>
> Báo cáo này được tạo bởi AI (Claude) dựa trên dữ liệu công khai tại thời điểm phân tích.
> Nội dung chỉ mang tính chất **tham khảo thông tin**, không phải tư vấn đầu tư chuyên nghiệp.
> Dữ liệu có thể chưa cập nhật theo thời gian thực. Nhà đầu tư cần tự nghiên cứu kỹ lưỡng,
> tham khảo tư vấn tài chính được cấp phép, và tự chịu trách nhiệm về quyết định của mình.
> Đầu tư chứng khoán luôn có rủi ro mất vốn.
"""


def build_full_report_demo() -> str:
    """Generate a demo formatted report."""
    key_metrics = build_key_metrics_table({
        "ticker": "VCB",
        "price": 89500,
        "market_cap": 318000,
        "pe": 12.5,
        "pb": 2.8,
        "ev_ebitda": 9.2,
        "roe": 0.224,
        "roa": 0.018,
        "net_margin": 0.498,
        "revenue": 55200,
        "net_profit": 27500,
        "eps": 7720,
        "debt_equity": 0.67,
        "esg_score": 7.8,
        "esg_risk": "Low Risk",
        "recommendation": "MUA (Buy)",
        "target_price": 105000,
        "upside": "+17.3%",
        "time_horizon": "12 tháng",
        "high_low_52w": "98,500 / 72,300",
        "dividend_yield": 0.022,
    })

    income_stmt = build_income_statement_table(
        years=[2022, 2023, 2024],
        revenues=[42500, 49800, 55200],
        gross_profits=[30100, 35400, 42000],
        ebitdas=[32000, 37500, 40200],
        net_profits=[21200, 24800, 27500],
        epss=[5940, 6950, 7720],
    )

    peers = build_peer_comparison_table([
        {"ticker": "VCB", "market_cap": 318000, "revenue_growth": 0.109, "gross_margin": 0.761,
         "net_margin": 0.498, "roe": 0.224, "pe": 12.5, "pb": 2.8, "debt_equity": 0.67, "esg_score": 7.8},
        {"ticker": "BID", "market_cap": 290000, "revenue_growth": 0.095, "gross_margin": 0.720,
         "net_margin": 0.430, "roe": 0.185, "pe": 11.2, "pb": 2.1, "debt_equity": 0.82, "esg_score": 6.9},
        {"ticker": "TCB", "market_cap": 180000, "revenue_growth": 0.132, "gross_margin": 0.740,
         "net_margin": 0.461, "roe": 0.192, "pe": 9.8, "pb": 1.7, "debt_equity": 0.72, "esg_score": 6.5},
    ])

    swot = build_swot_table({
        "strengths": ["Thương hiệu #1, chất lượng tín dụng vượt trội", "ROE cao nhất nhóm SOE banks", "Hệ sinh thái digital banking mạnh"],
        "weaknesses": ["Premium định giá vs peers", "FOL chỉ còn ~10% → hạn chế dòng vốn ngoại"],
        "opportunities": ["Nâng hạng FTSE EM → inflows mạnh", "Mở rộng bancassurance, wealth management"],
        "threats": ["NIM thu hẹp do cạnh tranh tiền gửi", "Rủi ro nợ xấu bất động sản"],
    })

    risks = build_risk_matrix([
        {"risk": "NPL tăng từ real estate", "probability": "M", "impact": "H", "mitigation": "Dự phòng 154% — buffer lớn"},
        {"risk": "SBV siết quota tín dụng", "probability": "L", "impact": "M", "mitigation": "VCB luôn được ưu tiên quota"},
        {"risk": "NIM thu hẹp do lãi suất", "probability": "M", "impact": "M", "mitigation": "Tái cơ cấu danh mục CASA"},
        {"risk": "Cyber security / data breach", "probability": "L", "impact": "H", "mitigation": "ISO 27001; đầu tư IT security"},
    ])

    rec = build_recommendation_box({
        "recommendation": "MUA",
        "target_price": 105000,
        "upside": "+17.3%",
        "time_horizon": "12 tháng",
        "conviction": "Cao (High)",
        "method": "P/B ROE-adjusted (2.9x × BVPS 2025F) + DCF cross-check",
        "catalysts": "(1) Tăng trưởng EPS +16% năm 2025F, (2) FTSE EM upgrade catalyst, (3) Bancassurance recovery",
    })

    report = "# PHÂN TÍCH CỔ PHIẾU: VCB — VIETCOMBANK\n\n"
    report += "> *Ngày phân tích: 15/03/2025 | Nguồn: Báo cáo tài chính 2024, FiinPro, Vietstock*\n\n"
    report += key_metrics + "\n"
    report += income_stmt + "\n"
    report += peers + "\n"
    report += swot + "\n"
    report += risks + "\n"
    report += rec
    report += DISCLAIMER

    return report


def main():
    parser = argparse.ArgumentParser(description="Format Vietnam stock analysis report")
    parser.add_argument("--demo", action="store_true", help="Generate demo report")
    parser.add_argument("--output", "-o", help="Output file path")
    parser.add_argument("--input", "-i", help="Input JSON data file")
    args = parser.parse_args()

    if args.demo or not args.input:
        report = build_full_report_demo()
    else:
        with open(args.input, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Build report from provided data
        report = ""
        if "key_metrics" in data:
            report += build_key_metrics_table(data["key_metrics"]) + "\n"
        if "peers" in data:
            report += build_peer_comparison_table(data["peers"]) + "\n"
        if "swot" in data:
            report += build_swot_table(data["swot"]) + "\n"
        if "risks" in data:
            report += build_risk_matrix(data["risks"]) + "\n"
        if "recommendation" in data:
            report += build_recommendation_box(data["recommendation"])
        report += DISCLAIMER

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"Report written to {args.output}")
    else:
        print(report)


if __name__ == "__main__":
    main()
