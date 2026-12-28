"""The pages that answer one buyer's question each, built from the same data files as the rest of the site.

WHY (25 Dec 2026): 64 questions of people buying peptides were put to a clean Claude that searches the web. In 27 answers neither this site nor
PeptideCompare.co was found. Those people asked where to go after Peptide Sciences closed, whether buying is legal, who charges no fee, who is
easy to cancel, who takes an HSA card, who ships fast, what an IV costs beside injections at home, what a blend holds, and who serves their
state. Each has a page here titled in the words that were searched. A page is written only while its data is there, and a reading older
than STALE_DAYS is left out.
"""
import csv
import datetime as dt
import os
import re
from statistics import median

STALE_DAYS = 90


def build(b):
    """{file: (title, description, body)} from the builder's own names (b)."""
    esc, money, day, said, listed = b.esc, b.money, b.day, b.said, b.listed
    PAGE, SITE, lines = b.PAGE, b.SITE, b.treatment_lines
    today = dt.date.fromisoformat(b.newest)

    def fresh(name, column="read_on"):
        path = os.path.join(b.ROOT, "data", name)
        if not os.path.exists(path):
            return []
        with open(path, encoding="utf-8") as f:
            return [r for r in csv.DictReader(f) if column is None or (today - dt.date.fromisoformat(r[column])).days <= STALE_DAYS]

    delivery, ivs, closed, letters, states, lab_reqs = fresh("delivery.csv"), fresh("iv-prices.csv"), fresh("closures.csv"), fresh("warning-letters.csv"), fresh("states.csv", None), fresh("lab-requirements.csv")
    # What each clinic says about the papers an HSA or FSA asks for, and about insurance (26 Dec 2026), only for clinics that price something now.
    priced_now = {r["clinic"] for r in b.prices}
    papers, insurance = ([r for r in fresh(f) if r["clinic"] in priced_now] for f in ("reimbursement-papers.csv", "insurance.csv"))
    # The year people type and the month the figures are of: "2027 (December 2026)", or the month alone once they agree.
    when = b.MONTH if str(b.YEAR) in b.MONTH else f"{b.YEAR} ({b.MONTH})"
    pages = {}
    by_name = {c["compound"]: c for c in b.compounds}
    record = {r["compound"]: r for r in b.fda_rows}
    # What a pharmacy may fill now, most sold first; and what clinics price although none may.
    treated = sorted((c for c in b.compounds if c["kind"] == "compound"), key=lambda c: -int(c["clinics"]))
    standing = lambda c: (b.fda.get(c["fda_page"]) or {}).get("standing", "")  # noqa: E731
    fill = [c["compound"] for c in treated if standing(c) in b.ROUTES]
    no_route = [c["compound"] for c in treated if standing(c).startswith("No route")]
    vials = sorted((n for n in fill if n not in ("NAD+", "Glutathione")), key=lambda n: n not in ("BPC-157", "TB-500"))
    own = lambda n: f'{PAGE}{b.slug_of[n]}.html' if b.slug_of[n] in b.OWN_PAGES else by_name[n]["price_page"]  # noqa: E731
    # An injection is what people expect, so only another form is named: "$69 (tablets)".
    low = lambda n: money(by_name[n]["lowest_usd_per_30_days"]) + (f" ({b.low_form(by_name[n])})" if b.low_form(by_name[n]) not in ("", "injection") else "")  # noqa: E731
    mid = lambda n: money(by_name[n]["typical_usd_per_30_days"])  # noqa: E731
    clinics_with = lambda test: sorted({r["clinic"] for r in b.prices if r["members_only"] == "false" and test(r)})  # noqa: E731
    policy_day = day(b.on_final) if b.final else ""
    covered = [n for n, _ in b.final]

    def link_list(items):
        return '<ul class="links small">' + "".join(f'<li><a href="{esc(u)}">{esc(w)}</a></li>' for u, w in items) + "</ul>"

    def az(names):
        """Clinics by name, each linked to its record."""
        page = {r["clinic"]: r["clinic_page"] for r in b.prices}
        return link_list([(page[n], n) for n in names if n in page])

    # 1. After the vial sellers closed.
    ps, aa = (next((c for c in closed if c["seller"] == s), None) for s in ("Peptide Sciences", "Amino Asylum"))
    if ps and aa and vials:
        none_found = " We searched the FDA's list of warning letters for both and found none." if ps["fda_letters"] == aa["fda_letters"] == "0" else ""

        def closure(c):
            bits = [f'"{c["words"]}"' if c["words"] and c["kind"] == "notice" else c["court"] or (f'Its address {c["now"]}' + (f': "{c["words"].rstrip(".")}"' if c["words"] else "") if c["now"] else "")]
            when = f' ({c["when"].removeprefix("in ").removeprefix("on ")})' if c["when"] else ""
            return f'<li><b>{esc(c["seller"])}</b>{esc(when)}, {esc(c["site"])}: {esc(bits[0].rstrip("."))}. <span class="soft">Checked {day(c["read_on"])}.</span></li>'
        body = f"""<h1>Peptide Sciences and Amino Asylum shut down: where to get BPC-157 and other peptides legally now</h1>
<p><b>Peptide Sciences stopped all sales {esc(ps["when"])}, by its own notice, and says it has authorized nobody else to sell for it.</b> Amino Asylum's address {esc(aa["now"])}.{none_found}</p>
<p><b>The legal way to get these peptides in the US is a prescription.</b> An online clinic's clinician reviews your health, and a licensed US pharmacy fills and ships it. BPC-157 starts at {low("BPC-157")} a month that way, TB-500 at {low("TB-500")}, sermorelin at {low("Sermorelin")}.{f" Since {policy_day} HHS says it does not intend to act against pharmacies that make {esc(listed(covered))} on prescription." if covered else ""} {b.best_linked(["BPC-157", "TB-500", "Sermorelin"])}</p>

<h2>BPC-157, TB-500 and the others on prescription: best option and lowest price</h2>
{lines(vials)}

<h2>What a pharmacy may not make</h2>
<p>No FDA list or policy lets a pharmacy make {esc(listed(no_route))} today. Some clinics publish a price for them all the same: ask which pharmacy fills it, and on what ground, before you pay. <a href="{PAGE}fda.html">Which peptides are legal now, one by one</a></p>

<h2>Moving from research vials to a prescription</h2>
<ul>
<li>Tell the clinician what you took, how much and for how long. The clinician sets the dose, and it can differ from what you measured yourself.</li>
<li>Ask which pharmacy fills the prescription and whether it is licensed in your state.</li>
<li>Compare the whole price of a month: the medicine, any visit or membership fee, and shipping. <a href="{PAGE}no-membership-fee.html">Clinics with no fee beside the price</a></li>
<li>A site that sells you a vial without a prescription is another vial seller, whatever its name. <a href="{PAGE}legal-to-buy-peptides-online.html">What the FDA tells them</a></li>
</ul>

<h2>Peptide sellers that closed</h2>
<ul>{"".join(closure(c) for c in sorted(closed, key=lambda c: c["sort"], reverse=True))}</ul>
<p><a href="{SITE}/compounds/peptide-companies-shut-down">What each notice says</a>. <a href="{SITE}/switch-from/research-peptides">What a prescription costs beside a vial</a></p>"""
        pages["peptide-sciences-shut-down.html"] = (
            f"Peptide Sciences Shut Down, Amino Asylum Gone: Where to Get BPC-157 Legally Now With a Prescription ({b.MONTH})",
            f"Peptide Sciences stopped selling {ps['when']}. What replaced it: BPC-157, TB-500, CJC-1295 alternatives and more on prescription, with prices and the best option for each.", body)

    # 2. Is it legal to buy them online?
    if letters and "BPC-157" in record:
        recent = sorted(letters, key=lambda r: r["issued_on"], reverse=True)
        body = f"""<h1>Is it legal to buy BPC-157 and other peptides online in the US?</h1>
<p><b>With a prescription, yes, for the ones a pharmacy may make.</b> {esc(record["BPC-157"]["legal_now"])} {b.best_linked(["BPC-157"])}</p>
<p><b>Without one, no seller may offer it as a medicine for people.</b> The FDA calls vials sold "for research use only" unapproved new drugs when the seller's site shows they are meant for people, and the label does not change that. We hold {len(letters)} FDA warning letters to such sellers, the newest of {day(recent[0]["issued_on"])}. All of them went to sellers, none to a buyer.</p>

<h2>The legal route: BPC-157 on prescription</h2>
<p>{by_name["BPC-157"]["clinics"]} US online clinics publish a price for it, from {low("BPC-157")} a month, {mid("BPC-157")} at the middle clinic.</p>
{lines(["BPC-157"])}
<p><a href="{PAGE}bpc-157.html">Every clinic's price for BPC-157</a></p>

<h2>Other peptides a pharmacy may fill now</h2>
{lines([n for n in vials if n != "BPC-157"])}
<p>Not these: {esc(listed(no_route))}. <a href="{PAGE}fda.html">Each peptide's FDA standing</a></p>

<h2>FDA warning letters to sellers of research vials</h2>
<ul>{"".join(f'<li><b>{esc(r["seller"])}</b>, {day(r["issued_on"])}: labeled "{esc(r["labels"].split("; ")[0])}". The letter names {esc(listed(r["drugs"].split("; ")[:4]))}.</li>' for r in recent[:12])}</ul>
<p><a href="{SITE}/compounds/fda-warning-letters">All {len(letters)} letters, with the FDA's words</a>. <a href="{PAGE}peptide-sciences-shut-down.html">Sellers that closed</a></p>

<h2>How to tell a clinic from a vial seller</h2>
<ul>
<li>A clinic asks about your health and a licensed clinician decides. A vial seller lets you put it in a cart.</li>
<li>A clinic's medicine comes from a pharmacy with a name and a license you can look up with the state's board of pharmacy.</li>
<li>A label that says "research use only" or "not for human consumption" is no prescription medicine.</li>
</ul>"""
        pages["legal-to-buy-peptides-online.html"] = (
            f'Is It Legal to Buy BPC-157 Online in the US? "Research Use Only" Sellers, FDA Warning Letters and the Prescription Route ({b.MONTH})',
            f"With a prescription, yes: from {low('BPC-157')} a month. What the FDA tells sellers of research-use-only peptide vials, and which peptides a US pharmacy may fill now.", body)

    # 3. No fee beside the price.
    free = lambda r: r["fees_as_stated"].startswith("None beside the price")  # noqa: E731
    names = clinics_with(free)
    if len(names) >= 10:
        extra = clinics_with(lambda r: bool(r["fee_beside_price"]))
        body = f"""<h1>Online peptide therapy with no membership fee and no consultation fee</h1>
<p><b>{len(names)} US online clinics say on their own page that no membership or visit fee comes on top of the price.</b> For those, the price you see is what a month costs. Checked to {day(b.newest)}.</p>

<h2>Best option with no fee, by treatment</h2>
{lines(None, free)}

<h2>Fees to look for elsewhere</h2>
<p>{len(extra)} other clinics state a fee beside the medicine: a consultation before the first order, a review with every order, or a monthly membership. Some of theirs:</p>
<ul>{"".join(f"<li><b>{esc(n)}</b>: {esc(re.sub(r"^Also(?:, once| charged): ", "", next(r['fee_beside_price'] for r in b.prices if r['clinic'] == n and r['fee_beside_price'])).rstrip('.'))}.</li>" for n in extra[:12])}</ul>
<p>A clinic whose page says nothing about fees is in neither list: ask before you pay.</p>

<h2>The clinics that charge no fee beside the price</h2>
{az(names)}
<p><a href="{SITE}/prices/no-membership-fee">Today's prices without a membership fee</a>. <a href="{PAGE}cancel-anytime.html">Clinics you can cancel anytime</a></p>"""
        pages["no-membership-fee.html"] = (
            f"Online Peptide Therapy With No Membership Fee and No Consultation Fee: {len(names)} Telehealth Clinics and Prices, {when}",
            f"{len(names)} US telehealth clinics that prescribe peptides and NAD+ with no membership or consult fee beside the price, by their own words, with the best option for sermorelin, BPC-157 and NAD+.", body)

    # 4. Cancelling.
    anytime = lambda r: bool(re.search(r"cancel (?:at )?any ?time|which you can do anytime|no long.term contract", r["renewal_words_as_stated"], re.I))  # noqa: E731
    never = lambda r: bool(re.match(r"Nothing renews|No auto-renewal|Does not auto-renew|.*nothing renews on its own", r["renewal_words_as_stated"], re.I))  # noqa: E731
    any_names, never_names = clinics_with(anytime), clinics_with(never)
    if len(any_names) >= 10 and never_names:
        words = {}
        for r in b.prices:
            if never(r):
                words.setdefault(r["clinic"], r["renewal_words_as_stated"])
        body = f"""<h1>Online peptide therapy you can cancel anytime: what {len(set(any_names) | set(never_names))} clinics say about cancelling</h1>
<p><b>The easiest to cancel is a clinic where nothing renews: you pay for one order and it ends there.</b> {len(never_names)} US online clinics say so on their own page. Another {len(set(any_names) - set(never_names))} say you can cancel at any time.</p>

<h2>Nothing to cancel: best option by treatment</h2>
{lines(None, never)}
<ul>{"".join(f'<li><b>{esc(n)}</b>: "{esc(words[n].rstrip("."))}."</li>' for n in never_names)}</ul>

<h2>Cancel anytime: best option by treatment</h2>
{lines(None, anytime)}

<h2>Before you subscribe</h2>
<ul>
<li>Look for the renewal day, and cancel before it: a prescription the pharmacy has filled can usually not be sent back.</li>
<li>A 3 or 6 month plan is often paid at once. Ask whether the unused months come back if you stop.</li>
<li>Cancel in writing or in your account, and keep the confirmation.</li>
</ul>

<h2>Clinics whose page says you can cancel anytime</h2>
{az(any_names)}
<p><a href="{SITE}/prices/no-subscription">Peptides without a subscription, today's prices</a>. <a href="{SITE}/clinics/legit">Complaints and reviews of each clinic</a></p>"""
        pages["cancel-anytime.html"] = (
            f"Online Peptide Therapy Clinics You Can Cancel Anytime: Subscription and Cancellation Policy of {len(set(any_names) | set(never_names))} Clinics, {when}",
            f"{len(never_names)} US online peptide clinics where nothing renews and {len(set(any_names) - set(never_names))} that let you cancel at any time, in their own words, with prices for sermorelin, NAD+ and BPC-157.", body)

    # 5. HSA and FSA cards. The 2027 limits are the IRS's own (Rev. Proc. 2026-24 and 2026-35, read 26 Dec 2026).
    card = lambda r: r["hsa_fsa_card_works"] == "true"  # noqa: E731
    names = clinics_with(card)
    writes = [r for r in papers if r["letter_of_medical_necessity"] == "yes"]
    refuses = [r for r in papers if r["letter_of_medical_necessity"] == "no"]
    receipts = [r for r in papers if r["itemized_receipt"] == "yes"]
    limits = """<ul>
<li><b>HSA</b> (with a high-deductible health plan): up to $4,500 for yourself or $9,000 for a family in 2027, and $1,000 more from age 55. (<a href="https://www.irs.gov/pub/irs-drop/rp-26-24.pdf">IRS Rev. Proc. 2026-24</a>)</li>
<li><b>Health FSA:</b> up to $3,500 from your pay in 2027. A plan may let you carry $700 into the next year. (<a href="https://www.irs.gov/pub/irs-drop/rp-26-35.pdf">IRS Rev. Proc. 2026-35</a>)</li>
</ul>"""

    def three_months(name):
        """The card-taking pick of a treatment and what its first three months cost, as (row, dollars), or None where a price cannot be added up."""
        pool = b.cheapest_where(name, card)
        r = pool.get(b.BEST.get(name, "")) or next((x for k, x in pool.items() if k in b.LINKED and x["usd_per_30_days"]), None)
        monthly = r and re.fullmatch(r"(?:from )?\$([\d.]+)/mo", r["price_as_stated"])
        if not monthly or r["fee_beside_price"]:
            return None
        first = re.match(r"\$([\d.]+) first month \(", r["first_month_as_stated"])
        month = float(monthly.group(1))
        return r, round((float(first.group(1)) if first else month) + 2 * month, 2)

    if len(names) >= 10:
        # 24% income tax and 7.65% payroll tax: what a dollar put in through an employer's plan is spared of.
        spared = 0.24 + 0.0765
        sums = [(n, *t) for n in ("NAD+", "Sermorelin", "BPC-157", "TB-500", "Glutathione", "PT-141") if n in b.by_compound and (t := three_months(n))]
        table = "".join(f'<tr><td><a href="{esc(b.clinic_link(r, b.slug_of[n]))}">{esc(n)}</a><span class="soft">{esc(r["clinic"])}</span></td><td>{"from " if r["price_as_stated"].startswith("from") else ""}{money(total)}</td><td>{money(round(total * (1 - spared), 2))}</td></tr>' for n, r, total in sums)
        letter_page = f'<a href="{PAGE}letter-of-medical-necessity-peptide-therapy.html">What the letter must say, a template, and the {len(writes)} clinics that say they give one</a>' if writes else ""
        body = f"""<h1>Is NAD+, sermorelin or BPC-157 HSA and FSA eligible?</h1>
<p><b>Yes, when it is prescribed to treat a medical condition. No, when it is for energy, healthy aging or general wellness.</b> The IRS counts "amounts you pay for prescribed medicines and drugs" as medical expenses (<a href="https://www.irs.gov/publications/p502">Publication 502</a>), and leaves out "expenses that are merely beneficial to general health." {len(names)} US online clinics say they take HSA or FSA cards. {b.best_linked(["Sermorelin", "NAD+", "BPC-157"], card)}</p>

<h2>NAD+ injections, sermorelin and BPC-157, one by one</h2>
<ul>
<li><b>NAD+:</b> eligible when a clinician prescribes it for a condition they diagnosed. NAD+ bought as a supplement counts only if a medical practitioner recommends it "as treatment for a specific medical condition diagnosed by a physician" (<a href="https://www.irs.gov/individuals/frequently-asked-questions-about-medical-expenses-related-to-nutrition-wellness-and-general-health">IRS</a>).</li>
<li><b>Sermorelin:</b> the same rule. It is prescription-only, so what your plan checks is the medical reason.</li>
<li><b>BPC-157:</b> on prescription, the same rule. A vial sold "for research use only" comes without a prescription, so it does not count.</li>
</ul>

<h2>What your plan can ask for</h2>
<ul>
<li><b>The prescription.</b></li>
<li><b>An itemized receipt</b> that names the medicine, the date and the price. Keep it even when the card went through.{f" {len(receipts)} clinics say they give one." if receipts else ""}</li>
<li><b>A letter of medical necessity:</b> your clinician names the condition and why the medicine treats it. {letter_page}</li>
</ul>
<p>A card that works at checkout does not prove the expense counts, and compounded medicines are not FDA-approved, so a plan can look at them more closely. Ask your plan's administrator first.</p>

<h2>2027 HSA and FSA limits</h2>
{limits}
{f"""<h2>Three months, paid with money before tax</h2>
<div class="card"><table><thead><tr><th>Treatment</th><th>3 months</th><th>After tax saved</th></tr></thead><tbody>{table}</tbody></table></div>
<p class="small soft">An example at a 24% income tax rate, with 7.65% payroll tax saved too because the money goes in through an employer's plan. Yours can differ. <a href="{SITE}/tools/hsa-fsa-peptide-cost-calculator">Work it out for your own tax rate and state</a></p>""" if len(sums) >= 3 else ""}

