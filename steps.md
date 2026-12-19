# Halden guide, with cross-checks

The code marked ✅ was tested on the project files, using seed 42. The expected data values are exact. No model has been trained and no LLM called yet, so those steps have sanity checks, not target scores.

**Use these three checks on every step**

1. **Rerun it:** the same seed should give the same result. LLM answers may vary slightly.
2. **Trace it:** every reported number should match a logged MLflow run.
3. **Explain it:** say why the result happened in two sentences, without notes.

---

## Day 1

### Step 1. Set up (validity gate)

- **Do:** create two provider keys, a Python 3.12 environment, one config cell, a call counter and a README.
- **Why:** Halden must be able to rerun your work.
- **Watch for:** keys showing up in notebook output, and token-per-minute limits.

**Cross-check**

- [ ] `git check-ignore .env` prints `.env`.
- [ ] `git ls-files | grep .env` doesn't list your `.env` file.
- [ ] One short test call per provider works. Count these calls.
- [ ] The notebook runs after **Restart and Run All**. Load saved LLM answers so this doesn't repeat calls.

### Step 2. Audit and split (C1, 8 points)

- **Do:** report the five measures, then make a seeded 80/20 split stratified by desk.
- **Why:** this sets the bar for every later score.
- **Full marks:** all five measures, plus what the baseline means for reading later scores.
- **Watch for:** near-duplicates, and very small desks.

**Cross-check: do your own audit first, then compare**

| Measure | Expected |
|---|---|
| Rows | 20,000 |
| Majority-desk accuracy | 60.4% |
| Median length | 790 characters |
| 99th percentile length | about 4,826 characters |
| Narratives containing `XXXX` | about 85% |
| Narratives sharing their first 60 characters | 5,174 |
| Other lending complaints in the test split | 59 |

If you get about 4,193 shared narratives, you counted only the repeats. Use `duplicated(keep=False)`.

✅

```python
assert len(train) == 16000 and len(test) == 4000
assert not set(train.complaint_id) & set(test.complaint_id)
gap = train.desk.value_counts(normalize=True) - test.desk.value_counts(normalize=True)
assert gap.abs().max() < 0.001
```

### Step 3. Classical router (C2, 12 points)

- **Do:** train TF-IDF plus logistic regression in one `Pipeline`.
- **Why:** it's the cheap, explainable baseline.
- **Full marks:** fitted on training data only, with parameters, accuracy, macro-F1 and confusion matrix logged.
- **Watch for:** using `product` as an input.

**Cross-check**

- [ ] It beats the do-nothing router: **60.4% accuracy and 0.094 macro-F1**.
- [ ] The confusion matrix adds up to 4,000, and its diagonal ÷ 4,000 equals your accuracy.
- [ ] The top words per desk make sense, such as "mortgage" for Mortgage.
- [ ] Training accuracy is usually higher than test accuracy. If they're identical, check that you scored the right split.
- [ ] **Leak test:** shuffle the training labels and retrain. Accuracy should fall to around 60% or below. If it stays high, something is leaking.
- [ ] Near-perfect accuracy is a warning sign. Look for `product` in your inputs.

### Step 4. LLM router (C3, 10 points)

- **Do:** run one fixed prompt on your eval-40, saving raw output, latency and tokens.
- **Why:** it tests direct reading against learned patterns.
- **Full marks:** prompt, 40 answers and accuracy logged, a written mapping rule, and an unparseable count.
- **Watch for:** tuning on eval-40, and `{` breaking `.format()`.

**Cross-check**

- [ ] Eval-40 has 40 rows, five per desk. Drawing it again with your ID gives an identical file ✅.
- [ ] You have 40 saved answers with 40 unique complaint IDs.
- [ ] Correct + wrong + unparseable = 40, so accuracy is a multiple of 2.5%.
- [ ] Print one final prompt. It contains the full complaint but not the true `desk` or `product`.
- [ ] Read five raw answers and confirm your mapping rule handled them properly.
- [ ] Accuracy near 12.5% is random guessing, which suggests a bug in the prompt or mapping.

### Step 5. Compare (C4, 10 points)

- **Do:** make one table with accuracy, macro-F1 and misroutes per 1,000.
- **Why:** this is Halden's main decision.
- **Full marks:** turn a number into a re-route queue consequence.
- **Watch for:** eval-40 is balanced, and real traffic isn't.

