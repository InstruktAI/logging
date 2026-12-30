---
description: What settling a dependency update means here — a merged Rust update publishes a release that cannot be taken back — with the criteria for the dependencies the contract rests on.
---

# Dependency Update Focus — Spec

## What it is

The project fill for settling dependency updates
(`sdlc/procedure/lifecycle/integrate`). No branch or group has a procedure of
its own; the general rules apply to all of them, with the facts and criteria
below.

## Canonical fields

### A merge releases

Every push to `main` starts the release workflow
(`project/logging/procedure/publishing`). An update of a Rust crate that the
programs or the writer crate are built from changes what is shipped, so it is
released to GitHub, crates.io and PyPI without another question. Updates of
GitHub Actions, of Python development tools and of crates used only by tests or
benchmarks release nothing.

- Put updates that are ready together into one candidate. Each separate merge
  is a release of its own.
- A release ends by pushing its own commit to `main`. Let a running release
  finish before promoting the next candidate, and compose that candidate on the
  release commit. When `main` moves first, the running release stops without
  publishing, and the next push releases both.

### What to look at

- **`fancy-regex`** interprets what people pass to `--grep` and `--exclude`. The
  tool promises Python's regular expressions; the `filter_*` cases in
  `conformance/reader` pin that. A changed expectation there is a changed
  contract, not a fixture to update.
- **`memchr`** finds the secrets the Rust writer redacts, and **`time`** makes the
  timestamp of its lines. The `conformance/writer` cases decide, unchanged.
- **`tracing`, `tracing-subscriber`** are part of the writer crate's public
  interface: services pass its layer to their own subscriber. A version they
  cannot combine with theirs breaks them.
- **The minimum Rust version** in `Cargo.toml` is a promise to those who build
  the crates. An update that needs a newer one is a breaking change.
- **Runner images** in `build-verify.yml` set the oldest system the programs run
  on. `renovate.json` keeps them out of the updates on purpose.

### A red check that says nothing about the update

The macOS jobs wait for a scarce kind of runner. GitHub reports a job that never
got one as failed or cancelled, with the note that it was not acquired by a
runner. Run that job again; the update is not the cause.

## See Also

- [project/logging/procedure/publishing](../procedure/publishing.md)
