---
description: How a candidate of this repository is observed running for real — two command-line programs and two writer libraries in a temporary home, the system's own newsyslog, and the release artifacts that CI builds — and what stays unobserved.
---

# Verification Substrate — Spec

## What it is

The project fill for live verification (`sdlc/policy/live-verification`). It
names the real surfaces of this repository, how to run each one in isolation,
and the surfaces no run observes.

## Canonical fields

### Archetype and surfaces

Command-line programs and libraries. There is no service, database, browser or
container, so no verification image exists.

| Surface | Observed through |
| --- | --- |
| The files both writers produce | a small program per language that configures the writer and logs, then the file itself |
| `instrukt-ai-logs` | the built program reading those files |
| `instrukt-ai-log-setup` | the built program writing its configuration into a temporary home |
| Rotation around a running writer, on macOS | the system's `newsyslog` run on that configuration |
| Release archives, installer, crates and Python packages | `.github/workflows/build-verify.yml`, on every pull request |

### Execution host

`local` for the first four, `ci` for the release artifacts. The CI jobs hold a
read-only token and no secret, so their public logs are the evidence.

### Isolation

Every run gets its own temporary directory, removed when it ends, holding
`HOME`, `XDG_STATE_HOME` and `XDG_CONFIG_HOME`. Pass exactly these through
`env -i`, so nothing from the caller's environment reaches the program. Runs
share nothing and can go side by side.

`instrukt-ai-log-setup` also loads a scheduler into the login session of the
user who runs it, whatever `HOME` says. Give it a `PATH` holding an empty
directory only. It then writes every file, reports the scheduler as a problem
and exits with an error; that is the expected result here.

### Running it

1. Build with `cargo build --workspace`. The programs are in `target/debug/`.
   Prepare Python with `make install` and use `.venv/bin/python`.
2. In the isolated environment, let a writer log for an app, then read it back
   with `instrukt-ai-logs <app> --since 5m`.
3. Run `instrukt-ai-log-setup` as described above.
4. On macOS, let a writer pass the rotation size and keep it running. Run
   `/usr/sbin/newsyslog -r -f <home>/.config/instrukt-ai/newsyslog.conf`, log
   again, and read back. The archive and the new file together hold every line.
   `newsyslog` adds a line of its own to the new file, with the computer's name
   in it; keep that line out of anything published.

### Credentials

None. Publishing secrets exist only in the release workflow, which verification
never starts except as the dry run in `project/logging/procedure/publishing`.

### Blind spots

- Loading the scheduler into launchd or systemd, and its half-hourly runs. The
  `setup/` conformance cases check the exact commands against stand-ins.
- Rotation by a real `logrotate` on Linux. Conformance checks its configuration
  text only.
- Uploads to crates.io and PyPI, which cannot be undone and have no rehearsal
  beyond the dry run.

## See Also

- [project/logging/policy/reliability-checklist](../policy/reliability-checklist.md)
- [project/logging/design/test-strategy](../design/test-strategy.md)
