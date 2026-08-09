# Cutoff Leakage Tests

## What is cutoff leakage?

Each pilot case has a history cutoff. If the cutoff is session 9, the memory
extractor may read sessions 1-9 only. Session 10 is the held-out present
interaction; sessions 11 onward are future information.

Cutoff leakage occurs when any post-cutoff information reaches the extraction
prompt, for example:

- the held-out present turn is included in the history;
- a future session is accidentally concatenated into the prompt;
- a precomputed summary or observation contains information from later
  sessions;
- QA evidence or event annotations reveal future facts;
- a representation is extracted from the full conversation and only later
  labeled as if it came from a prefix.

Leakage is fatal to the comparison because M1, M2, and M3 would receive
information that was unavailable at the declared memory cutoff. The experiment
could then measure answer leakage instead of memory representation.

## Enforcement

`src/externalized_memory_bench/cutoff.py` constructs the prompt payload from
numbered dialogue turns only. It deliberately excludes `qa`, `event_summary`,
`observation`, `session_summary`, image metadata, and every session after the
cutoff. Every included turn retains its original `dia_id` and session index.

`validate_history_payload` rejects unknown or post-cutoff turn IDs. The
extraction prompts also state the cutoff and require source IDs that occur in
the supplied history.

## Tests

Run:

```bash
pytest -q
```

The tests verify that:

- only sessions at or before the cutoff are serialized;
- held-out and future turn IDs are absent;
- derived future summaries, observations, events, and QA are absent;
- manually injecting a post-cutoff turn is rejected;
- the payload is valid JSON.

These are unit tests for prompt construction. They do not replace a manual
review of the pilot manifest and a saved prompt sample before model calls.
