# DCF workbook workflow

Use this reference whenever constructing or materially updating the DCF.

## 1. Establish the model basis

Record the following before mapping values:

- company and valuation purpose;
- currency and unit scale;
- historical and forecast periods;
- fiscal year-end;
- valuation date and discounting convention;
- terminal value method;
- whether the output is enterprise value, equity value, or per-share value.

Use the same unit across FCF, terminal value, enterprise value, and the equity bridge. Convert source values once in a visible input row if the source and template use different scales.

## 2. Map source rows by meaning

Inspect labels and formulas rather than assuming row numbers. Typical source rows include:

| DCF item | Preferred source | Notes |
|---|---|---|
| Revenue | Income statement or operating build | Use for growth and margin cross-checks |
| EBIT | Operating profit normalized for financing and non-operating income | Remove investment income; add back financing costs if included in operating profit |
| Cash taxes | Tax schedule or cash-tax row | Respect NOLs and forecast timing where modeled |
| D&A | Cash flow statement or fixed-asset schedule | Keep separate from capex |
| Change in NWC | Working-capital schedule | Use increase as a cash outflow |
| Capex | Cash flow statement or capex schedule | Display as a positive deduction or negative cash flow consistently |
| Cash | Latest actual balance sheet | Use valuation-date or latest available balance |
| Non-operating investments | Latest actual balance sheet | Include only assets not already represented in operating FCF |
| Debt | Debt schedule or balance sheet | Include short- and long-term interest-bearing debt |
| Minority interest and other claims | Balance sheet or valuation bridge | Deduct when relevant |

If the source workbook contains forecast drivers or a detailed product build, preserve those forecasts; do not replace them with generic growth rates merely to simplify the DCF.

## 3. Construct unlevered FCF

Preferred direct formulation:

```text
EBIT
− cash taxes on operating profit
+ D&A and other non-cash operating charges
− capital expenditures
− increase in net operating working capital
+/− other operating adjustments
= unlevered FCF
```

When the source provides operating cash flow:

```text
reported operating cash flow
+ financing costs included in operating cash flow, net of appropriate tax effect when needed
− non-operating investment income included in operating cash flow
+/− other normalization items
− capex
= unlevered FCF
```

Show a forecast reconciliation between the source OCF and the rebuilt operating cash flow. Small floating-point differences may use a tolerance; unexplained structural differences may not.

Historical FCF may be shown for context but only explicit forecast FCF is discounted.

## 4. Discount explicit cash flows

Use a visible time factor for each forecast period.

For year-end discounting:

```text
t = (forecast period end − valuation date) / 365
discount factor = 1 / (1 + WACC)^t
PV of FCF = FCF × discount factor
```

If using mid-year convention, document it and apply it consistently to every forecast FCF and terminal value. Never mix year-end and mid-year timing silently.

## 5. Terminal value

Gordon growth:

```text
TV at terminal date = final-year FCF × (1 + g) / (WACC − g)
PV of TV = TV × terminal-period discount factor
```

Require `WACC > g`. Keep both inputs visible and editable.

Exit multiple:

```text
TV at terminal date = terminal-year reference metric × exit multiple
PV of TV = TV × terminal-period discount factor
```

Identify the metric and period, such as terminal-year EBITDA. Do not silently combine Gordon growth and exit multiple in one base case; one may be a cross-check.

## 6. Enterprise-to-equity bridge

Typical bridge:

```text
enterprise value
+ cash and cash equivalents
+ non-operating financial assets
+ other non-operating investments
− interest-bearing debt
− minority interest
− preferred stock and other senior claims
= equity value
```

Avoid double-counting financial assets whose returns are already included in forecast operating cash flow. If cash is restricted or needed for operations and the model distinguishes excess cash, use the source model's convention and disclose it.

Calculate per-share value only when a reliable diluted share count is available.

## 7. Sensitivity analysis

For Gordon growth, use WACC across columns and terminal growth down rows. Center the table on the base case and highlight the matching cell. Each result must recalculate the full DCF formula from the row and column assumptions; do not paste static values.

For exit-multiple valuation, vary WACC and exit multiple instead.

## 8. Minimum checks

Add visible formula-driven checks appropriate to the workbook:

| Check | Expected result |
|---|---|
| Forecast operating cash flow reconciliation | Difference within tolerance |
| FCF component reconciliation | DCF FCF equals input/bridge FCF |
| Enterprise value reconciliation | Sum of explicit PV and terminal PV equals EV |
| Equity bridge reconciliation | Bridge components equal equity value |
| Base sensitivity cell | Equals base equity value |
| Gordon-growth denominator | WACC greater than terminal growth |
| Source period alignment | No actual/forecast off-by-one shift |
| Formula errors | No errors in relevant DCF and bridge ranges |

Use one assertion per row with actual, expected, difference, tolerance, status, and a short explanation. Aggregate statuses into a single model status.

## 9. Assumption and source discipline

Priority for missing assumptions:

1. user-provided value;
2. source workbook value;
3. template value;
4. provisional assumption clearly labeled as unvalidated.

Do not infer that a template default is company-specific. If it is retained, add a note that it should be calibrated. External research for WACC, capital structure, risk-free rate, beta, or market risk premium requires the user's request or a task that clearly includes research, and sources must be cited.

