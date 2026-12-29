"""Reader links on the standalone archive. The comparison site handles clinic visits.
Keep primary references legible here, including when a page is printed offline.
"""
import html
import re
from html.parser import HTMLParser
from urllib.parse import urlsplit

WORKSHEET = "nad-sermorelin-q1-2027.html"
PLACES = {
    "cash-prices-without-insurance-2027.html": ("What to check before you pay", "Compare first payments and refills, then list any extra fees"),
    "nad-injection-cost.html": ("", "Compare NAD+ injection bills over 30 to 90 days"),
    "nad-plus.html": ("", "Check the dates of NAD+ injection refills"),
    "sermorelin-cost.html": ("", "Compare first and repeat payments for sermorelin injections"),
    "sermorelin.html": ("", "See how refill dates affect the cost of sermorelin injections"),
    "pt-141.html": ("", "Compare paying monthly with prepaying for three months of PT-141"),
    "new-year-2027-peptide-clinic-deals.html": ("", "Compare the full quarter after an introductory price"),
    "top-states-nad-sermorelin-bpc157-cost-2027.html": ("", "Compare NAD+ and sermorelin injection costs for January through March"),
    "calculator.html": ("Direct links to verified 2027 comparison tables", "Compare full orders with the cost per 30 days"),
}


def add_worksheet(name, body, page, enabled=True):
    if not enabled or name not in PLACES or WORKSHEET in body:
        return body
    heading, words = PLACES[name]
    target = page + WORKSHEET + "?via=reference" + ("#pt" if name == "pt-141.html" else "")
    call = f'<p><a href="{target}">{words}</a> in the printable Q1 2027 worksheet.</p>'
    if heading:
        mark = f"<h2>{heading}</h2>"
        if mark in body:
            return body.replace(mark, mark + "\n" + call, 1)
    return body.replace("<h2>", call + "\n<h2>", 1)


class References(HTMLParser):
    def __init__(self, body, roots):
        super().__init__(convert_charrefs=False)
        self.body, self.roots = body, roots
        self.line_start = [0] + [m.end() for m in re.finditer("\n", body)]
        self.open_source = None
        self.changes = []
        self.feed(body)
        self.close()
        if self.open_source:
            raise ValueError("Unclosed source link")

    def index(self):
        line, col = self.getpos()
        return self.line_start[line - 1] + col

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        dest = (dict(attrs).get("href") or "").strip()
        if not dest or dest.startswith("mailto:"):
            return
        url = urlsplit(dest)
        if not url.scheme and not url.netloc and "\\" not in dest:
            return
        if any(dest == r or dest.startswith((r + "/", r + "?", r + "#")) for r in self.roots):
            return
        if url.scheme != "https" or not url.hostname:
            raise ValueError("An external citation needs a public HTTPS source")
        pos = self.index()
        self.open_source = pos, pos + len(self.get_starttag_text()), url

    def handle_endtag(self, tag):
        if tag != "a" or self.open_source is None:
            return
        start, label, url = self.open_source
        end = self.index()
        title = self.body[label:end]
        if url.hostname == "doi.org":
            ref = url.path.lstrip("/")
            text = title if ref in title else title + " (" + html.escape(ref) + ")"
        elif url.hostname == "www.federalregister.gov" and re.match(r"^/documents/\d{4}/\d{2}/\d{2}/\d{4}-\d+/", url.path):
            text = title + " (Federal Register " + html.escape(url.path.split("/")[5]) + ")"
        else:
            words = url.hostname.removeprefix("www.") + url.path + (("?" + url.query) if url.query else "")
            text = title + ' <span class="source-address">(' + html.escape(words) + ')</span>'
        self.changes.append((start, self.body.index(">", end) + 1, text))
        self.open_source = None

    def render(self):
        doc = self.body
        for start, end, text in reversed(self.changes):
            doc = doc[:start] + text + doc[end:]
        if self.changes and 'class="source-address"' in doc:
            doc = doc.replace('</style>', '.source-address{overflow-wrap:anywhere}\n</style>', 1)
        return doc


def finish(name, body, site, page, repo, raw, enabled=True):
    doc = add_worksheet(name, body, page, enabled)
    return References(doc, (site, page.rstrip("/"), repo, raw.rstrip("/"))).render()
