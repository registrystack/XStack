#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["jsonschema>=4.18", "pyyaml>=6"]
# ///
"""Render a Registry Stack build brief from v1 design evidence and scoped decisions."""

import argparse
import hashlib
import json
import sys
from html import escape
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

import validate_handoff as vh

TARGET = "v0.52.0"
SOURCE = "71ea8a6ab185cdb546abb3f0c28b16bd14c3c336"
LEVELS = ("alpha", "beta", "live")
SECTIONS = (
    ("purpose", "Purpose and scope"),
    ("people", "People"),
    ("records", "Records"),
    ("requests", "Requests and lifecycle"),
    ("access", "Access and disclosure"),
    ("journeys", "Apps and journeys"),
)


def decisions_errors(decisions, handoff):
    schema = json.loads(
        Path(vh.REFS, "brief-decisions.schema.json").read_text(encoding="utf-8")
    )
    errors = [
        f"{error.json_path}: {error.validator} check failed"
        for error in Draft202012Validator(schema).iter_errors(decisions)
    ]
    if errors:
        return errors
    if decisions["service"] != handoff["service"]["id"]:
        errors.append("service must match the hand-off's service id")
    seen = set()
    for gap in decisions["gaps"]:
        if gap["id"] in seen:
            errors.append(f"duplicate gap {gap['id']}")
        seen.add(gap["id"])
    unresolved = {row["ref"] for row in handoff["unresolved"]}
    for ref in decisions.get("resolutions", {}):
        if ref not in unresolved:
            errors.append(
                f"resolution {ref} has no matching unresolved row in the hand-off"
            )
    return errors


def text(value):
    """Collapse whitespace and escape HTML so a value stays inside one line."""
    return escape(" ".join(value.split()), quote=False)


def table(headers, rows):
    def line(cells):
        text_cells = (text(cell) for cell in cells)
        return "| " + " | ".join(cell.replace("|", r"\|") for cell in text_cells) + " |"

    return "\n".join(
        [line(headers), line(["---"] * len(headers)), *(line(row) for row in rows)]
    )


def gap_review(handoff, decisions, level):
    reviews = {row["id"]: row for row in decisions["gaps"]}
    evidence = {row["id"]: row for row in handoff["gaps"]}
    decision_rows, phase_rows, blockers = [], [], []
    for rule in vh.load_required_from()["gaps"]:
        number = rule["id"]
        ref = f"D-{number}"
        reviewed = reviews.get(number)
        original = evidence[number]
        owner = reviewed["owner"] if reviewed else handoff["service"]["owner"]
        status = reviewed["status"] if reviewed else "open"
        if reviewed:
            decision_rows.append(
                (
                    ref,
                    reviewed["decision"],
                    status,
                    reviewed["source"],
                    owner,
                    reviewed["review_trigger"],
                    f"S-1 `gaps/{number}`",
                )
            )
        else:
            decision_rows.append(
                (
                    ref,
                    "No build decision recorded.",
                    status,
                    "[DOCUMENT] S-1",
                    owner,
                    "Before build",
                    f"S-1 `gaps/{number}`",
                )
            )
        needs_agreement = level == "live" or (
            level == "beta" and rule["trust_boundary"]
        )
        if status == "open" or (needs_agreement and status != "agreed"):
            requirement = (
                rule["requires"][level]
                if level != "alpha"
                else "Record a safe disposition for the scoped alpha."
            )
            blockers.append((f"Gap {number} · {rule['name']}", requirement, owner, ref))
        refs = ", ".join(f"`{item}`" for item in original.get("refs", []))
        note = f"`{original['status']}`. {original['note']} {refs}"
        phase_rows.append(
            (
                rule["name"],
                ref,
                note,
                "yes" if rule["trust_boundary"] else "no",
                *(rule["requires"][phase] for phase in LEVELS),
            )
        )
    return decision_rows, phase_rows, blockers


def unresolved_review(handoff, decisions, level):
    required_from = {
        f"questions/{row['id']}": row["required_from"] for row in handoff["questions"]
    }
    resolutions = (
        decisions.get("resolutions", {}) if decisions["level"] == level else {}
    )
    owner = handoff["service"]["owner"]
    rows, blockers = [], []
    for unresolved in handoff["unresolved"]:
        ref = unresolved["ref"]
        phase = required_from.get(ref, "alpha")
        resolution = resolutions.get(ref)
        if resolution:
            rows.append(
                (
                    f"`{ref}`",
                    unresolved["reason"],
                    resolution["owner"],
                    phase,
                    f"{resolution['decision']} ({resolution['source']})",
                )
            )
        else:
            rows.append((f"`{ref}`", unresolved["reason"], owner, phase, "open"))
            if LEVELS.index(level) >= LEVELS.index(phase):
                blockers.append((ref, unresolved["reason"], owner, "S-1"))
    return rows, blockers


