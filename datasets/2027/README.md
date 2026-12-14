---
license: cc-by-4.0
task_categories:
  - tabular-regression
tags:
  - healthcare
  - longevity
  - blood-tests
  - peptides
  - price-transparency
  - clinical-labs
---
# 2027 US Longevity & Peptide Baseline Bloodwork Cash-Price Benchmark (snapshot 2026-12-14)

Self-ordered cash prices for **12 baseline blood tests** checked around prescribed peptide and NAD+ protocols (**74 quotes**), each read from a US direct-access lab service's own page (Mito Health, Private MD Labs, Request A Test, Walk-In Lab, Accesa Labs, HealthLabs.com, Labcorp OnDemand, Everlywell, myLAB Box), with the fee per order each page states.

- **Live index:** https://peptidecompare.co/lab-tests
- **Prescribed peptide and NAD+ prices at US online clinics:** https://peptidecompare.co/prices
- **Public no-auth MCP server (Streamable HTTP):** https://peptidecompare.co/mcp
- **Methodology:** https://peptidecompare.co/methodology

## Cash price ranges, fee per order included

Ranges count only totals whose page states every fee. A price whose page says a lab or draw fee is added at checkout without stating it (`fee_added_but_amount_unstated` true, Mito Health) is listed but is not a total.

| Blood test | Lowest total | Median total | Highest total | Labs with a full total |
| --- | ---: | ---: | ---: | ---: |
| [IGF-1](https://peptidecompare.co/lab-tests/igf-1) | $35.63 | $81.00 | $139.00 | 7 |
| [HbA1c](https://peptidecompare.co/lab-tests/hba1c) | $29.00 | $41.00 | $74.00 | 7 + 1 without a stated fee |
| [hs-CRP](https://peptidecompare.co/lab-tests/hs-crp) | $23.32 | $60.50 | $79.00 | 6 |
| [Vitamin D](https://peptidecompare.co/lab-tests/vitamin-d) | $59.00 | $73.00 | $99.00 | 5 + 1 without a stated fee |
| [ApoB](https://peptidecompare.co/lab-tests/apob) | $26.34 | $65.00 | $96.00 | 7 |
| [TSH](https://peptidecompare.co/lab-tests/tsh) | $39.00 | $43.00 | $139.00 | 5 + 1 without a stated fee |
| [CMP](https://peptidecompare.co/lab-tests/cmp) | $39.00 | $41.00 | $49.00 | 4 + 1 without a stated fee |
| [CBC](https://peptidecompare.co/lab-tests/cbc) | $28.00 | $30.00 | $33.00 | 4 + 1 without a stated fee |
| [Lipid Panel](https://peptidecompare.co/lab-tests/lipid-panel) | $29.00 | $43.00 | $59.00 | 5 + 1 without a stated fee |
| [Fasting Insulin](https://peptidecompare.co/lab-tests/fasting-insulin) | $18.41 | $43.00 | $89.00 | 6 |
| [Homocysteine](https://peptidecompare.co/lab-tests/homocysteine) | $64.00 | $68.00 | $79.00 | 5 + 1 without a stated fee |
| [Vitamin B12](https://peptidecompare.co/lab-tests/vitamin-b12) | $24.79 | $40.00 | $53.00 | 6 |

## Columns worth knowing
- `price_paid_in_parts`: Private MD Labs states some prices only as "$1 today" and the rest "after results"; the price is their sum, and the $1 is part of it, not a fee.
- `states_note`: what the record's page says about states it does not serve, or "not stated on this page". Several services leave out New York, New Jersey and Rhode Island; Everlywell's HbA1c page says it ships everywhere except New York.

## Notes
- Every quote is checked word for word against a saved copy of the lab service's page, read on its `read_on` date.
- Licensed under CC BY 4.0 by PeptideCompare.co (O-mega Enterprise, Inc.). Prices only, not medical advice.
