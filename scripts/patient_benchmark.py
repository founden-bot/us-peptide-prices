"""One plain page for people who pay for care themselves: what each prescribed peptide and NAD+ costs a month without insurance, and what the FDA says
about it. No clinic is recommended on it and no code is given. Every figure comes from data/*.csv, so it changes with the Monday refresh.

The same rows are written as data/clinic-cash-prices.csv in the columns ClearHealthCosts asks for from anyone with a list of prices
(https://clearhealthcosts.com/lots-prices-share/): one row per clinic, treatment and form, at that clinic's lowest price for 30 days."""
import csv
import os
from collections import defaultdict

FILE = "cash-prices-without-insurance-2027.html"
SHEET = "clinic-cash-prices.csv"
TAGS = "utm_source=patient-benchmark&utm_medium=reference&utm_campaign=cash-prices-2027"
HHS = "https://www.federalregister.gov/documents/2026/12/23/2026-26219/hhs-enforcement-discretion-policy-regarding-503a-compounding-by-pharmacies-using-certain-peptide"
COLUMNS = ["provider_name", "customer_insurer_name", "procedure_name", "hcpcs_code", "price_charged", "price_insurance paid", "price_you paid",
           "provider_address", "city_name", "state", "zip_code", "input_by", "notes", "Procedure date"]


def sheet_rows(b, names):
    best = {}
    for r in b.prices:
        if r["compound"] not in names or not r["usd_per_30_days"] or r["members_only"] == "true":
            continue
        key = (r["clinic"], r["compound"], r["form"])
        if key not in best or float(r["usd_per_30_days"]) < float(best[key]["usd_per_30_days"]):
            best[key] = r
    for (clinic, name, form), r in sorted(best.items(), key=lambda kv: (names.index(kv[0][1]), kv[0][2], float(kv[1]["usd_per_30_days"]))):
        notes = [f"The clinic's own words: {r['price_as_stated']}", r["how_compared"], r["fee_beside_price"], "Compounded, prescription needed" if r["compounded"] == "true" else "Prescription needed",
                 f"Read on the clinic's website {r['read_on']}, not a bill", r["clinic_page"]]
        cost = f"{float(r['usd_per_30_days']):.2f}"
        yield [clinic, "", f"{name} {form}, 30-day supply", "", cost, "", "", "Online clinic", "", "", "", "hello@peptidecompare.co", ". ".join(n for n in notes if n), r["read_on"]]


def build(b):
    priced = [c for c in b.treatments if c["kind"] == "compound" and c["lowest_usd_per_30_days"]]
    priced.sort(key=lambda c: -int(c["clinics"]))
    made = [c for c in priced if b.may_be_made(c["compound"])]
    other = [c for c in priced if not b.may_be_made(c["compound"])]
    record = {r["page"]: r for r in b.fda_rows}
    names = [c["compound"] for c in made]

    path = os.path.join(b.ROOT, "data", SHEET)
    rows = list(sheet_rows(b, names))
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        w.writerows(rows)

    link = lambda c: f'<a href="{b.esc(c["price_page"])}?{b.esc(TAGS)}">{b.esc(c["compound"])}</a>'
    row = lambda c: (f'<tr><td>{link(c)}</td><td>{b.money(c["lowest_usd_per_30_days"])}</td>'
                     f'<td>{b.money(c["typical_usd_per_30_days"]) if c["typical_usd_per_30_days"] else "too few"}</td><td>{b.esc(c["clinics"])}</td></tr>')
    head = ["Treatment", "Lowest a month", "Typical a month", "Clinics"]

    def says(c):
        r = record.get(c["fda_page"])
        if not r:
            return ""
        source = f'<a href="{b.esc(r["fda_source"])}">FDA source</a> · <a href="{b.esc(r["page"])}?{b.esc(TAGS)}">every FDA document quoted</a>, checked {b.day(r["checked_on"])}'
        policy = f' · <a href="{HHS}">HHS policy of December 23, 2026</a>' if "HHS" in r["standing"] else ""
        return f'<h3>{b.esc(c["compound"])}</h3>\n<p>{b.esc(r["legal_now"])}</p>\n<p class="small soft">{source}{policy}</p>'

    clinics = defaultdict(lambda: [False, False, False])
    for r in b.prices:
        c = clinics[r["clinic"]]
        c[0] |= bool(r["fee_beside_price"])
        c[1] |= bool(r["first_month_as_stated"])
        c[2] |= r["hsa_fsa_card_works"] == "true"
    fee, first, card = (sum(c[i] for c in clinics.values()) for i in range(3))

    body = f"""<h1>What prescribed peptides and NAD+ cost without insurance in {b.YEAR}</h1>
<p>Insurance rarely pays for these treatments, so the clinic's price is what you pay. This is what {len(clinics)} US online clinics state on their own websites, brought to a 30-day supply so they compare. Read between {b.day(b.oldest)} and {b.day(b.newest)}.</p>
<h2>Treatments a pharmacy may make on prescription</h2>
<p>"Typical" is the middle clinic: half charge more, half charge less. Some may be made only as an injection, a spray or a cream; each one's entry below says which.</p>
{b.price_table(head, [row(c) for c in made])}
<h2>What to check before you pay</h2>
<ul>
<li><strong>Fees beside the price.</strong> We found a consultation, membership or other charge on top of the price at {fee} clinics. Ask any clinic what the whole first bill is.</li>
<li><strong>First-month prices.</strong> {first} clinics advertise a lower first month. Ask what month two costs. The table uses the ongoing price.</li>
<li><strong>HSA and FSA cards.</strong> {card} clinics say their checkout takes them. Whether a treatment qualifies depends on your plan and your clinician's reason for prescribing it.</li>
<li><strong>Which pharmacy fills it.</strong> Ask for the name, and look up its state license.</li>
<li><strong>"Research use only."</strong> Those vials are not prescribed medicine and are left out here.</li>
</ul>
<h2>What the FDA says about each one</h2>
<p>Allowed to be made is not the same as approved: the FDA does not review compounded medicines for safety or for whether they work.</p>
{chr(10).join(says(c) for c in made)}
<h2>Sold by clinics, but not open to pharmacies today</h2>
<p>Clinics also list these. The FDA's own pages leave a pharmacy no route to make them, so ask a clinic what it would dispense. Prices are shown because people are being charged them.</p>
{b.price_table(head, [row(c) for c in other])}
{chr(10).join(says(c) for c in other)}
<h2>Use it</h2>
<p>Free to copy, print or repost with credit. <a href="{b.RAW}{SHEET}">The {len(rows):,} prices behind the first table</a>, one row per clinic, as a spreadsheet. <a href="{b.SITE}/methodology?{b.esc(TAGS)}">How prices are read</a>. If a price is wrong, write to <a href="mailto:hello@peptidecompare.co">hello@peptidecompare.co</a> and it is corrected.</p>"""
    low = lambda n: next((b.money(c["lowest_usd_per_30_days"]) for c in made if c["compound"] == n), "")
    about = f"Cash prices at {len(clinics)} US online clinics, per 30 days: NAD+ from {low('NAD+')}, sermorelin from {low('Sermorelin')}, BPC-157 from {low('BPC-157')}, with the FDA's position on each and its source."
    return {FILE: (f"Peptide and NAD+ Prices Without Insurance {b.YEAR}: {len(clinics)} US Clinics", about, body)}
