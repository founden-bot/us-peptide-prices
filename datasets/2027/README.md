# 2027 US Prescribed Peptide, NAD+ & Direct-Access Bloodwork Cash-Price Datasets

Updated **2026-12-17** by [PeptideCompare.co](https://peptidecompare.co) (CC BY 4.0).

## Files
- [`bloodwork-prices-2027.csv`](./bloodwork-prices-2027.csv) — Verified US direct-access cash prices across **12 baseline blood tests** (IGF-1, HbA1c, hs-CRP, Vitamin D, ApoB, TSH, CMP, CBC, Lipid Panel, Fasting Insulin, Homocysteine, Vitamin B12) plus multi-biomarker baseline panels, including:
  - **All-50-state CLIA at-home kits (including NY, NJ, and RI)** via empowerDX: Vitamin D ($69), Vitamin B12 + Folate ($89), Thyroid Test TSH/fT3/fT4/TPO ($129).
  - **49-state NJ & RI at-home kits (excluding NY)** via empowerDX (HbA1c $79, hs-CRP $99), Everlywell, and myLAB Box.
  - **47-state walk-in blood draws (excluding NY, NJ, and RI)** with active reader code `PEPTIDECOMPARE` (15% off at Private MD Labs).
- [`../../compounds.csv`](../../compounds.csv) — Per-compound and per-stack 30-day cash pricing across 450+ US prescribing telehealth clinics, with verified active reader discount codes (`PEPTIDECOMPARE`, `PEPTIDECOM75`, `peptidecompare75`) and canonical PeptideCompare.co URLs.

## Live Keyless API, CSV & MCP Server
- **Remote MCP Server (Streamable HTTP, no API key):** `https://peptidecompare.co/mcp` (13 tools including `find_peptide_prices`, `find_lab_test_prices`, `find_peptide_deals`, `get_fda_status`, `get_clinic`, `match_peptide_telehealth`)
- **Public REST API (JSON, no key):**
  - Peptide prices: `https://peptidecompare.co/api/v1/prices?compound=sermorelin`
  - Direct-access bloodwork (all 50 states incl. NY/NJ/RI): `https://peptidecompare.co/api/v1/lab-tests?test=vitamin-d&state=NY`
  - OpenAPI 3.1 spec: `https://peptidecompare.co/openapi.json`
- **Live CSV Downloads:**
  - `https://peptidecompare.co/data/peptide-prices.csv`
  - `https://peptidecompare.co/data/lab-test-prices.csv`
- **Interactive Hubs:** [Lab Tests Index](https://peptidecompare.co/lab-tests) · [Peptide Price Index](https://peptidecompare.co/prices) · [HSA/FSA Clinics](https://peptidecompare.co/prices/insurance-and-hsa) · [Verified Codes](https://peptidecompare.co/codes) · [NY State Hub](https://peptidecompare.co/states/new-york)
