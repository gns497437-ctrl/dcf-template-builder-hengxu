# Narrow OOXML relationship repair

Read this only when the supported spreadsheet importer fails because an `.xlsx` package contains a relationship whose internal target part is missing.

An `.xlsx` file is a ZIP package. A relationship file such as `xl/_rels/workbook.xml.rels` may contain an obsolete relationship to a deleted worksheet or other part. Some spreadsheet applications tolerate an unreferenced dangling relationship, while strict importers reject the package.

Use `scripts/repair_dangling_rels.py` to diagnose this narrow condition.

## Safe process

1. Report only:

```powershell
python scripts/repair_dangling_rels.py input.xlsx
```

2. Review the report. A relationship is eligible for removal only if:
   - `TargetMode` is not `External`;
   - the resolved target part is absent from the ZIP package; and
   - the relationship ID is not referenced by the owning XML part.
3. Write a separate repaired copy:

```powershell
python scripts/repair_dangling_rels.py input.xlsx --output repaired.xlsx
```

The script refuses in-place output and does not remove relationships that appear referenced by their owner.

## Stop conditions

Do not use this script for missing worksheet parts that are still referenced from `workbook.xml`, corrupt XML, invalid formulas, missing VBA parts, signature problems, encryption, or general workbook recovery. Do not delete content-type entries or synthesize workbook parts to make an import pass.

After repair, re-import the copy, inspect sheet names and used ranges, render the relevant sheets, and confirm that the repair did not change visible workbook content. Preserve the original file.