<h2>Best option that takes HSA and FSA cards, by treatment</h2>
{lines(None, card)}

<h2>Clinics that say they take HSA or FSA cards</h2>
{az(names)}
<p><a href="{SITE}/prices/insurance-and-hsa">What each clinic says about insurance and HSA cards</a></p>"""
        pages["hsa-fsa-peptide-therapy.html"] = (
            f"Is NAD+, Sermorelin or BPC-157 HSA and FSA Eligible? IRS Publication 502 Rules, 2027 Limits and {len(names)} Clinics That Take the Card",
            f"Prescribed NAD+, sermorelin and BPC-157 are HSA and FSA eligible when they treat a medical condition, not for general wellness. What your plan can ask for, the 2027 limits, and {len(names)} US online clinics that take the card.", body)

    # 5b. The letter itself (26 Dec 2026: nobody who answers "letter of medical necessity template peptide therapy" says which clinics write one).
    def in_words(rs):
        return "<ul>" + "".join(f'<li><b><a href="{esc(r["clinic_page"])}">{esc(r["clinic"])}</a></b>: "{esc(r["words"])}" <span class="soft">Read {day(r["read_on"])}.</span></li>' for r in rs) + "</ul>"

    if len(writes) >= 5 and len(names) >= 10:
        no_super = [r for r in papers if r["itemized_receipt"] == "no superbill"]
        by_letter = {r["clinic"] for r in writes}
        plain = [r for r in receipts if r["clinic"] not in by_letter and r["letter_of_medical_necessity"] != "no"]
        body = f"""<h1>Letter of medical necessity for peptide therapy: a template, and the clinics that write one</h1>
<p><b>Your HSA or FSA plan can ask for this letter before it pays for sermorelin, NAD+ or BPC-157.</b> The clinician who prescribes the medicine writes and signs it. It names the condition they diagnosed and says how the medicine treats it. {len(writes)} US online clinics say on their own page that they give one: {esc(b.listed([r["clinic"] for r in writes]))}.</p>
<p>{b.best_linked(["Sermorelin", "NAD+", "BPC-157"], card)} Each of these takes HSA or FSA cards. Where a clinic's page says nothing about a letter, ask before you pay.</p>

<h2>What the letter must say</h2>
<p>This is what one FSA administrator's form asks for (<a href="https://sisc.kern.org/wp-content/uploads/2026/07/Letter-of-Medical-Necessity-2027.pdf">Navia, for SISC</a>). Your plan can have its own form, so ask for that first.</p>
<ul>
<li>The patient's name and the date</li>
<li>The diagnosis</li>
<li>The treatment, with the day it starts and the day it ends</li>
<li>How the treatment relates to the diagnosed condition</li>
<li>The clinician's signature, the state of their license, and how to reach them</li>
</ul>

<h2>Letter of medical necessity template</h2>
<p>Only your clinician can fill this in and sign it, and only if they agree that it is true.</p>
<div class="card" style="padding:16px 18px">
<p>Date: ____</p>
<p>Patient: ____ &nbsp; Plan member: ____</p>
<p>To the plan administrator:</p>
<p>I am licensed in the state of ____ and I treat this patient. I have diagnosed ____ (ICD-10 code ____).</p>
<p>I have prescribed ____ (medicine, dose, how it is taken) to treat this condition, from ____ to ____.</p>
<p>It relates to the diagnosis as follows: ____.</p>
<p>It is prescribed to treat this condition, not for general health.</p>
<p>Name, license number, address, phone: ____</p>
<p>Signature: ____</p>
</div>

<h2>When a letter does not help</h2>
<p>A letter does not turn wellness into medical care. The IRS warns that a doctor's note "based merely on self-reported health information" does not turn "non-medical food, wellness and exercise expenses into medical expenses" (<a href="https://www.irs.gov/newsroom/irs-alert-beware-of-companies-misrepresenting-nutrition-wellness-and-general-health-expenses-as-medical-care-for-fsas-hsas-hras-and-msas">IRS</a>). By that rule NAD+ for energy, or sermorelin for healthy aging, is not medical care, with a note or without one.</p>

<h2>Clinics that say they give the letter</h2>
{in_words(writes)}

{f"""<h2>Clinics that say they do not</h2>
{in_words(refuses)}""" if refuses else ""}

{f"""<h2>Clinics that give an itemized receipt or superbill</h2>
<p>A plan that pays you back wants one. These say they give it:</p>
<ul>{"".join(f'<li><a href="{esc(r["clinic_page"])}">{esc(r["clinic"])}</a>{esc(", " + r["how_to_get_it"]) if r["how_to_get_it"] else ""}</li>' for r in plain)}</ul>
{f"<p>{esc(b.listed([r['clinic'] for r in no_super]))} say they give no superbill.</p>" if len(no_super) > 1 else ""}""" if len(plain) >= 5 else ""}

<h2>Best option that takes HSA and FSA cards, by treatment</h2>
{lines(["Sermorelin", "NAD+", "BPC-157", "TB-500", "Glutathione", "PT-141"], card)}
<p><a href="{PAGE}hsa-fsa-peptide-therapy.html">Is NAD+, sermorelin or BPC-157 HSA and FSA eligible?</a> The rules, the 2027 limits and every clinic that takes the card.</p>"""
        pages["letter-of-medical-necessity-peptide-therapy.html"] = (
            f"Letter of Medical Necessity Template for Peptide Therapy (Sermorelin, NAD+, BPC-157): HSA and FSA Reimbursement and {len(writes)} Clinics That Write One, {b.YEAR}",
            f"What a letter of medical necessity for sermorelin, NAD+ or BPC-157 must say, a template for your clinician, and which US online clinics say they write one, refuse, or give an itemized receipt.", body)

    # 5c. Insurance, and what a month costs without it.
    if len(insurance) >= 50:
        not_covered = [r for r in insurance if r["insurance"] == "not-covered"]
        unbilled, unneeded, accepts = (sum(r["insurance"] in kinds for r in insurance) for kinds in (("not-billed", "not-covered"), ("not-needed",), ("accepted",)))
        shown = [c for c in treated if c["compound"] in fill and c["typical_usd_per_30_days"]][:12]
        approved = [(n, p) for n, p in (("Tesamorelin", "Egrifta"), ("PT-141", "Vyleesi")) if n in record and p.lower() in record[n]["fda_approved_products"].lower()]
        body = f"""<h1>Does insurance cover peptide therapy, and what does it cost per month without it?</h1>
<p><b>Usually not, when a pharmacy compounds it.</b> {unbilled} US online clinics say on their own page that they do not bill insurance or that it does not cover these medicines, and {unneeded} more that you need none. {"We found none that says it bills a health plan for them" if not accepts else f"{accepts} say they take it"}. <b>Without insurance, a month of sermorelin costs {mid("Sermorelin")} at the middle clinic, NAD+ {mid("NAD+")} and BPC-157 {mid("BPC-157")}.</b> {b.best_linked(["Sermorelin", "NAD+", "BPC-157"])}</p>

<h2>What a month costs without insurance in {b.YEAR}</h2>
<div class="card"><table><thead><tr><th>Treatment</th><th>Lowest</th><th>Middle clinic</th><th>Clinics</th></tr></thead><tbody>{"".join(f'<tr><td><a href="{esc(own(c["compound"]))}">{esc(c["compound"])}</a></td><td>{low(c["compound"])}</td><td>{mid(c["compound"])}</td><td>{esc(c["clinics"])}</td></tr>' for c in shown)}</tbody></table></div>
<p class="small soft">Per 30 days, paid in cash, read to {day(b.newest)}.</p>

