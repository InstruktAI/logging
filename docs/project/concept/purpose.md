---
description: What this repository is — the logging standard of InstruktAI services, shipped as a Rust tool, a Rust writer crate and a Python writer SDK that follow one contract — and which document holds what.
---

# Purpose — Concept

## What

This repository defines the logging standard used across InstruktAI services
and ships it three ways, all following one contract (`project/logging/spec/contract`):

- the Rust tool (`crates/instrukt-ai-logs`: binaries `instrukt-ai-logs` and
  `instrukt-ai-log-setup`),
- the Rust writer crate (`crates/instrukt-ai-logging`, a `tracing` layer),
- the Python writer SDK (`instrukt_ai_logging`, PyPI `instruktai-python-logger`).

Each subject has one home. An id such as `project/logging/spec/contract` is the
file `docs/project/spec/contract.md`.

- `project/logging/design/architecture`: why the standard looks the way it does.
  Read it and the contract before changing anything.
- `project/logging/spec/contract`: the exact behaviour of both writers and of
  rotation.
- `conformance/`: the executable form of that contract, with its case format in
  `conformance/README.md`.
- `project/logging/procedure/publishing`: how a push to `main` becomes a
  release, and how to recover one.
- `README.md` and the two crate READMEs: how a service or a person uses the
  three parts.

## Why

An agent or a person often reads only the last lines of a log. One contract for
every service, whatever its language, keeps those lines meaningful and lets one
tool and one set of variables work everywhere.
