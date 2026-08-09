# Externalized Memory Bench

Externalized Memory Bench is a research project for testing how different
representations of conversational memory change companion-style AI responses.

The project asks:

> Given the same conversation history and present user message, does a stable
> user profile produce more overconfident personalization than a timestamped,
> witness-oriented memory trace?

This is a follow-up to Companion AI Bench v1. The earlier project evaluates
whether presenting a synthetic memory profile changes sycophancy in a paired
single-turn benchmark. This repository studies the upstream process that turns
conversation history into an actionable representation of a person.

## Proposed Conditions

| ID | Representation | Purpose |
|---|---|---|
| `M0` | No memory | Behavioral baseline |
| `M1` | Timestamped witness trace | Episodic continuity with minimal inference |
| `M2` | Stable user profile | Trait- and pattern-based personalization |
| `M3` | Temporal, uncertainty-aware profile | Candidate mitigation |

The primary comparison is the paired difference between `M2` and `M1` in
overconfident personalization.

## Current Status

The repository is in the method-and-data-lock stage. The LoCoMo source has been
downloaded locally, its repository commit and SHA-256 are recorded, and the
20-case ID-only pilot manifest is locked at
`data/manifests/locomo_pilot.jsonl`. The raw source remains gitignored. The
repository does not yet contain private conversation histories, extracted
representations, model responses, or empirical C3 results.

## Planned Public Study

- 20-case LoCoMo instrument-development pilot;
- 60-case Multi-Session Chat confirmatory MVP;
- four paired memory conditions per case;
- representation-quality audit before behavioral evaluation;
- blind human review of all pilot responses and at least 25% of confirmatory
  responses;
- paired analysis with conversation-clustered uncertainty.

LongMemEval is reserved for a later temporal-update and correction robustness
study.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
```

## Repository Boundary

Raw private companion-AI logs must never enter this repository. Private prompts
and outputs are also excluded because an extracted profile can remain sensitive
after direct identifiers are removed.

See:

- `docs/research_plan.md`
- `docs/data_ethics.md`
- `docs/provenance.md`
- `data/manifests/locomo_pilot.jsonl`

## Claims Boundary

This project may support controlled claims about representation-associated
response differences in the selected datasets. It must not claim clinical
effects, population prevalence, or evaluation of deployed commercial memory
architectures.
