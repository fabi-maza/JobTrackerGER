# 🇩🇪 Germany Job Tracker

Automatically fetches job listings from 5 sources, scores each one against your personal profile, and saves everything into a single CSV — no duplicates, no manual work.

---

## ⚡ Quick Start

**1. Install dependencies**
```bash
pip install -r requirements.txt
pip install python-dotenv
```

**2. Create a `.env` file** in the project folder:
```
ADZUNA_APP_ID=your_id_here
ADZUNA_APP_KEY=your_key_here
```
Get free credentials at https://developer.adzuna.com/ — Adzuna is skipped if not set, all other sources still run.

**3. Edit `profile.py`** with your skills and target job titles (this drives everything — see Configuration below).

**4. Run it**
```bash
python main.py
```

Output: `jobs_germany.csv` — sorted by fit score, best matches first.

---

## 📋 Sources

| Source | Type | Key needed? | Coverage |
|---|---|---|---|
| **Adzuna DE** | Free API | Yes (free) | Strong German market coverage |
| **Arbeitsagentur** | Free API | No | Official German federal job board |
| **Remotive** | Free API | No | Remote jobs, Germany-filtered |
| **StepStone** | Scraping | No | Germany's #1 job board |
| **Arbeitnow** | Free API | No | Europe-focused, remote & visa sponsorship |

---

## ⚙️ Configuration

There are two files to configure — `profile.py` controls what gets searched and how results are scored. `config.py` controls locations, filters, and technical settings.

### `profile.py` — your personal profile

This is the most important file. Keep it updated as your skills grow.

```python
# How strong you are at each skill (1 = familiar, 2 = solid, 3 = core strength)
SKILLS = {
    "sql": 3,
    "python": 3,
    "etl": 3,
    "qlik sense": 3,
    "data modeling": 3,
    "tableau": 1,
    ...
}

# Job titles you're targeting — also used as search keywords
TARGET_TITLES = [
    "analytics engineer",
    "bi developer",
    "data engineer",
    ...
]

# Jobs containing these words score 0 immediately
DEALBREAKERS = [
    "senior",
    "lead",
    "6+ years",
    ...
]
```

### `config.py` — technical settings

```python
LOCATIONS = ["Berlin", "Munich", "Hamburg", "Köln", "remote"]
EXCLUDE_KEYWORDS = ["unpaid", "internship", "praktikum", "werkstudent"]
MIN_SALARY_EUR = 0   # set e.g. 40000 to filter below that
```

---

## 🏆 Fit Scoring

Every job gets a score from 0 to 100 based on how well it matches your profile:

| Component | Max points | Logic |
|---|---|---|
| Target title match | 40 | Any TARGET_TITLE found in job text → +40 (once) |
| Skill matches | 60 | Matched skills × their weights, normalized to 60 pts |
| Dealbreaker | 0 | Any DEALBREAKER found → score = 0 immediately |

Jobs are sorted highest score first in the CSV.

---

## 📊 CSV Columns

| Column | Description |
|---|---|
| `fit_score` | 0–100 match score against your profile |
| `date_added` | Date this row was written |
| `title` | Job title |
| `company` | Company name |
| `location` | City / region |
| `salary` | Salary range (if available) |
| `source` | Which source found it |
| `posted_date` | When the job was posted |
| `url` | Direct link to apply |
| `search_keyword` | Which keyword triggered this result |
| `description_snippet` | First 300 chars of job description |

---

## 🔁 How it works

```
profile.py TARGET_TITLES
        ↓
Fetch from 5 sources
        ↓
Normalize → Deduplicate → Filter
        ↓
Score against profile.py
        ↓
Append new jobs to CSV (sorted by fit_score)
```

- **Deduplication** — same title + company across sources is counted once
- **Append-only** — re-running never duplicates rows already in the CSV
- **Filtering** — removes jobs matching EXCLUDE_KEYWORDS or below MIN_SALARY_EUR
- **Logs** — written to `job_tracker.log`

---

## 🕗 Schedule (run daily)

**Windows (Task Scheduler):**
Create a basic task → trigger daily → action: `python C:\path\to\job_tracker\main.py`

**Linux / Mac (cron):**
```bash
0 8 * * * cd /path/to/job_tracker && python main.py
```

---

## 📁 Project Structure

```
job_tracker/
├── main.py              # Entry point — run this
├── config.py            # Locations, filters, API keys
├── profile.py           # Your skills, target titles, dealbreakers
├── pipeline.py          # Normalize, deduplicate, filter
├── scorer.py            # Fit scoring logic
├── output.py            # CSV writer
├── .env                 # API keys — never commit this to Git
├── requirements.txt
└── sources/
    ├── adzuna.py
    ├── arbeitsagentur.py
    ├── remotive.py
    ├── stepstone.py
    └── arbeitnow.py
```

---

## 📝 Notes

- Add `.env` to your `.gitignore` — never commit API keys
- StepStone uses random delays (2–5s) between requests to avoid getting blocked
- Adzuna is skipped gracefully if credentials are missing — all other sources still run
- The Arbeitsagentur API page numbering starts at 1, not 0
- Arbeitnow has no keyword search — jobs are fetched in bulk and filtered locally