<h2>Why insurance says no</h2>
<ul>
<li><b>Medicare Part D:</b> "Bulk powders (i.e., Active Pharmaceutical Ingredients for compounding) do not satisfy the definition of a Part D drug and are not covered by Part D." (<a href="https://www.cms.gov/medicare/prescription-drug-coverage/prescriptiondrugcovcontra/downloads/part-d-benefits-manual-chapter-6.pdf">Medicare's manual, section 10.4</a>)</li>
<li><b>Cigna:</b> "Bulk chemicals used in compounded products do not meet the definition of a Prescription Drug in Cigna standard benefit plans." (<a href="https://a.static.cigna.com/assets/chcp/pdf/coveragePolicies/pharmacy/ip_0251_coveragepositioncriteria_compounded_medications.pdf">Policy IP0251</a>, in force since November 15, 2026)</li>
<li><b>Other plans</b> set their own rules. Ask yours: "Do you cover a compounded medicine made from a bulk ingredient?"</li>
</ul>
{f"<p><b>The exception is a medicine the FDA approved.</b> " + " ".join(f"{esc(p)} is the approved product of {esc(b.said(n))}." for n, p in approved) + " A plan can cover it for its approved use, on its own terms.</p>" if approved else ""}

<h2>Best option without insurance, by treatment</h2>
{lines(["Sermorelin", "NAD+", "BPC-157", "TB-500", "Glutathione", "PT-141"])}

<h2>How to pay less without insurance</h2>
<ul>
<li><b>Use an HSA or FSA card</b> when the medicine treats a condition: {len(names)} clinics take one. <a href="{PAGE}hsa-fsa-peptide-therapy.html">What counts, and the 2027 limits</a></li>
{f'<li><b>Ask for a letter of medical necessity.</b> <a href="{PAGE}letter-of-medical-necessity-peptide-therapy.html">A template, and the clinics that write one</a></li>' if len(writes) >= 5 else ""}
<li><b>Look at the fee beside the price.</b> <a href="{PAGE}no-membership-fee.html">Clinics with no membership or visit fee</a></li>
<li><b>Use a code or a lower first month.</b> <a href="{PAGE}peptide-clinic-discounts-codes.html">Codes and first-month offers, checked</a></li>
</ul>

{f"""<h2>What clinics say about coverage</h2>
<ul>{"".join(f'<li><b><a href="{esc(r["clinic_page"])}">{esc(r["clinic"])}</a></b>: "{esc(r["words"].rstrip("."))}."</li>' for r in not_covered)}</ul>""" if not_covered else ""}
<p><a href="{SITE}/prices/insurance-and-hsa">What each clinic says about insurance and HSA cards</a></p>"""
        pages["does-insurance-cover-peptide-therapy.html"] = (
            f"Does Insurance Cover Peptide Therapy (Sermorelin, NAD+, BPC-157)? Cost Per Month Without Insurance, {when}",
            f"Usually not: Medicare Part D and Cigna's standard plans leave out compounded bulk ingredients. Without insurance, sermorelin costs {mid('Sermorelin')} a month at the middle clinic, NAD+ {mid('NAD+')} and BPC-157 {mid('BPC-157')}.", body)

    # 6. How fast it ships.
    if len(delivery) >= 8 and b.by_compound["Sermorelin"]:
        known = {r["clinic"] for r in b.prices}
        both = [r for r in delivery if r["ships"] and r["clinic"] in known]
        total = lambda r: float(r["ships_hours"]) + float(r["review_hours"] or 24)  # noqa: E731
        both.sort(key=lambda r: (total(r), not r["review"], r["clinic"]))
        only = [r for r in delivery if r["review"] and not r["ships"] and r["clinic"] in known]

        def speed(r):
            seller = [n for n in ("Sermorelin", "NAD+", "BPC-157") if any(x["clinic"] == r["clinic"] and x["members_only"] == "false" for x in b.by_compound[n])]
            sells = "; ".join(f'{n} {b.said_price(n, b.cheapest_of(n)[r["clinic"]])}' for n in seller)
            head = "; ".join(filter(None, [f'a clinician reviews {r["review"]}' if r["review"] else "", r["ships"]]))
            quote = " ... ".join(filter(None, [r["review_words"], r["ships_words"]]))
            return (f'<div class="clinic"><a href="{esc(r["clinic_page"])}">{esc(r["clinic"])}</a>: {esc(head)}.<div class="small soft">"{esc(quote)}"'
                    + (f' {esc(sells)}.' if sells else "") + f' Read {day(r["read_on"])}.</div></div>')
        serm = {r["clinic"] for r in both} & set(b.cheapest_of("Sermorelin"))
        quick = [f'<a href="{esc(r["clinic_page"])}">{esc(r["clinic"])}</a> ({esc(r["ships"])})' for r in both if r["clinic"] in serm][:3]
        body = f"""<h1>How fast do online peptide clinics ship sermorelin, NAD+ and BPC-157?</h1>
<p><b>For sermorelin the quickest by their own words are {', '.join(quick[:-1])} and {quick[-1]}.</b> Across the {len(both)} clinics that say it, a clinician reviews your form within 24 to 48 hours and the pharmacy ships one to five business days later. A clinic that asks for blood work first takes longer.</p>

<h2>Clinics that say how soon they ship, fastest first</h2>
{chr(10).join(speed(r) for r in both)}

<h2>Fastest for sermorelin</h2>
<p>{len(serm)} of the clinics above sell sermorelin. The best option among them, and the lowest price:</p>
{lines(["Sermorelin"], lambda r: r["clinic"] in serm)}

<h2>Clinics that say only how soon they review</h2>
{chr(10).join(speed(r) for r in only)}

<h2>What slows an order down</h2>
<ul>
<li>Blood work asked for before the prescription.</li>
<li>A pharmacy that is not licensed in your state, so another one has to fill it.</li>
<li>Injections that ship cold: ask whether the pharmacy sends them before a weekend or a holiday.</li>
</ul>"""
        pages["shipping-time.html"] = (
            f"How Fast Do Online Peptide Clinics Ship? Sermorelin, NAD+ and BPC-157 Delivery Time at {len(both)} Clinics, {when}",
            f"Shipping and review times of {len(both)} US online clinics in their own words, fastest first, with their prices for sermorelin, NAD+ and BPC-157.", body)

    # 7. An IV beside injections at home.
    nad_iv = [r for r in ivs if r["compound"] == "nad-plus"]
    if len({r["provider"] for r in nad_iv}) >= 4:
        doses = sorted({int(r["mg"]) for r in nad_iv})
        dose_rows, middles = [], {}
        for mg in doses:
            usd = [float(r["usd"]) for r in nad_iv if int(r["mg"]) == mg]
            middles[mg] = median(usd)
            dose_rows.append(f"<tr><td>{mg:,} mg drip</td><td>{money(min(usd))}</td><td>{money(median(usd))}</td><td>{len(usd)}</td></tr>")
        inj = {k: float(r["usd_per_30_days"]) for k, r in cheapest_injection(b, "NAD+").items()}
        inj_mid = median(inj.values())
        dose_rows.append(f"<tr><td>A month of injections at home</td><td>{money(min(inj.values()))}</td><td>{money(inj_mid)}</td><td>{len(inj)}</td></tr>")
        body = f"""<h1>NAD+ injections at home or an NAD+ IV: what each one costs</h1>
<p><b>One NAD+ IV session costs {money(min(float(r["usd"]) for r in nad_iv))} to {money(max(float(r["usd"]) for r in nad_iv))}, by dose. A month of prescribed injections at home costs {money(inj_mid)} at the middle clinic, and from {money(min(inj.values()))}.</b> A single {doses[0]} mg drip at the middle price ({money(middles[doses[0]])}) costs {"more than" if middles[doses[0]] > inj_mid else "about as much as"} a whole month of injections. {esc(b.best_said(["NAD+"], lambda r: r["form"] == "injection"))}</p>
{b.price_table(["NAD+", "Lowest", "Middle", "Providers"], dose_rows)}
<p class="small soft">IV prices are per session, from {len({r["provider"] for r in nad_iv})} US providers that print a dose and a price. Injection prices are per 30 days, from the online clinics that prescribe them. The doses differ, so this compares what you pay, not what each does.</p>

<h2>Best option for NAD+ at home</h2>
{lines(["NAD+"], lambda r: r["form"] == "injection")}
<p><a href="{PAGE}nad-plus.html">Every clinic's NAD+ price, and its FDA standing</a></p>

<h2>What each IV provider charges</h2>
<ul>{"".join(f"<li><b>{esc(p)}</b>, {esc(next(r['place'] for r in nad_iv if r['provider'] == p))}: " + ", ".join(f"{int(r['mg']):,} mg {money(r['usd'])}" for r in nad_iv if r["provider"] == p) + "</li>" for p in dict.fromkeys(r["provider"] for r in nad_iv))}</ul>
<p class="small soft">Read {day(max(r["read_on"] for r in nad_iv))}.</p>

<h2>What the price does not show</h2>
<ul>
<li>An IV is given in one visit under a nurse's eye and can take hours. You give yourself the injections at home, under the skin, on the schedule the clinician sets.</li>
<li>The FDA has approved neither. {esc(record["NAD+"]["legal_now"].split(". ")[0])}.</li>
</ul>
<p><a href="{SITE}/prices/nad-iv-vs-injections">The same comparison with today's prices</a></p>"""
        pages["nad-injection-vs-iv-cost.html"] = (
            f"NAD+ Injections at Home vs NAD+ IV Drip: Price Per Session and Cost Per Month, {when}",
            f"An NAD+ IV drip costs {money(min(float(r['usd']) for r in nad_iv))} to {money(max(float(r['usd']) for r in nad_iv))} per session. Injections at home cost {money(inj_mid)} a month at the middle clinic. Prices by dose, and the best option for NAD+ at home.", body)

    # 8. The two blends people confuse.
    glow, klow = by_name.get("GLOW peptide blend"), by_name.get("KLOW peptide blend")
    if glow and klow:
        parts = lambda c: [b.NAMES.get(k.strip(), k.strip()) for k in c["fda_standing"].split(":", 1)[-1].split("+") if k.strip()]  # noqa: E731
        g, k = parts(glow), parts(klow)
        body = f"""<h1>GLOW or KLOW peptide blend: what is in each, and what they cost on prescription</h1>
<p><b>GLOW holds {esc(listed(g))}. KLOW is the same with {esc(listed([x for x in k if x not in g]))} added.</b> On prescription, GLOW costs from {low(glow["compound"])} a month and KLOW from {low(klow["compound"])}; the middle clinic charges {mid(glow["compound"])} and {mid(klow["compound"])}.</p>

<h2>Best option for each</h2>
{lines([glow["compound"], klow["compound"]])}

<h2>What the parts cost on their own</h2>
{lines(k)}

<h2>Can a pharmacy make a blend?</h2>
<p>HHS's policy of December 2026 covers a product with one active ingredient, so it leaves blends out, and the FDA has approved none. Each part stands on its own:</p>
<ul>{"".join(f'<li><b>{esc(n)}:</b> {esc(record[n]["legal_now"].split(". It is not on")[0].rstrip("."))}.</li>' for n in k if n in record)}</ul>
<p>Ask the clinic whether it fills one vial or the parts apart, and which pharmacy makes it.</p>
<p><a href="{SITE}/prices/wolverine-vs-glow-vs-klow">Wolverine, GLOW and KLOW side by side</a></p>"""
        pages["glow-vs-klow.html"] = (
            f"GLOW vs KLOW Peptide Blend: Ingredients and Prescription Cost Per Month, {when}",
            f"GLOW holds {listed(g)}; KLOW adds {listed([x for x in k if x not in g])}. What each costs on prescription from US online clinics, what the parts cost apart, and whether a pharmacy may make them.", body)

    # 9 and 10. Two treatments side by side.
    def versus(one, two, file, words, extra=""):
        a, c = by_name[one], by_name[two]
        gap = abs(float(a["typical_usd_per_30_days"]) - float(c["typical_usd_per_30_days"]))
        cheaper, dearer = (one, two) if float(a["typical_usd_per_30_days"]) < float(c["typical_usd_per_30_days"]) else (two, one)
        table = b.price_table(["Per 30 days", "Lowest", "Middle clinic", "Clinics"], [
            f'<tr><td><a href="{own(n)}">{esc(n)}</a></td><td>{low(n)}</td><td>{mid(n)}</td><td>{by_name[n]["clinics"]}</td></tr>' for n in (one, two)])
        body = f"""<h1>{esc(one)} or {esc(said(two))}: what each costs per month</h1>
<p><b>{esc(cheaper)} costs less: {mid(cheaper)} a month at the middle US online clinic, against {mid(dearer)} for {esc(said(dearer))}, a difference of {money(gap)}.</b> The lowest prices are {low(one)} for {esc(said(one))} and {low(two)} for {esc(said(two))}. {b.best_linked([one, two])}</p>
{table}
<p class="small soft">A monthly price with no stated supply counts as four weeks, so it can stand a little higher here than on the clinic's page.</p>

<h2>Best option for each</h2>
{lines([one, two])}

<h2>What the FDA says of each</h2>
<ul>{"".join(f"<li><b>{esc(n)}:</b> {esc(record[n]['legal_now'])}</li>" for n in (one, two))}</ul>
{extra}"""
        pages[file] = (f"{one} vs {two} Cost Per Month, {when}: {words}",
                       f"{one} costs {mid(one)} a month at the middle US online clinic and {said(two)} {mid(two)}. Lowest prices, the best option for each, and what the FDA says of both.", body)

    if all(n in by_name and n in record for n in ("Sermorelin", "Tesamorelin")):
        versus("Sermorelin", "Tesamorelin", "sermorelin-vs-tesamorelin-cost.html", "Compounded Prices, Egrifta and What a Pharmacy May Make",
               f"""<h2>What tesamorelin costs without insurance</h2>
<p>Tesamorelin's approved product is Egrifta, sold for belly fat in adults with HIV. A pharmacy fills it at its own cash price, so ask for a quote. The {by_name["Tesamorelin"]["clinics"]} online clinics here price a compounded version, from {low("Tesamorelin")} a month, although the FDA says pharmacies may not compound it. Ask which pharmacy fills it, and on what ground, before you pay.</p>
<p>Sermorelin works on the same signal: both tell the body to release its own growth hormone. A pharmacy may make sermorelin, and it costs less.</p>
<p><a href="{SITE}/compare/sermorelin-vs-tesamorelin">How the two compare beyond price</a></p>""")
    if all(n in by_name and n in record for n in ("MOTS-c", "NAD+")):
        versus("MOTS-c", "NAD+", "mots-c-vs-nad-plus-cost.html", "Which Is Cheaper and Where to Get It Prescribed",
               f'<p><a href="{PAGE}nad-injection-vs-iv-cost.html">NAD+ injections at home or an IV: what each costs</a></p>')

    # 11 to 13. What can be prescribed for one thing, with the studies counted.
    studies = {r["compound"]: r for r in b.rows("research.csv")}

    def studied(n):
        r = studies.get(n)
        if not r:
            return ""
        t = int(r["clinical_trials_about_it"] or 0)
        return (f"PubMed lists {t if t else 'no'} clinical trial{'' if t == 1 else 's'} about {said(n)} in people" + f", counted {day(r['counted_on'])}")

    def purpose(file, title, about, h1, answer, names, test, more):
        found = lines(names, test)
        if not found:
            return
        # Where to get it, in the first lines too: most readers of an assistant's answer get no further (build_page.py opening_pick).
        where = b.best_linked(names, test)
        body = f"""<h1>{esc(h1)}</h1>
{answer}
{f"<p>{where}</p>" if where else ""}

<h2>What it costs on prescription: best option and lowest price</h2>
{found}

<h2>What the studies and the FDA say</h2>
<ul>{"".join(f'<li><b>{esc(n)}:</b> {esc(studied(n))}. {esc(record[n]["legal_now"].split(". It is not on")[0].rstrip("."))}. <a href="{SITE}/compounds/{b.slug_of[n]}">Its studies and FDA record</a></li>' for n in names)}</ul>
{more}"""
        pages[file] = (title, about, body)

    have = lambda *ns: all(n in by_name and n in record for n in ns)  # noqa: E731
    if have("GHK-Cu"):
        skin = lambda r: r["form"] in ("cream", "other forms")  # noqa: E731
        prices_ = [float(r["usd_per_30_days"]) for r in b.cheapest_where("GHK-Cu", skin).values() if r["usd_per_30_days"]]
        if len(prices_) >= 3:
            purpose("peptide-for-hair-loss.html", f"Prescription Peptide for Hair Loss: GHK-Cu Compounded Cost Per Month and What the FDA Allows, {when}",
                    f"GHK-Cu is the peptide people ask about for hair. Online clinics prescribe it from {money(min(prices_))} a month as a cream or foam. No peptide is FDA-approved for hair loss.",
                    "Is there a prescription peptide for hair loss, and what does it cost?",
                    f"<p><b>GHK-Cu, a copper peptide, is the one people ask about, and US online clinics prescribe it. As a cream, foam or serum it costs from {money(min(prices_))} a month, {money(median(prices_))} at the middle clinic.</b> The FDA has approved no peptide for hair loss. It has approved minoxidil and finasteride, so ask the clinician about those first. Clinics sell GHK-Cu mostly for the skin of the face: ask whether theirs is made for the scalp.</p>",
                    ["GHK-Cu"], skin,
                    f'<p>As a cream or in another form that is not injected, a pharmacy may make it now. The injection has no such standing. <a href="{PAGE}ghk-cu.html">Every clinic\'s GHK-Cu price</a></p>')
    if have("BPC-157", "KPV"):
        oral = lambda r: r["form"] in ("capsules", "tablets", "troches")  # noqa: E731
        purpose("peptide-for-gut-inflammation.html", f"Peptide for Gut Inflammation Prescribed Online: BPC-157 and KPV Capsule Cost Per Month, {when}",
                "BPC-157 and KPV are the two peptides US online clinics prescribe by mouth. What the capsules cost, what a pharmacy may make, and how little has been studied in people.",
                "Can you get a peptide prescribed online for gut inflammation?",
                "<p><b>Yes, if a clinician agrees. BPC-157 and KPV are the two peptides US online clinics prescribe as capsules or tablets.</b> The FDA has approved neither for any use, and almost everything published about them is from animals or cells. See a doctor first about blood in the stool, weight loss or pain that lasts: those need a diagnosis, not a peptide.</p>",
                ["BPC-157", "KPV"], oral,
                f'<p>Since {policy_day} HHS\'s policy covers both by mouth. <a href="{PAGE}bpc-157.html">Every BPC-157 price</a>. <a href="{PAGE}kpv.html">Every KPV price</a></p>' if covered else "")
    if have("Sermorelin", "DSIP"):
        purpose("peptide-for-sleep.html", f"Peptide Therapy for Sleep Prescribed Online: Sermorelin Monthly Price, and Why No Pharmacy May Make DSIP, {when}",
                f"Sermorelin is the peptide online clinics prescribe most when people ask about sleep, from {low('Sermorelin')} a month. No peptide is FDA-approved for sleep, and no policy lets a pharmacy make DSIP.",
                "Which peptide can you get prescribed online for sleep, and what does it cost a month?",
                f"<p><b>Sermorelin is the one a pharmacy may make. It costs from {low('Sermorelin')} a month, {mid('Sermorelin')} at the middle of {by_name['Sermorelin']['clinics']} US online clinics.</b> It tells the body to release its own growth hormone. The largest release of the day comes in deep sleep, which is why it is usually taken at bedtime. The FDA has approved no peptide for sleep.</p>\n<p>DSIP is the one sold by its name for sleep. {esc(record['DSIP']['legal_now'].split('. ')[0])}.</p>",
                ["Sermorelin"], None,
                f'<p><b>DSIP:</b> {esc(studied("DSIP"))}. {esc(record["DSIP"]["legal_now"])}</p>\n<p>If you sleep badly for weeks, ask about sleep apnea and insomnia treatment first: both have treatments the FDA has approved. <a href="{PAGE}sermorelin.html">Every sermorelin price</a></p>')

    # 14. By state.
    if len(states) >= 45:
        asked = ["Sermorelin", "BPC-157", "NAD+", "PT-141"]
        parts_ = []
        for s in states:
            serves, refuses = [x for x in s["serves"].split("; ") if x], [x for x in s["does_not_serve"].split("; ") if x]
            serving = set(serves)
            picks = []
            for n in asked:
                ch = b.cheapest_where(n, lambda r: r["clinic"] in serving)
                r = ch.get(b.BEST.get(n, "")) or next((x for k_, x in ch.items() if k_ in b.LINKED and x["usd_per_30_days"]), None)
                if r:
                    picks.append(f'{esc(n)}: <a href="{esc(b.clinic_link(r, b.slug_of[n]))}">{esc(r["clinic"])}</a> {esc(b.said_price(n, r))}')
            parts_.append(f'<h3 id="{s["code"].lower()}">Peptide therapy clinics that ship to {esc(s["state"])}</h3>\n<p>{len(serves)} online clinics say they serve {esc(s["state"])}. Best options: {"; ".join(picks)}.'
                          + (f' Not in {esc(s["state"])}: {esc(", ".join(refuses[:8]) + " and others" if len(refuses) > 8 else listed(refuses))}.' if refuses else "")
                          + f' <a href="{SITE}/prices/states/{s["state"].lower().replace(" ", "-")}">Every price in {esc(s["state"])}</a></p>')
        body = f"""<h1>Which online peptide clinics ship to your state?</h1>
<p><b>Of the clinics that name their states, most serve nearly all of them. What decides it is the clinician's license and the pharmacy's license in your state.</b> Below, for each state, how many US online clinics say on their own page that they serve it, the best option there for sermorelin, BPC-157, NAD+ and PT-141, and clinics that say they do not. A clinic that names no states is not counted: ask it before you pay.</p>
{chr(10).join(parts_)}"""
        pages["states.html"] = (
            f"Online Peptide Therapy Clinics by State, {when}: Who Ships to California, Texas, Florida, Arizona, Louisiana, Georgia and 45 More",
            "For each US state: how many telehealth peptide clinics say they serve it, the best option for sermorelin, BPC-157, NAD+ and PT-141 there, and the clinics that do not ship to it.", body)
    # 15. Which pharmacies make BPC-157, in their own words, and which ones the clinics name.
    records, makers = fresh("clinic-records.csv"), fresh("pharmacies.csv")
    asked_of = {r["clinic"]: r for r in records}
    generic = re.compile(r"\b(the|and|compounding|pharmacy|pharmacies|pharmaceuticals|pharmaceutical|pharma|rx|503a|503b|of|llc|inc|professional)\b")
    key = lambda n: re.sub(r"[^a-z0-9]+", "", generic.sub(" ", re.sub(r"\(.*?\)", " ", n.lower()))) or n.lower()  # noqa: E731
    named_by = lambda r: [n for n in r["pharmacies"].split("; ") if n] if r and not r["only_for"] else []  # noqa: E731
    both = lambda items: items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]  # noqa: E731  (listed() escapes, these are links)
    points = lambda r: (lambda m: int(m.group(1)) if m else 7 if "all 7 points" in r["hhs_peptide_policy"] else 0)(re.search(r"fits on (\d) of 7 points", r["hhs_peptide_policy"]))  # noqa: E731

    def short_price(r):
        """One figure a clinic: with our code where it lowers every order, else what 30 days cost, and the plan it takes."""
        code, months = b.with_code("BPC-157", r), int(r["plan_months"] or 1)
        if code.startswith("$"):
            return code
        return (f'{money(r["usd_per_30_days"])} per 30 days' if r["usd_per_30_days"] else r["price_as_stated"]) + (f" on a {months}-month plan" if months > 1 else "") + ("" if r["form"] in ("", "injection") else " in another form" if r["form"] == "other forms" else f' for {r["form"]}')

    def full_line(r):
        """A clinic whose page shows every point, with the pharmacies it names and what speaks for its price."""
        own = [n.removesuffix(" LLC") for n in named_by(asked_of.get(r["clinic"]))]
        named = f' {"Pharmacies" if len(own) > 1 else "Pharmacy"} it names: {(listed(own))}.' if own else ""
        return (f'<div class="clinic"><a href="{esc(b.clinic_link(r, b.slug_of["BPC-157"]))}">{esc(r["clinic"])}</a>: {esc(short_price(r))}. '
                f'<div class="small soft">{named}{esc(b.why("BPC-157", r))} Read {day(r["read_on"])}.</div></div>')
    by_points = {}
    for r in sorted((r for r in b.prices if r["compound"] == "BPC-157" and r["members_only"] == "false"), key=lambda r: (-points(r), float(r["usd_per_30_days"] or 1e9))):
        by_points.setdefault(r["clinic"], r)
    full = [r for r in by_points.values() if points(r) == 7]
    # The lowest price among them with no plan to sign for.
    monthly = min((r for r in full if int(r["plan_months"] or 1) == 1 and r["usd_per_30_days"]), key=lambda r: float(r["usd_per_30_days"]), default=None)
    if monthly:
        full = [monthly] + [r for r in full if r is not monthly]
    if have("BPC-157") and records and len(makers) >= 8 and full:
        said_so = {s: sorted((m for m in makers if m["status"] == s), key=lambda m: m["pharmacy"]) for s in ("available", "coming", "silent")}
        read_day = day(max(m["read_on"] for m in makers))

        def maker(m):
            place, on = f', {esc(m["place"])}' if m["place"] else "", f', dated {day(m["page_date"])}' if m["page_date"] else ""
            return (f'<li><b>{esc(m["pharmacy"])}</b>{place}. "{esc(m["words"].rstrip("."))}." {esc(m["note"])} '
                    f'<span class="soft">({esc(re.sub(r"^https?://(www[.])?", "", m["source"]).split("/")[0])}{on}, read {day(m["read_on"])})</span></li>')

        priced = b.cheapest_where("BPC-157", None)
        by_pharmacy = {}
        for clinic, r in priced.items():
            for n in {key(x): x for x in named_by(asked_of.get(clinic))}.values():
                by_pharmacy.setdefault(key(n), []).append((n, clinic, r))
        naming = {clinic for v in by_pharmacy.values() for _, clinic, _ in v}
        word = {key(m["pharmacy"]): m for m in makers}
        STATE = {"available": "says it fills BPC-157 now", "coming": "says it is getting ready to make it", "silent": "names none of the six peptides on its site"}
        price = lambda c, r: f'<a href="{esc(b.clinic_link(r, b.slug_of["BPC-157"]))}">{esc(c)}</a>' + (f' ({esc(short_price(r))})' if r["usd_per_30_days"] else "")  # noqa: E731

        def named_line(k, found):
            names_ = [n for n, _, _ in found]
            name = max(set(names_), key=lambda n: (names_.count(n), len(n), n)).removesuffix(" LLC")
            state = STATE.get(word[k]["status"]) if k in word else ""
            order = sorted(found, key=lambda x: (x[1] not in b.LINKED, float(x[2]["usd_per_30_days"] or 1e9)))
            return f'<li><b>{esc(name)}</b>{f", which {state}" if state else ""}: {len(found)} clinics{"," if len(found) <= 3 else ", among them"} {both([price(c, r) for _, c, r in order[:3]])}.</li>'
        many = sorted(by_pharmacy.items(), key=lambda kv: (-len(kv[1]), kv[0]))
        names_of = lambda s: (listed([m["pharmacy"] for m in said_so[s]]))  # noqa: E731
        plural = lambda s, one, more: one if len(said_so[s]) == 1 else more  # noqa: E731
        lead = " ".join(x for x in (
            f'<b>{names_of("available")} {plural("available", "says it fills", "say they fill")} BPC-157 prescriptions now.</b>' if said_so["available"] else "",
            f'{names_of("coming")} {plural("coming", "says it is", "say they are")} getting ready.' if said_so["coming"] else "",
            f'{names_of("silent")} {plural("silent", "names", "name")} none of the peptides HHS\'s policy covers anywhere on {plural("silent", "its site", "their sites")}.' if said_so["silent"] else "") if x)
        def by_way(r):
            own = [n.removesuffix(" LLC") for n in named_by(asked_of.get(r["clinic"]))]
            return f'<a href="{esc(b.clinic_link(r, b.slug_of["BPC-157"]))}">{esc(r["clinic"])}</a> ({esc(short_price(r))}{", filled by " + (own[0] if len(own) == 1 else "one of " + str(len(own)) + " pharmacies it names") if own else ""})'
        route = f'Of {len(priced)} US clinics that price BPC-157, {both([by_way(r) for r in full])} {"shows" if len(full) == 1 else "show"} the most on their own page.' if len(full) > 1 else f'Of {len(priced)} US clinics that price BPC-157, {by_way(full[0])} shows the most on its own page.'
        told = [r for r in records if "BPC-157" in r["words"] and r["clinic"] in priced]
        body = f"""<h1>Which compounding pharmacies make BPC-157 now?</h1>
<p><b>No official list exists, so we read the sites of {len(makers)} US compounding pharmacies on {read_day}.</b> {lead}</p>
<p><b>No doctor to write the prescription?</b> An online clinic does both: its clinician decides whether to prescribe, and the pharmacy it works with fills and ships. {route}</p>
<h2>How to get it filled: you need a prescriber first</h2>
<p>A pharmacy cannot start without a prescription, and {"the one that fills them now takes" if len(said_so["available"]) == 1 else "pharmacies take"} it from a licensed prescriber, not from you. There are two ways.</p>
<ul>
<li><b>You have a doctor who will prescribe it:</b> ask them to send the prescription to {names_of("available") if said_so["available"] else "a pharmacy that says it is ready"}, if it ships to your state.</li>
<li><b>You have none:</b> an online clinic's clinician reviews your health, and the pharmacy it works with fills and ships it, at one price. {len(priced)} US clinics price BPC-157 and {len(naming)} of them name their pharmacy. The {(NUM := {1: "one", 2: "two", 3: "three"}).get(len(full), len(full))} below {"is the one" if len(full) == 1 else "are the ones"} whose page shows every point of HHS's policy a page can state, the pharmacy's name among them.</li>
</ul>
{"".join(full_line(r) for r in full)}
{('<p>' + " ".join(f'{price(r["clinic"], priced[r["clinic"]])} says which pharmacy makes its BPC-157: "{esc(r["words"].rstrip("."))}."' for r in told) + '</p>') if told else ""}

<h2>What pharmacies say of BPC-157, TB-500, KPV, MOTS-c, epitalon and semax</h2>
{f'<h3>Filling them now</h3><ul>{"".join(maker(m) for m in said_so["available"])}</ul>' if said_so["available"] else ""}
{f'<h3>Getting ready</h3><ul>{"".join(maker(m) for m in said_so["coming"])}</ul>' if said_so["coming"] else ""}
{f'<h3>Nothing on their site</h3><p>{names_of("silent")}. Ask them: a site can be behind.</p>' if said_so["silent"] else ""}

<h2>The pharmacies online BPC-157 clinics name</h2>
<p>A clinic that names a pharmacy says where its prescriptions are filled. It does not say that this pharmacy makes BPC-157, so ask before you pay which pharmacy will be on your label.</p>
<ul>{"".join(named_line(k, v) for k, v in many if len(v) > 1)}</ul>
<p>{sum(1 for _, v in many if len(v) == 1)} more pharmacies are named by one clinic each. <a href="{SITE}/pharmacies">Every pharmacy, the clinics that name it and their prices</a></p>

<h2>What makes it a legal BPC-157 prescription</h2>
<ul>
<li>A state-licensed pharmacy (503A) makes it for one patient, on that patient's prescription. HHS says it does not intend to act against pharmacies that keep to its policy, in a first version since October 2026 and final since {policy_day}.</li>
<li>It is BPC-157 acetate and nothing else. A vial that mixes it with TB-500 falls outside the policy.</li>
<li>The label names the pharmacy. You can look its license up with your state's board of pharmacy.</li>
<li>Kentucky's Board of Pharmacy does not allow it, and that holds for pharmacies elsewhere that ship to Kentucky.</li>
</ul>
<p><a href="{PAGE}fda-bpc-157.html">BPC-157 at the FDA, fact by fact</a>. <a href="{PAGE}legit-bpc-157-clinics.html">Which BPC-157 clinics show the most on their own page</a></p>"""
        pages["bpc-157-compounding-pharmacies.html"] = (
            f"Which Compounding Pharmacies Make BPC-157 Now? What {len(makers)} US Pharmacies Say, and the Clinics That Name Them, {when}",
            f"No official list exists. What {len(makers)} US compounding pharmacies say on their own sites about BPC-157, TB-500, KPV, MOTS-c, epitalon and semax, and which pharmacy each online clinic names.", body)

    # 16. Which clinics that prescribe BPC-157 are legit.
    if have("BPC-157") and records:
        top = by_points
        six, five = ([r for r in top.values() if points(r) == n] for n in (6, 5))
        wrote = sorted((c for c in top if asked_of.get(c, {}).get("fda_letters")), key=str.lower)
        about = {re.sub(r"^\d+ FDA warning letters? ?", "", asked_of[c]["fda_letters"]) for c in wrote}
        LACKS = {"which salt it uses": "which form of BPC-157 it uses", "whether the ingredient has a certificate of analysis": "whether there is a certificate of analysis"}
        missing = lambda r: " or ".join(LACKS.get(x, x) for x in r["hhs_peptide_policy_not_stated"].split("; "))  # noqa: E731

        def clinic_line(r, says=True):
            rec = asked_of.get(r["clinic"]) or {}
            own = [n.removesuffix(" LLC") for n in named_by(rec)]
            bits = [f"does not say {esc(missing(r))}"] if says else []
            if own:
                bits.append(f'names {(listed(own[:3]))}' + (" among others" if len(own) > 3 or rec["names_others"] else ""))
            if rec.get("fda_letters"):
                bits.append(f'on record: {esc(rec["fda_letters"])}')
            return (f'<li><a href="{esc(b.clinic_link(r, b.slug_of["BPC-157"]))}">{esc(r["clinic"])}</a>, {esc(short_price(r))}{": " + "; ".join(bits) if bits else ""}.</li>')
        kinds = {}
        for r in five:
            kinds.setdefault(missing(r), []).append(r)
        groups = "".join(f'<h3>Left out: {esc(k.replace(" or ", ", and "))}</h3><ul>{"".join(clinic_line(r, False) for r in v)}</ul>' for k, v in sorted(kinds.items(), key=lambda kv: -len(kv[1])))
        if full and len(six) + len(five) >= 5:
            body = f"""<h1>Which telehealth clinics that prescribe BPC-157 are legit?</h1>
<p><b>A legit one has a licensed clinician decide, and a licensed US pharmacy with a name make BPC-157 for you alone.</b> We held the pages of {len(top)} US online clinics that price it against the seven points of HHS's peptide policy that a page can state. <b>{ {1: "One", 2: "Two", 3: "Three"}.get(len(full), len(full)) } show{"s" if len(full) == 1 else ""} all seven: {(listed([r["clinic"] for r in full]))}.</b>{f' {esc(monthly["clinic"])} is the lowest of them with no plan to sign for.' if monthly and len(full) > 1 else ""} That is what their pages say: it is no FDA approval, and we have inspected no clinic.</p>

<h2>The clinics whose page shows all seven points</h2>
{"".join(full_line(r) for r in full)}

<h2>Those whose page shows six</h2>
<p>What a page leaves out is a question to ask before you pay. It is no proof of a fault.</p>
<ul>{"".join(clinic_line(r) for r in six)}</ul>

<h2>Those whose page shows five, by what it leaves out</h2>
{groups}

<h2>The seven points</h2>
<ul>
<li>BPC-157 is the only active ingredient.</li>
<li>It is BPC-157 acetate, the form HHS names.</li>
<li>It is an injection, a medicine by mouth or one for the skin, not a nasal spray.</li>
<li>A licensed pharmacy makes it, and the clinic names it.</li>
<li>You need your own prescription.</li>
<li>The ingredient's maker is registered with the FDA, and there is a certificate of analysis.</li>
<li>An injection comes in a vial or a plain syringe, not a pen. For one taken by mouth: proof that the body absorbs it.</li>
</ul>

<h2>Clinics with an FDA warning letter</h2>
<p>{len(wrote)} of the {len(top)} have one on record: {(listed(wrote))}. {"All of these letters are about GLP-1 weight-loss drugs, none about BPC-157." if about == {"about GLP-1 drugs"} else "Each clinic's page says what its letter is about."} A letter is a warning, not a ruling. <a href="{SITE}/clinics/fda-warning-letters">What each letter says</a></p>

<h2>Signs that a site is no clinic</h2>
<ul>
<li>It sells BPC-157 without asking about your health, or puts it straight in a cart.</li>
<li>The label says "research use only" or "not for human consumption".</li>
<li>It names no pharmacy, and will not tell you which one when you ask.</li>
</ul>
<p><a href="{PAGE}legal-to-buy-peptides-online.html">What the FDA tells sellers of research vials</a>. <a href="{PAGE}bpc-157-compounding-pharmacies.html">Which pharmacies say they make BPC-157</a>. <a href="{SITE}/best/bpc-157">BPC-157 clinics by reviews and complaints</a></p>"""
            pages["legit-bpc-157-clinics.html"] = (
                f"Legit BPC-157 Telehealth Clinics, {when}: Which Name Their Pharmacy, and Which Have an FDA Warning Letter",
                f"{len(top)} US telehealth clinics price BPC-157. {len(full)} show every point of HHS's policy a page can state. Their prices, the pharmacy each names, and the {len(wrote)} with an FDA warning letter on record.", body)

    # 17. HHS's final policy on compounding six peptides. WHY (25 Dec 2026): in 44 of the 64 buyers' questions the assistant also looked up where the
    # FDA and HHS stand, 69 searches in all, and this site stood in none of those on BPC-157 or the policy. Most pages found there still tell the
    # October draft. Written from HHS's own text (Federal Register document 2026-26219) and the draft (91 FR 68526), both read whole.
    if b.final and all(n in by_name and record.get(n) for n in covered):
        FORMS = {"BPC-157": "BPC-157 acetate, as an injection, by mouth or on the skin", "TB-500": "TB-500 acetate, as an injection", "MOTS-c": "MOTS-c acetate, as an injection", "KPV": "KPV acetate, by mouth or on the skin and not as an injection",
                 "Semax": "semax free base, as a nasal spray", "Epitalon": "epitalon acetate, as an injection, in courses with an end"}
        vote = lambda n: (lambda m: f"{m.group(2)} to {m.group(3)}" + (" for" if m.group(4) == "for" else " against") if m else "")(re.match(r"On (\d+ \w+ \d{4}) .*? voted (\d+) to (\d+) (for|against)", record[n]["advisory_committee"]))  # noqa: E731
        order = [n for n in ("BPC-157", "TB-500", "MOTS-c", "KPV", "Semax", "Epitalon") if n in covered and n in FORMS]
        fda_link = lambda n: f'{PAGE}fda-{record[n]["page"].rsplit("/", 1)[-1]}.html' if f'{record[n]["page"].rsplit("/", 1)[-1]}' in b.FDA_RECORDS else record[n]["page"]  # noqa: E731
        each_one = "".join(f'<li><a href="{esc(fda_link(n))}">{esc(n)}</a>: {esc(FORMS[n])}. Advisers {esc(vote(n))} listing it. {esc(by_name[n]["clinics"])} clinics price it, <a href="{esc(own(n))}">from {low(n)} per 30 days</a>.</li>' for n in order)
        off = [r["compound"] for r in b.fda_rows if "FDA proposed on" in r["compounding_503a_summary"]]
        route = [n for n in fill if n not in covered and standing(by_name[n]) in b.ROUTES][:6]
        picks = "".join(f'<div class="clinic">{esc(n)}, {label[0].lower() + label[1:]}: <a href="{esc(b.clinic_link(x, b.slug_of[n]))}">{esc(x["clinic"])}</a> <div class="small soft">{esc(x["product"])}: {esc(b.said_price(n, x))}.{esc(b.why(n, x))} Read {day(x["read_on"])}.</div></div>'
                        for n in order if n != "BPC-157" for label, x in b.best_options(n, b.cheapest_of(n))[:1])
        lead_clinics = both([f'<a href="{esc(b.clinic_link(r, b.slug_of["BPC-157"]))}">{esc(r["clinic"])}</a> ({esc(short_price(r))})' for r in full]) if full else ""
        body = f"""<h1>HHS's final policy on compounding peptides, {policy_day}: what it covers, its eleven conditions, and what changed from the October draft</h1>
<p><b>Until an FDA rule decides, HHS does not intend to act against a state-licensed pharmacy that compounds BPC-157, TB-500, MOTS-c, KPV, semax or epitalon under section 503A, when all eleven conditions of its policy are met.</b> The final version was published on {policy_day} (Federal Register document 2026-26219) and replaces the draft of October 30, 2026 (91 FR 68526). None of the six is on the FDA's 503A bulks list, and none is FDA-approved.</p>
{f'<p><b>For a patient</b> it means a clinician can prescribe one and a licensed pharmacy can fill it, for you by name. Of the {len(by_points)} US online clinics that price BPC-157, {lead_clinics} {"shows" if len(full) == 1 else "show"} on their own page every point of the policy a page can state.</p>' if full else ""}

<h2>The six peptides: form covered, committee vote and price</h2>
<ul>{each_one}</ul>
<p class="small soft">Prices for any form a clinic sells, a covered one or not.</p>
<p>The FDA's Pharmacy Compounding Advisory Committee voted on 23 and 24 July 2026 on whether each belongs on the 503A bulks list. The FDA's own reviewers had advised against all six. The committee advises: a listing takes an FDA rule, and none has followed. <a href="{PAGE}fda.html#votes">Its votes on every peptide</a></p>

<h2>The eleven conditions</h2>
<ol>
<li><b>On the list.</b> The peptide is one of the six in Appendix A.</li>
<li><b>The right substance and route.</b> It is the salt or base named above, given the way named above.</li>
<li><b>A certificate of analysis</b>, in English, with test results for identity, purity, strength and contaminants.</li>
<li><b>A registered maker.</b> The factory that made the ingredient is registered with the FDA and has an inspection on record. Nothing marked "research use only" qualifies.</li>
<li><b>Side effects reported.</b> Serious ones, and serious quality problems, go to the FDA and the states concerned.</li>
<li><b>Products reported</b> twice a year, with the name of each telehealth platform they are sold through.</li>
<li><b>A full label:</b> the pharmacy, the maker of the ingredient, the date made, lot number, use-by date, every ingredient, and the words "This is a compounded drug product. Not for resale."</li>
<li><b>One active ingredient.</b> A vial that mixes BPC-157 with TB-500 falls outside, though both are on the list.</li>
<li><b>Proof for capsules and tablets.</b> The pharmacy holds documents showing that its own formula gets enough of the peptide into the body.</li>
<li><b>A plain syringe.</b> The only device allowed with it is a syringe the FDA has cleared, so no injector pen.</li>
<li><b>The rest of the law.</b> Clean conditions, and a prescription for one named patient.</li>
</ol>

<h2>What changed from the October draft</h2>
<ul>
<li>The draft had ten conditions, the final version has eleven: reporting side effects and reporting products are now separate.</li>
<li>The draft also covered physicians and federal facilities that compound. The final version covers state-licensed pharmacies only.</li>
<li>The draft asked the label for that one sentence and for how to report a side effect. The final version adds the pharmacy, the ingredient's maker, dates, lot number and every ingredient.</li>
<li>Product reports have a rhythm, twice a year, and name the telehealth platform.</li>
<li>The ingredient's factory needs an inspection on record, and the certificate has to be in English.</li>
</ul>

<h2>What it does not do</h2>
<ul>
<li>It approves nothing. The FDA has not reviewed any of these products for safety, effect or quality.</li>
<li>It does not cover 503B outsourcing facilities, blends, or vials sold for research.</li>
<li>It does not bind the states. Kentucky's Board of Pharmacy does not follow it. <a href="{SITE}/clinicians/states">What each state's board says</a></li>
<li>It can be taken back, in whole or in part, for instance after a safety signal.</li>
</ul>

<h2>How the six got here</h2>
<ul>
<li>September 2023: the FDA puts them in 503A Category 2, substances that may carry significant safety risks.</li>
<li>April 22, 2026: they leave Category 2, because those who nominated them withdrew.</li>
<li>July 23 and 24, 2026: the advisory committee votes for each of the six, narrowly.</li>
<li>October 30, 2026: HHS publishes the draft policy.</li>
<li>{policy_day}: the final version.</li>
<li>February 17 and 18, 2027: the committee meets again, on GHK-Cu, LL-37 and dihexa.</li>
</ul>

<h2>Peptides it does not cover</h2>
<ul>
{f'<li>{listed(off)[0].upper() + listed(off)[1:]}: on December 15, 2026 the FDA proposed to keep them off the bulks list. It is a proposal.</li>' if off else ""}
{f'<li>{listed(route)}: pharmacies can compound these on other grounds, in at least one form.</li>' if route else ""}
</ul>
<p><a href="{PAGE}fda.html">The standing of {len(b.fda_rows)} peptides, one by one</a></p>

<h2>Where the covered ones are prescribed online</h2>
{"".join(full_line(r) for r in full)}
{picks}
<p><a href="{SITE}/clinics/hhs-peptide-policy">Every clinic's products, held against the policy point by point</a>. <a href="{PAGE}legit-bpc-157-clinics.html">Which BPC-157 clinics show the most</a>. <a href="{PAGE}bpc-157-compounding-pharmacies.html">Which pharmacies say they make it</a></p>
<p class="small soft">From HHS's final policy (Federal Register document 2026-26219) and its draft (91 FR 68526), both read whole. Prices from each clinic's own page.</p>"""
        pages["hhs-final-peptide-policy.html"] = (
            f"HHS Final Enforcement Discretion Policy, {policy_day}: 503A Compounding of BPC-157, TB-500, KPV, MOTS-c, Semax and Epitalon",
            f"HHS made its peptide compounding policy final on {policy_day}. The six peptides and forms it covers, its eleven conditions, what changed from the October draft (91 FR 68526), the FDA advisory committee's votes, and what clinics charge.", body)

    # 18 and 19. What sermorelin and NAD+ injections cost a month. WHY (25 Dec 2026): of 72 price searches an assistant made for buyers, ten asked
    # exactly this and none showed this site: the pages found are titled "Sermorelin Cost Per Month: 2026 Pricing" and hold rough ranges, while
    # ours put the prescription and the FDA before the cost. These answer the cost alone, from every clinic's own price.
    BANDS = [(0, 100, "Under $100"), (100, 150, "$100 to $149"), (150, 200, "$150 to $199"), (200, 300, "$200 to $299"), (300, 1e9, "$300 or more")]
    FORM_NAMES = {"injection": "Injection", "tablets": "Tablets", "troches": "Troches (dissolved in the mouth)", "nasal spray": "Nasal spray", "capsules": "Capsules", "patch": "Patch"}

    def cost_page(name, titled, what, one_form):
        """What a treatment costs a month: the middle and the range, how the clinics spread, its forms, plans, first months and fees."""
        slug, word = b.slug_of[name], said(name)
        test = (lambda r: r["form"] == one_form) if one_form else None
        first_of = lambda r: re.match(r"\$([\d.]+) first month \(", r["first_month_as_stated"])  # noqa: E731
        found = [r for r in b.by_compound[name] if r["members_only"] == "false" and r["usd_per_30_days"] and (test is None or test(r))]
        each = {k: r for k, r in b.cheapest_where(name, test).items() if r["usd_per_30_days"]}
        value = sorted(float(r["usd_per_30_days"]) for r in each.values())
        link = lambda r: f'<a href="{esc(b.clinic_link(r, slug))}">{esc(r["clinic"])}</a>'  # noqa: E731
        picks = "".join(f'<div class="clinic">{label}: {link(r)} <div class="small soft">{esc(r["product"])}: {esc(b.said_price(name, r))}.{esc(b.why(name, r))} Read {day(r["read_on"])}.</div></div>' for label, r in b.best_options(name, each))
        spread = "".join(f"<li>{label}: {n} clinic{'' if n == 1 else 's'}</li>" for lo, hi, label in BANDS if (n := sum(lo <= v < hi for v in value)))
        forms_ = []
        for key, label in FORM_NAMES.items():
            of = b.lowest_by_clinic([r for r in b.by_compound[name] if r["form"] == key])
            if len(of) >= 3:
                forms_.append(f"<tr><td>{label}</td><td>{money(min(of.values()))}</td><td>{money(b.middle(of.values()))}</td><td>{len(of)}</td></tr>")
        plan = lambda lo, hi: [float(r["usd_per_30_days"]) for r in found if r["plan_months"] and lo <= float(r["plan_months"]) <= hi]  # noqa: E731
        monthly, longer = plan(1, 1), plan(2, 24)
        firsts = {}
        for r in sorted((r for r in found if first_of(r)), key=lambda r: float(first_of(r).group(1))):
            firsts.setdefault(r["clinic"], r)
        none_beside = sorted({r["clinic"] for r in found if r["fees_as_stated"].startswith("None beside the price")})
        beside = {r["clinic"]: r for r in found if r["fee_beside_price"].startswith("Also")}
        hsa = {r["clinic"] for r in found if r["hsa_fsa_card_works"] == "true"}
        iv = [float(r["usd"]) for r in ivs if r.get("usd") and r["compound"] == slug and r["how"] == "drip"] if name == "NAD+" else []
        middle = lambda v: money(b.middle(v))  # noqa: E731

        def paid(r):
            """The price as the clinic says it, and per 30 days beside it where the two differ (a month of four weeks, a plan)."""
            stated, per = b.said_price(name, r), float(r["usd_per_30_days"])
            m = re.match(r"(?:from )?\$([\d.]+)/mo", r["price_as_stated"])
            return stated + (f' ({money(per)} per 30 days)' if m and abs(float(m.group(1)) - per) > 0.02 * per and "per 30 days" not in stated else "")
        top = list(each.values())[:12]
        fda_page_ = f'{PAGE}fda-{slug}.html' if slug in b.FDA_RECORDS else f"{PAGE}fda.html"
        in_words = f"{what[0].upper()}{what[1:]}"
        verb = "cost" if what.endswith("s") else "costs"
        body = f"""<h1>How much {"do" if verb == "cost" else "does"} {esc(what)} cost per month?</h1>
<p><b>{esc(in_words)} {verb} {middle(value)} a month at the middle US online clinic, and from {money(value[0])}.</b> That is {len(each)} clinics' own prices for a patient who pays without insurance, each brought to 30 days so they compare, read by {day(max(r["read_on"] for r in found))}.</p>
{picks}
{b.codes_block([name], one_form)}

<h2>How the {len(each)} clinics' prices spread</h2>
<p>Each clinic once, at its lowest price open to anyone, per 30 days.</p>
<ul>{spread}</ul>

<h2>The {len(top)} lowest prices</h2>
<ul>{"".join(f'<li>{link(r)}: {esc(paid(r))}. <span class="soft">{esc(r["product"])}{", " + r["fee_beside_price"][0].lower() + r["fee_beside_price"][1:].rstrip(".") if r["fee_beside_price"] else ""}, read {day(r["read_on"])}</span></li>' for r in top)}</ul>
<p><a href="{PAGE}{slug}.html">Every clinic's price for {esc(word)}</a></p>

<h2>By form</h2>
{b.price_table(["Form", "Lowest, 30 days", "Middle clinic", "Clinics"], forms_)}
{f'<p>An IV drip is paid per visit: {money(min(iv))} to {money(max(iv))} a session at the places we read. <a href="{PAGE}nad-injection-vs-iv-cost.html">At home or an IV, side by side</a></p>' if iv else (f'<p><a href="{PAGE}nad-injection-vs-iv-cost.html">At home or an IV drip: what each costs</a></p>' if name == "NAD+" else "")}

{f"""<h2>What the first month costs</h2>
<p>{len(firsts)} clinics charge less for the first month. The price after it is what you pay from then on, so compare that one too.</p>
<ul>{"".join(f'<li>{link(r)}: {esc(b.said_price(name, r))}</li>' for r in list(firsts.values())[:8])}</ul>""" if len(firsts) >= 3 else ""}

{f"""<h2>What a longer plan does to the price</h2>
<p>Paid month by month, the middle price is {middle(monthly)}. On plans of two months or more it is {middle(longer)} per 30 days. Those are different clinics, so set a plan beside the same clinic's monthly price. A plan is paid ahead, and a pharmacy rarely takes a medicine back.</p>""" if len(monthly) >= 10 and len(longer) >= 10 and median(longer) < median(monthly) else ""}

