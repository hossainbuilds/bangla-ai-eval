# Contributing / অবদান রাখুন

## বাংলায়

এই প্রজেক্টে সবচেয়ে বড় অবদান হলো **একটা ভালো প্রশ্ন**। এমন প্রশ্ন যেটা যেকোনো বাংলাদেশি সহজেই পারে, কিন্তু AI ভুল করতে পারে। কোড জানার দরকার নেই।

### একটা প্রশ্ন যোগ করার ধাপ
1. [`cases/`](cases) ফোল্ডারে বিষয় অনুযায়ী ফাইল খুলুন (যেমন `bd-facts.yaml`)।
2. উপরের ডানে পেন্সিল (✏️ Edit) আইকনে ক্লিক করুন। GitHub নিজেই আপনার জন্য একটা কপি বানিয়ে নেবে।
3. ফাইলের একদম শেষে নিচের মতো করে আপনার প্রশ্ন লিখুন:

```yaml
- id: bd-facts-021          # বিষয়ের নাম + পরের নম্বর
  prompt: বাংলাদেশের জাতীয় মাছের নাম কী?
  answer: ইলিশ
  accept:                    # অন্য যেসব বানানও সঠিক (না থাকলে এই অংশ বাদ দিন)
    - ইলিশ মাছ
  author: your-github-username
  verified: false
```

4. নিচে **Commit changes** → **Propose changes** → **Create pull request** চাপুন।
5. স্বয়ংক্রিয় পরীক্ষা (CI) ফরম্যাট ঠিক আছে কিনা দেখবে। তারপর একজন রিভিউয়ার দেখে merge করবেন।

### ভালো প্রশ্নের নিয়ম
- **উত্তর একটাই, আর নিশ্চিত।** মতামত বা "নির্ভর করে" ধরনের প্রশ্ন না।
- **রাজনীতি, ধর্মীয় বিতর্ক বা কোনো ব্যক্তিকে নিয়ে বিতর্কিত প্রশ্ন না।**
- **যে তথ্য বদলায় না।** "এখন মন্ত্রী কে" ধরনের প্রশ্ন এক বছরে পুরনো হয়ে যায়।
- একই উত্তরের সব প্রচলিত বানান `accept` এ দিন।
- AI দিয়ে প্রশ্ন বানাতে পারেন, কিন্তু **প্রতিটা উত্তর নিজে যাচাই করে** তবেই দিন। যাচাই না করা প্রশ্ন এই benchmark এর মূল্য নষ্ট করে।
- একটা PR এ 5–10টা প্রশ্ন সবচেয়ে ভালো।

### রিভিউ
অন্যের প্রশ্ন যাচাই করাও বড় অবদান। কোনো উত্তর ভুল বা অস্পষ্ট দেখলে Issue খুলুন। আর আপনি নিশ্চিত হলে PR দিয়ে `verified: true` করুন।

---

## In English

The most valuable contribution is **a good question**: one any Bangladeshi gets right, and a model might not. No coding needed.

1. Open the matching file in [`cases/`](cases) and click the ✏️ **Edit** icon (GitHub forks for you).
2. Add your case at the end, using the YAML shape above.
3. **Commit changes → Propose changes → Create pull request.** CI checks the format, then a reviewer merges it.

**Rules:** one clear, stable answer · no politics, religious disputes or claims about individuals · list every accepted spelling under `accept` · if AI helped draft a case, **verify the answer yourself** · 5–10 cases per PR is ideal.

**Code contributions** (new providers, scoring modes, reports) are welcome too:

```bash
pip install PyYAML pytest
python -m bangla_eval validate
python -m pytest -q
```

### 5-Minute PR Checklist (Non-Coders & Developers)

Before clicking **Create pull request**, confirm:
- [ ] **Exact file & ID match:** File name in `cases/<category>.yaml` matches `category:` at the top of the file, and every `id:` uses `<category>-<3-digit-number>` (e.g. `dialect-008`, `riddles-004`).
- [ ] **Required fields present:** Every entry has `id`, `prompt`, `answer` (or `pattern` when `match: regex`), `author` (your GitHub username), and `verified: false`.
- [ ] **Accepted spelling variants included:** Common valid Bangla spellings (e.g. `ভালো` / `ভাল`, `ষোলো` / `ষোল`) are listed under `accept:`.
- [ ] **No duplicate IDs or prompts:** Checked against existing entries in the same file.
- [ ] **Validated locally (optional for browser PRs; CI runs this automatically):**
  ```bash
  pip install PyYAML pytest
  python -m bangla_eval validate
  python -m pytest -q
  ```

### New Category File Schema (`cases/<new-category>.yaml`)

```yaml
category: everyday-units
title: Everyday Bangladeshi Units (দৈনন্দিন পরিমাপ)
description: Common local land, weight, and counting units used across Bangladesh.
cases:
- id: everyday-units-001
  prompt: ১ বিঘা সমান কত কাঠা? শুধু সংখ্যা লেখো।
  answer: ২০
  fold_digits: true
  author: your-github-username
  verified: false
```

### Case fields
| Field | Required | Meaning |
|---|---|---|
| `id` | ✓ | `<category>-<3-digit number>`, unique |
| `prompt` | ✓ | The question, in Bangla |
| `answer` | ✓* | Canonical answer (*not needed for `match: regex`) |
| `accept` | | Other correct spellings |
| `match` | | `exact` (default), `contains`, `regex` |
| `pattern` | | Regex for `match: regex` |
| `fold_digits` | | `true` if ১৬ and 16 both count as correct |
| `note` | | Anything a reviewer should know |
| `author` | ✓ | Your GitHub username |
| `verified` | | `true` once a second native speaker has checked it |
