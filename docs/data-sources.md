# Data sources: lab results paired with clinician actions

Nov 26, 2026

## Summary

The reference panel is a consumer wellness lab panel. "# of labs" is how many lab values the source measured. "Panel match" is how many of the reference panel's markers it covers; only NHANES and NAMCS were matched marker by marker, and the rest say "Not matched". NHANES lab counts include environmental chemicals (metals, pesticides and similar), which is why they are large.

| Data source |  # of labs | Panel match | Actionable data |  Samples |
| --- | --- | --- | --- | --- |
| NHANES 2017–20 |  About 200 | 57 | Yes. Self-reported yes/no: did a doctor advise weight control, exercise, less salt, less fat, or cholesterol medication. Plus named prescriptions with reason codes |  15,560 people; 9,693 adults; 8,209 adults with the full core panel |
| NHANES 2021–23 |  About 125 (more may still be released) | 69 | Almost none. Only whether the person takes cholesterol or blood-pressure medication |  11,933 people; 8,153 adults; 5,627 adults with the full core panel |
| NHANES 2015–16 |  About 270 | 57 (adds ApoB, zinc, testosterone) | Yes, same as 2017–20 |  9,971 people; 5,992 adults |
| NHANES 2013–14 |  About 330 | 64 (adds ApoB, zinc, testosterone, omega fatty acids, MMA; no hs-CRP) | Yes, same as 2017–20 |  10,175 people; 6,113 adults |
| NHANES 2011–12 |  About 300 | 69 (adds ApoB, thyroid panel, zinc, testosterone, omega fatty acids, MMA, ANA; no hs-CRP or ferritin) | Yes. Same four advice questions and named prescriptions, but no reason codes yet |  9,756 people; 5,864 adults |
| NHANES 2009–10 |  About 260 | 60 (adds ApoB, thyroid panel, PSA) | Partly. Cholesterol-specific advice only (eat less fat, control weight, exercise, medication), told to take blood-pressure medication, named prescriptions |  10,537 people; 6,527 adults |
| NHANES 2007–08 |  About 270 | 60 (adds ApoB, thyroid panel, PSA) | Partly, same as 2009–10, plus told to control weight for diabetes risk |  10,149 people; 6,228 adults |
| NHANES 2005–06 |  About 310 | 58 (adds ApoB, PSA, homocysteine) | Partly, same as 2007–08 |  10,348 people; 5,563 adults |
| NHANES 2003–04 |  About 470 | 58 (adds PSA, homocysteine, MMA) | Partly. Cholesterol- and blood-pressure-specific advice, named prescriptions |  10,122 people; 5,620 adults |
| NHANES 2001–02 |  About 350 | 55 (adds PSA, MMA, TSH) | Partly, same as 2003–04 |  11,039 people; 5,993 adults |
| NHANES 1999–2000 |  About 280 | 60 (adds homocysteine, MMA, TSH, ANA) | Partly, same as 2003–04 |  9,965 people; 5,448 adults |
| NHANES, every cycle since 1999 combined |  125 to 470 per cycle | 86 (no single person has all) | See the rows above |  About 119,600 people in total, each tested once |
| [NHANES Kaggle (harmonized NHANES 1988–2018)](https://www.kaggle.com/datasets/nguyenvy/nhanes-19882018) | Not counted. Same lab data as the NHANES cycles through 2017–18, cleaned and merged into one set | Not matched separately; should equal the per-cycle rows above through 2017–18 | Likely yes. Its paper lists questionnaire and prescription-medication modules. Not confirmed that the "doctor told you" advice questions were kept | All participants 1988–2018 (count not confirmed). No 2021–23 cycle. Also on figshare and Hugging Face |
| NAMCS 2016 |  7 | 7 (cholesterol, HDL, LDL, triglycerides, HbA1c, glucose, creatinine) | Yes. Clinic-recorded at the same visit: counselling on diet, exercise or weight, drugs ordered or continued, referral and return timing |  13,165 office visits (agent-reported); not all carry lab values |
| Arivale |  64–77 clinical blood tests, plus 766 metabolites and 274 proteins | Not matched (likely high) | No. Coaching happened but was not captured as data. Repeat labs show outcomes only |  Nearly 5,000 people, 1–8 time points each; about 938 in the ELITE Portal subset |
| InsideTracker |  39 | Not matched (at most 39) | Weak. Before-and-after results per marker, unconfirmed; no advice text |  20,342 users with two or more blood tests |
| Human Phenotype Project |  Not found. Blood tests are one part of 667 measurements per person | Not matched | No advice. Logged diet, lifestyle and medication, usable for prediction |  13,000+ people with a first visit; repeat visits for a subset |
| Checkup2Action |  Not stated. Liver, kidney, glucose, lipid, urine and blood-count panels | Not matched | Yes, the best fit. Physician-style action cards: issue, priority, department, follow-up window. Not released |  2,000 check-up reports |
| HealthCareMagic / iCliniq, MedRedQA |  No fixed panel. Free text; whatever the patient mentions | Not matched | Yes. Doctors' written replies with next steps |  112,165 Q&A rows in HealthCareMagic, a few thousand about lab values; about 51,000 in MedRedQA, roughly 18% about labs (agent-reported) |
| ACCORD, SPRINT, COAG, GRADE trials |  A handful per trial (HbA1c, lipids, INR) | Not matched (HbA1c and lipids are on the reference list; INR is not) | Yes, narrow. Protocol-driven drug and dose changes tied to lab values |  ACCORD 10,251; SPRINT 9,361; COAG 1,015; GRADE about 5,000 (last three agent-reported) |
| JMDC, CPRD |  Not found. Routine check-up and GP test results | Not matched | Yes. Later prescriptions and referrals; paid access |  JMDC about 13 million people; CPRD about 19 million (agent-reported) |
| NOHARM (Stanford e-consults) | Not stated; lab values inside case text | Not matched | Yes, for grading. 4,249 candidate actions, each rated for appropriateness and harm by 29 physicians. Release status unclear | 100 e-consult cases (agent-reported) |
| Lab interpretive-comment programmes (RCPAQAP, UK NEQAS) | Varies by case; numeric panels | Not matched | Yes. Lab physicians' written advice on each panel, peer-scored, with an expert model comment. Participant-only | 20+ cases a year (UK NEQAS); monthly cases (RCPAQAP) (agent-reported) |
| Synthea (synthetic records) | Not counted; synthetic lab observations | Not matched | Yes, but synthetic. Lab results trigger medication orders and care plans, each with a reason. Open, Apache licence | Unlimited; generated on demand |
| EHRSHOT (Stanford) | Not counted; numeric labs with units | Not matched | Yes. Prescriptions and procedures on the same timeline; no notes. Research-only licence | 6,739 patients, 41.7 million events (agent-reported) |
| MIMIC-IV (hospital inpatients) | Not counted; numeric lab events | Not matched | Yes. Prescriptions and orders; follow-up actions labelled in 718 discharge summaries. Inpatient, research-only | 300,720 admissions with structured discharge medications (agent-reported) |
| Diabetes 130-US Hospitals (UCI) | 2 (HbA1c and glucose, as coarse categories) | 2 | Weak. Whether medication changed, and insulin up, down or steady. Inpatient. Open, CC BY | 101,766 hospital encounters (agent-reported) |
| PPMSA health-check dialogues (Chinese) | No fixed panel; values quoted in questions (glucose, LDL, ALT, uric acid) | Not matched | Weak. Replies give diet, recheck and referral advice, but appear machine-generated. Open, Apache licence | 3,503 dialogues (agent-reported) |
| DoctorFLAN (Chinese) | No fixed panel | Not matched | Weak. Test-interpretation, next-exam and treatment-plan items rewritten from exam questions by GPT-4; physicians checked a sample | About 92,000 items; 1,000 on test interpretation (agent-reported) |
| PortalPal patient-message replies | Not stated | Not matched | Partly. Replies written by a primary-care doctor; useful for tone. Non-commercial licence | About 100 messages (agent-reported) |
| JAMA Clinical Challenge / Medbullets | No fixed panel; labs inside case vignettes | Not matched | Partly. "What would you do next" answers with clinician explanations. JAMA text needs its own licence | 1,524 JAMA cases; 308 exam items (agent-reported) |
| MedRealMM (JD Health, Chinese) | No fixed panel; uploaded lab-report images | Not matched | Yes. Real doctor replies to consultations. Research-only agreement | 5,620 consultations; lab share unknown (agent-reported) |
| MedR-Bench | No fixed panel; labs inside case reports | Not matched | Weak. Treatment plans extracted from published case reports by GPT-4o | 496 treatment-planning cases (agent-reported) |
| [Kaggle: Patient Treatment Classification](https://www.kaggle.com/datasets/saurabhshahane/patient-treatment-classification) | About 8 blood-count values (haematocrit, haemoglobin, red cells, white cells, platelets, MCH and similar) | Not matched (all are blood-count markers on the reference list) | Weak. One yes/no label: admit the patient or send home. Private hospital in Indonesia | Not confirmed |
| [Kaggle: Blood Values New Dataset](https://www.kaggle.com/datasets/ilhanuysal/bloodvalues) | 12 (glucose, AST, ALT, creatinine, BUN, urea, TSH, triglycerides, cholesterol, HDL, LDL, free T4) | Not matched (nearly all are on the reference list) | No. Labs, age and sex only | 4,598 outpatients in Turkey, 2017–18 |
| [Kaggle: Diagnostic Pathology Test Results](https://www.kaggle.com/datasets/pareshbadnore/diagnostic-pathology-test-results) | 9 (including glucose, HbA1c, cholesterol, hemoglobin, blood pressure) | Not matched | No. A health-condition label only. Describes itself as real-world; not verified | Not confirmed |
| [Kaggle: Laboratory Test Results (anonymized)](https://www.kaggle.com/datasets/pinuto/laboratory-test-results-anonymized-dataset) | Not confirmed (includes HbA1c, hemoglobin, total IgE) | Not matched | No. Results with units and normal/abnormal flags | Not confirmed |
| Kaggle competition: Smoker Status from Bio-Signals (Playground, 2023) | About a dozen health-check values (lipids, liver enzymes, creatinine, blood sugar, hemoglobin) | Not matched | No. Target is smoking status. Competition data was machine-generated from Korean national health-check data | Not confirmed |
| Kaggle competition: Cirrhosis Outcomes (Playground, 2024) | A handful of liver-related lab values | Not matched | No. Target is patient outcome | Not confirmed |
| [Kaggle hackathon: Vitals & Variables](https://www.kaggle.com/competitions/kaggle-community-olympiad-vitals-variables-predicting-patient-outcomes) | Not confirmed; vitals and clinical variables | Not matched | No. Predicts an adverse event within 30 days | Not confirmed |
| [Kaggle hackathon: MedGemma Impact Challenge (Google, 2026)](https://blog.google/innovation-and-ai/technology/health/med-gemma-impact-challenge/) | None; no shared dataset | Not applicable | No data. A build-an-app contest; its model update added extracting structured data from lab reports | 850+ teams, $100,000 in prizes |
| Rule sources (CDS Connect, RCPath, fatty-liver pathway, EU claims) |  None | Not applicable: published guideline rules for a few markers each, no lab data | Yes, as rules: lab threshold to recommended action |  Not samples: about 325 retest rules and 27 critical limits (RCPath), a handful each elsewhere |

Per-cycle NHANES counts come from matching the reference list against the column names in each cycle's lab files; "adds" lists markers that 2017–20 lacks. Many tests cover only a subsample or an age or sex group (for example PSA in men 40 and over), so a count says the marker exists in that cycle, not that every participant has it.

Kaggle rows come from a search of Kaggle listings on 2026-11-26; most dataset pages were not opened, so details are as listed. Several popular Kaggle "healthcare" and "medicine recommendation" datasets are synthetic and were left out.

## NHANES: cases and similarity to the reference panel

The best cycle is 2017–March 2020, because it has labs, advice questions and named prescriptions together. Counts were computed from the public files ([snapshot of CDC files dated 2025-10-13](https://github.com/deepayan/nhanes-snapshot)) and are unweighted.

- 15,560 people, of whom 9,693 are adults.
- **8,209 adults have a full core panel**: CBC, chemistry panel, total and HDL cholesterol, HbA1c and hs-CRP.
- 8,186 of those answered the four "did a doctor tell you to…" questions, and 4,309 received at least one piece of advice.
- 4,023 also have fasting LDL, triglycerides, glucose and insulin.
- 4,864 have at least one named prescription (18,902 drug rows with reason codes). The most common are atorvastatin, metformin, lisinopril and levothyroxine.

###### \<q> what is CBC, chemistry panel, HbA1c. give me a bullet point short one liners.

\<a>

- CBC (complete blood count): counts red cells, white cells and platelets; screens for anemia and infection.
- Chemistry panel: about 20 blood values covering liver enzymes, kidney function, electrolytes, glucose and proteins.
- HbA1c: average blood sugar over the past two to three months; used to diagnose and track diabetes.

###### \<q> give example of did doctor tell you. also does advice relate to did doctor tell you qn

\<a> The four questions ask whether, in the past 12 months, a doctor told you to (1) control or lose weight, (2) exercise more, (3) cut salt, or (4) cut fat or calories. Yes, "advice" here means exactly that: 4,309 people said yes to at least one of the four.

###### \<q> what do you mean fasting? they were measured for if they were fastin?

\<a> About half of adults were assigned a morning visit and asked to fast overnight first. LDL, triglycerides, glucose and insulin are reported only for that fasting group, because eating changes those values. The other tests do not need fasting, so everyone has them.

### Lab-to-action pairs (2017–March 2020)

| Lab finding | People | What they report |
| --- | --- | --- |
| Total cholesterol ≥ 240 | 751 | 282 told to take medication, 251 told to cut fat, 332 told to exercise |
| LDL ≥ 160 | 314 | 131 told to take medication, 32 on a statin |
| HbA1c 5.7–6.4, no diabetes diagnosis | 2,120 | 407 told they have prediabetes, 702 told to manage weight, 1,014 told to exercise |
| HbA1c ≥ 6.5 | 1,130 | 856 diagnosed, 686 on pills, 308 on insulin |

### More cases

- The 2011–2016 cycles asked the same advice questions and add 16,077 adults, for about **24,300 in total**.
- Of those, 7,561 also have ApoB, and the 2011–12 cycle has a full thyroid panel on 2,177 people.
- 2021–23 has richer labs (vitamin D, testosterone, DHEA-S, AMH, magnesium) on 5,627 adults. The advice questions were dropped, and the prescription file pulled has no drug names.

###### \<q> so why not use these? what is difference between this cycle and previous?

\<a> You can use them; pooling the cycles is fine. The differences: 2011–14 have no hs-CRP, ApoB exists only in 2011–16, thyroid only in 2011–12, and each cycle is a different set of people. 2017–20 is "best" only as the largest single file with advice, hs-CRP and prescriptions together.

###### \<q> clafify what this means - is just we can do different models right? one for 2021-23 cycle (since they all have same protocol), one for 2011-2016 protocol, etc. right?

\<a> Close. It means 2021–23 cannot supply the action side: nobody was asked the "doctor told you" questions, and there are no drug names. So use 2011–March 2020 as one pooled set for lab-to-advice work, and 2021–23 for lab-only work, such as realistic wellness-style panels. Separate models per cycle are optional: lab methods are mostly comparable, and what differs is which columns exist.

### Similarity to the reference panel

Hand mapping against the reference panel's test list. Ratios, eGFR and biological age count as covered because they can be derived.

| Panel category | 2017–20 | 2021–23 |
| --- | --- | --- |
| Heart (15) | 7 | 7 |
| Thyroid (5) | 0 | 0 |
| Hormones incl. PSA (12) | 5 | 8 |
| Metabolic (5) | 4 | 4 |
| Nutrients (19) | 5 | 14 |
| Blood counts (16) | 15 | 15 |
| Liver (9) | 9 | 9 |
| Kidney, electrolytes (9) | 9 | 9 |
| Autoimmunity (4) | 0 | 0 |
| Urinalysis (19) | 0 | 0 |
| Other (6) | 3 | 3 |
| **Total** | **57** | **69** |

- Across all cycles, 86 of the reference panel's markers are covered, but no single person has them all.
- Never covered (33): urinalysis, the six LDL/HDL particle tests, Lp(a), rheumatoid factor, prolactin, leptin, cortisol, blood type, amylase and lipase.
- Nine of the 2021–23 nutrient markers rest on the omega fatty-acid file, which [CDC lists](https://wwwn.cdc.gov/nchs/nhanes/search/datapage.aspx?Component=Laboratory&Cycle=2021-2023) but the snapshot lacked.

### Limits

The advice answers are self-reported yes/no for the past year and are not tied to a specific result.

- There is one draw per person.
- The counts are unweighted.

###### \<q> what do you mean by advice answers? clarify.

\<a> "Advice answers" are the participant's own yes/no replies to four survey questions: in the past 12 months, did a doctor tell you to (1) control or lose weight, (2) exercise more, (3) cut salt, or (4) cut fat or calories. They are what the person remembers being told, not a clinic record, and the survey does not say which lab result prompted the advice.

## Arivale: what data exists

Arivale holds repeat blood panels and deep molecular data on nearly 5,000 wellness subscribers, but coaching was not captured as analyzable data. The table is reconstructed from published papers, not from ISB's data dictionary, which could not be obtained.

| Data | What's there | Source |
| --- | --- | --- |
| People | Nearly 5,000, with 1–8 time points each; blood and stool sampled every six months | [Nature Communications 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8196202/) |
| Clinical labs | 64–77 blood tests, depending on the paper | [Nature Medicine 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10115644/) |
| Metabolomics | 766 plasma metabolites | [Nature Medicine 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10115644/) |
| Proteomics | 274 plasma proteins | [Nature Medicine 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10115644/) |
| Genome | Genomics on each participant | [Nature Medicine 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10115644/) |
| Gut microbiome | 16S sequencing from at-home stool kits | [Cell Reports Medicine 2024](<https://www.cell.com/cell-reports-medicine/fulltext/S2666-3791(24)00360-4>) |
| Wearable | Fitbit activity data | [Nature Communications 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8196202/) |
| Questionnaires | About 3,482 self-reported features, including diet, lifestyle, conditions and medications | [Cell Reports Medicine 2024](<https://www.cell.com/cell-reports-medicine/fulltext/S2666-3791(24)00360-4>) |
| Coaching | Delivered by phone by dietitians and nurses, but actions and compliance were not captured in analyzable form | [Scientific Reports 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6497671) |

- **Access:** a data use agreement with ISB (data-access@isbscience.org). Requests are framed around nonprofit research, so ask about commercial use first.
- **Alternative route:** a controlled-access subset of roughly 938 participants sits on the [ELITE Portal](https://eliteportal.synapse.org/Explore/Studies/DetailsPage?studyKey=Arivale_SWS).
- **Open question:** Supplementary Table 4 of the Scientific Reports 2019 paper lists general recommendations per out-of-range marker. Neither attempt to open it succeeded.

###### \<q> Re coaching  - so we have zero data on what actual coaching was telling the participants? so it cannot be used to build some sort of prediction model (i.e. results -> coaching tips?)&#32;

\<a>

- Close to zero, as far as the published record shows: the main outcomes paper says participants' actions and compliance were not collected in a form suitable for analysis.
- So a results-to-coaching-tips model cannot be trained from it today.
- What it can support: results-to-outcome models, since each person has repeat labs over time in the program.
- Unconfirmed: whether ISB holds coach notes or the per-marker recommendation table (Supplementary Table 4). Worth asking in the access request.

## InsideTracker: what you can derive

The open CSV should support before-and-after results per marker, but not advice text. Source: [PLOS Digital Health 2026](https://journals.plos.org/digitalhealth/article?id=10.1371/journal.pdig.0001271), CC BY.

- **Results:** can we see how each person's blood markers changed between tests? Most likely, but unconfirmed. The paper analyses 20,342 users who each had two or more blood tests, across 39 markers (2012–2023), and says its CSV holds the raw data behind that analysis. If so, you can compute each user's first-test value, later value and the change for every marker. It is unconfirmed because the CSV itself could not be opened to check its columns.
- **Actions:** at most a flag for whether a user made an Action Plan. The paper reports that only in summary tables (S8, S9). Action Plan uptake was 72%.
- **Advice text:** no.
- **Optimal ranges:** table S11 gives per-marker optimal-range definitions and their sources.

**Open question:** the CSV (S1 Data, 2.2 MB) could not be opened from the research environment, so its columns are unconfirmed. Download it and check the header row.

## Human Phenotype Project: lifestyle-to-blood model

A predictive model of how lifestyle and nutrition move blood tests can be derived from this cohort, and its own team has built one. Source: [HealthFormer, arXiv 2604.27899](https://arxiv.org/abs/2604.27899).

- HealthFormer is a model over 667 measurements per person, spanning blood markers, behavior and medication exposure, from 15,000+ multi-visit participants.
- On a held-out nutrition trial it reproduced individual six-month changes, with r = 0.78 for diastolic blood pressure. That is the only marker the abstract quantifies.
- Checked against 41 published trial comparisons, it got the direction right every time and landed inside the confidence interval in 30.

**Caveats:** the cohort is observational, so this is prediction, not proof of cause. The data is gated (controlled access), and the abstract does not say whether the model is released.

## Doctor-written text corpora

Two corpora of doctors replying to pasted lab values are downloadable today; the set closest to a wellness-panel action plan is not yet released. Figures are from a research agent unless marked checked.

| Source | What it holds | Status and licence |
| --- | --- | --- |
| [HealthCareMagic / iCliniq doctor Q&A](https://huggingface.co/datasets/lavita/ChatDoctor-HealthCareMagic-100k) | Patients paste lab values and platform doctors reply with next steps. 112,165 rows (checked). Keyword counts: about 1,350 each for hemoglobin and cholesterol, 1,170 for creatinine, 640 for TSH | Downloadable. No licence declared (checked), so legal review is needed before commercial use |
| [MedRedQA (Reddit AskDocs)](https://aclanthology.org/2023.ijcnlp-main.42) | About 51,000 questions answered by verified medical professionals. An [outside audit](https://arxiv.org/abs/2603.18294) found roughly 18% of a test sample involved lab results | Downloadable from [CSIRO](https://data.csiro.au/collection/csiro:62454). Non-commercial licence; suits evaluation, not shipped weights. Size and licence not confirmed first-hand |
| [Checkup2Action](https://arxiv.org/abs/2605.11533) | 2,000 real check-up reports with action cards naming the issue, priority, department and follow-up window (checked) | Not downloadable; email the authors |
| [NOHARM](https://arxiv.org/pdf/2512.01241) | 100 real Stanford e-consults with 4,249 candidate actions, each rated for appropriateness and harm by 29 physicians. Useful for calibrating clinician-style judges | Release status unclear |
| Lab interpretive-comment programmes (RCPAQAP, UK NEQAS) | Lab physicians write and peer-score advice on numeric panels, with an expert model comment per case | Participant-only; a licensing lead |
| HealthBench (OpenAI) | Only 82 of 3,692 consumer conversations involve lab results, per the same audit | Thin for labs |

Nothing wellness- or longevity-specific turned up beyond the synthetic biomarker benchmark ([biocypher/biochatter](https://github.com/biocypher/biochatter)).

## Patient-record datasets

NAMCS, CDC's survey of US doctor's-office visits, is the strongest downloadable find: fewer labs than NHANES, but the doctor's response is recorded by the clinic, not recalled by the patient.

### NAMCS (checked against CDC documentation)

- Each visit row can carry the patient's latest cholesterol, HDL, LDL, triglycerides, HbA1c, glucose and creatinine values, with the draw date ([2018 documentation](https://ftp.cdc.gov/pub/Health_Statistics/NCHS/dataset_documentation/namcs/doc2018-508.pdf)).
- The same row records what the doctor did: counselling on diet, exercise or weight reduction, drugs ordered or continued, and referral or return timing.
- 2016 has 13,165 visits and is a free download (agent-reported). Only 496 physicians contributed to the 2018 release, so 2016 is the one to use.
- CDC's [terms](https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/NAMCS/readme2018.txt) limit use to statistical analysis and forbid linking to identifiable data. They state no commercial ban (agent-reported).
- Limits: seven labs only, and no free-text notes.

### Other finds (agent-reported unless marked checked)

| Source | What links labs to action | Access |
| --- | --- | --- |
| [Checkup2Action](https://arxiv.org/abs/2605.11533) | Real check-up reports with action plans; ranked first by two agents | Not released; email the authors |
| [ACCORD](https://biolincc.nhlbi.nih.gov/studies/accord), SPRINT, COAG | Trials where lab values drove treatment. ACCORD has 10,251 diabetes patients (checked). In COAG each INR reading produced a warfarin dose change | Registered request; no commercial-use restriction listed for ACCORD (checked) |
| [GRADE](https://repository.niddk.nih.gov/study/151) | Insulin starts and the reasons insulin was not started | Request to NIDDK |
| [JMDC](https://www.jstage.jst.go.jp/article/ace/5/2/5_23008/_html/-char/en) (Japan) | Annual check-up values linked to later prescriptions, about 13 million people | Paid, commercial |
| [CPRD Aurum](https://academic.oup.com/ije/article/48/6/1740/5374844) (UK) | GP test results linked to prescriptions and referrals, about 19 million people | Paid licence plus protocol approval |
| [Synthea](https://github.com/synthetichealth/synthea) | Synthetic records where lab results trigger medication orders and care plans, each with a reason | Open, Apache-licensed; rule-driven, not real practice |
| [EHRSHOT](https://som-shahlab.github.io/ehrshot-website/docs/intro/dataset), MIMIC-IV | Real labs with prescriptions on one timeline (Stanford outpatients; inpatients) | Research-only licences |

**Dead ends:** the Taiwan, Korea and China check-up cohorts. Advice is given there but is not in the released data.

## Machine-readable rules

Several sources map a lab threshold to an action with provenance; the open-licence ones are narrow, and the broad UK tables need permission. Agent-reported unless marked checked.

| Source | Example rule | Format and licence |
| --- | --- | --- |
| [AHRQ CDS Connect statin logic](https://cds.ahrq.gov/node/21) (US government) | Adults 20–75 with LDL at or above 190 mg/dL: consider a statin (checked) | Executable CQL; status "experimental"; no licence stated (checked) |
| [UK retest intervals, RCPath G147](https://www.rcpath.org/static/253e8950-3721-4aa2-8ddd4bd94f73040e/g147_national-minimum_retesting_intervals_in_pathology.pdf) | HbA1c every two to six months in type 2 diabetes until stable, then six-monthly; roughly 325 rules (checked) | PDF tables; personal, non-commercial use only, so a product needs the college's sign-off (checked) |
| [UK critical results, RCPath G158](https://www.rcpath.org/asset/BB86B370-1545-4C5A-B5826A2C431934F5/) | Sodium under 120 mmol/L: phone within two hours; about 27 analytes | PDF table; same licence |
| [Fatty-liver primary-care pathway](https://doi.org/10.3389/fmed.2024.1383112) | FIB-4 under 1.3: lifestyle advice. 1.3 to 2.67: a scan. Above that: referral | Flowchart; CC BY |
| [EU permitted health claims](https://www.legislation.gov.uk/eur/2012/432/data.html) | 2 g a day of EPA and DHA for triglycerides | HTML table or Excel; regulator-vetted doses, not threshold-triggered |
| [WHO SMART antenatal care guide](https://build.fhir.org/ig/WorldHealthOrganization/smart-anc) | Haemoglobin under 110 g/L in pregnancy: daily iron and folic acid | FHIR and CQL; CC0. Wrong population, but the best open template of a lab-to-dose rule |
| [HL7 CKD example](https://build.fhir.org/ig/cqframework/cpg-example-ckd) | eGFR stage 4 or worse: renal panel every 3 months; high kidney-failure risk: nephrology referral | CQL; no licence stated |
| [Newcastle GP haematology guide](https://laboratories.newcastle-hospitals.nhs.uk/wp-content/uploads/2024/11/GP-Adult-haematology-guidelines-v10.pdf) | Platelets under 80 persisting over 4 months: refer | PDF; no licence statement |
| [openEHR guideline models](https://github.com/openEHR/gdl-guideline-models) | About 740 rule apps, mostly calculators (FIB-4, CKD-EPI, transferrin saturation) | Apache-2.0 |
| [Choosing Wisely Canada labs list](https://choosingwiselycanada.org/wp-content/uploads/2022/10/Choosing-Wisely-Canada-Labs-Recommendations-Full-List.pdf) | About 80 "don't test" statements, such as vitamin D in low-risk adults | PDF; licence not shown |

**Dead ends:**

- Arivale's recommendation table (Supplementary Table 4) could not be opened.
- NICE requires a paid licence for AI use.
- ADA, KDIGO and ESC publish PDFs only, with no computable release found.
- ARUP and Mayo testing algorithms are PDF flowcharts, all rights reserved.

## Combined ranking

No public dataset pairs wellness-panel results with physician-written plans, so the working set is three downloadable layers plus rules to grade against.

### Download today

| Layer | Source | What it gives |
| --- | --- | --- |
| Wide panel | NHANES 2017–20 | 8,209 adults, 57 reference-panel markers, self-reported advice, prescriptions |
| Clinician actions | NAMCS 2016 | 7 labs with same-visit counselling, drugs and referrals |
| Doctor language | HealthCareMagic | Thousands of replies to pasted lab values; licence unclear |
| Grading rules | CDS Connect, fatty-liver pathway, EU claims | Threshold-to-action rules with provenance |

### Worth an email

- Checkup2Action authors, for real check-up reports with action plans.
- ISB or the ELITE Portal, for Arivale.
- The ACCORD, SPRINT, COAG and GRADE trial repositories.
- The Royal College of Pathologists, for permission on its tables.
- The lab interpretive-comment programmes, RCPAQAP and UK NEQAS.

### Paid

- JMDC (Japan) and CPRD (UK).

### The gap

None of the three research passes found a public dataset of wellness-panel results paired with physician-written plans. A lab-testing provider's own clinician notes are that data, so public sources can only bootstrap a judge, not replace it.

## Terms

**CBC (complete blood count):** the standard blood test that counts and measures blood cells: red cells (plus hemoglobin and hematocrit, which show oxygen-carrying capacity), white cells (often broken down by type, such as neutrophils and lymphocytes) and platelets. Doctors use it to screen for anemia, infection, inflammation and clotting problems. It is the "Blood counts" row in the NHANES coverage table.

## Sources

Links sit beside each table above. "Checked" in the text means the page was opened directly; everything else was opened by one of three research agents and not re-verified.

**Opened directly**

- [NHANES snapshot of CDC public files, dated 2025-10-13](https://github.com/deepayan/nhanes-snapshot) (all counts)
- [NHANES 2017–March 2020 laboratory files](https://wwwn.cdc.gov/nchs/nhanes/search/datapage.aspx?Component=Laboratory&Cycle=2017-2020)
- [NHANES 2021–2023 laboratory files](https://wwwn.cdc.gov/nchs/nhanes/search/datapage.aspx?Component=Laboratory&Cycle=2021-2023)
- [Arivale, Nature Communications 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8196202/)
- [Arivale, Scientific Reports 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6497671)
- [InsideTracker, PLOS Digital Health 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13012459/)
- [HealthFormer, arXiv 2604.27899](https://arxiv.org/abs/2604.27899)
- [ChatDoctor HealthCareMagic-100k](https://huggingface.co/datasets/lavita/ChatDoctor-HealthCareMagic-100k)
- [Checkup2Action, arXiv 2605.11533](https://arxiv.org/abs/2605.11533)
- [NAMCS 2018 readme](https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/NAMCS/readme2018.txt)
- [ACCORD on BioLINCC](https://biolincc.nhlbi.nih.gov/studies/accord)
- [AHRQ CDS Connect statin artifact](https://cds.ahrq.gov/node/21)
- [RCPath minimum retesting intervals (G147)](https://www.rcpath.org/static/253e8950-3721-4aa2-8ddd4bd94f73040e/g147_national-minimum_retesting_intervals_in_pathology.pdf)

**Known only from search-result excerpts**

- Arivale figures from Nature Medicine 2023 and Cell Reports Medicine 2024 (metabolite, protein, lab-test and questionnaire counts), and the ELITE Portal subset size.
