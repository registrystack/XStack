# Build brief inputs

`handoff_to_brief.py` combines a v1 `service-handoff.yaml` with a `brief-decisions.yaml`. The hand-off is the design evidence. The decision file is a bridge authoring input. The output is Markdown suited to review and to App Kit's `project/registry/BRIEF.md` convention.

Start with the [standalone pilot decisions](../pilots/household-support-grant/brief-decisions.yaml) or the [integrated pilot decisions](../pilots/household-support-grant/integration/brief-decisions.yaml). Both follow the [decision input schema](brief-decisions.schema.json).

| Input | What to record |
| --- | --- |
| `service` | The hand-off's `service.id`. |
| `level` | The phase these build choices cover. Use `--level` to check a different phase or request a brief at a different level from the original design. Record decisions for the requested phase before building from it. |
| `scope.purpose` | The smallest useful slice, selected products and what each owns, the starter workspace with evidence of its availability, plus excluded capabilities. |
| `scope.people` and `scope.access` | Named people and services, who they act for, identity claims and provider, profiles, explicit operations, visible and writable inputs or fields, row boundaries, applicable audiences and purposes, and authority over disclosure. |
| `scope.records` and `scope.requests` | What is recorded, minimum inputs, effects and status. Name each BReg Action, its mode, the exact authority for review and application, and what the person sees after a confirmed write. |
| `scope.journeys` | An App Kit `J-n` for each selected journey with the person, purpose, trigger, confirmed outcome, refusal and recovery paths, and source refs back to the hand-off. |
| `gaps` | One row per gap ID, giving `status`, `decision`, `owner`, `source` and `review_trigger`. Use a short statement of the actual choice and a source pointer. Include evidence tags such as `[DOCUMENT]`, `[PRODUCT]` or `[ASSUMPTION]`. |
| `resolutions` | Optional. For each unresolved hand-off ref answered at the target phase, record the `decision`, `owner` and `source`. An owner can explicitly remove a dependency from scope and document what takes its place. |

At **alpha**, a gap can be `proposed`, `deferred` or `excluded` when the scope has a safe synthetic disposition. Use demo identity, a local runtime and bounded access. Admit only the data and capability the slice needs. Use `open` for a decision that blocks the selected slice.

At **beta**, every trust-boundary gap needs an `agreed` decision with the accountable owner and source. For a feature the service owner excludes, record the agreed scope and why it answers that requirement. Convenience defaults are visible in the decision log. At **live**, every gap needs an explicit owner-backed answer to its live requirement, including convenience decisions where they apply. The phase questions come from [required-from.json](required-from.json). The renderer can check the presence and status of the recorded answers. The owner and the integration team verify what the cited evidence actually authorizes.

An `unresolved` v1 question blocks from its `required_from` level unless a resolution is recorded for the target phase. Other unresolved rows block from alpha because v1 gives them no later required level. Design questions and tags stay visible for service-owner triage, including items outside the selected slice. Cross-check relevant tags before accepting a gap answer.

The command writes Markdown to stdout. Exit `0` means the phase decisions are recorded, `1` means invalid inputs or phase blockers, and `2` means invalid command usage. Valid inputs with blockers yield an inspectable draft clearly labelled **Blocked**, with diagnostics on stderr. Keep that draft separate from a brief used for configuration.
