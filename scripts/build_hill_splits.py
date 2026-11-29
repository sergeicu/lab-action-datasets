#!/usr/bin/env python3
"""Build the train / dev / final splits for the lab-to-action hill.

Reads data/nhanes_2017_2020_adults.csv (from scripts/build_nhanes_2017_2020.py),
keeps adults with the full core panel, and writes:

  .autolab/hills/lab-to-action/data/train.csv      70%  features + labels, public
  .autolab/hills/lab-to-action/private/dev.csv     15%  features + labels, held out, scored by `hills eval`
  .autolab/hills/lab-to-action/private/final.csv   15%  features + labels, held out, scored by `hills eval --final`

Row ids are random so they do not map back to NHANES SEQN.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "nhanes_2017_2020_adults.csv"
HILL = ROOT / ".autolab" / "hills" / "lab-to-action"
SEED = 20261129

LABS = [
    "wbc_k_ul", "rbc_m_ul", "hemoglobin_g_dl", "hematocrit_pct", "mcv_fl", "mch_pg", "mchc_g_dl",
    "rdw_pct", "platelets_k_ul", "mpv_fl", "neutrophils_pct", "lymphocytes_pct", "monocytes_pct",
    "eosinophils_pct", "basophils_pct", "albumin_g_dl", "alk_phos_u_l", "alt_u_l", "ast_u_l",
    "bun_mg_dl", "bicarbonate_mmol_l", "calcium_mg_dl", "chloride_mmol_l", "ck_u_l",
    "creatinine_mg_dl", "globulin_g_dl", "glucose_serum_mg_dl", "ggt_u_l", "iron_ug_dl", "ldh_u_l",
    "phosphorus_mg_dl", "potassium_mmol_l", "sodium_mmol_l", "bilirubin_total_mg_dl",
    "total_protein_g_dl", "uric_acid_mg_dl", "total_chol_mg_dl", "hdl_mg_dl", "triglycerides_mg_dl",
    "ldl_friedewald_mg_dl", "ldl_nih_mg_dl", "glucose_fasting_mg_dl", "insulin_uu_ml", "hba1c_pct",
    "hscrp_mg_l", "ferritin_ng_ml", "urine_alb_creat_mg_g",
]
FEATURES = ["age", "sex", *LABS]
LABELS = [
    "told_control_weight", "told_increase_exercise", "told_reduce_salt", "told_reduce_fat_calories",
    "told_take_chol_meds", "told_prediabetes", "rx_statin", "rx_metformin",
]


def main() -> None:
    df = pd.read_csv(SRC, low_memory=False)
    df = df[df["has_core_panel"]].copy()
    rng = np.random.default_rng(SEED)
    df = df.iloc[rng.permutation(len(df))].reset_index(drop=True)
    df["row_id"] = rng.permutation(len(df)) + 100000
    cols = ["row_id", *FEATURES, *LABELS]
    out = df[cols].copy()
    for c in LABELS:
        out[c] = out[c].astype("Int8")

    n = len(out)
    n_train = int(round(n * 0.70))
    n_dev = int(round(n * 0.15))
    parts = {
        HILL / "data" / "train.csv": out.iloc[:n_train],
        HILL / "private" / "dev.csv": out.iloc[n_train:n_train + n_dev],
        HILL / "private" / "final.csv": out.iloc[n_train + n_dev:],
    }
    for path, part in parts.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        part.sort_values("row_id").to_csv(path, index=False)
        print(f"{path.relative_to(ROOT)}: {len(part):,} rows, {part.shape[1]} columns")


if __name__ == "__main__":
    main()
