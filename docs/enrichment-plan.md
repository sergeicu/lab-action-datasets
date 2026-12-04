# Plan: using lab data that has no clinician actions

Written 2026-11-26. The question: most public lab data (for example NHANES
2021–23) has no doctor note or referral. Can we use it anyway, either by
generating referrals synthetically and testing them against clinicians, or by
learning a patient-similarity space and transferring actions from similar
labelled patients?

**Short answer:** the first idea is the right backbone, with one correction.
The second is useful as a supporting tool, not as the predictor.

## The constraint both ideas hit

- **Labels exist for only a few markers.** NHANES has four generic advice
  questions plus medication; NAMCS has seven labs. No source has doctor actions
  for thyroid, hormones, nutrients or most of a full wellness panel. A model or a
  nearest-neighbour lookup can only transfer the labels that exist.
- **The labels record what happened, not what should happen.** In NHANES
  2017–20, only 131 of 314 people with LDL ≥ 160 said they were told to take
  medication, and only 406 of 2,119 in the prediabetes HbA1c range said they
  were told so. A model trained on that learns under-treatment and access to
  care.

## Idea 1: generate referrals, then compare with clinicians

Works if the synthetic referrals are treated as the answers being tested, not
as ground truth. The unlabelled data's value is as a supply of realistic cases.

- Clinicians label blind, before seeing any generated suggestion.
- At least two clinicians per case, to measure how much doctors disagree with
  each other. That agreement is the ceiling any system can reach.

## Idea 2: autoencoder and similar patients

Similar overall panels do not imply the same action: one badly abnormal value
is swamped by sixty normal ones. Actions are driven by a few abnormal markers
plus modifiers such as age and medication. So:

- Measure similarity on how far each marker is from its normal range, not raw
  values.
- Start with nearest-neighbour or PCA; use an autoencoder only if it beats them.
- A masked autoencoder is useful for one job: filling in markers a cycle did not
  measure, to build fuller wellness-style panels (plausible, not real values).

Similarity does help with: picking a diverse case set for clinicians,
retrieving similar labelled cases as context for the language model, spotting
unfamiliar cases, and spreading clinician labels to near neighbours.

## The plan

1. **Build the case set.** NHANES 2017–20 gives 8,209 adults with a full core
   panel (`scripts/build_nhanes_2017_2020.py`). Re-sample toward a younger,
   healthier mix, since people who buy wellness lab panels are not the general population.
2. **Generate actions three independent ways.** Guideline rules; a "usual care"
   model trained on the NHANES and NAMCS labels; and a language model with
   retrieved similar cases.
3. **Mine the disagreements.** Cases where the three disagree are the hard ones.
   Send those plus a random sample to clinicians, blind.
4. **Calibrate the judges.** Clinician labels become the gold set. Tune AI judges
   until they agree with clinicians about as often as clinicians agree with each
   other, then let the judges grade everything.
5. **Keep it running.** New cases get embedded; unfamiliar ones go to
   clinicians; the whole set is re-graded when the model changes.

Steps 3–5 are the continuous-evaluation loop. In a production system, its own clinician
notes would replace the public labels, so this public version is a demo of the
method.

**Main risk:** clinician time. A few hundred cases with two reviewers each is an
assumption for a credible first gold set, not a calculated number.
