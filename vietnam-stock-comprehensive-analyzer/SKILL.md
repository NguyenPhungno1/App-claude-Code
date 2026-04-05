---
name: vietnam-stock-comprehensive-analyzer
version: 1.0.0
description: >
  Comprehensive professional analyzer for Vietnamese stocks, sectors and market.
  Performs deep analysis covering technical indicators, fundamental financials,
  Vietnam & global macroeconomics, industry trends, government policies, domestic
  & international competitors, ESG evaluation, profit & earnings forecasts (1-3 years),
  SWOT, valuation, risks and clear investment recommendations.
  Use this skill when the user asks to "phân tích [mã CK]", "analyze [ticker]",
  "đánh giá cổ phiếu", "stock analysis Vietnam", "phân tích ngành", "báo cáo chứng khoán",
  "phân tích VN-Index", "đầu tư [ngành]", "ESG [mã]", "dự báo lợi nhuận", or any
  related Vietnamese stock/market query.
triggers:
  - phân tích
  - đánh giá
  - báo cáo
  - review
  - phân tích kỹ thuật
  - phân tích cơ bản
  - phân tích ESG
  - dự báo lợi nhuận
  - earnings forecast
  - mã CK
  - cổ phiếu
  - VN-Index
  - HNX
  - UPCoM
  - ngành
  - vĩ mô
  - chính sách nhà nước
  - đối thủ cạnh tranh
  - Fed
  - lãi suất
  - lạm phát
author: vietnam-stock-analyzer
---

# Vietnam Stock Comprehensive Analyzer

Professional-grade skill for in-depth Vietnamese stock and market analysis.

## Quick Start

When triggered, ask for:
1. **Ticker symbol** (e.g., VCB, HPG, VNM, FPT) or **index/sector** (VN-Index, banking, real estate)
2. **Analysis scope**: full report, quick overview, or specific section (technical/fundamental/ESG/forecast)
3. **Time horizon**: short-term (< 1 month), medium-term (1–12 months), long-term (1–3 years)
4. **Available data**: user-supplied financials, annual reports, ESG reports (if any)

> If data is missing, suggest sources from `references/data-sources.md` before proceeding.

---

## Analysis Workflow (Strict Order)

### Step 1 — Confirm & Gather
- Confirm ticker/sector and scope
- Identify missing data; prompt user or suggest data sources
- Note data freshness (prefer latest quarterly/annual report)

### Step 2 — Structured Analysis Sections

Execute all applicable sections in order. Use `##` headers and emoji for each section.

#### 2.1 Company / Sector Overview
- Business model, history, ownership structure (SOE / private / foreign-owned)
- Market cap, listing exchange (HOSE / HNX / UPCoM), trading liquidity
- Key business segments and revenue mix

#### 2.2 Technical Analysis
- Trend: MA20, MA50, MA200 — bullish/bearish/sideways
- Momentum: RSI(14), MACD, Stochastic
- Volume analysis: OBV, volume trend vs price
- Support / resistance levels, Fibonacci retracements
- Chart patterns (if identifiable from price history provided)

#### 2.3 Fundamental Analysis
Run `scripts/calculate_ratios.py` (or calculate manually) for:

| Category | Metrics |
|---|---|
| Profitability | ROE, ROA, Net Margin, Gross Margin, EBITDA Margin |
| Valuation | P/E, P/B, EV/EBITDA, P/S |
| Leverage | Debt/Equity, Interest Coverage, Net Debt/EBITDA |
| Efficiency | Asset Turnover, Receivable Days, Inventory Days |
| Cash Flow | FCF Yield, CFO/Net Income |

Compare metrics vs:
- Industry peers (Vietnam)
- Regional benchmarks (SEA markets)
- 3-year historical trend

#### 2.4 ESG Analysis
See `references/esg-checklist.md` for detailed criteria.

