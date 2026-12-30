"""Generate the state picker from the live site's public treatment and state decisions.
No third-party destinations, checkout codes or price arithmetic leave the site."""
import datetime as dt
import html
import json
import re
import urllib.request
from pathlib import Path

FILE = "clinic-finder.html"
TAGS = "utm_source=github&utm_medium=tool&utm_campaign=clinic-finder"
ENTRY = {
    "index.html": "", "clinics.html": "", "states.html": "", "peptide-clinic-discounts-codes.html": "",
    "nad-plus.html": "nad-plus", "nad-injection-cost.html": "nad-plus", "bpc-157.html": "bpc-157",
    "sermorelin.html": "sermorelin", "sermorelin-cost.html": "sermorelin", "pt-141.html": "pt-141",
    "glutathione-injection-cost.html": "glutathione", "ghk-cu.html": "ghk-cu",
}


def entry(name, doc, page):
    if name not in ENTRY or FILE in doc:
        return doc
    slug = ENTRY[name]
    target = page + FILE + ("#" + slug if slug else "")
    prompt = f'<p><a class="finder-link" href="{target}">Find a clinic for your treatment and state →</a></p>'
    css = ".finder-link{display:inline-flex;align-items:center;min-height:44px;font-weight:600}"
    assert doc.count("</h1>") == 1
    return doc.replace("</h1>", "</h1>\n" + prompt, 1).replace("</style>", css + "\n</style>", 1)


def load(site, source=None):
    if source:
        feed = json.loads(Path(source).read_text())
    else:
        req = urllib.request.Request(site + "/data/open/clinic-finder.json",
                                      headers={"User-Agent": "us-peptide-prices-refresh/1.0"})
        with urllib.request.urlopen(req, timeout=60) as response:
            feed = json.load(response)
    states = feed["states"]
    assert len(states) >= 50 and all(re.fullmatch("[A-Z]{2}", k) for k in states)
    assert {"nad-plus", "sermorelin"}.issubset({t["slug"] for t in feed["treatments"]})
    dt.date.fromisoformat(feed["checked"])
    for t in feed["treatments"]:
        assert re.fullmatch("[a-z0-9-]+", t["slug"])
        assert states.keys() == t["byState"].keys()
        for ids in t["byState"].values():
            assert len(ids) <= 2 and all(0 <= i < len(t["clinics"]) for i in ids)
        for c in t["clinics"]:
            assert set(c) == {"name", "product", "path"}
            assert re.fullmatch("/clinics/[a-z0-9-]+/" + t["slug"] + r"#price-[a-z0-9-]+", c["path"])
    return feed


CSS = """
.finder button,.finder summary{font:inherit;cursor:pointer;background:white;color:var(--ink);border:1px solid var(--line);border-radius:24px;padding:8px 14px;min-height:44px}
.finder button:hover,.finder summary:hover,.match:hover{background:var(--fill)}
.finder button[aria-pressed=true]{color:white;background:var(--ink)}
.finder button:focus-visible,.finder summary:focus-visible,.match:focus-visible{outline:2px solid currentColor;outline-offset:3px}
.finder .choices{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 16px}
.finder details{max-width:100%}
.finder summary{border-radius:12px;font-weight:600}
.finder .regions{padding:6px;max-height:232px;overflow:auto;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(158px,100%),1fr));gap:4px}
.finder .regions button{border-radius:10px;font-size:15px;text-align:left;padding:6px 9px}
.finder h2{margin:22px 0 10px;font-size:19px}
.match{display:flex;align-items:center;gap:12px;border:1px solid var(--line);border-radius:14px;padding:14px;margin:8px 0;text-decoration:none}
.match .name{display:block;font-weight:650;font-size:18px}
.match .logo{flex:none;width:38px;height:38px;border-radius:10px;display:grid;place-items:center;background:var(--fill);font-weight:600}
.match img{background:white;border-radius:10px;object-fit:contain}
.match .copy{min-width:0;overflow-wrap:anywhere}
.match .go{display:block;font-size:14px;text-decoration:underline;text-underline-offset:3px;margin-top:3px}
.finder .full{display:inline-block;padding:10px 0;min-height:44px}
.finder [hidden]{display:none}
"""


