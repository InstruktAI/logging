---
description: Why the logging standard looks the way it does — one primary stream per service at a predictable path, readable single lines, few stable knobs, one tool beside two thin writers, and rotation that runs entirely as the user.
---

# Architecture — Design

## Purpose

This document captures the design intent and constraints of the InstruktAI
logging standard: the Python writer SDK (`instrukt_ai_logging`), the Rust writer
crate (`instrukt-ai-logging`) and the Rust tool (`instrukt-ai-logs`,
`instrukt-ai-log-setup`) that reads the logs and wires their rotation.

The exact behaviour both writers (Python and Rust) implement — line format, log
location, env vars and selection, redaction, truncation, file handling and
rotation — is specified in `project/logging/spec/contract`, with `conformance/`
as its executable form.

**Primary intent.** Logs must remain meaningfully queryable even when a consumer
(especially an AI) only reads a limited "tail window" (e.g. the last N
characters). The most common failure mode is third-party debug/info spam pushing
important service logs out of the window.

## Inputs/Outputs

- A writer takes the app name, an optional source (one per process of an app
  with several) and the app's environment variables. It appends lines to one
  file and returns that file's path.
- `instrukt-ai-logs` takes an app name and a time window. It prints the lines of
  all the app's files, rotated archives included, merged by time.
- `instrukt-ai-log-setup` takes nothing. It writes the user's rotation
  configuration and scheduler unit, loads the scheduler, and reports what is
  wrong with them.

## Invariants

### One primary log stream per service

- Prefer a single primary file per service (rotated) instead of many
  per-component files.
- Query by logger namespace and key/value fields inside the log line.

### Local-first storage; predictable path

- Default target path is `$XDG_STATE_HOME/instrukt-ai/{app}/{app}.log`
  (fallback `~/.local/state`, per the XDG Base Directory spec), identical on
  macOS and Linux.
- The default path is user-writable by construction — no installer step, no
  sudo or elevated permissions. A nonempty `{APP}_LOG_DIR` selects the complete
  app directory through the shared resolver; unset/empty keeps the default.
  An unwritable override fails rather than redirecting logs.
- Both writers fail fast: an unopenable log file/dir raises out of
  `configure_logging(...)` (Python) or is an `Err` from `init`/`Builder::init`
  (Rust) rather than degrading, since a process that cannot write its logs
  must not start blind. A Rust host can explicitly provide a writer to keep
  structured, redacted diagnostics on a destination it already owns.
- Path rules live once per language: `resolve_log_dir`/`resolve_log_root` in
  the Rust crate serve both the Rust writer and the tool.

### Human-readable text, structured enough for machines

- Use a consistent single-line format.
- Include lightweight key/value fields when helpful.
- Avoid JSON-first unless a consumer explicitly requires it.

### Minimal knobs; stable contract

- Four variables per app select what is logged: a level for the app, a level for
  third-party loggers, a list of third-party loggers to spotlight, and a list of
  loggers to mute.
- Spotlighting some third-party loggers holds every other one at WARNING and
  above. Muting holds a logger there whether it is the app's own or not, so a
  noisy part of an app can be silenced too.
- `project/logging/spec/contract` holds their names, defaults and exact rules.

### One tool, two writers

- The reader and the rotation setup are one Rust tool, installed once per
  machine, independent of any service's language or virtualenv.
- Each language gets a thin writer that follows the contract; the shared
  `conformance/writer` cases keep their output identical.

### Infra logs are separate

Application logs (Python `logging`, Rust `tracing`) and service-manager/process
logs (stdout/stderr, crash-before-logging) are different layers. The storage
contract of this project covers application logs only.

### Non-negotiables

- Rotation must exist and run entirely as the producing user: a per-user
  rotation conf plus a per-user scheduler (launchd LaunchAgent on macOS,
  systemd user timer on Linux), wired once and idempotently by the explicit
  runtime-install step (`instrukt-ai-log-setup`, the Rust tool; `make
  install-runtime` in this repository) — never by a writer
  (`configure_logging(...)` in Python, `init` in Rust), which ensures only
  the log directory and file. No `/etc` configuration, no sudo, no system
  rotation daemon — root never touches these files, so rotated/recreated logs
  cannot come back root-owned.
- No secret leakage (redaction must be part of the standard).
- Large payloads must not dominate the tail window (truncate very long lines).

## Primary flows

1. A machine is prepared once: `instrukt-ai-log-setup` wires rotation for every
   app under the shared log root, present and future.
2. A service configures its writer at startup and logs. The writer notices when
   rotation has moved its file and continues in the new one.
3. A person or an agent reads a window with `instrukt-ai-logs`, and follows it
   live when needed.

## Failure modes

- **The log cannot be opened at startup.** The process stops. Path, writer and
  rotation all belong to the user, so this means a genuine local
  misconfiguration.
- **A line cannot be written later.** The line is dropped, counted and reported
  on stderr; the service continues (`project/logging/spec/contract`).
- **Rotation was never wired, or its scheduler refuses.** Logging continues and
  the files grow without bound. `instrukt-ai-log-setup` reports the problem and
  exits with an error; no writer warns about it.

## See Also

- [project/logging/spec/contract](../spec/contract.md)
- [project/logging/design/test-strategy](test-strategy.md)