- **Environmental (E)**: emissions, energy use, environmental compliance
- **Social (S)**: labor practices, community impact, supply chain
- **Governance (G)**: board structure, transparency, related-party transactions
- ESG Risk Score and rating vs sector peers
- Alignment with Vietnam ESG/sustainability regulations

#### 2.5 Macro — Vietnam & Global
- Vietnam GDP growth, inflation (CPI), SBV interest rate policy
- VND/USD exchange rate trend, FX reserves
- FDI inflows to relevant sector
- Global context: Fed policy, China economy, commodity prices
- See `references/policy-reference.md` for recent government policies

#### 2.6 Industry & Competitor Analysis
See `references/competitor-comparison-template.md`.

Build a comparison table:
- 3–5 direct competitors (Vietnam + regional if applicable)
- Key metrics: Revenue growth, ROE, P/E, market share, ESG score
- Porter's Five Forces summary (1 sentence per force)
- Industry cycle stage (growth / mature / decline)

#### 2.7 Earnings & Profit Forecast (1–3 Years)
See `references/forecasting-methodology.md`.  
Run `scripts/generate_forecast_table.py` to produce scenario table.

Required outputs:
- Base / Best / Worst case EPS and Net Profit for Y+1, Y+2, Y+3
- Key assumptions (revenue growth driver, margin assumptions, CAPEX)
- CAGR summary

#### 2.8 SWOT Analysis
Four-quadrant table. Be specific — no generic statements.

#### 2.9 Valuation & Target Price
See `references/valuation-guide.md`.

- DCF (primary for stable businesses)
- P/E / P/B relative valuation (cross-check)
- EV/EBITDA for capital-intensive sectors
- Target price range (bear / base / bull) with upside/downside %
- Recommend time horizon for target

#### 2.10 Risks
- Business / operational risks
- Financial risks (leverage, liquidity, FX)
- Regulatory / policy risks
- ESG risks
- Market / macro risks
- Probability × Impact matrix (High/Med/Low)

#### 2.11 Investment Recommendation
```
Recommendation : MUA (Buy) / GIỮ (Hold) / BÁN (Sell)
Target Price   : VND ___,___ (upside: +X%)
Time Horizon   : X months
Conviction     : High / Medium / Low
```

---

### Step 3 — Output Format

Deliver a **Markdown professional report** with:

1. **Key Metrics Summary Table** at top (include ESG score + forecast)
2. All sections from Step 2 with clear `##` headers and emoji
3. **Comparison tables** for competitors and forecast scenarios
4. **Highlight** critical numbers using bold
5. **Disclaimer** at the end (always required)

Use `scripts/format_report.py` to generate formatted tables when computing ratios/forecasts.

---

## Reference Files

| File | When to Load |
|---|---|
| `references/data-sources.md` | When user lacks data or asks for sources |
| `references/esg-checklist.md` | For Section 2.4 ESG Analysis |
| `references/forecasting-methodology.md` | For Section 2.7 Forecast |
| `references/competitor-comparison-template.md` | For Section 2.6 Competitors |
| `references/valuation-guide.md` | For Section 2.9 Valuation |
| `references/policy-reference.md` | For Section 2.5 Macro/Policy |
| `references/examples.md` | For sample reports and prompt examples |
| `assets/report-template.md` | As base template for full report output |

## Scripts

| Script | Purpose |
|---|---|
| `scripts/calculate_ratios.py` | Compute ROE, ROA, P/E, leverage, efficiency ratios |
| `scripts/generate_forecast_table.py` | Build 3-scenario 3-year earnings forecast table |
| `scripts/format_report.py` | Generate formatted Markdown tables |
| `scripts/validate_input.py` | Validate and sanitize user-supplied financial data |

---

## Tone & Quality Standards

- Professional, objective, data-driven — no hype, no vague statements
- All claims must reference a data source or calculation
- Flag data gaps explicitly; do not fabricate numbers
- Maintain consistency of units (VND billions unless stated)
- Ensure disclaimer is always present in final output
