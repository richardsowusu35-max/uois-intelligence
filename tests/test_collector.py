import unittest
from uois_collector import classify_signal, dedup_key, is_relevant, parse_feed

class CollectorTests(unittest.TestCase):
    def test_rss_parse(self):
        xml = """<rss><channel><item><title>Manual supplier reporting creates delays</title><link>https://example.org/reporting</link><description>Teams rely on spreadsheets and manual reporting.</description><pubDate>Tue, 29 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>"""
        items=parse_feed(xml)
        self.assertEqual(len(items),1)
        self.assertEqual(items[0]["published"],"2026-12-29")
        self.assertEqual(classify_signal(items[0]["title"]+items[0]["summary"]),"Manual work")
    def test_atom_parse(self):
        xml = """<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Supplier capacity shortage</title><link href="https://example.org/atom"/><summary>Capacity shortage</summary><updated>2026-12-29T12:00:00Z</updated></entry></feed>"""
        items=parse_feed(xml)
        self.assertEqual(len(items),1)
        self.assertEqual(items[0]["url"],"https://example.org/atom")
    def test_dedup_normalizes(self):
        self.assertEqual(dedup_key("https://example.org/reporting/"," Test "),"https://example.org/reporting|test")
    def test_relevance_filter(self):
        self.assertTrue(is_relevant("Invoice processing delay","Late payment is common"))
        self.assertFalse(is_relevant("A new product launch","A company announced a product"))
if __name__=="__main__": unittest.main()