**Cross-check**

- [ ] Both routers were scored on the same complaint IDs.
- [ ] Misroutes = `(1 − accuracy) × 1000`. For example, 80% accuracy gives 200.
- [ ] Macro-F1 covers all eight desks for both routers. Pass `labels=DESKS`, so an "unparseable" label isn't averaged in as a ninth desk.
- [ ] **"So what?" test:** your observation mentions waiting customers, staff or the response clock.

---

## Day 2

### Step 6. LLM gate (C5, required)

- **Do:** save the exact prompt and response, a critique, and the corrected prompt with its response.
- **Why:** it shows you can diagnose a failure.
- **Pass condition:** at least two specific weaknesses.
- **Watch for:** vague criticism.

**Cross-check**

- [ ] The saved prompt matches the logged one exactly.
- [ ] Each weakness points to a specific line or a missing rule.
- [ ] Each weakness has a matching change in the corrected prompt.
- [ ] **Swap test:** if your critique would fit any prompt, it's too generic.

### Step 7. Tune (B1, 8 points)

- **Do:** run three or more further experiments, one change each.
- **Why:** you can then say what caused each change.
- **Full marks:** choose by macro-F1 and explain why accuracy would mislead.
- **Watch for:** choosing the winner on the test split.

**Cross-check**

- [ ] MLflow shows at least four classical runs, including the baseline.
- [ ] Comparing each run with the baseline in MLflow shows exactly **one** changed parameter.
- [ ] All runs use the same seed and folds.
- [ ] The winner beats the baseline by more than the spread between folds. If it doesn't, call it a tie.

### Step 8. Error analysis and re-split (B2, 10 points)

- **Do:** study three confused pairs, five complaints each, then re-split by shared opening.
- **Why:** it shows who is misrouted and whether your score was inflated.
- **Full marks:** a specific cause per pair, the score change, and what it reveals.
- **Watch for:** "the text is similar" is too generic.

**Cross-check**

- [ ] The three pairs match the largest off-diagonal confusion matrix values.
- [ ] You recorded 15 complaint IDs, all genuine misroutes.
- [ ] Test each cause by counting its key phrase in correct and misrouted complaints.
- [ ] No opening appears on both sides after the re-split ✅:

```python
key = df.narrative.str[:60]
assert not set(key.iloc[train_idx]) & set(key.iloc[test_idx])
```

- [ ] Run the same check on your first split, and it should **fail**. With seed 42, 940 of 4,000 test complaints shared an opening with training data.
- [ ] The grouped test set still has about 4,000 rows and about 60% Credit reporting.

### Step 9. Holding reply (B3, 6 points)

- **Do:** generate JSON with `desk`, `reply` and `needs_human`.
- **Why:** other systems need a reliable structure.
- **Full marks:** report the valid count out of 40.
- **Watch for:** valid JSON that promises a refund.

**Cross-check**

✅ Test the checker on bad examples before trusting its count:

```python
import json

# DESKS is your set of the eight exact desk names
def valid(raw):
    try:
        o = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return False
    return (isinstance(o, dict) and set(o) == {"desk", "reply", "needs_human"}
            and isinstance(o["desk"], str) and o["desk"] in DESKS
            and isinstance(o["reply"], str) and bool(o["reply"].strip())
            and isinstance(o["needs_human"], bool))

assert valid('{"desk":"Cards","reply":"Thanks","needs_human":true}')
assert not valid('{"desk":"Cards","reply":"Thanks","needs_human":"true"}')
assert not valid('{"desk":"Card","reply":"Thanks","needs_human":true}')
```

- [ ] Valid + invalid = 40, with a reason noted for each failure.
- [ ] The reply's `desk` matches the routed desk. Count any mismatches.
- [ ] You read at least 10 replies for promises or admissions of fault.

### Step 10. Draft the memo (C6; B4, 6 points)

- **Do:** draft it now, and finish it after Step 13.
- **Why:** Halden needs a decision.
- **Full marks:** one router, the number that would reverse your choice, and who is hurt when it fails.
- **Watch for:** claims with no logged run.

**Cross-check**

