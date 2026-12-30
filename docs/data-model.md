# UOIS data model

## Entity boundaries
- Source: permitted place to collect information from.
- Signal: candidate indication from a source item.
- Evidence: atomic claim and provenance record.
- Opportunity: problem dossier, not an idea card.
- Collection Run: operational audit record.

Airtable is the operational source of truth. This repository stores code, schemas, tests and runbooks.

## Relationships
- One Source can generate many Signals.
- One Signal may be reviewed and linked to Evidence.
- One Opportunity can have many Evidence records.
- Evidence may support or contradict an Opportunity.
- Collection Runs record collection counts and failures.

## Epistemic labels
- Verified: independently checked against the underlying record or primary source.
- Observed: directly witnessed in a workflow or operation.
- Reported: stated by a source or interviewee but not independently verified.
- Estimated: calculated from stated assumptions or partial data.
- Hypothesis: plausible explanation awaiting a test.
- Unknown: not yet established.

A single source may support a reported claim; it does not prove willingness to pay.

## Global coverage
Record actual geographic scope and sector context for every item. Global is the ambition, not a default geography. Track coverage gaps and avoid over-weighting regions with stronger digital publication infrastructure.
