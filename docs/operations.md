# UOIS operations runbook

## One-time setup
1. Create an Airtable personal access token scoped to this base with record read/write access.
2. In GitHub, open Settings → Secrets and variables → Actions.
3. Add the five secrets listed in the root README.
4. Confirm GitHub Actions is enabled.
5. Open Actions → UOIS daily public-source collection → Run workflow.
6. Inspect Collection Runs and new Signals in Airtable.
7. Keep a Sources record Active only when automated access is permitted.

## Required secrets
- AIRTABLE_PAT
- AIRTABLE_BASE_ID
- AIRTABLE_SOURCES_TABLE_ID
- AIRTABLE_SIGNALS_TABLE_ID
- AIRTABLE_RUNS_TABLE_ID

## Failure handling
- 401/403: check token validity, base access and scopes. Never paste tokens into issues or logs.
- 404: verify base and table IDs.
- 422: compare Airtable field names and select options with the current schema.
- Feed errors: check source URL, publisher availability, rate limits and terms.
- Zero signals: inspect the feed manually; zero may be legitimate or indicate an overly narrow filter.
- Partial status: some feeds failed while others completed; inspect the Errors field.

## Human control
Automation must not mark evidence Verified, claim a payer is confirmed, mark an Opportunity Paid Pilot or Building, or delete contrary evidence. Those decisions require primary-source checks and customer-level evidence.
