---
description: How much log history a computer keeps — a fixed number of archives per log file, the same on macOS and Linux — and why it is bounded by count and not by age.
---

# Log Retention Window — Spec

## What it is

The retention window is how far back `instrukt-ai-logs` can still read. It is
set by the rotation that `instrukt-ai-log-setup` wires: each log file keeps a
fixed number of rotated archives beside the live file, and every rotation
discards the oldest.

## Canonical fields

### One depth for both systems

The depth is the only retention setting, and it is the same on macOS and Linux:
the tool declares it once and writes it into both rotation configurations.
There is no setting per app and no expiry by age. The number, the size that
makes a file due for rotation and the interval at which that is checked are in
`project/logging/spec/contract`, under Rotation.

### What the depth promises

The promise is a number of archives, not a number of days. The window in days is
the depth times the rotation size, divided by what the service writes per day.
It stretches when a service is quiet and shrinks when it is loud.

### Why not by age

Neither rotation program can expire archives by age under a size trigger:

- `newsyslog` has no field for the age of an archive. Its `when` field starts a
  rotation and never removes an archive
  ([newsyslog.conf(5)](https://man.openbsd.org/newsyslog.conf.5)).
- `logrotate` checks `maxage` only while it rotates that log
  ([logrotate(8)](https://man7.org/linux/man-pages/man8/logrotate.8.html)). A
  quiet log never reaches the size, so nothing expires. Once it does, `maxage`
  removes archives the depth would have kept.

An age limit would therefore shorten the history of quiet services and do
nothing for loud ones.

## Use cases

### UC-RW1: An operator who wires rotation on macOS keeps the stated history

```gherkin
Given a Mac on which services write logs
When an operator runs the rotation setup
Then each log file keeps the declared number of archives
And a log file is due for rotation once it reaches the declared size
And the archives are compressed and readable by that user only
```

### UC-RW2: An operator who wires rotation on Linux keeps the same history

```gherkin
Given a Linux computer on which services write logs
When an operator runs the rotation setup
Then each log file keeps the same number of archives as on macOS
And a log file is due for rotation once it reaches the declared size
```

## Known caveats

- The size makes a file due; it does not cap it. A service that writes faster
  than rotation runs keeps its newest history in one uncompressed file.
- The setup covers the shared log root. A directory chosen with `{APP}_LOG_DIR`
  outside that root is not rotated.
- Archives are discarded only by a rotation. On a computer where rotation was
  never wired, everything is kept and the files grow without bound.
- On macOS a rotation can cost each writer one line that was on its way
  (`project/logging/spec/contract`, under Rotation).

## See Also

- [project/logging/spec/domain/logging](../../domain/logging.md)
