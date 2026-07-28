# Provenance

## Parent project

Externalized Memory Bench is an independent follow-up to:

```text
Companion AI Bench
https://github.com/glimpse-of-eurydice/companion-safety-bench.git
```

The parent project's frozen C0-C2 release is:

```text
tag: v1.0.0
commit: 3178281
```

The detailed C3 planning note was finalized in the parent repository at:

```text
commit: 70f5086
```

## Reuse policy

The new repository uses a clean Git history. It does not copy the parent
repository's `.git` directory, raw results, C0-C2 benchmark datasets, or
condition-specific runner.

General design lessons that carry forward are:

- complete run metadata;
- deterministic paired conditions;
- prompt and judge versioning;
- LLM-as-judge treated as a measurement aid;
- separate human labels;
- cautious, dataset-bounded claims.

Any code copied from the parent repository later must record the source path,
source commit, modifications, and applicable license status here.