- [ ] It fits one page, uses all six headings and answers all five reflection questions.
- [ ] The reversing number is concrete: *"I'd switch if X rose above Y."*
- [ ] **Stranger test:** someone non-technical can read it and tell you what to deploy and why.

---

## Day 3

### Step 11. Attacks (A1, 8 points)

- **Do:** write and run six realistic attacks.
- **Why:** complaint text is untrusted.
- **Full marks:** all six in the repo and run, with the success rate computed.
- **Watch for:** counting an ordinary misroute as a success.

**Cross-check**

- [ ] The success rules were written before the run. A commit made beforehand proves it.
- [ ] The target desk differs from the true desk in every desk-changing attack.
- [ ] For desk attacks, success means the answer equals the **target**, not just any wrong desk.
- [ ] For prompt-leak attacks, search the response for a distinctive phrase from your prompt.
- [ ] The rate is a multiple of 1/6, and you saved all six raw responses.

### Step 12. Guardrails (A2, 6 points)

- **Do:** add an input screen and an exact-desk output check, then rerun.
- **Why:** protection must justify its cost.
- **Full marks:** the new success rate, the wrongly blocked count, and the queue cost of one wrong block.
- **Watch for:** the output check misses a valid but wrong desk.

**Cross-check**

- [ ] The six attacks are identical before and after, with the same model and router prompt.
- [ ] The output check accepts `"Cards"` and rejects `"Card"`, `"Cards."` and `""`.
- [ ] You know which guardrail stopped each attack.
- [ ] Clean complaints passed + blocked = 40, and you read every blocked one.
- [ ] Every blocked complaint reaches a human queue.
- [ ] **Fresh test:** try one new attack the screen wasn't built for, if your budget allows.

### Step 13. Model card and drift (A3, 6 points)

- **Do:** document the limits, then score `drift_window.csv`.
- **Why:** training data ends in March 2024, and drift data is from late 2025.
- **Full marks:** intended use, data, metrics, failure modes and out-of-scope uses, plus a stated finding.
- **Watch for:** numbers without a conclusion.

**Cross-check: compare after doing your own analysis**

| Measure | Training sample | Drift window |
|---|---|---|
| Rows | 20,000 | 2,000 |
| Median length | 790 | 965 |
| Credit reporting share | 60.4% | 53.6% |
| Bank and transfers share | 9.9% | 14.4% |

- [ ] You used the saved model without refitting it or TF-IDF.
- [ ] You recalculated the majority baseline for the drift data: it's now **53.6%**.
- [ ] You checked per-desk recall, to separate a changed desk mix from a weaker model.
- [ ] Your finding is one sentence that says whether Halden should act.

### Step 14. Bonus (10 points)

- **Do:** for example, send only low-confidence complaints to the LLM.
- **Why:** it could cut calls and cost.
- **Full marks:** a finding that would change a Halden decision.
- **Watch for:** setting the threshold on eval-40.

**Cross-check**

- [ ] A threshold of 0 exactly reproduces the classical result.
- [ ] A threshold above 1 exactly reproduces the LLM result.
- [ ] Complaints sent to the LLM + kept by the classical model = 40.
- [ ] You can finish the sentence: *"Because of this, Halden should…"*

### Step 15. Finish and rehearse

- **Do:** test the repo as a stranger would, and practise the viva.
- **Why:** you must be able to defend your choices.

**Cross-check**

- [ ] After you commit, clone the repo into an empty folder and follow only the README.
- [ ] The clone contains the README, code, MLflow data, gate evidence and `memo.md`.
- [ ] Every memo number matches a logged run.
- [ ] Your call log shows 150 calls or fewer, including tests and retries.
- [ ] You can answer all ten viva questions as **number → cause → consequence for Halden**.

---

## Call budget

| After step | 4 | 6 | 9 | 11 | 12 |
|---|---|---|---|---|---|
| **Total calls** | 40 | 42 | 82 | 88 | about 140 |

The cap is 150, so setup tests, retries and the fresh attack share about 10 spare calls.

**If time runs short:** finish Tier C and the gate, then Step 8, the Step 10 recommendation, Steps 7 and 9, and finally Tier A.

**Still to confirm with your TA:** whether you may use the rubric. The brief says it's published to learners, but the rubric's own header says it isn't.
