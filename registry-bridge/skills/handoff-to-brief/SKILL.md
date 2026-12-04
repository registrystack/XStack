---
name: handoff-to-brief
description: Prepare a Registry Stack v0.52.0 build brief from a validated v1 service-handoff.yaml. Select a scoped journey, products, roles, Actions and authority, record decisions with evidence and owners, then check the alpha, beta or live requirements and render BRIEF.md. Use when given an existing Registry Bridge hand-off and asked for build inputs for Registry Stack or App Kit.
argument-hint: "<service-handoff.yaml> [brief-decisions.yaml] [--level alpha|beta|live]"
---

# Hand-off to build brief

Read the v1 `service-handoff.yaml` as design evidence. Use its questions, pages, back-office rows, open items and gap references to write a scoped `BRIEF.md` for Registry Stack **v0.52.0**, source `71ea8a6ab185cdb546abb3f0c28b16bd14c3c336`. Keep the v1 file intact. Build owners can use the brief to prepare configuration and App Kit journeys.

1. **Validate the hand-off.** Run `uv run --no-project "${CLAUDE_PLUGIN_ROOT}/scripts/validate_handoff.py" PATH_TO_HANDOFF`. Use the hand-off's level unless the user names a different target. Read `${CLAUDE_PLUGIN_ROOT}/references/brief-decisions.md` and `required-from.json` in the same folder. Structural validation checks the design contract. Decide build readiness after reviewing the scope and gaps.
2. **Scope a build with the adopter.** Start from a named person, pages they can walk and an observable outcome. Link the selected journey to hand-off rows and mark excluded branches, channels and effects. Trace each selected product and operation to the v0.52.0 tagged source or matching released interface. For App Kit, follow its `registry/BRIEF.md` and `registry-apps` conventions where they fit. Confirm the host and client release compatibility before depending on them. Some product or Kit sources require separate access. If a required source or starter workspace is unavailable, name its owner and record the dependency as open. Use an existing template only after confirming its availability, files and capabilities. Treat the XStack prototype and its mock as design evidence.
3. **Write the decisions.** If the adopter supplies `brief-decisions.yaml`, review it against this hand-off and the requested level. Otherwise author it using the reference and the fictional pilot. State the record types and inputs, the named Actions and effects, each profile's allowed operations and rows, the identity and authority behind each grant, and who owns review and application. Use the smallest scopes supported by the pinned contracts. Assign an owner and review trigger to every gap. Mark assumptions `proposed` and retain questions that depend on unverified policy, platform or data. An explicit exclusion can keep a capability out of a synthetic alpha. For a beta or live decision that rules out a capability, cite the owner-confirmed scope as an answer to the phase requirement. A design note, a starter default, or an agent's proposal supplies evidence or an option for review. Record `agreed` only when the proper owner has answered the phase requirement and there is a source for their decision.
4. **Render and review.** Run the command below. Add `--level` to check a different phase. Review both the command's exit status and sections 0, 7, 9 and 10. Write the brief to the adopter's chosen path, or to `project/registry/BRIEF.md` in an App Kit project. Keep a blocked rendering as an explicitly marked draft and report each blocker with its owner. The next stage needs product-specific checks on the authored configuration and tests of the selected journeys against matching binaries.

```bash
uv run --no-project "${CLAUDE_PLUGIN_ROOT}/scripts/handoff_to_brief.py" PATH_TO_HANDOFF PATH_TO_DECISIONS
```

The fictional Household Support Grant example under `${CLAUDE_PLUGIN_ROOT}/pilots/household-support-grant/` supplies the v1 evidence, the alpha decisions and the rendered output. Keep the chosen phase and authority assumptions visible when passing the brief on.
