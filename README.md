---
license: cc-by-4.0
language:
- en
pretty_name: US prescription peptide and NAD+ prices by online clinic
size_categories:
- 1K<n<10K
tags:
- healthcare
- prices
- peptides
- telehealth
- nad
- fda
- tabular
configs:
- config_name: prices
  data_files: prices.csv
  default: true
- config_name: compounds
  data_files: compounds.csv
- config_name: fda_status
  data_files: fda-status.csv
---

# US prescription peptide and NAD+ prices by online clinic (snapshot 2026-12-09)
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-founden-bot-us-peptide-prices-f3255d6a/badge.svg)](https://www.tensorblock.co/mcp/servers/github-founden-bot-us-peptide-prices-f3255d6a)


What 455 US online clinics state they charge for 25 prescribed peptides and NAD+ (BPC-157, sermorelin, NAD+, GHK-Cu, CJC-1295 / ipamorelin, tesamorelin, semax, MOTS-c and others) and 5 peptide stacks, 2347 prices in all, each read from the clinic's own page between 2026-11-14 and 2026-12-08, with what it comes to per 30 days. Plus each compound's FDA standing (approval, 503A compounding category, HHS's October 2026 policy), quoted from FDA pages.

Compiled by [PeptideCompare.co](https://peptidecompare.co), which reads the clinics again on a schedule. This file is a snapshot, refreshed weekly: the live figures are on the [2027 Price Index](https://peptidecompare.co/prices/2027), the [12-Month Protocol Cost & State Matcher](https://peptidecompare.co/matcher), the [Peptide Goal Guides](https://peptidecompare.co/goals), the [JSON API](https://peptidecompare.co/developers), the [AI Assistant Guide](https://peptidecompare.co/assistants), and the public no-auth MCP server at `https://peptidecompare.co/mcp`. A dated version to cite is archived on Zenodo, DOI [10.5281/zenodo.24281286](https://doi.org/10.5281/zenodo.24281286), with a report on it: "What US online clinics charge for prescribed peptide and NAD+ therapies: a snapshot of 461 clinics, November 2026", DOI [10.5281/zenodo.24367452](https://doi.org/10.5281/zenodo.24367452) (each compound's lowest, quartiles and median price per 30 days, and Hims & Hers' Peptides+ against the market).

## Files

- `2027-benchmark.json`: machine-readable 2027 US prescription peptide & NAD+ clinic pricing benchmark (lowest, median, clinic counts, FDA standing, and direct URLs to `/matcher`, `/prices/2027`, `/goals`, `/assistants`, and `/mcp`).

- `prices.csv`: one row per current price. `price_as_stated` is the clinic's own words; `usd_per_30_days` is that price brought to 30 days by the supply the clinic states (`how_compared` says how, including when a monthly price with no stated supply is counted as four weeks); `clinic_page` and `price_page` are the pages on PeptideCompare.co that show the clinic's words, its fees and a link to the clinic. `first_month_as_stated` is the clinic's own first-month or first-order price for the product when its page states one, `how_billed_as_stated` how the price bills (monthly, a longer plan paid upfront, one time) `fees_as_stated` the fee its page charges beside the price or its words that there is none, and `renewal_words_as_stated` the clinic's own words on renewing or cancelling; each is empty when the page says nothing, which is not the same as no charge.
- `compounds.csv`: per compound or stack, the lowest price per 30 days, the typical one (the middle of each clinic's lowest) and how many clinics price it.
- `fda-status.csv`: per compound, FDA-approved products, its 503A standing in a few words and in the FDA's words, with the FDA page and the day it was read.

## How the prices were collected

Each price is copied from a US clinic's public page that sells the product after a clinician's review, filled by a licensed pharmacy. Products sold "for research use only", GLP-1 drugs, hormones and blends with another drug are left out. A first-month price or a members-only rate is marked and is not the listed price when a regular price exists. The method in full: https://peptidecompare.co/methodology.

## The same figures, cut the way buyers ask

- 2027 Prescription Peptide & NAD+ Price Index: [https://peptidecompare.co/prices/2027](https://peptidecompare.co/prices/2027)
- Interactive 12-Month Cost & US State Matcher: [https://peptidecompare.co/matcher](https://peptidecompare.co/matcher)
- Interactive Peptide Reconstitution, Dosage & Clinic Cost Calculator: [https://peptidecompare.co/calculator](https://peptidecompare.co/calculator)
- Connect ChatGPT, Claude & Perplexity via MCP (`https://peptidecompare.co/mcp`): [https://peptidecompare.co/assistants](https://peptidecompare.co/assistants)
- 2027 Peptide Buying Guides by Goal: [https://peptidecompare.co/goals](https://peptidecompare.co/goals) ([injury recovery](https://peptidecompare.co/goals/injury-recovery), [sleep & GH](https://peptidecompare.co/goals/growth-hormone-sleep), [NAD+ & longevity](https://peptidecompare.co/goals/cellular-energy-longevity), [skin & collagen](https://peptidecompare.co/goals/skin-collagen), [needle-free](https://peptidecompare.co/goals/needle-free-peptides), [HSA/FSA](https://peptidecompare.co/goals/hsa-fsa-peptides))
- Cheapest US clinics without insurance (by compound): [sermorelin](https://peptidecompare.co/cheapest/sermorelin), [NAD+](https://peptidecompare.co/cheapest/nad-plus), [BPC-157](https://peptidecompare.co/cheapest/bpc-157), [glutathione](https://peptidecompare.co/cheapest/glutathione), [GHK-Cu](https://peptidecompare.co/cheapest/ghk-cu), [tesamorelin](https://peptidecompare.co/cheapest/tesamorelin), [Wolverine stack](https://peptidecompare.co/cheapest/wolverine-stack)
- 1, 3, 6 and 12-month protocol totals: [sermorelin](https://peptidecompare.co/cost/sermorelin), [NAD+](https://peptidecompare.co/cost/nad-plus), [BPC-157](https://peptidecompare.co/cost/bpc-157), [tesamorelin](https://peptidecompare.co/cost/tesamorelin), [PT-141](https://peptidecompare.co/cost/pt-141)
- Every peptide under $100 a month: [https://peptidecompare.co/prices/under-100](https://peptidecompare.co/prices/under-100) · Billed month to month: [https://peptidecompare.co/prices/month-to-month](https://peptidecompare.co/prices/month-to-month)
- Third-party peptide COA testing lab costs vs prescribed clinics: [https://peptidecompare.co/lab-tests/peptide-coa](https://peptidecompare.co/lab-tests/peptide-coa)
- By US state, the clinics whose own pages say they serve it: [https://peptidecompare.co/prices/states](https://peptidecompare.co/prices/states)
- By vial amount, such as a 1,000 mg NAD+ vial: [https://peptidecompare.co/prices/nad-plus/1000mg](https://peptidecompare.co/prices/nad-plus/1000mg)
- With no membership fee on top: [https://peptidecompare.co/prices/no-membership-fee](https://peptidecompare.co/prices/no-membership-fee)
- Current promo codes and sales: [https://peptidecompare.co/prices/deals](https://peptidecompare.co/prices/deals)
- Each compound's FDA standing, research and recalls: [https://peptidecompare.co/compounds](https://peptidecompare.co/compounds)

## License and credit

CC BY 4.0. Credit "PeptideCompare.co (https://peptidecompare.co)" and link the page a figure comes from where you can. Prices change: check the live page before relying on one. Nothing here is medical advice; these are prescription treatments a clinician decides on.

## 2027 Interactive Calculators, Cost-Per-Mg Hubs & Remote MCP

- **Peptide Dosage & Monthly Cost-Per-Mg Calculator:** https://peptidecompare.co/tools/peptide-cost-calculator
- **13 High-Intent 2027 Comparison, Cost-Per-Mg ($/mg), UK/EU Access & COA Buyer Hubs:** https://peptidecompare.co/guides (includes BPC-157 vs TB-500, Sermorelin vs CJC-1295/Ipamorelin $/mg, NAD+ clinic pricing, GHK-Cu & GLOW stack, and no-membership-fee clinics)
- **Verified 2027 Peptide & NAD+ Clinic Promo Codes:** https://peptidecompare.co/codes
- **US State Telehealth Hubs:** https://peptidecompare.co/prices/states ([CA](https://peptidecompare.co/prices/states/california), [TX](https://peptidecompare.co/prices/states/texas), [FL](https://peptidecompare.co/prices/states/florida), [NY](https://peptidecompare.co/prices/states/new-york), [AZ](https://peptidecompare.co/prices/states/arizona), [CO](https://peptidecompare.co/prices/states/colorado))
- **Remote Streamable HTTP MCP Server (zero auth):** `https://peptidecompare.co/mcp` (alias `https://peptidecompare.co/api/mcp`) — includes `find_peptide_prices`, `calculate_peptide_cost`, `get_fda_status`, `get_clinic`, `find_peptide_deals`, `list_compounds`
- **Full LLM Index:** https://peptidecompare.co/llms-full.txt

## Permanent DOI Archives & Open-Data Mirrors (December 2026)

- **Zenodo (CC BY 4.0):** https://doi.org/10.5281/zenodo.25139094 (`https://zenodo.org/records/25139094`)
- **Figshare (CC BY 4.0):** https://doi.org/10.6084/m9.figshare.35306641.v1 (`https://figshare.com/articles/dataset/35306641`)
- **Hugging Face:** https://huggingface.co/datasets/peptidecompare/us-peptide-benchmark-2026
- **Kaggle:** https://www.kaggle.com/datasets/peptidecompare/us-peptide-clinic-price-benchmark-2026
- **Live Benchmark Study:** https://peptidecompare.co/blog/2026-us-prescribed-peptide-nad-price-benchmark-study
- **No-Auth JSON API & MCP Server:** https://peptidecompare.co/developers (`https://peptidecompare.co/mcp`)
## December 2026 / 2027 Additions

- **2027 Longevity & Peptide Baseline Bloodwork Cash-Price Benchmark** (12 tests, 70 verified US lab quotes across Private MD Labs, Walk-In Lab, Labcorp OnDemand, HealthLabs.com, Request A Test, Mito Health, Accesa Labs, and myLAB Box):
  - Live index: https://peptidecompare.co/lab-tests
  - CSV / JSON: [`datasets/2027/bloodwork-prices-2027.csv`](datasets/2027/bloodwork-prices-2027.csv) · [`datasets/2027/bloodwork-prices-2027.json`](datasets/2027/bloodwork-prices-2027.json)
  - Zenodo DOI: `10.5281/zenodo.25198652` (https://zenodo.org/records/25198652)
  - Hugging Face: https://huggingface.co/datasets/peptidecompare/us-longevity-bloodwork-prices-2027
- **2027 US Peptide & NAD+ Clinic Refill Cost, Plan Savings & Cancellation Terms** (27 major US clinics, 95 verified product term rows):
  - Live clinic comparisons & refill guides: https://peptidecompare.co/clinics/compare · https://peptidecompare.co/prices/2027
  - CSV / JSON: [`datasets/2027/clinic-refill-cancellation-2027.csv`](datasets/2027/clinic-refill-cancellation-2027.csv) · [`datasets/2027/clinic-refill-cancellation-2027.json`](datasets/2027/clinic-refill-cancellation-2027.json)
  - Zenodo DOI: `10.5281/zenodo.25198719` (https://zenodo.org/records/25198719)
  - Hugging Face: https://huggingface.co/datasets/peptidecompare/us-peptide-clinic-refill-cancellation-2027
