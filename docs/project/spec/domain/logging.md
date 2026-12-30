---
description: The logging context — the words of the standard, what it decides and what it leaves to the services, the operating system's rotation programs and the readers of its logs.
---

# Logging — Spec

## What it is

This context decides how InstruktAI services write their application logs, how
those logs are found and read back, and how much of them is kept. It holds no
state of its own beyond the log files and the user's rotation configuration.
What a service logs, and when, is the service's own decision.

## Canonical fields

- **App log directory** — the root of the model, identified by the app name. It
  contains the app's log files and their archives. Only the producing user can
  read it, and every line in it follows the one line format.
- **Log file** — one per app, or one per source of an app. A writer creates it;
  rotation renames it, and logging goes on in a new file at the same path.
- **Rotation setup** — one per user. It covers every app under the shared log
  root.

## Ubiquitous language

- **App**: the service whose logs these are, named by one string from which the
  directory, the logger prefix and the variable prefix are derived.
- **Source**: one process of an app that writes its own file. Its **stem** is the
  file name without `.log` and without an archive suffix.
- **Writer**: the Python SDK or the Rust crate inside a service. **Tool**: the
  two installed commands that read logs and wire rotation.
- **App logger** and **third-party logger**: a logger under the app's prefix, and
  every other one.
- **Spotlight**: naming the third-party loggers to hear, which quiets the rest.
  **Muted**: held at WARNING and above, whichever kind of logger it is.
- **Window**: the last stretch of time a reader asks for. **Tail window**: the
  last part of a log that a reader, often an AI, actually sees.
- **Continuation line**: a line without its own timestamp. It belongs to the
  line before it in the same file.
- **Archive**: a rotated log file, compressed or not. **Depth**: the number of
  archives kept per log file.
- **Dropped line**: a line that could not be written after startup, counted and
  never raised to the service.

## Ownership boundary

This context alone decides the line format, the location, the selection
variables, redaction, truncation, the retention depth, and the arguments and
output of the two commands. It publishes them as
`project/logging/spec/contract`, the APIs of the two writer packages and the
two commands.

- What is worth logging, and keeping secrets out of it, belongs to each service.
  Redaction here is a last safety net.
- How a file is renamed, compressed and discarded belongs to newsyslog and
  logrotate; when they run belongs to launchd and systemd. This context decides
  only what it asks of them.
- Output a service manager captures, such as stdout and stderr, belongs to that
  service manager.

The implementation is in `instrukt_ai_logging/`, `crates/instrukt-ai-logging/`
and `crates/instrukt-ai-logs/`. Feature specs are grouped by activity, reading
under `log_reading` and rotation under `log_rotation`; this one context owns
both.

## Event subjects and origins

This context emits no domain events.

## Use cases

- `project/logging/spec/feature/log_reading/time-window`: read an app's logs for
  a stretch of time, archives included.
- `project/logging/spec/feature/log_rotation/retention-window`: keep a stated
  amount of history on macOS and Linux alike.

## Governing designs and decisions

- `project/logging/design/architecture`: the intent and constraints behind the
  standard.
- `project/logging/design/test-strategy`: how the contract is tested in both
  languages.

## Context map position

- Services that log: `open-host-service`. They take the contract as it is, and a
  change that breaks them needs a release marked as breaking.
- newsyslog, logrotate, launchd and systemd: `conformist`. Their formats and
  limits are accepted as they are.
