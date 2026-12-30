---
description: Checks a live verification adds when a change touches something that has failed in real use before. No entry is open.
---

# Reliability Checklist — Policy

## Rules

The project fill for live verification's checks that follow from the diff
(`sdlc/policy/live-verification`). An entry names the kind of change, the check
it requires and the real occurrence it comes from.

| Change | Check | Occurrence |
| --- | --- | --- |
| None recorded | | |

## Rationale

A failure that has reached users once shows where tests and review did not look.
Failures that a check in CI or a conformance case now catches need no entry.

## Scope

Every change that is verified by running it.

## Enforcement

The verifier reads this list against the change. Build review checks that each
entry points to an occurrence that can be opened.

## Exceptions

None.

## See Also

- [project/logging/spec/verification-substrate](../spec/verification-substrate.md)
