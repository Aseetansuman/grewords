# grewords
difficult gre words practice

## LinkedIn Reference Automation (Safe Workflow)

This repository now includes `linkedin_reference_automation.py`, a lightweight automation helper for finding and prioritizing people to request references/referrals from on LinkedIn.

### What it does
- Uses a **manually prepared CSV** of prospects (no login automation / no scraping).
- Scores each profile based on:
  - mutual connections,
  - alumni match,
  - shared keywords,
  - seniority signals in title.
- Produces:
  - `ranked_prospects.csv` (prioritized list),
  - `outreach_messages.md` (personalized message drafts).

### Quick start

```bash
python3 linkedin_reference_automation.py linkedin_prospects_example.csv \
  --role "Backend Engineer" \
  --your-name "Your Name" \
  --top 10
```


### See what it does (terminal preview)

Run with `--preview` to print a quick summary directly in your terminal:

```bash
python3 linkedin_reference_automation.py linkedin_prospects_example.csv \
  --role "Backend Engineer" \
  --your-name "Your Name" \
  --top 3 \
  --preview
```

This will show:
- the top ranked prospects with scores, and
- one generated sample outreach message (for the top prospect).

You can also open the generated files:

```bash
cat ranked_prospects.csv
cat outreach_messages.md
```

### Input CSV format
Required headers:

- `name`
- `title`
- `company`
- `location`
- `profile_url`
- `mutual_connections` (number)
- `alumni_match` (`yes/no`, `true/false`, or `1/0`)
- `shared_keywords` (number)

Use `linkedin_prospects_example.csv` as a template.

### Notes
- This tool is intentionally designed for compliant, user-driven workflows.
- Always follow LinkedIn's Terms of Service and applicable privacy rules.
