---
description: The rules every change here keeps — both languages change together, the four selection variables stay stable, the behavioral invariants of the log files, the checks to run, and versions that only the release bumps.
---

# Conventions — Policy

## Rules

### Contract and knobs

- Python and Rust are in scope alike. A change to the contract changes both
  writers, `project/logging/spec/contract` and the `conformance/` cases
  together.
- Keep the env var contract stable:
  - `{APP}_LOG_LEVEL`
  - `{APP}_THIRD_PARTY_LOG_LEVEL`
  - `{APP}_THIRD_PARTY_LOGGERS`
  - `{APP}_MUTED_LOGGERS`
- Prefer adding capabilities behind existing knobs over introducing new knobs.
- A deliberate departure of the tool from 0.6.x is a `tool-*` conformance case
  and a `CHANGELOG.md` entry.

### Behavioral invariants

- Logs remain tail-friendly: prevent third-party spam from pushing signal out
  of the tail window.
- Output stays human-readable, single-line per event.
- Default log destination targets `$XDG_STATE_HOME/instrukt-ai/{app}/{app}.log`
  (fallback `~/.local/state`, per the XDG Base Directory spec) — one
  predictable default location. Nonempty `{APP}_LOG_DIR` selects the complete
  app directory through the existing shared resolver; unset/empty keeps the
  default.
- Rotation is owned by the library in user space (newsyslog/logrotate run as
  the producing user); never reintroduce root-owned rotation or system `/etc`
  config.
- Logging fails fast at startup; never degrade or continue when it cannot
  initialize.
- Redact secrets and truncate very long lines (tail killers).

### Implementation

- Python: stdlib `logging` only, no runtime dependencies. Rust: `tracing`
  (plus `tracing-log` for the `log` crate); no panics or `unwrap`/`expect`
  outside tests.
- Third-party selection is by logger prefix (dotted namespace; in Rust also
  `::`), e.g. `httpcore` means `httpcore.*`.
- The "ours vs third-party" boundary is deterministic and requires no
  filesystem layout change.
- One unified tool (`instrukt-ai-logs`, Rust) serves retrieval and time slicing
  on every platform; its behaviour is pinned by `conformance/reader` and
  `conformance/setup`.
- `make install` prepares this checkout only. Wiring rotation into the user's
  launchd or systemd is the separate, explicit `make install-runtime`.

### Checks

- Add unit tests or conformance cases for any behavior change. They use
  temporary `HOME` and XDG directories and fake `launchctl`/`systemctl`, never
  the real ones (`project/logging/design/test-strategy`).
- `make lint` and `make test` run every check of both languages; `make format`
  formats. One language alone:
  - Python: `uv run ruff format .`, `uv run ruff check .`, `uv run pyright`,
    `uv run mypy`, `uv run pytest`.
  - Rust: `cargo fmt --all`,
    `cargo clippy --workspace --all-targets -- -D warnings`,
    `cargo test --workspace` (unit, integration and conformance tests).
- `make test` stays within one minute on a developer's Mac with warm build
  output, measured with `time make test`. What needs longer belongs in
  `.github/workflows/build-verify.yml`, which proves the release artifacts on
  every pull request.

### Versions and releases

- One version covers `pyproject.toml`, `uv.lock`, `Cargo.toml` and
  `Cargo.lock`; `python3 .github/scripts/version.py check` verifies it. Never
  bump by hand: every push to `main` runs `auto-release.yml`, whose inspector
  decides `minor`, `patch` or `none`, and which builds and verifies the release
  commit before it tags and publishes anything
  (`project/logging/procedure/publishing`).
- A push to `main` that changes a shipped file publishes to crates.io and PyPI,
  where a version can never be replaced. Shipped are the Python package and its
  metadata (`README.md` included), both crates with their sources and READMEs,
  and the versions in `Cargo.lock` of the crates they are built from.

## Rationale

- Services import the SDK at startup, so a dependency of the logger would
  become a dependency conflict in every one of them.
- A small, stable set of variables can be taught and searched for across
  services; each extra knob makes that harder.
- A process that cannot write its logs must not start blind.
- Root-owned rotation hands the producing user files it can no longer write.

## Scope

Every change to this repository, in either language.

## Enforcement

`.github/workflows/ci.yml` runs the checks and both conformance suites on every
pull request. Review judges the rules a check cannot see.

## Exceptions

A runtime dependency of the Python SDK needs its reason in the commit body.
