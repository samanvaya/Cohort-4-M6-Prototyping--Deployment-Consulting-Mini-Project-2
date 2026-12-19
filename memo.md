# Halden Credit: routing complaints to the right desk

## Situation

Halden sends each complaint to one of eight desks. A complaint at the wrong desk waits to be re-routed while the customer's response clock runs. I tested whether a router could choose the desk, and whether a model trained on past complaints or a prompted LLM does it better.

## What I built

- **Classical router:** TF-IDF and logistic regression, trained on 16,000 real complaints.
- **LLM router:** Gemini 3.5 Flash Lite, given desk definitions and one complaint at a time.
- **Holding reply:** a second prompt that drafts an acknowledgement as JSON.

## Results

| Router | Tested on | Accuracy | Macro-F1 | Misroutes per 1,000 |
|---|---|---|---|---|
| Always the biggest desk | 4,000 held-out | 60.4% | 0.094 | 396 |
| **Classical, tuned** | **4,000 held-out** | **86.6%** | **0.742** | **134** |
| Classical, tuned | 2,000 from late 2025 | 82.2% | 0.698 | 178 |
| Classical, tuned | 40, five per desk | 75.0% | 0.766 | 250 |
| LLM | 40, five per desk | 80.0% | 0.803 | 200 |

- **Read accuracy against 60.4%.** Always choosing Credit reporting scores that without reading anything. Macro-F1 counts all eight desks equally, so it shows the small desks that accuracy hides.
- **The LLM's lead is two complaints out of 40**, which could be chance (p = 0.69). Weighted to Halden's real desk mix, it would misroute about 220 per 1,000, a rough estimate.
- **Repeated template letters barely inflated the score.** Keeping them on one side of the split cost 0.35 points of accuracy.
- **All 40 holding replies were valid JSON, but not all were safe.** Five said a review had started when it had not, and eight named the wrong desk.

## What I would deploy

The **classical router**, with a person checking the least confident fifth. On late 2025 complaints, that means about 206 checks per 1,000 and cuts misroutes from 178 to 79, if staff always pick the right desk. Nearly half of those checks find a real mistake. This router has the stronger evidence, answers in under a millisecond and keeps complaint text inside Halden. I would switch if the LLM made clearly fewer than **134 misroutes per 1,000** on at least 500 complaints at the real desk mix. Holding replies need a person's approval before sending.

## Risks

- **Small desks are hurt most.** The classical router finds only 14 of 59 Other lending complaints, so payday and personal loan customers wait longest. Of its 536 misroutes, 237 go to Credit reporting.
- **The LLM fails differently.** It found only 2 of 5 Debt collection complaints, often following the credit report damage instead of the debt. People disputing a debt would wait.
- **Manipulated complaints:** one of six planted instructions made the LLM choose the wrong desk. An input screen cut that to none and wrongly blocked none of 40 clean complaints. Each wrong block would cost about 5 staff minutes (my assumption) and delay a customer. It was worth it as a cheap first layer, but it caught only 2 of 8 new attacks.
- **The router ages.** On late 2025 complaints it made 178 misroutes per 1,000, up from 134. About 60% of the accuracy loss came from the router itself, mostly on Debt collection, and the rest from a changed desk mix.

## What I would monitor

Every week: re-routes per 1,000 by desk, a hand-checked sample with extra from small desks, the share sent to Credit reporting, desk mix and complaint length. Confidence scores barely moved while accuracy fell, so only re-routes and hand-checked complaints would have revealed the drift. I would retrain on recent complaints before launch, and again if the sample stays above 160 misroutes per 1,000.
