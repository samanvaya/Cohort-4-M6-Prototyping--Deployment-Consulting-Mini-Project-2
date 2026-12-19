# Model card: Halden complaint router

**Model:** TF-IDF and logistic regression (C = 4), trained on 16,000 complaints. MLflow run `b1-winner-heldout`.

**Intended use:** suggest one of eight desks for a new written complaint in English. Staff can always re-route it.

**Data:** public US Consumer Financial Protection Bureau complaints from September 2023 to March 2024. They concern many lenders, not Halden, and private details are masked as `XXXX`.

| Tested on | Accuracy | Macro-F1 | Always biggest desk |
|---|---|---|---|
| 4,000 held-out complaints, same period | 86.6% | 0.742 | 60.4% |
| 2,000 complaints, November to December 2025 | 82.2% | 0.698 | 53.6% |

**Known failure modes**

- **Small desks:** it finds only 14 of 59 Other lending complaints and about half of Vehicle loan.
- **Debt disputes:** Debt collection complaints that talk about a credit report often go to Credit reporting.
- **Age:** on late 2025 complaints, Debt collection recall fell from 68% to 54%.
- **Learned names:** it relies partly on lender names, which may differ at Halden.

**Never use it to:**

- decide, reject or close a complaint
- judge fraud, credit or a customer's honesty
- set priority or response deadlines
- route without a way for staff to correct it
