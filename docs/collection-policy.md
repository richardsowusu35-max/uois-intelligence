# Collection policy

Use public RSS/Atom feeds and documented public APIs only where the source terms permit automated retrieval. Respect rate limits, copyright notices and source-specific conditions.

Do not bypass login walls, paywalls, CAPTCHAs or technical controls. Do not collect personal or sensitive data unnecessarily. Store metadata and short excerpts, not full copyrighted articles. Do not infer global scope from a domain name or describe vendor-sponsored findings as independent research.

## Current collector behavior
1. Reads active RSS source records from Airtable.
2. Fetches sources whose Access Method is RSS.
3. Parses RSS items and Atom entries.
4. Extracts title, URL, publication date and summary.
5. Applies a transparent keyword filter.
6. Deduplicates on normalized URL and title.
7. Writes candidate Signals with Processing Status New.
8. Writes a Collection Runs audit record.

It does not crawl linked pages, extract full reports, identify buyers, estimate losses or validate opportunities.

## Known limitations
- Keyword filtering creates false positives and false negatives.
- RSS summaries may be missing, truncated or contain HTML.
- Date formats vary by publisher.
- The first version processes at most 50 items per feed.
- Some publishers may not permit automated collection; review terms before activation.

## Weekly human review
Verify the source, date, geography, methodology, sponsorship and relevance. Preserve contrary evidence. Promote only signals that identify a meaningful workflow and affected actor.

## Source admission checklist
- [ ] Public feed/API and access method confirmed.
- [ ] Terms and attribution requirements reviewed.
- [ ] Geography and industry scope described accurately.
- [ ] Rate limits and update cadence understood.
- [ ] No authentication bypass or unnecessary personal-data collection.
