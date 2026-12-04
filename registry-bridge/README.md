# registry-bridge

Design a public service with XStack, then build it on Registry Stack.

XStack supplies the prototype and build spec. The bridge records one chosen design as a service hand-off, then turns that evidence and reviewed scope decisions into a Registry Stack build brief. Treat the mock platform as design evidence.

It lives in this fork of XStack, in its own folder. XStack is by Public Digital and is MIT licensed. So is this plugin.

Some Registry Stack and App Kit source materials require separate access.

## What's here

| Path | What it is |
|---|---|
| `references/handoff.md` | The hand-off contract, field by field |
| `references/handoff.schema.json` | The contract as JSON Schema |
| `references/required-from.json` | The 13 things Registry Stack needs that XStack does not ask, and what each level (alpha, beta, live) requires |
| `scripts/validate_handoff.py` | Validates a `service-handoff.yaml` |
| `skills/design-to-handoff/` | Turns one XStack prototype iteration into a `service-handoff.yaml`, with evals |
| `skills/handoff-to-brief/` | Prepares and checks `BRIEF.md` for Registry Stack v0.52.0 |
| `references/brief-decisions.md` | Describes the scope and decision input for the build brief |
| `pilots/household-support-grant/` | The v1 hand-off, scoped alpha decisions and rendered brief for the fictional Kestria pilot |
| `tests/` | Tests for the validator, the eval grader and the brief command |

## Load the bridge locally

From the fork checkout, run `claude --plugin-dir ./registry-bridge`. Invoke `/registry-bridge:design-to-handoff` for a chosen prototype or `/registry-bridge:handoff-to-brief path/to/service-handoff.yaml` for an existing v1 hand-off. To supply reviewed decisions, pass the decisions file as the second argument.

## Read or reproduce the pilot brief

Read the [Household Support Grant BRIEF.md](pilots/household-support-grant/BRIEF.md) alongside the [v1 hand-off](pilots/household-support-grant/service-handoff.yaml). The brief scopes one synthetic self-service intake, using BReg for the write and App Kit for the portal. It specifies deferred capabilities and phase requirements. Pass the brief to the integration team as `project/registry/BRIEF.md` when working in App Kit.

The command prints Markdown. A different target phase can be checked with `--level beta` or `--level live`. Exit `1` with a **Blocked** draft means the named decision owners need to resolve those rows before that phase can proceed.

```bash
uv run --no-project registry-bridge/scripts/handoff_to_brief.py \
  registry-bridge/pilots/household-support-grant/service-handoff.yaml \
  registry-bridge/pilots/household-support-grant/brief-decisions.yaml
```

## Checks

From the repository root:

```bash
uv run --no-project --with pytest --with jsonschema --with pyyaml pytest registry-bridge/tests
uv run --no-project registry-bridge/scripts/validate_handoff.py registry-bridge/pilots/household-support-grant/service-handoff.yaml
claude plugin validate --strict registry-bridge
```

Kestria is a fictional country. Every person, number and institution in the pilot is fictional.
