# US prescription peptide and NAD+ prices by online clinic (snapshot 2026-12-08)

What 455 US online clinics state they charge for 25 prescribed peptides and NAD+ (BPC-157, sermorelin, NAD+, GHK-Cu, CJC-1295 / ipamorelin, tesamorelin, semax, MOTS-c and others) and 5 peptide stacks, 2347 prices in all, each read from the clinic's own page between 2026-11-14 and 2026-12-08, with what it comes to per 30 days. Plus each compound's FDA standing (approval, 503A compounding category, HHS's October 2026 policy), quoted from FDA pages.

Compiled by [PeptideCompare.co](https://peptidecompare.co), which reads the clinics again on a schedule. This file is a snapshot, refreshed weekly: the live figures are on the [price pages](https://peptidecompare.co/prices), in the [JSON API](https://peptidecompare.co/developers) and in the MCP server at https://peptidecompare.co/mcp. A dated version to cite is archived on Zenodo, DOI [10.5281/zenodo.24281286](https://doi.org/10.5281/zenodo.24281286), with a report on it: "What US online clinics charge for prescribed peptide and NAD+ therapies: a snapshot of 461 clinics, November 2026", DOI [10.5281/zenodo.24367452](https://doi.org/10.5281/zenodo.24367452) (each compound's lowest, quartiles and median price per 30 days, and Hims & Hers' Peptides+ against the market).

## Files

- `prices.csv`: one row per current price. `price_as_stated` is the clinic's own words; `usd_per_30_days` is that price brought to 30 days by the supply the clinic states (`how_compared` says how, including when a monthly price with no stated supply is counted as four weeks); `clinic_page` and `price_page` are the pages on PeptideCompare.co that show the clinic's words, its fees and a link to the clinic. `first_month_as_stated` is the clinic's own first-month or first-order price for the product when its page states one, `how_billed_as_stated` how the price bills (monthly, a longer plan paid upfront, one time) `fees_as_stated` the fee its page charges beside the price or its words that there is none, and `renewal_words_as_stated` the clinic's own words on renewing or cancelling; each is empty when the page says nothing, which is not the same as no charge.
- `compounds.csv`: per compound or stack, the lowest price per 30 days, the typical one (the middle of each clinic's lowest) and how many clinics price it.
- `fda-status.csv`: per compound, FDA-approved products, its 503A standing in a few words and in the FDA's words, with the FDA page and the day it was read.

## How the prices were collected

Each price is copied from a US clinic's public page that sells the product after a clinician's review, filled by a licensed pharmacy. Products sold "for research use only", GLP-1 drugs, hormones and blends with another drug are left out. A first-month price or a members-only rate is marked and is not the listed price when a regular price exists. The method in full: https://peptidecompare.co/methodology.

## The same figures, cut the way buyers ask

- Cheapest US clinics without insurance (by compound): [sermorelin](https://peptidecompare.co/cheapest/sermorelin), [NAD+](https://peptidecompare.co/cheapest/nad-plus), [BPC-157](https://peptidecompare.co/cheapest/bpc-157), [glutathione](https://peptidecompare.co/cheapest/glutathione), [GHK-Cu](https://peptidecompare.co/cheapest/ghk-cu), [Wolverine stack](https://peptidecompare.co/cheapest/wolverine-stack)
- 1, 3, 6 and 12-month protocol totals: [sermorelin](https://peptidecompare.co/cost/sermorelin), [NAD+](https://peptidecompare.co/cost/nad-plus), [BPC-157](https://peptidecompare.co/cost/bpc-157), [tesamorelin](https://peptidecompare.co/cost/tesamorelin)
- Every peptide under $100 a month: [https://peptidecompare.co/prices/under-100](https://peptidecompare.co/prices/under-100) · Billed month to month: [https://peptidecompare.co/prices/month-to-month](https://peptidecompare.co/prices/month-to-month)
- Third-party peptide COA testing lab costs vs prescribed clinics: [https://peptidecompare.co/lab-tests/peptide-coa](https://peptidecompare.co/lab-tests/peptide-coa)
- By US state, the clinics whose own pages say they serve it: [https://peptidecompare.co/prices/states](https://peptidecompare.co/prices/states)
- By vial amount, such as a 1,000 mg NAD+ vial: [https://peptidecompare.co/prices/nad-plus/1000mg](https://peptidecompare.co/prices/nad-plus/1000mg)
- With no membership fee on top: [https://peptidecompare.co/prices/no-membership-fee](https://peptidecompare.co/prices/no-membership-fee)
- Current promo codes and sales: [https://peptidecompare.co/prices/deals](https://peptidecompare.co/prices/deals)
- Each compound's FDA standing, research and recalls: [https://peptidecompare.co/compounds](https://peptidecompare.co/compounds)

## License and credit

CC BY 4.0. Credit "PeptideCompare.co (https://peptidecompare.co)" and link the page a figure comes from where you can. Prices change: check the live page before relying on one. Nothing here is medical advice; these are prescription treatments a clinician decides on.