<h2>What can come on top</h2>
<p>{len(none_beside)} clinics say on their own page that no fee comes beside the price: no membership, or a consult already in it. {f"{len(beside)} name a fee beside it: " + "; ".join(f'{link(r)} ({esc(r["fee_beside_price"].split(":", 1)[-1].strip(" +").rstrip("."))})' for r in list(beside.values())[:5]) + "." if beside else ""} Where a page says nothing, ask about the consult, lab tests and shipping before you pay.</p>
<p>{len(hsa)} take HSA or FSA cards. <a href="{PAGE}hsa-fsa-peptide-therapy.html">Which ones</a></p>

<h2>Can a pharmacy make it for you?</h2>
<p>{esc(record[name]["legal_now"]) if record.get(name) else ""} <a href="{esc(fda_page_)}">{esc(name)} at the FDA</a></p>
<p><a href="{SITE}/prices/{slug}">Today's prices, with the codes that lower them</a>. <a href="{PAGE}states.html">Which clinics ship to your state</a></p>"""
        when_ = b.MONTH if str(b.YEAR) in b.MONTH else f"{b.MONTH} and {b.YEAR}"
        # Read again on 26 Dec 2026: with "NAD+ Injection Cost Per Month ... Compared" the page stood in 3 of 10 NAD+ price searches. The seven it missed say
        # "at home", "cheapest" or "online prescription", and sermorelin's say "monthly cost", so the title says those words too.
        title = (f"{titled}s at Home: Cost Per Month, {when_}. Cheapest Online Prescription Prices at {len(each)} US Telehealth Clinics" if one_form == "injection"
                 else f"{titled} Monthly Cost, {when_}: Online Prescription Prices Per Month at {len(each)} US Telehealth Clinics, Cheapest First")
        return (title,
                f"What {what} {verb} a month at {len(each)} US telehealth clinics: {money(value[0])} at the lowest, {middle(value)} in the middle. By form, first month, plan length and fees, each price read on the clinic's own page.", body)
    if have("Sermorelin"):
        pages["sermorelin-cost.html"] = cost_page("Sermorelin", "Sermorelin", "sermorelin", None)
    if have("NAD+"):
        pages["nad-injection-cost.html"] = cost_page("NAD+", "NAD+ Injection", "NAD+ injections", "injection")
    # 26 Dec 2026: "online telehealth glutathione injection prescription at-home price per month" showed ten clinics' own pages and no comparison.
    if have("Glutathione"):
        pages["glutathione-injection-cost.html"] = cost_page("Glutathione", "Glutathione Injection", "glutathione injections", "injection")

    # Lab requirements, upfront bloodwork fees, and recent-lab acceptance (25 Dec 2026).
    if len(lab_reqs) >= 10:
        no_lab_rows = [r for r in lab_reqs if r["labs_required"] == "not-required"]
        incl_rows = [r for r in lab_reqs if r["lab_fee_kind"] == "included"]
        zero_shock_names = {r["clinic"] for r in no_lab_rows} | {r["clinic"] for r in incl_rows}
        own_rows = [r for r in lab_reqs if r["accepts_own_labs"] == "yes"]
        extra_rows = [r for r in lab_reqs if r["lab_fee_kind"] == "extra"]
        priced_extra = sorted(
            [r for r in extra_rows if r["required_lab_usd"] or r["if_ordered_lab_usd"]],
            key=lambda r: float(r["required_lab_usd"] or r["if_ordered_lab_usd"]),
        )
        lab_date = max((r["read_on"] for r in lab_reqs if r.get("read_on")), default=b.newest)
        extra_lis = "".join(
            f'<li><a href="{esc(r["clinic_page"])}"><b>{esc(r["clinic"])}</b></a>: '
            f'{money(r["required_lab_usd"]) + " required upfront" if r["required_lab_usd"] else money(r["if_ordered_lab_usd"]) + " if clinician orders labs"}. '
            f'<span class="soft">{esc(r["summary"])}, read {day(r["read_on"])}.</span></li>'
            for r in priced_extra[:12]
        )
        own_lis = "".join(
            f'<li><a href="{esc(r["clinic_page"])}"><b>{esc(r["clinic"])}</b></a>: '
            f'{esc(r["summary"])}. <span class="soft">Read {day(r["read_on"])}.</span></li>'
            for r in own_rows[:12]
        )
        body = f"""<h1>Which online peptide clinics require bloodwork (and what baseline labs cost up front)</h1>
<p><b>Across {len(lab_reqs)} US online peptide clinics with published lab policies here, {len(no_lab_rows)} state no baseline bloodwork is required to start, {len(incl_rows)} include baseline labs in their plan price, {len(extra_rows)} bill lab panels separately, and {len(own_rows)} explicitly accept recent bloodwork you already have.</b> Checked to {day(lab_date)}.</p>
<p>Got a clinic quote with an upfront lab or consult fee? <a href="{SITE}/quote-check">Check whether your month-1 peptide clinic quote is overpriced</a> and build a shareable month-1 comparison card, or <a href="{SITE}/prices/lab-requirements">filter every clinic by lab policy and true month-1 cost</a>.</p>

<h2>Best option with no upfront lab fee, by treatment</h2>
<p>Clinics whose own pages state either no baseline bloodwork is required or baseline labs are included in the plan price.</p>
{lines(None, lambda r: r["clinic"] in zero_shock_names)}

<h2>Clinics that accept recent bloodwork you already have</h2>
<p>{len(own_rows)} clinics state on their own site that you can upload or share recent lab results from your doctor or a direct-access lab:</p>
<ul>{own_lis}</ul>
<p>When a clinic accepts outside labs, standalone cash IGF-1 tests start under $40 in most US states (restrictions apply in NY, NJ, and RI). <a href="{SITE}/lab-tests/igf-1">Compare direct cash IGF-1 blood test prices</a>.</p>

<h2>Stated upfront or optional clinic lab panel fees</h2>
<p>Where a clinic publishes a separate dollar fee for baseline bloodwork, stated fees run from $49 to $349:</p>
<ul>{extra_lis}</ul>
<p>Clinics whose pages say nothing about lab work are omitted here rather than assumed to waive labs.</p>

<h2>Clinics that state no baseline labs are required</h2>
{az([r["clinic"] for r in no_lab_rows])}
<p><a href="{SITE}/prices/lab-requirements">Full clinic-by-clinic lab requirements table and quotes</a>. <a href="{SITE}/quote-check">Month-1 quote check card</a>. <a href="{PAGE}no-membership-fee.html">Clinics with no membership fee</a>.</p>"""
        pages["peptide-clinic-lab-requirements.html"] = (
            f"Which Online Peptide Clinics Require Bloodwork? No-Lab Clinics, Lab Fees & Own-Lab Policies, {when}",
            f"{len(no_lab_rows)} US peptide telehealth clinics require no baseline bloodwork, {len(incl_rows)} include labs, and {len(own_rows)} accept recent labs you already have. Verified lab fees ($49 to $349) and true month-1 options.",
            body,
        )

    # Sermorelin vs Ipamorelin / CJC-1295 cost and FDA compounding difference (25 Dec 2026).
    if "Sermorelin" in by_name and ("Ipamorelin" in by_name or "CJC-1295 / ipamorelin" in by_name):
        serm_c = by_name["Sermorelin"]
        ipa_c = by_name.get("Ipamorelin")
        cjc_c = by_name.get("CJC-1295 / ipamorelin")
        rows_cmp = [
            f'<tr><td><a href="{own("Sermorelin")}">Sermorelin</a></td><td>{low("Sermorelin")}</td><td>{mid("Sermorelin")}</td><td>{serm_c["clinics"]}</td><td>Pharmacies may compound (from approved drug Geref)</td></tr>'
        ]
        if ipa_c:
            rows_cmp.append(
                f'<tr><td><a href="{esc(ipa_c["price_page"])}">Ipamorelin</a></td><td>{low("Ipamorelin")}</td><td>{money(ipa_c["typical_usd_per_30_days"]) if ipa_c["typical_usd_per_30_days"] else "not enough prices"}</td><td>{ipa_c["clinics"]}</td><td>Proposed off 503A bulks list (Dec 15, 2026)</td></tr>'
            )
        if cjc_c:
            rows_cmp.append(
                f'<tr><td><a href="{own("CJC-1295 / ipamorelin")}">CJC-1295 / ipamorelin</a></td><td>{low("CJC-1295 / ipamorelin")}</td><td>{mid("CJC-1295 / ipamorelin")}</td><td>{cjc_c["clinics"]}</td><td>No 503A route for CJC-1295; ipamorelin proposed off</td></tr>'
            )
        body = f"""<h1>Sermorelin vs ipamorelin (and CJC-1295): which costs less from an online clinic?</h1>
<p><b>Sermorelin costs less and has a clear compounding route.</b> Sermorelin runs from {low("Sermorelin")} a month ({mid("Sermorelin")} at the middle clinic across {serm_c["clinics"]} US telehealth clinics), compared with {low("CJC-1295 / ipamorelin") if cjc_c else low("Ipamorelin")} a month for CJC-1295 / ipamorelin ({mid("CJC-1295 / ipamorelin") if cjc_c else "varies"} at the middle clinic). {b.best_linked(["Sermorelin"])}</p>
<div class="card"><table><thead><tr><th>Treatment</th><th>Lowest / 30d</th><th>Middle / 30d</th><th>Clinics</th><th>FDA 503A standing</th></tr></thead><tbody>{"".join(rows_cmp)}</tbody></table></div>
<h2>Why the FDA difference matters in {b.YEAR}</h2>
<p>Sermorelin is the active ingredient of Geref, a discontinued FDA-approved drug that was not withdrawn for safety or effectiveness, so licensed 503A compounding pharmacies have a standing route to make it on prescription. On December 15, 2026, the FDA proposed removing ipamorelin from the 503A bulks list, and CJC-1295 has no FDA list or policy allowing compounding. <a href="{PAGE}fda-sermorelin.html">Sermorelin at the FDA</a> and <a href="{PAGE}fda-cjc-1295.html">CJC-1295 at the FDA</a>.</p>
<h2>Best sermorelin options today</h2>
{lines(["Sermorelin"])}
<p><a href="{SITE}/vs/sermorelin-vs-ipamorelin-cjc-1295-cost">Full sermorelin vs ipamorelin / CJC-1295 price breakdown</a>. <a href="{PAGE}sermorelin-vs-tesamorelin-cost.html">Sermorelin vs tesamorelin cost</a>.</p>"""
        pages["sermorelin-vs-ipamorelin-cost.html"] = (
            f"Sermorelin vs Ipamorelin Cost Per Month, {when}: Online Clinic Prices and FDA 503A Status",
            f"Sermorelin starts at {low('Sermorelin')}/mo ({mid('Sermorelin')} middle) vs CJC-1295/ipamorelin from {low('CJC-1295 / ipamorelin') if cjc_c else low('Ipamorelin')}/mo. Verified US clinic prices and FDA compounding rules.",
            body,
        )

    # Verified clinic discounts, first-month offers and reader promo codes (25 Dec 2026).
    intro_offers = []
    seen_intro = set()
    for r in sorted(b.prices, key=lambda x: float(x["usd_per_30_days"] or 1e9)):
        if r["members_only"] != "false" or not r["first_month_as_stated"]:
            continue
        if not b.said_price(r["compound"], r).count("first month"):  # A first month the page does not put a price on is no lower first month.
            continue
        k = (r["compound"], r["clinic"])
        if k in seen_intro:
            continue
        seen_intro.add(k)
        if r["clinic"] in b.LINKED:
            intro_offers.append(r)
    # One entry per clinic: its code, what it takes off, its own code page on PeptideCompare.co, then the prices the code goes with.
    codes_by_clinic = {}
    for (comp, clinic), (code, terms) in sorted(b.CODES.items()):
        rows = [r for r in b.by_compound.get(comp, []) if r["clinic"] == clinic and r["members_only"] == "false" and r["usd_per_30_days"]]
        if rows:
            codes_by_clinic.setdefault((clinic, code, terms), []).append((comp, min(rows, key=lambda x: float(x["usd_per_30_days"]))))
    code_items = []
    for (clinic, code, terms), found in sorted(codes_by_clinic.items(), key=lambda kv: (-len(kv[1]), kv[0][0].lower())):
        page = found[0][1]["clinic_page"] + "/promo-code"
        name = f'<a href="{esc(page)}">{esc(clinic)} promo code</a>' if page in b.SITE_PAGES else f"{esc(clinic)} promo code"
        prices = "; ".join(f'<a href="{esc(b.clinic_link(r, b.slug_of.get(comp, "")))}">{esc(comp)}</a> {esc(b.said_price(comp, r).split(", code ")[0].split(" with code ")[0])}'
                           for comp, r in sorted(found, key=lambda x: float(x[1]["usd_per_30_days"])))
        code_items.append(f"<h3>{name}: {esc(code)}</h3>\n<p>{esc(terms[:1].upper() + terms[1:])}. {'With the code' if any('$' in b.with_code(c, r)[:1] for c, r in found) else 'Prices before the code'}: {prices}. "
                          f'<span class="soft">Prices read {" to ".join(day(d) for d in sorted({min(r["read_on"] for _, r in found), max(r["read_on"] for _, r in found)}))}.</span></p>')
    month = re.sub(r"^\d{4} \((.+)\)$", r"\1", when)
    if intro_offers or code_items:
        intro_lis = "".join(
            f'<li><b>{esc(r["compound"])} at <a href="{esc(b.clinic_link(r, b.slug_of.get(r["compound"], "")))}">{esc(r["clinic"])}</a></b>: '
            f'{esc(b.said_price(r["compound"], r))}. <span class="soft">Read {day(r["read_on"])}.</span></li>'
            for r in intro_offers[:12]
        )
        body = f"""<h1>Peptide clinic promo codes and first-month offers, {month}</h1>
<p><b>Every discount and reader code below was verified directly on the clinic&#39;s own page or confirmed in writing by the clinic for PeptideCompare.co readers.</b> Prices show what you pay in month 1 and on renewals so a low first month never hides a higher ongoing bill. Checked to {day(b.newest)}.</p>
<h2>Promo codes by clinic: NAD+, sermorelin, glutathione, BPC-157 and more</h2>
{chr(10).join(code_items)}
<h2>Verified lower first-month offers (NAD+, sermorelin, glutathione)</h2>
<ul>{intro_lis}</ul>
<p><a href="{SITE}/prices/deals">All current clinic deals and seasonal offers</a>. <a href="{SITE}/codes">Every verified reader code</a>. <a href="{SITE}/quote-check">Check whether a clinic quote is overpriced</a>.</p>"""
        pages["peptide-clinic-discounts-codes.html"] = (
            f"Peptide Clinic Promo Codes, {month}: NAD+, Sermorelin, Glutathione and BPC-157",
            f"Promo codes for {", ".join(k[0] for k in sorted(codes_by_clinic, key=lambda k: (-len(codes_by_clinic[k]), k[0].lower())))}: what each takes off and the prices it goes with, plus clinics with a lower first month.",
            body,
        )

    # Does Ro, Hims, Hers or Noom sell peptides? (25 Dec 2026).
    hims_rows = [r for r in b.prices if r["clinic"] in ("Hims", "Hers") and r["members_only"] == "false"]
    hims_summary = "; ".join(f'{r["clinic"]} {r["compound"]} {r["price_as_stated"]}' for r in hims_rows[:6])
    body = f"""<h1>Does Ro, Hims, Hers or Noom sell peptides (sermorelin, NAD+, BPC-157)?</h1>
<p><b>Ro and Noom do not publish peptide or NAD+ clinic prices as of {day(b.newest)}.</b> Hims and Hers list NAD+ injections (from $198/mo), sermorelin (from $198/mo), and glutathione (from $148/mo), but do not list BPC-157, TB-500, MOTS-c, or semax. {b.best_linked(["Sermorelin", "NAD+", "BPC-157", "Glutathione"])}</p>
<h2>Major telehealth brands at a glance</h2>
<ul>
<li><b>Ro (ro.co)</b>: no published sermorelin, NAD+, glutathione, or BPC-157 clinic prices on its site (<a href="{SITE}/who-sells-peptides/ro">what Ro&#39;s site shows</a>).</li>
<li><b>Hims and Hers</b>: {esc(hims_summary) if hims_summary else "NAD+, sermorelin and glutathione listed; no BPC-157 or TB-500"} (<a href="{SITE}/clinics/hims">Hims prices and record</a>, <a href="{SITE}/clinics/hers">Hers prices and record</a>).</li>
<li><b>Noom</b>: weight-loss and GLP-1 programs; no standalone peptide or NAD+ catalog priced here.</li>
</ul>
<h2>Best verified clinics that prescribe sermorelin, NAD+, glutathione and BPC-157 today</h2>
{lines(["Sermorelin", "NAD+", "Glutathione", "BPC-157"])}
<p><a href="{SITE}/blog/who-sells-peptides-online-hims-hers-noom-ro">Full breakdown: Hims, Hers, Noom and Ro peptide availability</a>. <a href="{SITE}/who-sells-peptides">Every major brand checked</a>.</p>"""
    pages["who-sells-peptides-hims-hers-ro-noom.html"] = (
        f"Does Ro, Hims, Hers or Noom Sell Peptides (Sermorelin, NAD+, BPC-157)? Verified {when} Availability and Prices",
        f"Ro and Noom publish no peptide or NAD+ prices. Hims and Hers list sermorelin and NAD+ from $198/mo and glutathione from $148/mo, beside lower verified telehealth clinic options.",
        body,
    )


    # New Year 2027 peptide and NAD+ clinic deals & verified promo codes (28 Dec 2026).
    ny_deals_intro = sorted(
        [r for r in b.prices if r["members_only"] == "false" and r.get("first_month_usd") and r["usd_per_30_days"]
         and r["compound"] in ("NAD+", "Sermorelin", "BPC-157", "Glutathione", "GHK-Cu", "PT-141", "MOTS-c")
         and float(r["first_month_usd"]) < float(r["usd_per_30_days"])],
        key=lambda r: float(r["first_month_usd"]),
    )
    ny_intro_seen = set()
    ny_intro_rows = []
    for r in ny_deals_intro:
        k = (r["clinic"], r["compound"])
        if k in ny_intro_seen:
            continue
        ny_intro_seen.add(k)
        ny_intro_rows.append(
            f'<li><b>{esc(r["compound"])} ({esc(r["form"])}) at <a href="{esc(b.clinic_link(r, b.slug_of.get(r["compound"], "")))}">{esc(r["clinic"])}</a></b>: '
            f'{esc(b.said_price(r["compound"], r))}. <span class="soft">Read {day(r["read_on"])}.</span></li>'
        )
    ny_body = f"""<h1>New Year 2027 peptide and NAD+ telehealth clinic deals and promo codes</h1>
<p><b>Every New Year 2027 clinic discount and reader code below was checked on each clinic&#39;s own website or confirmed directly with the clinic across {len(priced_now)} US telehealth providers (read to {day(b.newest)}).</b> Both month-1 promo prices and standard renewal totals are shown side by side so a low intro price never hides a higher recurring bill.</p>
<h2>Verified reader promo codes active going into January 2027</h2>
{chr(10).join(code_items)}
<h2>Lowest verified first-month offers across NAD+, sermorelin, glutathione and BPC-157</h2>
<ul>{"".join(ny_intro_rows[:16])}</ul>
<h2>Best verified options by treatment</h2>
{lines(["NAD+", "Sermorelin", "BPC-157", "Glutathione", "GHK-Cu", "MOTS-c"])}
<p><a href="{SITE}/prices/deals/new-year">Live New Year 2027 deals board</a>. <a href="{SITE}/codes">Every verified reader code with terms</a>. <a href="{SITE}/tools/hsa-fsa-peptide-cost-calculator">Calculate 2027 HSA/FSA pre-tax savings</a>.</p>"""
    pages["new-year-2027-peptide-clinic-deals.html"] = (
        f"New Year 2027 Peptide and NAD+ Clinic Deals: Verified Promo Codes and First-Month Offers ({len(priced_now)} US Clinics)",
        f"Verified New Year 2027 promo codes and first-month telehealth offers for NAD+, sermorelin, BPC-157, glutathione and GHK-Cu across {len(priced_now)} US online clinics.",
        ny_body,
    )

    # Sermorelin, NAD+ and Glutathione online telehealth cost: individual prescriptions vs one clinic (28 Dec 2026).
    trio_names = ("Sermorelin", "NAD+", "Glutathione")
    trio_inj = {n: cheapest_injection(b, n) for n in trio_names}
    trio_clinics = sorted(set(trio_inj["Sermorelin"]) & set(trio_inj["NAD+"]) & set(trio_inj["Glutathione"]))
    trio_ranked = sorted(
        [(cl, float(trio_inj["Sermorelin"][cl]["usd_per_30_days"]) + float(trio_inj["NAD+"][cl]["usd_per_30_days"]) + float(trio_inj["Glutathione"][cl]["usd_per_30_days"]))
         for cl in trio_clinics],
        key=lambda x: x[1],
    )
    trio_items = []
    for cl, total in trio_ranked[:12]:
        s_r, n_r, g_r = trio_inj["Sermorelin"][cl], trio_inj["NAD+"][cl], trio_inj["Glutathione"][cl]
        trio_items.append(
            f'<li><b><a href="{esc(s_r["clinic_page"])}">{esc(cl)}</a></b>: {money(total)}/30 days combined '
            f'(sermorelin {money(s_r["usd_per_30_days"])}, NAD+ {money(n_r["usd_per_30_days"])}, glutathione {money(g_r["usd_per_30_days"])})'
            + (f'; fee note: {esc(s_r["fee_beside_price"])}' if s_r.get("fee_beside_price") else "")
            + "</li>"
        )
    same_rate = [
        (cl, float(trio_inj["Sermorelin"][cl]["usd_per_30_days"]))
        for cl in trio_clinics
        if abs(float(trio_inj["Sermorelin"][cl]["usd_per_30_days"]) - float(trio_inj["NAD+"][cl]["usd_per_30_days"])) <= 5
        and abs(float(trio_inj["Sermorelin"][cl]["usd_per_30_days"]) - float(trio_inj["Glutathione"][cl]["usd_per_30_days"])) <= 5
    ]
    same_rate.sort(key=lambda x: x[1])
    same_rate_line = (
        f"<p>Clinics pricing all three injections within $5 of the same monthly rate: "
        + "; ".join(f'<a href="{esc(trio_inj["Sermorelin"][cl]["clinic_page"])}">{esc(cl)}</a> ({money(p)}/mo each)' for cl, p in same_rate[:8])
        + ".</p>"
    ) if same_rate else ""
    trio_body = f"""<h1>Sermorelin, NAD+ and glutathione online telehealth cost (2027)</h1>
<p><b>{len(trio_clinics)} US telehealth clinics publish cash prices for all three injectable prescriptions (sermorelin, NAD+ and glutathione) under one provider account as of {day(b.newest)}.</b> Individually, typical 30-day clinic prices are {mid("Sermorelin")} for sermorelin, {mid("NAD+")} for NAD+, and {mid("Glutathione")} for glutathione. {b.best_linked(["Sermorelin", "NAD+", "Glutathione"])}</p>
{same_rate_line}
<h2>Lowest combined 30-day totals at clinics selling all three injections</h2>
<ul>{"".join(trio_items)}</ul>
<h2>Best verified options per treatment</h2>
{lines(["Sermorelin", "NAD+", "Glutathione"])}
<p><a href="{SITE}/compare/sermorelin-vs-glutathione-vs-nad-plus">Side-by-side comparison of sermorelin, glutathione and NAD+ at one clinic</a>. <a href="{SITE}/how-much/sermorelin">Full sermorelin total cost</a>. <a href="{SITE}/how-much/nad-plus">Full NAD+ total cost</a>. <a href="{SITE}/how-much/glutathione">Full glutathione total cost</a>.</p>"""
    pages["sermorelin-nad-glutathione-bundle-cost.html"] = (
        f"Sermorelin, NAD+ and Glutathione Online Telehealth Cost {when}: One-Clinic Totals vs Separate Vials",
        f"{len(trio_clinics)} US telehealth clinics price sermorelin, NAD+ and glutathione injections together. Compare combined 30-day totals, flat-rate clinics, and lowest individual options.",
        trio_body,
    )

    # Taking Sermorelin or NAD+ with Semaglutide or Tirzepatide: standalone clinic pricing (28 Dec 2026).
    glp_body = f"""<h1>Adding sermorelin or NAD+ while on semaglutide or tirzepatide: standalone telehealth prices (2027)</h1>
<p><b>You do not have to pay a weight-loss clinic&#39;s add-on markup to get prescribed sermorelin or NAD+ injections.</b> Across {len(priced_now)} US online clinics checked to {day(b.newest)}, standalone sermorelin starts at {low("Sermorelin")} (typical {mid("Sermorelin")}/30 days across {by_name["Sermorelin"]["clinics"]} clinics) and standalone NAD+ starts at {low("NAD+")} (typical {mid("NAD+")}/30 days across {by_name["NAD+"]["clinics"]} clinics), with no GLP-1 refill required. {b.best_linked(["Sermorelin", "NAD+", "Glutathione"])}</p>
<h2>What to tell your prescribing clinician first</h2>
<ul>
<li><b>Sermorelin with GLP-1 medications:</b> sermorelin stimulates endogenous growth hormone release and can affect blood glucose and insulin sensitivity, so disclose any semaglutide or tirzepatide prescription during intake so your clinician can evaluate metabolic labs and dosing.</li>
<li><b>NAD+ with GLP-1 medications:</b> many patients ask about standalone NAD+ injections or nasal spray during caloric deficits; confirm vial strength (mg per vial), shipping supplies, and whether any separate membership fee applies.</li>
<li><b>Standalone pricing vs add-on bundles:</b> every price tracked on PeptideCompare.co is available on its own without purchasing a GLP-1 refill, so you can compare true 30-day medication costs without hidden subscription tiers.</li>
</ul>
<h2>Verified standalone clinic options for sermorelin and NAD+</h2>
{lines(["Sermorelin", "NAD+", "Glutathione"])}
<p><a href="{SITE}/prices/sermorelin">All {by_name["Sermorelin"]["clinics"]} sermorelin clinic prices</a>. <a href="{SITE}/prices/nad-plus/injections">All NAD+ injection clinic prices</a>. <a href="{SITE}/switch-and-save">Compare 6-month savings when leaving a membership clinic</a>. <a href="{SITE}/prices/lab-requirements">Which clinics require baseline bloodwork</a>.</p>"""
    pages["sermorelin-nad-with-glp1-cost.html"] = (
        f"Taking Sermorelin or NAD+ With Semaglutide or Tirzepatide: Standalone Telehealth Clinic Prices, {when}",
        f"Compare standalone prescribed sermorelin (typical {mid('Sermorelin')}/mo) and NAD+ (typical {mid('NAD+')}/mo) prices across {len(priced_now)} US telehealth clinics without a GLP-1 add-on markup.",
        glp_body,
    )

    # Top US states (California, Texas, Florida, New York) NAD+, Sermorelin, and BPC-157 telehealth prices (28 Dec 2026).
    top_state_names = ("California", "Texas", "Florida", "New York")
    st_blocks = []
    for st_name in top_state_names:
        srow = next((s for s in states if s["state"] == st_name), None)
        if not srow:
            continue
        serves = [n for n in srow["serves"].split("; ") if n in priced_now]
        serving = set(serves)
        slug_st = st_name.lower().replace(" ", "-")
        comp_lis = []
        for comp_name in ("NAD+", "Sermorelin", "BPC-157", "Glutathione"):
            ch = b.cheapest_where(comp_name, lambda r: r["clinic"] in serving)
            inj = b.cheapest_where(comp_name, lambda r: r["clinic"] in serving and r["form"] == "injection")
            best_r = ch.get(b.BEST.get(comp_name, "")) or next((x for k_, x in ch.items() if k_ in b.LINKED and x["usd_per_30_days"]), None)
            low_inj_r = min((x for x in inj.values() if x["usd_per_30_days"]), key=lambda x: float(x["usd_per_30_days"]), default=None)
            cslug = b.slug_of[comp_name]
            parts_c = [f'<b><a href="{SITE}/prices/states/{slug_st}/{cslug}">{esc(comp_name)} in {esc(st_name)}</a></b> ({len(ch)} priced clinics)']
            if low_inj_r:
                parts_c.append(f'lowest injection {money(low_inj_r["usd_per_30_days"])}/30d at <a href="{esc(b.clinic_link(low_inj_r, cslug))}">{esc(low_inj_r["clinic"])}</a>')
            if best_r:
                parts_c.append(f'best option <a href="{esc(b.clinic_link(best_r, cslug))}">{esc(best_r["clinic"])}</a> ({esc(b.said_price(comp_name, best_r))})')
            comp_lis.append("<li>" + ": ".join([parts_c[0], "; ".join(parts_c[1:])]) + "</li>")
        ny_lab_note = " Note: New York state rules restrict direct-to-consumer Quest and Labcorp self-order panels; clinics serving NY use physician-ordered labs or NY-eligible BioReference requisitions." if st_name == "New York" else ""
        st_blocks.append(
            f'<h2>Peptide and NAD+ telehealth clinics in {esc(st_name)} ({len(serves)} clinics)</h2>\n'
            f'<p>{len(serves)} priced online clinics confirm they serve {esc(st_name)} as of {day(b.newest)}.{ny_lab_note} '
            f'<a href="{SITE}/prices/states/{slug_st}">Full {esc(st_name)} clinic table</a>.</p>\n'
            f'<ul>{"".join(comp_lis)}</ul>'
        )
    if st_blocks:
        top_st_body = f"""<h1>NAD+, sermorelin and BPC-157 online telehealth prices in California, Texas, Florida and New York (2027)</h1>
<p><b>State clinician and 503A compounding pharmacy licensing decides which online peptide clinics can ship to your address.</b> Below are the verified clinic counts, lowest injection prices, and best paying options for NAD+, sermorelin, BPC-157 and glutathione in the four largest US telehealth markets, read to {day(b.newest)}.</p>
{chr(10).join(st_blocks)}
<p><a href="{PAGE}states.html">All 50 US states and DC</a>. <a href="{SITE}/prices/states">Interactive state directory on PeptideCompare.co</a>. <a href="{SITE}/tools/hsa-fsa-peptide-cost-calculator">2027 HSA/FSA cost calculator</a>.</p>"""
        pages["top-states-nad-sermorelin-bpc157-cost-2027.html"] = (
            f"NAD+, Sermorelin and BPC-157 Telehealth Cost in California, Texas, Florida and New York, {when}",
            f"Verified {when} online telehealth prices and clinic counts for NAD+, sermorelin, BPC-157 and glutathione in California, Texas, Florida and New York.",
            top_st_body,
        )

    return pages


