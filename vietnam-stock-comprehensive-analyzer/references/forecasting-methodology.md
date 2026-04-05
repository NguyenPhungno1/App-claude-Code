# Earnings & Profit Forecasting Methodology

## Overview

Use this methodology for Section 2.7 of the analysis. Always produce **three scenarios** (Base, Best, Worst) for **3 years forward** (Y+1, Y+2, Y+3). All assumptions must be explicitly stated.

---

## Step 1 — Establish Historical Baseline

Collect 3–5 years of historical data:

| Metric | Symbol |
|---|---|
| Revenue | Rev |
| Revenue Growth (YoY %) | Rev_g |
| Gross Profit Margin | GPM |
| EBIT Margin | EBIT_m |
| Net Profit Margin | NPM |
| EPS (VND) | EPS |
| Net Profit (VND bn) | NP |

Calculate:
- **Historical CAGR**: `CAGR = (Latest / Base) ^ (1/n) - 1`
- **Margin trend**: improving / stable / declining
- **Volatility**: std dev of annual growth rates

---

## Step 2 — Identify Key Revenue Drivers

For each business segment, identify:
1. **Volume driver**: units sold, loan book size, contracted backlog, ASP
2. **Price driver**: commodity price, average selling price trend, pricing power
3. **Mix shift**: higher/lower margin product shifts

Document macro linkages:
- GDP sensitivity (β coefficient if estimable)
- Interest rate sensitivity (for banks/financials)
- FX exposure (for exporters/importers)
- Regulatory dependency (policy-driven revenue)

---

## Step 3 — Build Scenario Assumptions

### Base Case (Most Likely — 50–60% probability)
- Revenue growth: historical CAGR ± small adjustment for current cycle
- Margins: stable or modest improvement based on operating leverage
- One-time items: excluded
- Macro: consensus GDP forecast, stable rates

### Best Case (Optimistic — 20–25% probability)
- Revenue growth: historical peak growth or +2–5pp above base
- Margins: full operating leverage realization, cost savings achieved
- Positive catalysts: new contract wins, capacity expansion, M&A synergies
- Macro: above-consensus GDP, rate cuts

### Worst Case (Pessimistic — 20–25% probability)
- Revenue growth: historical trough or -3–7pp below base
- Margins: compression from cost inflation, pricing pressure, one-off charges
- Negative catalysts: regulatory headwinds, commodity spike, bad debts
- Macro: below-consensus GDP, rate hikes, VND depreciation

---

## Step 4 — Build the Forecast Model

### Income Statement Projection

```
Net Revenue (Y+n)  = Rev(Y0) × (1 + rev_growth)^n
Gross Profit       = Net Revenue × GPM_forecast
EBIT               = Net Revenue × EBIT_margin_forecast
Interest Expense   = Net Debt × avg_interest_rate
PBT                = EBIT - Interest Expense + Other Income
Tax                = PBT × effective_tax_rate
Net Profit         = PBT - Tax
EPS                = Net Profit / Shares Outstanding
```

### Key Assumption Variables

| Variable | Base | Best | Worst | Source |
|---|---|---|---|---|
| Revenue growth Y+1 | X% | X+3% | X-4% | Historical CAGR, management guidance |
| Revenue growth Y+2 | X% | X+2% | X-3% | Sector outlook |
| Revenue growth Y+3 | X% | X+2% | X-2% | Long-term mean reversion |
| Gross margin | Y% | Y+1% | Y-2% | Cost trend analysis |
| EBIT margin | Z% | Z+1% | Z-2% | Operating leverage estimate |
| Tax rate | T% | T% | T% | Statutory rate / historical effective rate |
| Shares outstanding | S bn | S bn | S bn | Latest annual report |

---

## Step 5 — CAGR Summary Table

| Metric | Y0 (Actual) | Y+1 (F) | Y+2 (F) | Y+3 (F) | 3Y CAGR |
|---|---|---|---|---|---|
| Revenue (VND bn) | | | | | |
| Net Profit (VND bn) | | | | | |
| EPS (VND) | | | | | |
| GPM (%) | | | | | |
| NPM (%) | | | | | |

---

## Step 6 — Sensitivity Analysis

Run 2×2 sensitivity table on the two most important variables:

**Example: Revenue Growth × EBIT Margin → Net Profit Y+2**

|  | Margin -2% | Margin Base | Margin +1% |
|---|---|---|---|
| Rev Growth -5% | | | |
| Rev Growth Base | | | |
| Rev Growth +5% | | | |

---

## Guidance for Specific Sectors

### Banking (VCB, BID, CTG, TCB, MBB, etc.)
- Key drivers: credit growth (%), NIM (%), cost-of-risk (COR %)
- Formula: `NII = Avg Earning Assets × NIM`; `PPOP = NII + Non-II - OPEX`; `Net Profit = PPOP - Provision`
- SBV credit growth quota: use regulatory cap as ceiling

### Real Estate (VHM, NVL, PDR, etc.)
- Key drivers: handover units × ASP; land bank pipeline
- Revenue recognition: % completion or handover basis
- High uncertainty — prefer wide scenario spread

### Steel / Manufacturing (HPG, HSG, NKG)
- Key drivers: output volume (MT) × spread (selling price - HRC/scrap input)
- LME steel, HRC spot price as commodity assumption
- Utilization rate critical

### Consumer Staples (VNM, MSN, SAB)
- Key drivers: volume growth × price realization
- Nielsen/Kantar panel data for volume benchmarks
- Brand premium sustainability

### Technology (FPT, CMG)
- Key drivers: IT services growth, software export backlog
- Global IT spending index as proxy (IDC Vietnam data)

---

## Disclaimer for Forecasts

> All forecasts are based on assumptions and publicly available information at the time of analysis. Actual results may differ materially. This is not financial advice. See full disclaimer in report.
