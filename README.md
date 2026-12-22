# US Prescribed Peptide, NAD+ & Baseline Bloodwork Cash Prices (2027 Open Dataset)

Open, daily-verified cash-price dataset of **426+ US prescribing telehealth clinics** and **12 direct self-ordered blood tests**, compiled verbatim from each clinic's own live pricing page by **[PeptideCompare.co](https://peptidecompare.co/prices/2027?utm_source=github&utm_medium=readme&utm_campaign=jan2027-benchmark)**. Unregulated "research use only" websites are excluded.

> **Medical & Regulatory Notice:** Prescription required. A licensed provider decides if treatment is right for you. Compounded medications are not FDA-approved.

## Quick Links

- **[Read the prices as a web page](https://founden-bot.github.io/us-peptide-prices/)**: the lowest and the middle price per 30 days for every treatment, by form, with where each one stands at the FDA, **[which peptides a US pharmacy may compound](https://founden-bot.github.io/us-peptide-prices/fda.html)**, one by one in the FDA's own words, and **[every clinic A to Z](https://founden-bot.github.io/us-peptide-prices/clinics.html)**. Rebuilt from the files here every Monday.
- **[January 2027 Buyer Price Benchmark & Promo Codes Guide](./2027-january-buyer-guide.md)** — full side-by-side table of verified clinic rates, active reader codes, Wolverine/GLOW/KLOW stacks, and $37 baseline IGF-1 lab draws.
- **[New Year 2027 Clinic Offers & Codes](https://peptidecompare.co/prices/deals/new-year?utm_source=github&utm_medium=readme&utm_campaign=new-year-2027)** · **[Live 2027 Price Index](https://peptidecompare.co/prices/2027?utm_source=github&utm_medium=readme&utm_campaign=jan2027-benchmark)** · **[Verified Promo Codes](https://peptidecompare.co/codes?utm_source=github&utm_medium=readme&utm_campaign=jan2027-benchmark)** · **[Direct Baseline Lab Prices](https://peptidecompare.co/lab-tests?utm_source=github&utm_medium=readme&utm_campaign=jan2027-benchmark)** · **[HSA / FSA Guide](https://peptidecompare.co/prices/insurance-and-hsa?utm_source=github&utm_medium=readme&utm_campaign=jan2027-benchmark)**
- **[Free Zero-Script Price Box Embed for Writers & Calculators](https://peptidecompare.co/price-box?utm_source=github&utm_medium=readme&utm_campaign=jan2027-benchmark)**

## December 18, 2026 / January 2027 Cash Price Snapshot

| Compound | Lowest Listed / 30d | Market Median / 30d | Clinics Tracked | Live Comparison |
|---|---:|---:|---:|---|
| **NAD+** | $23.14 (featured from $89.00) | $166 | 426 | [Compare NAD+ prices](https://peptidecompare.co/prices/nad-plus?utm_source=github&utm_medium=readme&utm_campaign=jan2027-benchmark) |
| **Sermorelin** | $69.00 | $179 | 373 | [Compare Sermorelin prices](https://peptidecompare.co/prices/sermorelin?utm_source=github&utm_medium=readme&utm_campaign=jan2027-benchmark) |
| **Glutathione** | $36.33 (featured from $57.32) | $129 | 258 | [Compare Glutathione prices](https://peptidecompare.co/prices/glutathione?utm_source=github&utm_medium=readme&utm_campaign=jan2027-benchmark) |
| **BPC-157** | $106.61 (featured from $129.00) | $181 | 98 | [Compare BPC-157 prices](https://peptidecompare.co/prices/bpc-157?utm_source=github&utm_medium=readme&utm_campaign=jan2027-benchmark) |
| **Wolverine Stack (BPC-157 + TB-500)** | $170.99 (3-mo) / $179.00 (monthly) | — | 20+ | [Compare Wolverine Stack](https://peptidecompare.co/prices/wolverine-stack?utm_source=github&utm_medium=readme&utm_campaign=jan2027-benchmark) |
| **GHK-Cu** | $55.00 (featured from $95.36) | $160 | 98 | [Compare GHK-Cu prices](https://peptidecompare.co/prices/ghk-cu?utm_source=github&utm_medium=readme&utm_campaign=jan2027-benchmark) |
| **MOTS-c** | $106.61 (featured from $137.00) | $199 | 84 | [Compare MOTS-c prices](https://peptidecompare.co/prices/mots-c?utm_source=github&utm_medium=readme&utm_campaign=jan2027-benchmark) |
| **Tesamorelin** | $123.21 (featured from $160.18) | $232 | 39 | [Compare Tesamorelin prices](https://peptidecompare.co/prices/tesamorelin?utm_source=github&utm_medium=readme&utm_campaign=jan2027-benchmark) |
| **IGF-1 Baseline Blood Test** | **$37** (Labcorp) / **$42** (NY & NJ BioReference) | $72 | 6+ lab services | [Compare IGF-1 lab prices](https://peptidecompare.co/lab-tests/igf-1?utm_source=github&utm_medium=readme&utm_campaign=jan2027-benchmark) |

## Files in This Repository

- `compounds.csv` — compound-level lowest, median, best featured clinic, and active verified codes across US prescribing telehealth clinics
- `prices.csv` — full clinic-by-clinic normalized 30-day cash pricing table
- `fda-status.csv` — FDA approval and 503A compounding category record with source URLs
- `datasets/2027/bloodwork-prices-2027.csv` — 12 self-ordered US baseline blood tests (including CalaDX 48-state Labcorp/BioReference and Everlywell and myLAB Box at-home kits in 49 states, excluding NY)
- `2027-january-buyer-guide.md` — structured January 2027 buyer comparison and active verified clinic/lab reader codes

## Live Public REST API & Remote MCP Server (No Auth Required)

Connect Claude Desktop, Cursor, Windsurf, or any MCP-compatible AI assistant to query live US peptide, NAD+, stack, and baseline bloodwork prices across 13 tools (`find_peptide_prices`, `find_lab_test_prices`, `find_peptide_deals`, `compare_clinics`, `check_fda_standing`, and more):

```json
{
  "mcpServers": {
    "peptidecompare": {
      "url": "https://peptidecompare.co/mcp"
    }
  }
}
```

- Official MCP Registry: `co.peptidecompare/peptide-prices` (`v1.2.0`)
- OpenAPI 3.1 spec: `https://peptidecompare.co/openapi.json`
- Live CSV endpoints: `https://peptidecompare.co/data/peptide-prices.csv` · `https://peptidecompare.co/data/lab-test-prices.csv`
- `llms.txt`: `https://peptidecompare.co/llms.txt`

## License & Disclosure

Dataset released under **CC-BY-4.0** with attribution to [PeptideCompare.co](https://peptidecompare.co).

*Some of the links are from our partners. We might earn a commission if you click one.*