def render(feed, site, day):
    esc = html.escape
    treatments = feed["treatments"]
    title = "Find a US clinic by treatment and state"
    desc = "Choose your state to see online clinics that list a prescription treatment there. Check the product, price and fees on the clinic’s comparison page."
    fallback = "".join(f'<li><a href="{site}/prices/{t["slug"]}?{esc(TAGS)}">{esc(t["name"])} prices</a></li>' for t in treatments)
    buttons = "".join(f'<button type="button" data-drug="{t["slug"]}">{esc(t["name"])}</button>' for t in treatments)
    regions = "".join(f'<button type="button" data-code="{k}">{esc(v)}</button>' for k, v in feed["states"].items())
    payload = json.dumps(feed, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    body = f"""<h1>{title}</h1>
<p>Choose a treatment and where you live. Open a clinic to check its current price, fees and prescription requirements.</p>
<div class="finder" id="finder" hidden>
<strong>Treatment</strong>
<div class="choices" role="group" aria-label="Treatment">{buttons}</div>
<details id="place"><summary id="prompt">Choose your state</summary>
<div class="regions" role="group" aria-label="State">{regions}</div></details>
<div id="result" aria-live="polite" aria-atomic="true"></div>
</div>
<div id="fallback"><p>Compare the current prices by treatment and check your state on the price page.</p><ul class="links">{fallback}</ul></div>
<p class="small soft">Clinic availability checked {esc(day(feed["checked"]))}. The finder shows up to two options per treatment. A clinic can confirm availability for your address and whether it can prescribe for you.</p>
<p><a href="clinics.html">Browse all clinics by name</a></p>
<script type="application/json" id="data">{payload}</script>
<script>
const site = {json.dumps(site)}, tags = {json.dumps(TAGS)};
""" + JS + "\n</script>"
    return title, desc, body


JS = """
const data = JSON.parse(document.getElementById("data").textContent);
const finder = document.getElementById("finder");
const result = document.getElementById("result");
const place = document.getElementById("place");
const promptText = document.getElementById("prompt");
const drugs = [...finder.querySelectorAll("[data-drug]")];
const regions = [...finder.querySelectorAll("[data-code]")];
function node(tag, value, css) {
  const item = document.createElement(tag);
  item.textContent = value;
  if (css) item.className = css;
  return item;
}
function address(path, state) {
  const url = new URL(path, site);
  url.search = tags;
  if (state) url.searchParams.set("offer_state", state);
  return url.href;
}
function match(c, state) {
  const a = node("a", "", "match");
  a.href = address(c.path, state);
  const mark = node("span", c.name.split(" ").slice(0,2).map(s => s[0]).join(""), "logo");
  mark.setAttribute("aria-hidden", "true");
  const img = new Image(38, 38);
  img.alt = "";
  img.referrerPolicy = "no-referrer";
  img.onload = () => mark.replaceChildren(img);
  img.src = site + "/brand/providers/" + c.path.split("/")[2] + ".png";
  const copy = node("span", "", "copy");
  copy.append(node("span", c.name, "name"), node("span", c.product, "soft"),
              node("span", "Check price and fees →", "go"));
  a.append(mark, copy);
  return a;
}
function show() {
  const [slug, code] = location.hash.slice(1).split("/");
  const t = data.treatments.find(v => v.slug === slug) || data.treatments[0];
  const state = Object.hasOwn(data.states, code) ? code : "";
  drugs.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.drug === t.slug)));
  regions.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.code === state)));
  promptText.textContent = state ? "State · " + data.states[state] : "Choose your state";
  result.replaceChildren();
  if (state) {
    const ids = t.byState[state];
    result.append(node("h2", t.name + " in " + data.states[state]));
    if (!ids.length) result.append(node("p", "We have no confirmed match here. Check the state rules and availability on the comparison page."));
    ids.forEach(i => result.append(match(t.clinics[i], state)));
  }
  const link = node("a", "Compare all " + t.name + " prices →", "full");
  link.href = address("/prices/" + t.slug, state);
  result.append(link);
  if (state) {
    const reset = node("button", "Clear state");
    reset.onclick = () => choose(t.slug, "", true);
    result.append(node("div", ""), reset);
  }
  function choose(key, region, focus) {
    history.replaceState(null, "", "#" + key + (region ? "/" + region : ""));
    place.open = false;
    show();
    if (focus) promptText.focus();
  }
  drugs.forEach(b => b.onclick = () => choose(b.dataset.drug, state, false));
  regions.forEach(b => b.onclick = () => choose(t.slug, b.dataset.code, true));
}
place.addEventListener("keydown", event => {
  if (event.key === "Escape") { place.open = false; promptText.focus(); }
});
if (Date.now() - Date.parse(data.checked) < 9 * 86400000) {
  show();
  window.addEventListener("hashchange", show);
  document.getElementById("fallback").hidden = true;
  finder.hidden = false;
}
"""


def index(xml, page, checked):
    if not checked:
        # The file on disk still exists during a feed outage.
        if page + FILE + "<" not in xml:
            return xml.replace("</urlset>", f"<url><loc>{page}{FILE}</loc></url>\n</urlset>")
        return xml
    xml = re.sub(r"<url><loc>" + re.escape(page + FILE) + r"</loc>.*?</url>\n?", "", xml)
    return xml.replace("</urlset>", f"<url><loc>{page}{FILE}</loc><lastmod>{checked}</lastmod></url>\n</urlset>")
