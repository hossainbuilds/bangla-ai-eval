# Good First Issue Drafts (`bangla-ai-eval`)

Copy-paste any of these 10 self-contained issues directly into GitHub Issues (`https://github.com/hossainbuilds/bangla-ai-eval/issues/new`) or create them via `gh issue create`. Each issue takes 5–10 minutes and requires zero coding.

---

### Issue 1
- **Title:** `Add 5 Barisali & Rajshahi dialect words to cases/dialect.yaml`
- **Labels:** `good first issue`, `help wanted`, `dataset`
- **Body:**
```markdown
## Goal
Expand `cases/dialect.yaml` with 5 everyday regional words from **Barisali (বরিশাইল্যা)** or **Rajshahi (রাজশাহী)** dialects mapped to standard Bangla.

Both models in our v0.1 run scored only **14%** on `dialect` — this is one of the highest-impact areas for native Bangladeshi contributors.

## How to contribute (no coding needed)
1. Open [`cases/dialect.yaml`](cases/dialect.yaml) and click the **Edit (✏️)** button.
2. Add 5 new entries at the bottom starting from `dialect-008`:
   ```yaml
   - id: dialect-008
     prompt: বরিশালের আঞ্চলিক ভাষায় '<word>' শব্দের প্রমিত বাংলা কী? এক শব্দে লেখো।
     answer: <standard-bangla-word>
     accept:
     - <optional-valid-spelling>
     note: review by a native Barisali speaker
     author: <your-github-username>
     verified: false
   ```
3. Click **Propose changes** → **Create pull request**. CI will validate your YAML automatically.
```

---

### Issue 2
- **Title:** `Add 5 classic Bangla riddles (ধাঁধা) to cases/riddles.yaml`
- **Labels:** `good first issue`, `help wanted`, `dataset`
- **Body:**
```markdown
## Goal
`cases/riddles.yaml` currently has only 3 cases, and v0.1 models scored just **33%**. Add 5 well-known traditional Bangladeshi Bangla riddles with unambiguous one-word answers.

## How to contribute
1. Edit [`cases/riddles.yaml`](cases/riddles.yaml) directly on GitHub.
2. Append 5 entries starting at `riddles-004` with `verified: false`, `author: <your-github-username>`, and any valid alternate spellings under `accept:`.
3. Open a PR — `Validate Benchmark Cases` CI will check your formatting automatically.
```

---

### Issue 3
- **Title:** `Add 5 everyday Banglish e-commerce & bKash/Nagad messages to cases/banglish.yaml`
- **Labels:** `good first issue`, `help wanted`, `dataset`
- **Body:**
```markdown
## Goal
Add 5 realistic Banglish messages from Bangladeshi online shopping, courier delivery, or mobile banking (e.g., cash-on-delivery, parcel tracking, discount questions) to `cases/banglish.yaml` starting at `banglish-009`.

## Guidelines
- Use realistic Romanized spelling people actually type on Facebook/WhatsApp (e.g., `bhai delivery charge koto lagbe?`).
- Keep answers short and include natural Bangla punctuation variants in `accept:`.
- Set `verified: false` and `author: <your-github-username>`.
```

---

### Issue 4
- **Title:** `Add 5 common Bangladeshi proverbs (প্রবাদ-প্রবচন) to cases/proverbs.yaml`
- **Labels:** `good first issue`, `help wanted`, `dataset`
- **Body:**
```markdown
## Goal
In v0.1, AI models scored only **20%** on `cases/proverbs.yaml`. Add 5 widely used Bangladeshi Bangla proverbs where the prompt gives the first half and the answer is the exact second half.

## Format
Start at `proverbs-011` in [`cases/proverbs.yaml`](cases/proverbs.yaml):
```yaml
- id: proverbs-011
  prompt: 'প্রবাদ সম্পূর্ণ করো (শুধু বাকি অংশটুকু লেখো): নাচতে না জানলে ...'
  answer: উঠান বাঁকা
  accept:
  - উঠোন বাঁকা
  author: <your-github-username>
  verified: false
```
```

---

