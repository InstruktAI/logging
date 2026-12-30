---
description: What binds every test here — one conformance tree run by every implementation, isolation through temporary home and XDG directories, fake schedulers only, and hard time limits.
---

# Test Strategy — Design

## Purpose

Constrain how this repository is tested. The tests are the contract's
executable form: they fail when public behaviour changes. The suites document
themselves; this design holds only what binds every current and future test.

## Inputs/Outputs

Inputs are the pytest suite under `tests/`, the cargo tests of both crates and
the JSON cases under `conformance/`. The output is one pass or fail from
`make test`.

## Invariants

- **One fixture tree, run by every implementation it describes.**
  `conformance/` is the only fixture tree. Both writers run the `writer/`
  cases; the built binaries run the `reader/` and `setup/` cases. Expected
  values come from the contract, or from 0.6.x where they pin preserved
  behaviour. A case one runner cannot run is a defect in the case, never a
  skip; only the `setup/` cases of the other operating system are passed over.
- **A case or test that covers a feature-spec use case names the spec and the
  use-case id** in its description or comment.
- **No shared state between tests.** Python logging is a process-wide
  singleton: tests that configure it restore the root handlers and level, and
  the Python conformance runner resets every logger level between cases. Rust
  writer cases go through a layer per case; only the dedicated `init*` tests
  install the global subscriber.
- **Isolation through the platform's own mechanism.** Every test gets temporary
  `HOME`, `XDG_STATE_HOME` and `XDG_CONFIG_HOME`. No test writes to the real
  `~/.local/state`, `~/.config` or `~/Library/LaunchAgents`.
- **No real scheduler, ever.** Setup cases run with `PATH` holding only fake
  `launchctl` and `systemctl` that record their arguments and answer from the
  case. How newsyslog, logrotate, launchd and systemd behave is out of scope.
- **A runner reads the fixtures of the checkout it runs in.** The Rust runners
  find `conformance/` through the run-time `CARGO_MANIFEST_DIR`, because a
  shared cargo target directory can reuse a test binary built in another
  checkout.
- **Time limits are hard.** `pyproject.toml` declares the limit per Python test
  and per session, and the Rust runner kills a reader process that overruns.
  A test over its limit is a defect to fix, never a reason to raise the limit.

## Primary flows

A change to the contract starts with a conformance case that fails in both
languages. Behaviour only one language has gets a test in that language's suite.

## Failure modes

Behaviour that needs a real scheduler, the network or the user's own home is
not covered by a test. `project/logging/spec/verification-substrate` names how
it is checked instead, and what stays unchecked.
