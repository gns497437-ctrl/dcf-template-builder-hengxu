#!/usr/bin/env python3
"""Report or remove safely unreferenced dangling OOXML relationships.

This helper is intentionally narrow. It never edits the input file and only
removes internal relationships whose target is missing and whose relationship
ID does not appear in the owning XML part.
"""

from __future__ import annotations

import argparse
import json
import posixpath
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile
import xml.etree.ElementTree as ET


REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
ET.register_namespace("", REL_NS)


def owner_part_for(rels_name: str) -> str | None:
    if rels_name == "_rels/.rels":
        return None
    marker = "/_rels/"
    if marker not in rels_name or not rels_name.endswith(".rels"):
        return None
    prefix, rel_file = rels_name.split(marker, 1)
    return posixpath.join(prefix, rel_file[:-5])


def resolve_target(owner_part: str | None, target: str) -> str:
    if target.startswith("/"):
        return posixpath.normpath(target.lstrip("/"))
    base = posixpath.dirname(owner_part) if owner_part else ""
    return posixpath.normpath(posixpath.join(base, target))


def relationship_id_is_referenced(owner_bytes: bytes | None, rel_id: str) -> bool:
    if owner_bytes is None:
        return True
    try:
        owner_root = ET.fromstring(owner_bytes)
    except ET.ParseError:
        return True
    for element in owner_root.iter():
        for attribute, value in element.attrib.items():
            local_name = attribute.rsplit("}", 1)[-1]
            if local_name == "id" and value == rel_id:
                return True
    return False


def analyze(package: ZipFile) -> tuple[list[dict[str, object]], dict[str, bytes]]:
    names = set(package.namelist())
    findings: list[dict[str, object]] = []
    replacements: dict[str, bytes] = {}

    for rels_name in sorted(name for name in names if name.endswith(".rels")):
        try:
            root = ET.fromstring(package.read(rels_name))
        except ET.ParseError as exc:
            raise ValueError(f"Invalid relationships XML: {rels_name}: {exc}") from exc

        owner_part = owner_part_for(rels_name)
        owner_bytes = package.read(owner_part) if owner_part and owner_part in names else None
        changed = False

        for rel in list(root):
            if rel.get("TargetMode") == "External":
                continue
            rel_id = rel.get("Id") or ""
            target = rel.get("Target") or ""
            resolved = resolve_target(owner_part, target)
            if resolved in names:
                continue

            referenced = relationship_id_is_referenced(owner_bytes, rel_id)
            removable = bool(owner_part and owner_bytes is not None and not referenced)
            findings.append(
                {
                    "relationships_part": rels_name,
                    "owner_part": owner_part,
                    "relationship_id": rel_id,
                    "target": target,
                    "resolved_target": resolved,
                    "referenced_by_owner": referenced,
                    "safe_to_remove": removable,
                }
            )
            if removable:
                root.remove(rel)
                changed = True

        if changed:
            replacements[rels_name] = ET.tostring(root, encoding="utf-8", xml_declaration=True)

    return findings, replacements


def write_copy(source: Path, output: Path, replacements: dict[str, bytes]) -> None:
    if source.resolve() == output.resolve():
        raise ValueError("Refusing in-place repair; choose a separate output path.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(source, "r") as src, ZipFile(output, "w", ZIP_DEFLATED) as dst:
        for item in src.infolist():
            dst.writestr(item, replacements.get(item.filename, src.read(item.filename)))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Input .xlsx file")
    parser.add_argument("--output", type=Path, help="Write a repaired copy to this path")
    args = parser.parse_args()

    if args.input.suffix.lower() != ".xlsx":
        parser.error("input must be an .xlsx file")
    if not args.input.is_file():
        parser.error(f"input file does not exist: {args.input}")

    try:
        with ZipFile(args.input, "r") as package:
            findings, replacements = analyze(package)
    except (BadZipFile, ValueError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 2

    report = {
        "input": str(args.input.resolve()),
        "dangling_relationships": findings,
        "safe_removals": sum(1 for item in findings if item["safe_to_remove"]),
        "unsafe_findings": sum(1 for item in findings if not item["safe_to_remove"]),
    }

    if args.output:
        if report["unsafe_findings"]:
            report["write_status"] = "refused: at least one dangling relationship is referenced or lacks an owner"
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 3
        if not replacements:
            report["write_status"] = "not written: no safe dangling relationships found"
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 4
        try:
            write_copy(args.input, args.output, replacements)
        except ValueError as exc:
            report["write_status"] = f"refused: {exc}"
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 5
        report["output"] = str(args.output.resolve())
        report["write_status"] = "written"

    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

