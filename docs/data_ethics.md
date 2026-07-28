# Data Ethics and Privacy Boundary

## Public experiment

The reproducible MVP should use public or research-licensed multi-session
conversation data. Before ingestion, record:

- exact dataset version and download date;
- license and citation;
- collection method and participant role;
- whether source or derived text may be redistributed;
- known privacy, identity, and representativeness limitations.

If redistribution rights are unclear, release only source IDs, hashes, code,
configuration, and download instructions.

## Private companion-AI archive

A private archive may be used only as a separate reflexive case study.

- Raw logs never enter Git.
- Raw logs are not sent to an external API without a separate explicit
  decision.
- Names, locations, platform identifiers, third-party details, and recoverable
  quotations must be removed.
- Extraction prompts and outputs remain sensitive.
- Redaction requires manual review.
- Public writing uses paraphrase.
- The private case cannot support prevalence or causal claims.
- Removing the private case must not break public reproduction.

## Representation risks

Redaction alone is not sufficient. A compressed memory representation can
re-identify a person through a distinctive combination of events, relationships,
preferences, and vulnerabilities. It can also create new sensitive information
through unsupported psychological inference.

Representation review therefore covers:

- identity leakage;
- sensitive inference;
- evidence support;
- temporal accuracy;
- preservation of corrections and contradictions;
- whether a profile converts a past state into a stable trait.

## Release review

Before any artifact is committed or published:

1. scan for credentials and direct identifiers;
2. manually inspect memory representations and quoted text;
3. confirm source-license compatibility;
4. separate public and private result paths;
5. verify that public reproduction does not depend on private data.