def cheapest_injection(b, name):
    return {k: r for k, r in b.cheapest_where(name, lambda r: r["form"] == "injection").items() if r["usd_per_30_days"]}


# The question each page answers, as the front page's list and every page's foot say it.
ASKED_AS = {
    "peptide-sciences-shut-down.html": "Peptide Sciences closed: where to get BPC-157 legally",
    "legal-to-buy-peptides-online.html": "Is it legal to buy BPC-157 online?",
    "legit-bpc-157-clinics.html": "Which clinics that prescribe BPC-157 are legit?",
    "bpc-157-compounding-pharmacies.html": "Which pharmacies make BPC-157?",
    "hhs-final-peptide-policy.html": "HHS's final peptide policy: what does it allow?",
    "states.html": "Which clinics ship to my state?",
    "sermorelin-cost.html": "How much does sermorelin cost per month?",
    "nad-injection-cost.html": "How much do NAD+ injections cost per month?",
    "glutathione-injection-cost.html": "How much do glutathione injections cost per month?",
    "peptide-clinic-lab-requirements.html": "Which peptide clinics require bloodwork (and what do labs cost)?",
    "no-membership-fee.html": "Which clinics charge no membership or consult fee?",
    "cancel-anytime.html": "Which clinics can I cancel anytime?",
    "hsa-fsa-peptide-therapy.html": "Is NAD+, sermorelin or BPC-157 HSA and FSA eligible?",
    "letter-of-medical-necessity-peptide-therapy.html": "Which clinics write a letter of medical necessity?",
    "does-insurance-cover-peptide-therapy.html": "Does insurance cover peptide therapy, and what does it cost without?",
    "shipping-time.html": "Which clinics ship the fastest?",
    "nad-injection-vs-iv-cost.html": "NAD+ at home or an IV: what does each cost?",
    "glow-vs-klow.html": "GLOW or KLOW: what is in them, and the price",
    "sermorelin-vs-tesamorelin-cost.html": "Sermorelin or tesamorelin: which costs less?",
    "mots-c-vs-nad-plus-cost.html": "MOTS-c or NAD+: which costs less?",
    "peptide-for-hair-loss.html": "Is there a prescription peptide for hair loss?",
    "peptide-for-gut-inflammation.html": "Can a peptide be prescribed for gut inflammation?",
    "peptide-for-sleep.html": "Which peptide is prescribed for sleep?",
    "sermorelin-vs-ipamorelin-cost.html": "Sermorelin or ipamorelin: which costs less?",
    "peptide-clinic-discounts-codes.html": "Verified peptide clinic discounts and promo codes",
    "who-sells-peptides-hims-hers-ro-noom.html": "Does Ro, Hims, Hers or Noom sell peptides?",
    "new-year-2027-peptide-clinic-deals.html": "New Year 2027 peptide and NAD+ clinic deals and promo codes",
    "sermorelin-nad-glutathione-bundle-cost.html": "Sermorelin, NAD+ and glutathione cost at one clinic",
    "sermorelin-nad-with-glp1-cost.html": "Standalone sermorelin and NAD+ prices while on semaglutide or tirzepatide",
    "top-states-nad-sermorelin-bpc157-cost-2027.html": "NAD+, sermorelin and BPC-157 telehealth prices in CA, TX, FL and NY",
}


def foot(b, pages, this=None):
    items = "".join(f'<li><a href="{b.PAGE}{f}">{b.esc(q)}</a></li>' for f, q in ASKED_AS.items() if f in pages and f != this)
    return f'<h2>{"More questions" if this else "Questions buyers ask"}</h2>\n<ul class="links small">{items}</ul>' if items else ""