def render(handoff, decisions, level, handoff_file, digest, decisions_file):
    service = handoff["service"]
    decision_rows, phase_rows, blockers = gap_review(handoff, decisions, level)
    unresolved, unresolved_blockers = unresolved_review(handoff, decisions, level)
    blockers.extend(unresolved_blockers)
    if decisions["level"] != level:
        blockers.insert(
            0,
            (
                "Phase of the build scope",
                f"Record decisions scoped for {level}.",
                service["owner"],
                "S-3",
            ),
        )
    readiness = (
        f"Blocked for {level}" if blockers else f"Build inputs recorded for {level}"
    )
    output = [
        f"# Registry brief for {text(service['name'])}",
        "## 0. Decision summary",
        f"**{readiness}.** Build decisions are scoped to **{decisions['level']}**. The design hand-off is v1 at **{handoff['level']}**.",
        f"**Target.** Registry Stack **{TARGET}**, source `{SOURCE}` (S-2).",
        f"**Service owner.** {text(service['owner'])} (S-1).",
    ]
    if level == "alpha":
        output.append(
            "**Alpha boundary.** Local runtime, synthetic data, demo identity and explicitly bounded access. "
            "External identity, data sharing and real-world side effects need separately reviewed scope."
        )
    if blockers:
        output.append(
            "Section 9 records the blockers for the requested phase and who can resolve them."
        )

    for number, (key, title) in enumerate(SECTIONS, 1):
        output.extend((f"## {number}. {title}", decisions["scope"][key].strip()))

    output.extend(
        (
            "## 7. Decision log",
            table(
                (
                    "ID",
                    "Decision",
                    "Status",
                    "Source",
                    "Owner",
                    "Review trigger",
                    "Affects",
                ),
                decision_rows,
            ),
            "### Phase requirements and design evidence",
            table(
                (
                    "Gap",
                    "Decision",
                    "Hand-off evidence (S-1)",
                    "Trust boundary",
                    "Alpha",
                    "Beta",
                    "Live",
                ),
                phase_rows,
            ),
            "## 8. Sources and validation",
            table(
                ("Ref", "Source", "Establishes"),
                [
                    (
                        "S-1",
                        f"`{handoff_file}` (SHA-256 `{digest}`), XStack source `{handoff['sources']['xstack_ref']}`",
                        "v1 design evidence, including the full questions, pages, back-office work and open items.",
                    ),
                    (
                        "S-2",
                        f"[Registry Stack {TARGET}](https://github.com/registrystack/registry-stack/tree/{SOURCE})",
                        "The target source for product capabilities. See the selected interfaces in the scope.",
                    ),
                    (
                        "S-3",
                        f"`{decisions_file}`",
                        "The scope and gap dispositions authored for this brief.",
                    ),
                ],
            ),
            "The bridge validated the v1 hand-off structure, references and brief decision inputs. "
            "Product configuration, product versions on disk, policy authority and runtime behaviour need their own checks.",
        )
    )
    if handoff["missing_parts"]:
        output.extend(
            (
                "### Missing design inputs",
                table(
                    ("Part", "Note (S-1)"),
                    [(part["part"], part["note"]) for part in handoff["missing_parts"]],
                ),
            )
        )

    output.append("## 9. Open questions")
    if blockers:
        output.append(
            table(
                (
                    "ID",
                    "Question",
                    "Required before proceeding",
                    "Owner",
                    "Source",
                    "Status",
                ),
                [
                    (f"Q-{index}", ref, reason, owner, source, "open")
                    for index, (ref, reason, owner, source) in enumerate(blockers, 1)
                ],
            )
        )
    else:
        output.append(
            "No phase blockers in the supplied decisions. Review the design evidence below before expanding scope."
        )
    if unresolved:
        output.extend(
            (
                "### Unresolved design rows",
                table(
                    (
                        "Design ref (S-1)",
                        "Reason",
                        "Owner",
                        "Required from",
                        "Disposition",
                    ),
                    unresolved,
                ),
            )
        )
    if handoff["open_items"]:
        output.extend(
            (
                "### Design questions to verify",
                "The service owner coordinates these questions. D-1 through D-13 name the owners of the corresponding build decisions.",
                table(
                    ("Design ref (S-1)", "Question", "Design tags", "Triage owner"),
                    [
                        (
                            f"`open_items/{item['id']}`",
                            item["text"],
                            ", ".join(item["tags"]),
                            service["owner"],
                        )
                        for item in handoff["open_items"]
                    ],
                ),
            )
        )
    output.extend(
        (
            "## 10. Production readiness",
            "Use the phase requirements in section 7 and close the questions that affect the proposed build. "
            "Before using real records or credentials, verify the reviewed authority, the exact release and the deployed journeys.",
            "## Changelog",
            f"Derived from the v1 design hand-off and the {decisions['level']} scope in S-3 for {TARGET}.",
        )
    )
    return "\n\n".join(output) + "\n", blockers


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("handoff", type=Path, help="v1 service-handoff.yaml")
    parser.add_argument("decisions", type=Path, help="scope and owned gap decisions")
    parser.add_argument(
        "--level",
        choices=LEVELS,
        help="phase to check, defaulting to the hand-off's phase",
    )
    args = parser.parse_args(argv)

    try:
        design_bytes = args.handoff.read_bytes()
        handoff = vh.strict_load(design_bytes)
        decisions = vh.load(args.decisions)
    except (OSError, UnicodeError, yaml.YAMLError) as error:
        print(
            f"Could not read both inputs as YAML ({type(error).__name__}).",
            file=sys.stderr,
        )
        return 1

    errors = vh.validate(handoff) or decisions_errors(decisions, handoff)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1

    level = args.level or handoff["level"]
    brief, blockers = render(
        handoff,
        decisions,
        level,
        args.handoff.name,
        hashlib.sha256(design_bytes).hexdigest(),
        args.decisions.name,
    )
    print(brief, end="")
    for ref, requirement, owner, _ in blockers:
        print(f"{ref} ({owner}): {requirement}", file=sys.stderr)
    return int(bool(blockers))


if __name__ == "__main__":
    sys.exit(main())
