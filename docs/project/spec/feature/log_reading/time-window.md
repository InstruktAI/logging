---
description: "Reading an app's logs for the last N minutes, hours or days: every line in the window, from the live file and its rotated archives, in time order — and where the tool looked when nothing matches."
---

# Time-Window Log Retrieval — Spec

## What it is

Someone investigating a service asks `instrukt-ai-logs` for the last stretch of
its logs. They get every line of that stretch, whether rotation has since moved
or compressed the file that holds it.

## Canonical fields

- `--since N` means everything in the last N. Compressing a rotated file never
  removes its lines from the result.
- An archive last modified before the window is skipped unread, so the time a
  read takes grows with the window and not with the number of archives.
- An empty result goes with a note on standard error, never on standard output,
  so a program reading the output sees no lines.
- The accepted windows, filters and messages are pinned by
  `conformance/reader`.

## Use cases

### UC-TW1: A developer reads a window that rotation has partly compressed

```gherkin
Given a service's live log file and two compressed archives of it
And one archive holds a line inside the last hour
And every line of the other archive is older than that
When a developer reads the service's logs for the last hour
Then the line from the first archive is in the output
And it stands in time order among the lines of the live file
And no line of the second archive is in the output
```

### UC-TW2: A developer who gets nothing back learns where the tool looked

```gherkin
Given every log line of a service is older than the last hour
When a developer reads the service's logs for the last hour
Then the output holds no log line
And a note names the directory that was read
And it gives the time of the newest line in that directory
```

## See Also

- [project/logging/spec/domain/logging](../../domain/logging.md)
