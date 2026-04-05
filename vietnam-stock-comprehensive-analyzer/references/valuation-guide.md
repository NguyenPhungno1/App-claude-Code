# Valuation Guide — Vietnamese Stocks

## Valuation Method Selection

| Business Type | Primary Method | Cross-Check |
|---|---|---|
| Stable profitable company | DCF | P/E, P/B |
| High-growth company | P/E (forward) | EV/EBITDA, PEG |
| Bank / Financial | P/B (ROE-adjusted) | P/E, DDM |
| Real estate | NAV / RNAV | P/B |
| Capital-intensive (steel, utilities) | EV/EBITDA | P/B, DCF |
| Early stage / loss-making | EV/Revenue | Comparable transactions |
| Holding company | SOTP (Sum of Parts) | Discount to NAV |

---

## 1. DCF Valuation

### Formula
```
Intrinsic Value = Σ [FCF_t / (1 + WACC)^t] + Terminal Value / (1 + WACC)^n

Terminal Value = FCF_n × (1 + g) / (WACC - g)

WACC = (E/V × Re) + (D/V × Rd × (1 - Tax))
```

### Vietnam-Specific WACC Inputs

| Parameter | Typical Range | Notes |
|---|---|---|
| Risk-free rate (Rf) | 3.5–5.0% | 10Y Vietnam Government Bond yield |
| Equity Risk Premium (ERP) | 6–9% | Vietnam frontier/emerging market premium |
| Beta (β) | 0.6–1.5 | Calculated vs VN-Index; use industry beta if limited history |
| Cost of debt (Rd) | 7–12% | Weighted average loan rate (SBV data) |
| Terminal growth rate (g) | 3–5% | Vietnam long-run nominal GDP growth |
| Tax rate | 20% | Standard CIT; 10% for qualifying high-tech |

### Small-cap / Liquidity Premium
Add 1–3% to discount rate for small/mid caps with low liquidity.

---

## 2. P/E Relative Valuation

### Formula
```
Fair Value = Forward EPS × Target P/E

Target P/E = Historical average P/E ± adjustment for growth/quality change
```

### Vietnam Sector P/E Benchmarks (2024–2025)

| Sector | Low | Median | High |
|---|---|---|---|
| Banking | 6x | 9x | 14x |
| Real Estate | 8x | 14x | 25x |
| Steel / Materials | 5x | 8x | 12x |
| Consumer Staples | 14x | 18x | 25x |
| Technology | 12x | 18x | 30x |
| Utilities | 10x | 14x | 20x |
| Retail | 12x | 16x | 25x |
| Pharma / Healthcare | 14x | 20x | 35x |
| VN-Index (market) | 10x | 13x | 17x |

> Sources: Bloomberg, Vietstock, SSI Research (2024 data). Update with current market data.

---

## 3. P/B Valuation (Banks & Financials)

### Gordon Growth Model for Banks
```
Fair P/B = (ROE - g) / (COE - g)

Where:
  ROE = Sustainable Return on Equity
  g   = Long-term growth rate
  COE = Cost of equity (Rf + β × ERP)
```

### Vietnam Bank P/B Benchmarks

| Tier | Banks | P/B Range |
|---|---|---|
| Tier 1 SOE | VCB, BID, CTG | 1.5x – 3.0x |
| Tier 1 Private | TCB, MBB, ACB, VPB | 1.2x – 2.5x |
| Tier 2 | STB, SHB, LPB | 0.8x – 1.5x |
| Tier 3 small | Various | 0.5x – 1.0x |

---

## 4. EV/EBITDA

### Formula
```
Enterprise Value (EV) = Market Cap + Net Debt + Minority Interest

EV/EBITDA Multiple = EV / LTM EBITDA

Fair Value = Industry EV/EBITDA × Company EBITDA - Net Debt
           = Equity Value per share
```

### Vietnam EV/EBITDA Benchmarks

| Sector | Low | Median | High |
|---|---|---|---|
| Steel | 4x | 6x | 9x |
| Industrial real estate | 10x | 15x | 22x |
| Logistics / Port | 8x | 12x | 18x |
| Utilities | 7x | 10x | 14x |
| Consumer | 8x | 12x | 18x |

---

## 5. NAV / RNAV (Real Estate)

```
NAV = Land Bank Value + Development Pipeline Value
      + Investment Properties + Other Assets - Net Debt

RNAV = Risk-adjusted NAV (apply discount for execution risk, time value)

Discount to NAV = (Market Cap - NAV) / NAV
```

Typical Vietnam RE developer discount: **20–40%** to RNAV for execution risk.

---

## 6. Target Price Construction

### Three-Price Framework

| Scenario | Probability | Method | Target |
|---|---|---|---|
| Bear | 25% | Downside P/E or liquidation P/B | VND ___ |
| Base | 50% | DCF + P/E average | VND ___ |
| Bull | 25% | Upside P/E + DCF bull case | VND ___ |

**Weighted Target Price = Bear × 0.25 + Base × 0.50 + Bull × 0.25**

### Upside / Downside Calculation
```
Upside (%) = (Target Price - Current Price) / Current Price × 100
```

---

## Valuation Checklist

- [ ] At least 2 valuation methods applied
- [ ] Assumptions clearly stated and justified
- [ ] Compared to sector peer multiples
- [ ] Historical multiple range referenced
- [ ] Catalyst identified for re-rating
- [ ] Target time horizon specified (6M / 12M / 24M)
- [ ] Sensitivity table included
