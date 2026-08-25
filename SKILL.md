---
name: dcf-template-builder
description: Populate, adapt, and verify a DCF valuation template from a forecast model, three-statement workbook, or operating forecast. Use when the user provides an Excel valuation template plus company financial projections and wants a formula-driven DCF, valuation bridge, sensitivity analysis, or related model checks. Do not use for public-market research without a supplied model or for a valuation answer that does not require editing a workbook.
---

# DCF Template Builder

Build the DCF inside a copy of the supplied template, preserve its analytical structure and visual language, and deliver a traceable workbook rather than a pasted valuation result.

## Required workflow

1. Load and follow the `spreadsheets` skill before taking workbook actions. Use its supported spreadsheet runtime, authoring API, rendering, and export process.
2. Inspect both the template and source workbook before editing:
   - sheet names, used ranges, formulas, defined names, hidden or placeholder sheets;
   - period headers and actual/forecast boundaries;
   - units, currency, fiscal basis, sign conventions, and valuation date;
   - the template's styles, input colors, number formats, borders, and key output locations.
3. Render all relevant sheets before modification. Match the template unless the user asks for a redesign.
4. Read [references/dcf-workflow.md](references/dcf-workflow.md) for mapping, formulas, assumption priority, valuation mechanics, and audit checks.
5. Keep the original files unchanged. Work from a copy and export one completed `.xlsx` deliverable.

## Model construction rules

- Map by economic meaning and period, never by copying a fixed cell address from an example workbook.
- Use visible source/input cells and formulas. Do not hardcode derived cash flows, discount factors, terminal value, enterprise value, equity value, or sensitivity outputs.
- Preserve source workbook values as formulas or auditable imported inputs inside the output workbook. Avoid external workbook links in the delivered file.
- Distinguish actual and forecast periods clearly. Use consistent copy-across formulas across the forecast horizon.
- Prefer unlevered FCF based on operating items. If starting from reported operating cash flow, normalize financing and non-operating items before calling it unlevered FCF.
- Make WACC, terminal growth or exit multiple, valuation date, discounting convention, and equity-bridge items visible and editable.
- Apply the template's input/formula/link color convention. If the template has no convention, use blue for editable assumptions, green for internal-sheet links, and black for formulas.
- Add comments to material valuation assumptions and source-backed inputs. Comments should identify the workbook, sheet, row or range, period, and meaning.
- When the source lacks an input, follow this priority: user instruction, source workbook assumption, template assumption, then a clearly labeled provisional assumption. Do not present provisional values as externally validated.

## Workbook architecture

Prefer the template's existing DCF sheet. Add a compact input/bridge sheet only when it improves auditability or avoids external links. A complete model normally contains:

- operating bridge and explicit forecast FCF;
- discount periods, discount factors, and present values;
- terminal value using the selected method;
- enterprise value and EV/reference-metric cross-check;
- equity value bridge with cash, non-operating assets, debt, minority interest, and other claims when available;
- formula-driven WACC/terminal-assumption sensitivity;
- visible checks and an overall model status.

Do not force irrelevant rows into a sparse template. Label missing share-count data rather than inventing per-share value.

## Import failure handling

If the supported spreadsheet importer rejects an `.xlsx` because the OOXML package contains a dangling internal relationship:

1. Do not edit or overwrite the original.
2. Read [references/ooxml-repair.md](references/ooxml-repair.md).
3. Run `scripts/repair_dangling_rels.py` in report-only mode first.
4. Create a repaired working copy only when every removed relationship is both missing its target and unreferenced by its owner part.
5. Re-import and visually compare the repaired copy with the original as far as the available renderer permits.

If the issue is not this narrow case, stop repair attempts and report the blocker rather than broadly rewriting the workbook package.

## Completion gate

Do not deliver until all of the following are true:

- key DCF inputs and representative formulas were inspected after export;
- forecast FCF reconciles to its components within an explicit tolerance;
- terminal value uses the same timing convention as forecast FCF;
- enterprise value and equity bridge reconcile;
- the base case equals the matching sensitivity-table cell;
- WACC exceeds terminal growth for a Gordon-growth terminal value;
- relevant sheets contain no obvious formula errors;
- every user-facing sheet was rendered, inspected, and repaired for clipping or unreadable layout;
- checks show `OK` or clearly identify a limitation and its effect.

In the final response, link the completed workbook, summarize the valuation method and base-case assumptions, report the principal outputs in the workbook's units, and disclose any provisional assumptions.

