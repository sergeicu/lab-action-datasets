# lab-action-datasets

Research and code for finding public data that pairs **lab results** with
**what a clinician did about them** (advice, prescriptions, referrals), for
building and evaluating a "results → action plan" system for consumer lab testing.

## What's here

| Path | What it is |
| --- | --- |
| [`docs/data-sources.md`](docs/data-sources.md) | Survey of every candidate source: NHANES by cycle, NAMCS, Arivale, InsideTracker, doctor-written text corpora, trials, EHR datasets, rule sources and Kaggle. Summary table at the top: # of labs, overlap with the 119-marker reference panel, actionable data, sample size. |
| [`docs/enrichment-plan.md`](docs/enrichment-plan.md) | Plan for using lab data that has no clinician actions: synthetic referrals vs. clinician labels, patient similarity, and a continuous-evaluation loop. |
| [`scripts/build_nhanes_2017_2020.py`](scripts/build_nhanes_2017_2020.py) | Builds one row per adult from NHANES 2017–March 2020: ~45 lab values, the "did a doctor tell you to…" advice flags, diagnosis and treatment answers, and named prescriptions. |

## Quick start

```sh
pip install -r requirements.txt
python scripts/build_nhanes_2017_2020.py
```

This downloads the needed tables (about 2 MB) from the
[nhanes-snapshot](https://github.com/deepayan/nhanes-snapshot) copy of the CDC
public files into `data/raw/`, writes `data/nhanes_2017_2020_adults.csv`
(9,693 adults × 83 columns) and prints:

```
adults: 9,693
adults with core panel: 8,209
  ...answered all 4 advice questions: 8,186
  ...received at least one piece of advice: 4,309
  ...also have fasting LDL/TG/glucose/insulin: 4,023
  ...have >=1 named prescription: 4,864

lab -> action pairs among core-panel adults (unweighted):
  total chol >= 240: n=751; told_take_chol_meds=282, told_reduce_fat_calories=251, told_increase_exercise=332
  LDL >= 160: n=314; told_take_chol_meds=131, rx_statin=32
  HbA1c 5.7-6.4, no diabetes dx: n=2,119; told_prediabetes=406, told_control_weight=702, told_increase_exercise=1014
  HbA1c >= 6.5: n=1,130; told_diabetes=856, taking_diabetes_pills=686, taking_insulin=308
```

Core panel = WBC, hemoglobin, platelets, creatinine, ALT, total cholesterol,
HDL, HbA1c and hs-CRP all present.

## Caveats

- Counts are unweighted; use `wt_exam` / `wt_fasting` for population estimates.
- Advice answers are self-reported for the past 12 months and not tied to a
  specific lab result.
- Many rows in `docs/data-sources.md` are marked as reported by research agents
  and not re-verified.
