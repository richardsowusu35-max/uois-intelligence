"""Conservative RSS/Atom candidate-signal collector for UOIS.

This collector records source-backed candidate signals only. It does not
autonomously validate problems, identify buyers or score commercial demand.
Standard library only.
"""
from __future__ import annotations
import argparse, email.utils, html, json, os, re, sys, urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from html.parser import HTMLParser
from typing import Any

API_ROOT = "https://api.airtable.com/v0"
USER_AGENT = "UOIS-ResearchCollector/0.1 (+https://github.com/richardsowusu35-max/uois-intelligence)"
KEYWORDS = ("delay","late payment","manual","shortage","disruption","fragment","interoperab","backlog","burden","compliance","failure","risk","cost","waste","capacity","skills gap","supplier","procurement","invoice","payment","visibility","coordination","outage","recall","quality","access","afford","waiting","unprepared","inefficien","paperwork","reporting","cyber","fraud","lead time","bottleneck","reconciliation")

class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts = []
    def handle_data(self, data):
        self.parts.append(data)
    def text(self):
        return re.sub(r"\s+", " ", html.unescape(" ".join(self.parts))).strip()

def clean_text(value):
    parser = TextExtractor(); parser.feed(value or ""); return parser.text()

def local_name(tag):
    return tag.rsplit("}", 1)[-1].split(":")[-1].lower()

def child_text(element, *names):
    wanted = {n.lower() for n in names}
    for child in list(element):
        if local_name(child.tag) in wanted:
            return clean_text("".join(child.itertext()))
    return ""

def item_link(element):
    for child in list(element):
        if local_name(child.tag) == "link":
            candidate = child.attrib.get("href", "").strip() or (child.text or "").strip()
            if candidate.startswith(("https://", "http://")):
                return candidate
    return ""

def normalize_date(value):
    if not value: return ""
    try:
        dt = email.utils.parsedate_to_datetime(value)
        if dt: return dt.astimezone(timezone.utc).date().isoformat()
    except (TypeError, ValueError, OverflowError): pass
    try: return datetime.fromisoformat(value.replace("Z", "+00:00")).date().isoformat()
    except ValueError: return ""

def parse_feed(xml_text):
    root = ET.fromstring(xml_text)
    nodes = [n for n in root.iter() if local_name(n.tag) in {"item", "entry"}]
    parsed = []
    for node in nodes:
        title = child_text(node, "title"); link = item_link(node)
        summary = child_text(node, "description", "summary", "content", "encoded")
        published = child_text(node, "pubdate", "published", "updated", "date")
        if title and link:
            parsed.append({"title": title[:250], "url": link, "summary": summary[:5000], "published": normalize_date(published)})
    return parsed

def classify_signal(text):
    t = text.lower()
    if re.search(r"late payment|invoice|payment|receivable|payable", t): return "Delay"
    if re.search(r"manual|paperwork|reporting|spreadsheet", t): return "Manual work"
    if re.search(r"fragment|interoperab|disconnected|integration", t): return "Fragmentation"
    if re.search(r"shortage|cost|expensive|afford", t): return "Cost pressure"
    if re.search(r"quality|failure|recall|defect", t): return "Quality failure"
    if re.search(r"compliance|regulat|permit", t): return "Compliance burden"
    if re.search(r"visibility|tracking|transparen", t): return "Visibility gap"
    return "Emerging need"

def dedup_key(url, title):
    u = url.strip().lower().rstrip("/")
    t = re.sub(r"\s+", " ", title.strip().lower())
    return (u + "|" + t)[:900]

def is_relevant(title, summary):
    text = (title + " " + summary).lower()
    return any(k in text for k in KEYWORDS)

