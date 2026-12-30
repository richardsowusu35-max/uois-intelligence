# Unmet Opportunity Intelligence System (UOIS)

A global, evidence-first system for discovering, investigating and commercially validating unmet needs across industries and countries.

**Mission:** discover recurring operational problems; trace their causes and economic consequences; identify affected actors and budget holders; validate willingness to pay before building.

## System boundaries

- **Airtable** is the operational source of truth for Sources, Signals, Opportunities, Evidence and Collection Runs.
- **GitHub** holds versioned collection code, schemas, tests, runbooks and automation.
- **ChatGPT** supports research synthesis, hypothesis generation, evidence challenge, workflow analysis and commercial decision support. It must not silently convert hypotheses into facts.

## Core vocabulary

| Object | Meaning |
|---|---|
| Signal | A source-backed indication that an unmet need may exist. |
| Problem | A recurring failure or costly workaround in a real workflow. |
| Opportunity | A problem with an identifiable affected actor, economic consequence, plausible payer and deliverable intervention. |
| Evidence | A traceable item supporting or contradicting a claim. |
| Experiment | A test designed to change a decision. |

A signal is not a validated problem. A validated problem is not automatically a business.

## Evidence rules

Classify claims as **verified, observed, reported, estimated, hypothesis, or unknown**. Record source URL, publisher, publication date, geography, sample/context and limitations. Vendor-sponsored research must be labelled. Do not generalize country-specific statistics globally. Preserve contrary evidence.

Evidence grades:
- **A:** direct customer, transaction or operational evidence.
- **B:** independent primary research or official statistics.
- **C:** repeated reported evidence or credible trade research.
- **D:** single, indirect or weakly contextualized report.
- **H:** hypothesis without supporting evidence.

## Opportunity gates

- **G0 — Workflow and evidence:** understand the actual work, actors, handoffs, data, failure modes and workaround. No substantial build before this gate.
- **G1 — Commercial:** identify the payer, purchasing authority, budget route and a credible willingness-to-pay test. No substantial build before this gate.
- **G2 — Delivery:** show the intervention can be delivered safely, legally and economically.
- **G3 — Repeatability:** demonstrate repeat use, retention and acquisition that can scale.

Scoring is a prioritization aid, not a substitute for gates:
- Economic pain / impact: 25%
- Willingness-to-pay evidence: 20%
- Customer accessibility: 15%
- Activity frequency: 10%
- Deliverability: 10%
- Differentiation: 10%
- Recurring revenue potential: 10%

## Initial Airtable workspace

Base: [Unmet Opportunity Intelligence System](https://airtable.com/apppKoTSRYRhfyhey)

Tables:
1. **Sources** — approved public source catalogue.
2. **Signals** — raw candidate signals.
3. **Opportunities** — problem dossiers and validation stage.
4. **Evidence** — atomic support and counter-evidence.
5. **Collection Runs** — collection audit trail.

Airtable base ID: `apppKoTSRYRhfyhey`

Table IDs:
- Sources: `tblekcZ5OKmQZO1FG`
- Signals: `tblcmosZG7sE2p5Vi`
- Opportunities: `tbl8r1H075lSudWPh`
- Evidence: `tblgMtGU7CNWjonVX`
- Collection Runs: `tbltdeajPUuL4vlZG`

## Automated collection

The first collector is deliberately conservative:
- Reads only Sources records marked Active and using RSS.
- Fetches public RSS/Atom feeds.
- Extracts title, URL, publication date and a short description.
- Filters candidate items using a transparent keyword list.
- Deduplicates on normalized URL + title.
- Writes candidate Signals and a Collection Runs audit record.
- Never promotes a signal to a validated problem or opportunity.
- Stores short excerpts and metadata, not full articles.

This is a **candidate-signal collector**, not an autonomous research analyst. Keyword filtering will miss relevant items and admit false positives; weekly human review is required.

### Configure GitHub Actions

In repository **Settings → Secrets and variables → Actions**, add:

| Secret | Value |
|---|---|
| `AIRTABLE_PAT` | Airtable personal access token with record read/write access to this base |
| `AIRTABLE_BASE_ID` | `apppKoTSRYRhfyhey` |
| `AIRTABLE_SOURCES_TABLE_ID` | `tblekcZ5OKmQZO1FG` |
| `AIRTABLE_SIGNALS_TABLE_ID` | `tblcmosZG7sE2p5Vi` |
| `AIRTABLE_RUNS_TABLE_ID` | `tbltdeajPUuL4vlZG` |

Do not put tokens in code, issues, commits or logs. Grant the Airtable token only the scopes and base access it needs.

The workflow is scheduled daily at 06:13 UTC (06:13 in Ghana, which uses UTC+0) and can also be run manually from the Actions tab. GitHub scheduled workflows may be delayed or disabled after 60 days of inactivity in public repositories; check Actions periodically.

## Local test

Requires Python 3.11+; the collector uses only the standard library.

```bash
python -m unittest discover -s tests -v
```

Run a safe parse-only smoke test:

```bash
python -m uois_collector --self-test
```

## First research batch

The initial Airtable records are a manual seed batch, not outputs from the scheduled collector:
- EU late-payment and supplier payment-term pressure.
- Manual supply-chain reporting.
- SME operational integration after AI adoption.

Treat these as investigation candidates. Confirm the original study methods, geography, sample and dates before relying on figures. Then interview affected operators and identify the actual payer.

## Operating cadence

- Daily: collect permitted public feeds and log results.
- Weekly: review new signals, duplicates, source quality, geography and sector bias.
- Monthly: review opportunity dossiers and customer validation.
- Quarterly: audit source permissions, false positives, missed coverage and collector performance.

## Roadmap

1. Establish and test this RSS ingestion baseline.
2. Add source-specific connectors only when access rights and data quality are understood.
3. Add human-in-the-loop classification and evidence extraction.
4. Add customer interview and payer-validation workflows.
5. Add portfolio-level discovery analytics after data quality is sufficient.

**No software-before-evidence. No score-overrides-gates. No invented customer demand.**
