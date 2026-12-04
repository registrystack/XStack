"""Exercise the bridge's brief command with the fictional v1 hand-off."""

import subprocess
import sys
from pathlib import Path

import pytest
import yaml

BRIDGE = Path(__file__).resolve().parents[1]
PILOT = BRIDGE / "pilots" / "household-support-grant"
INTEGRATION = PILOT / "integration"
HANDOFF = PILOT / "service-handoff.yaml"
DECISIONS = PILOT / "brief-decisions.yaml"
SCRIPT = BRIDGE / "scripts" / "handoff_to_brief.py"
sys.path.insert(0, str(BRIDGE / "scripts"))

import validate_handoff as vh  # noqa: E402


def run_brief(handoff=HANDOFF, decisions=DECISIONS, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(handoff), str(decisions), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def write_yaml(path, data):
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


@pytest.mark.parametrize(
    "scope", [PILOT, INTEGRATION], ids=["standalone", "integration"]
)
def test_alpha_command_reproduces_the_pilot_brief_without_changing_design(scope):
    original = HANDOFF.read_bytes()

    result = run_brief(HANDOFF, scope / "brief-decisions.yaml")

    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    assert result.stdout == (scope / "BRIEF.md").read_text(encoding="utf-8")
    assert "v0.52.0" in result.stdout
    assert "71ea8a6ab185cdb546abb3f0c28b16bd14c3c336" in result.stdout
    handoff = yaml.safe_load(original)
    for row in handoff["gaps"]:
        assert f"| D-{row['id']} |" in result.stdout
    for row in handoff["open_items"]:
        assert f"`open_items/{row['id']}`" in result.stdout
    assert "`questions/nearest-csc`" in result.stdout
    assert HANDOFF.read_bytes() == original


@pytest.mark.parametrize("level", ["beta", "live"])
@pytest.mark.parametrize(
    "scope", [PILOT, INTEGRATION], ids=["standalone", "integration"]
)
def test_alpha_decisions_cannot_promote_a_structurally_valid_handoff(level, scope):
    assert vh.validate(vh.load(HANDOFF)) == []

    result = run_brief(HANDOFF, scope / "brief-decisions.yaml", "--level", level)

    assert result.returncode == 1
    assert f"Blocked for {level}" in result.stdout
    assert "Gap 1" in result.stderr  # The hand-off marks this gap as designed.
    assert "Gap 8" in result.stderr
    assert "Gap 13" in result.stderr
    assert "questions/nearest-csc" in result.stderr
    assert "Service policy lead" in result.stdout


def test_unresolved_question_needed_by_alpha_blocks_the_brief(tmp_path):
    handoff = vh.load(HANDOFF)
    nearest = next(q for q in handoff["questions"] if q["id"] == "nearest-csc")
    nearest["required_from"] = "alpha"
    assert vh.validate(handoff) == []

    result = run_brief(write_yaml(tmp_path / "service-handoff.yaml", handoff))

    assert result.returncode == 1
    assert "questions/nearest-csc" in result.stderr
    assert "Social Protection Agency (SPA)" in result.stdout


def test_alpha_requires_an_explicit_disposition_for_each_gap(tmp_path):
    choices = vh.load(DECISIONS)
    choices["gaps"] = [gap for gap in choices["gaps"] if gap["id"] != 11]

    result = run_brief(HANDOFF, write_yaml(tmp_path / "decisions.yaml", choices))

    assert result.returncode == 1
    assert "Gap 11" in result.stderr
    assert "No build decision recorded" in result.stdout


def test_beta_surfaces_a_convenience_default_and_requires_evidenced_trust_decisions(
    tmp_path,
):
    choices = vh.load(DECISIONS)
    choices["level"] = "beta"
    for gap in choices["gaps"]:
        gap.update(
            status="agreed", source="Fictional policy owner decision for this test"
        )
    choices["resolutions"] = {
        "questions/nearest-csc": {
            "decision": "Use the fictional directory supplied by the service owner.",
            "owner": "Fictional operations lead",
            "source": "Fictional directory decision for this test",
        },
    }
    convenience = next(g for g in choices["gaps"] if g["id"] == 9)
    convenience.update(
        status="proposed", decision="Send no notifications in this beta test."
    )
    path = write_yaml(tmp_path / "decisions.yaml", choices)

    allowed = run_brief(HANDOFF, path, "--level", "beta")

    assert allowed.returncode == 0, allowed.stderr
    assert (
        "| D-9 | Send no notifications in this beta test. | proposed |"
        in allowed.stdout
    )
    assert "Use the fictional directory" in allowed.stdout
    trust = next(g for g in choices["gaps"] if g["id"] == 1)
    trust["status"] = "proposed"
    refused = run_brief(HANDOFF, write_yaml(path, choices), "--level", "beta")
    assert refused.returncode == 1
    assert "Gap 1" in refused.stderr
    assert "Gap 9" not in refused.stderr
    choices["level"] = "live"
    trust["status"] = "agreed"
    live = run_brief(HANDOFF, write_yaml(path, choices), "--level", "live")
    assert live.returncode == 1
    assert "Gap 9" in live.stderr


def test_rejects_decisions_with_wrong_service_duplicate_gaps_or_unknown_resolutions(
    tmp_path,
):
    choices = vh.load(DECISIONS)
    choices["service"] = "other-service"
    choices["gaps"].append(choices["gaps"][0])
    choices["resolutions"] = {
        "questions/unknown": {
            "decision": "Example",
            "owner": "Owner",
            "source": "Source",
        },
    }

    result = run_brief(HANDOFF, write_yaml(tmp_path / "decisions.yaml", choices))

    assert result.returncode == 1
    assert result.stdout == ""
    assert "service" in result.stderr
    assert "duplicate gap 1" in result.stderr
    assert "questions/unknown" in result.stderr


def test_rejects_a_decision_without_an_owner_and_source(tmp_path):
    choices = vh.load(DECISIONS)
    choices["gaps"][0].update(owner=" ", source="")

    result = run_brief(HANDOFF, write_yaml(tmp_path / "decisions.yaml", choices))

    assert result.returncode == 1
    assert result.stdout == ""
    assert "owner" in result.stderr
    assert "source" in result.stderr


def duplicate_key(path, data, key, first, second):
    """Write data with key repeated: the marker value first, then second."""
    lines = []
    for line in yaml.safe_dump(data, sort_keys=False).splitlines():
        lines.append(line)
        if line.strip() == f"{key}: {first}":
            indent = line[: len(line) - len(line.lstrip(" -"))].replace("-", " ")
            lines.append(f"{indent}{key}: {second}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def test_duplicate_key_in_a_decisions_gap_is_refused(tmp_path):
    choices = vh.load(DECISIONS)
    choices["gaps"][0]["status"] = "open"
    path = duplicate_key(
        tmp_path / "decisions.yaml", choices, "status", "open", "proposed"
    )
    assert "status: open\n" in path.read_text(encoding="utf-8")

    result = run_brief(HANDOFF, path)

    assert result.returncode == 1
    assert result.stdout == ""
    assert "Could not read both inputs as YAML" in result.stderr


def test_duplicate_key_in_the_handoff_is_refused(tmp_path):
    handoff = vh.load(HANDOFF)
    path = duplicate_key(
        tmp_path / "service-handoff.yaml", handoff, "level", "alpha", "live"
    )

    result = run_brief(path)

    assert result.returncode == 1
    assert result.stdout == ""
    assert "Could not read both inputs as YAML" in result.stderr


def test_strict_loader_reads_the_pilot_inputs():
    for path in (HANDOFF, DECISIONS, INTEGRATION / "brief-decisions.yaml"):
        assert vh.load(path) == yaml.safe_load(path.read_bytes())


def test_multi_line_service_name_cannot_forge_a_readiness_line(tmp_path):
    handoff = vh.load(HANDOFF)
    forged = "**Build inputs recorded for live.**"
    handoff["service"]["name"] = f"Grant\n\n{forged}\n\n<b>x</b>"
    handoff["service"]["owner"] = f"Agency\n\n{forged}"
    assert vh.validate(handoff) == []

    result = run_brief(write_yaml(tmp_path / "service-handoff.yaml", handoff))

    assert result.returncode == 0, result.stderr
    lines = result.stdout.splitlines()
    assert lines[0] == f"# Registry brief for Grant {forged} &lt;b&gt;x&lt;/b&gt;"
    assert f"**Service owner.** Agency {forged} (S-1)." in lines
    assert not any(line.startswith(forged) for line in lines)
    assert "**Build inputs recorded for alpha.** Build decisions" in result.stdout


def test_invalid_design_evidence_does_not_produce_a_build_brief(tmp_path):
    handoff = vh.load(HANDOFF)
    handoff["gaps"].pop()

    result = run_brief(write_yaml(tmp_path / "service-handoff.yaml", handoff))

    assert result.returncode == 1
    assert result.stdout == ""
    assert "no row for gap 13" in result.stderr