class AirtableClient:
    def __init__(self, token, base_id):
        self.token, self.base_id = token, base_id
    def request(self, method, url, payload=None):
        body = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(url, data=body, method=method, headers={
            "Authorization": "Bearer " + self.token, "Content-Type": "application/json", "User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1000]
            raise RuntimeError(f"Airtable API HTTP {exc.code}: {detail}") from exc
    def table_url(self, table_id, params=None):
        url = f"{API_ROOT}/{self.base_id}/{table_id}"
        return url + ("?" + urllib.parse.urlencode(params) if params else "")
    def list_records(self, table_id):
        out, offset = [], ""
        while True:
            params = {"pageSize":"100"}
            if offset: params["offset"] = offset
            page = self.request("GET", self.table_url(table_id, params))
            out.extend(page.get("records", [])); offset = page.get("offset", "")
            if not offset: return out
    def create_records(self, table_id, records):
        count = 0
        for start in range(0, len(records), 10):
            result = self.request("POST", self.table_url(table_id), {"records":records[start:start+10], "typecast":False})
            count += len(result.get("records", []))
        return count
    def update_record(self, table_id, record_id, fields):
        self.request("PATCH", self.table_url(table_id) + "/" + record_id, {"fields":fields})

def fetch_feed(url):
    req = urllib.request.Request(url, headers={"User-Agent":USER_AGENT, "Accept":"application/rss+xml, application/atom+xml, application/xml, text/xml"})
    with urllib.request.urlopen(req, timeout=25) as response:
        if response.status < 200 or response.status >= 300: raise RuntimeError(f"Feed HTTP status {response.status}")
        raw = response.read(3_000_001)
        if len(raw) > 3_000_000: raise RuntimeError("Feed exceeds 3 MB safety limit")
        return raw.decode(response.headers.get_content_charset() or "utf-8", errors="replace")

def run_collection():
    token = os.environ["AIRTABLE_PAT"]; base_id = os.environ["AIRTABLE_BASE_ID"]
    sources_id = os.environ["AIRTABLE_SOURCES_TABLE_ID"]; signals_id = os.environ["AIRTABLE_SIGNALS_TABLE_ID"]
    runs_id = os.environ["AIRTABLE_RUNS_TABLE_ID"]; client = AirtableClient(token, base_id)
    today = datetime.now(timezone.utc).date().isoformat()
    client.create_records(runs_id, [{"fields":{"Run Name":f"RSS collection — {today}","Started Date":today,"Run Status":"Running","Workflow Version":"rss-collector-0.1"}}])
    runs = client.list_records(runs_id)
    run_id = max(runs, key=lambda r:r.get("createdTime",""))["id"]
    source_records = client.list_records(sources_id); existing = client.list_records(signals_id)
    seen = {str(r.get("fields",{}).get("Dedup Key","")) for r in existing}
    scanned, errors, pending, successful_feeds = 0, [], [], 0
    for source in source_records:
        fields = source.get("fields",{})
        if fields.get("Active") is not True or fields.get("Access Method") != "RSS": continue
        feed_url = str(fields.get("Feed / API URL","")).strip()
        if not feed_url.startswith(("https://","http://")): continue
        try:
            items = parse_feed(fetch_feed(feed_url)); scanned += len(items); successful_feeds += 1
            for item in items[:50]:
                if not is_relevant(item["title"], item["summary"]): continue
                key = dedup_key(item["url"], item["title"])
                if key in seen: continue
                seen.add(key); summary = item["summary"]
                pending.append({"fields":{
                    "Signal":item["title"], "Source URL":item["url"], "Published Date":item["published"] or None,
                    "Captured Date":today, "Geography":fields.get("Geography Coverage","Unknown"),
                    "Industry":fields.get("Industry Coverage","Unknown"),
                    "Signal Type":classify_signal(item["title"]+" "+summary),
                    "Observed Pain":(summary or item["title"])[:1800], "Evidence Snippet":summary[:700],
                    "Source Reliability":"Primary / official" if fields.get("Source Type") in {"RSS feed","Official statistics","Regulator / government"} else "Unverified",
                    "Dedup Key":key, "Processing Status":"New"}})
        except Exception as exc:
            errors.append(f'{fields.get("Source Name",source.get("id","Unknown source"))}: {type(exc).__name__}: {exc}')
    created = client.create_records(signals_id, pending)
    status = "Failed" if errors and successful_feeds == 0 else ("Partial" if errors else "Succeeded")
    client.update_record(runs_id, run_id, {"Finished Date":today,"Items Scanned":scanned,"Signals Added":created,
        "Errors":"\\n".join(errors)[:8000],"Run Status":status})
    return {"items_scanned":scanned,"signals_added":created,"source_errors":errors,"status":status}

def self_test():
    sample = """<rss version="2.0"><channel><item><title>Manual supplier reporting creates delays</title><link>https://example.org/reporting</link><description>Teams rely on spreadsheets and manual reporting.</description><pubDate>Tue, 29 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>"""
    items = parse_feed(sample)
    assert len(items)==1 and items[0]["published"]=="2026-12-29"
    assert classify_signal(items[0]["title"]+items[0]["summary"])=="Manual work"
    assert is_relevant(items[0]["title"],items[0]["summary"])
    assert dedup_key("https://example.org/reporting/"," Test ")=="https://example.org/reporting|test"
    atom = """<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Supplier capacity shortage</title><link href="https://example.org/atom"/><summary>Capacity shortage</summary><updated>2026-12-29T12:00:00Z</updated></entry></feed>"""
    assert len(parse_feed(atom))==1
    print("UOIS collector self-test passed.")

def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("--self-test",action="store_true")
    args=parser.parse_args()
    if args.self_test: self_test(); return 0
    try:
        result=run_collection(); print(json.dumps(result,indent=2)); return 0 if result["status"] in {"Succeeded","Partial"} else 1
    except Exception as exc:
        print(f"UOIS collection failed: {type(exc).__name__}: {exc}",file=sys.stderr); return 1

if __name__=="__main__": raise SystemExit(main())