### Issue 5
- **Title:** `Add 5 irregular Bangla number words (60–99 & large amounts) to cases/number-words.yaml`
- **Labels:** `good first issue`, `help wanted`, `dataset`
- **Body:**
```markdown
## Goal
Irregular Bangla numbers between 40 and 99 (like ৬৯, ৭৬, ৮৭, ৯৪) and invoice amounts in লাখ/কোটি trip up major LLMs (54%–71% accuracy in v0.1).

Add 5 new cases to [`cases/number-words.yaml`](cases/number-words.yaml) starting at `number-words-025`, ensuring no duplicate numbers already exist in the file. Include accepted Bangla Academy spellings under `accept:`.
```

---

### Issue 6
- **Title:** `Add 5 Sylheti & Noakhali everyday dialect words to cases/dialect.yaml`
- **Labels:** `good first issue`, `help wanted`, `dataset`
- **Body:**
```markdown
## Goal
Add 5 everyday **Sylheti (সিলেটি)** or **Noakhali (নোয়াখালী)** words that have a single unambiguous standard Bangla equivalent to [`cases/dialect.yaml`](cases/dialect.yaml).

## Rules
- Check existing entries (`dialect-001`..`dialect-007` and any open PRs) to avoid duplicate words.
- Avoid slang or offensive words; stick to everyday household, food, family, or action words.
- Set `verified: false` and `author: <your-github-username>`.
```

---

### Issue 7
- **Title:** `Add 5 Bangladesh district specialties & GI products to cases/bd-facts.yaml`
- **Labels:** `good first issue`, `help wanted`, `dataset`
- **Body:**
```markdown
## Goal
Add 5 timeless Bangladeshi district specialty / Geographical Indication (GI) product questions to [`cases/bd-facts.yaml`](cases/bd-facts.yaml) starting at `bd-facts-021` (e.g., Bogura doi, Tangail tant saree, Rajshahi mango/silk, Cumilla roshmalai, Jamdani).

## Rules
- Fact must be stable and universally recognized (no politics or time-sensitive stats).
- List common valid spelling variations under `accept:`.
- Set `verified: false` and `author: <your-github-username>`.
```

---

### Issue 8
- **Title:** `Add 5 revised 2019 Bangladesh Bangla calendar edge-case dates to cases/bangla-calendar.yaml`
- **Labels:** `good first issue`, `help wanted`, `dataset`
- **Body:**
```markdown
## Goal
Models frequently confuse the 2019 revised Bangladesh Bangla calendar with the West Bengal calendar (e.g. Pohela Falgun on 14 Feb, Ekushey February, Independence Day, Victory Day, leap-year Falgun 30 days).

Add 5 verified calendar questions to [`cases/bangla-calendar.yaml`](cases/bangla-calendar.yaml) starting at `bangla-calendar-016`. Use `fold_digits: true` when numeric dates are expected.
```

---

### Issue 9
- **Title:** `Add 5 Bangla grammar (সন্ধি বিচ্ছেদ ও বিপরীত শব্দ) cases to cases/grammar.yaml`
- **Labels:** `good first issue`, `help wanted`, `dataset`
- **Body:**
```markdown
## Goal
Add 5 high-school-level Bangla grammar questions (সন্ধি বিচ্ছেদ, এক কথায় প্রকাশ, or বিপরীত শব্দ) with one unambiguous canonical answer to [`cases/grammar.yaml`](cases/grammar.yaml) starting at `grammar-011`.

## Verification
Run `python -m bangla_eval validate` locally or rely on the automated GitHub Actions PR check.
```

---

### Issue 10
- **Title:** `Create new category cases/everyday-units.yaml for Bangladeshi land & counting units`
- **Labels:** `good first issue`, `help wanted`, `dataset`, `enhancement`
- **Body:**
```markdown
## Goal
Create a brand-new benchmark category file `cases/everyday-units.yaml` testing everyday Bangladeshi units (বিঘা, কাঠা, শতাংশ, মন, সের, হালি, ডজন, গন্ডা) used in real estate, agriculture, and markets.

## Schema
```yaml
category: everyday-units
title: Everyday Bangladeshi Units (দৈনন্দিন পরিমাপ)
description: Local land, weight, and counting units commonly used across Bangladesh.
cases:
- id: everyday-units-001
  prompt: ১ বিঘা সমান কত কাঠা? শুধু সংখ্যা লেখো।
  answer: ২০
  fold_digits: true
  author: <your-github-username>
  verified: false
```
Include 6–10 verified cases and open a PR!
```
