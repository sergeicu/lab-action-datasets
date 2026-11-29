#!/usr/bin/env python3
"""Idea 013 (direction A): run 012's clinical features, with the HGB half of
the blend bagged over 3 seeds (lr 0.03, 500 iters, l2 2.0) to cut variance. Run 011 of this code was killed by CPU contention from
other evaluations on the machine, so threads are capped at 2 here.

Added features: missingness indicators for the fasting-only labs (about half
the rows are blank), non-HDL cholesterol, TG/HDL, LDL/HDL, total/HDL, AST/ALT,
CKD-EPI 2021 eGFR, BUN/creatinine, albumin/globulin, HOMA-IR, log-transforms of
skewed labs, and age bins. Models are unchanged from 004.

Usage (this is exactly how the evaluator runs it):
    python predict.py --train TRAIN.csv --test TEST.csv --out predictions.csv --seed 0
"""
import argparse
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

LABELS = [
    "told_control_weight", "told_increase_exercise", "told_reduce_salt", "told_reduce_fat_calories",
    "told_take_chol_meds", "told_prediabetes", "rx_statin", "rx_metformin",
]

FASTING = ["glucose_fasting_mg_dl", "insulin_uu_ml", "ldl_friedewald_mg_dl", "ldl_nih_mg_dl", "triglycerides_mg_dl"]
SKEWED = ["triglycerides_mg_dl", "insulin_uu_ml", "hscrp_mg_l", "ferritin_ng_ml", "urine_alb_creat_mg_g",
          "alt_u_l", "ast_u_l", "ggt_u_l", "ck_u_l", "alk_phos_u_l", "glucose_serum_mg_dl", "glucose_fasting_mg_dl"]


def egfr_ckdepi_2021(scr: pd.Series, age: pd.Series, male: pd.Series) -> pd.Series:
    kappa = np.where(male == 1, 0.9, 0.7)
    alpha = np.where(male == 1, -0.302, -0.241)
    r = scr / kappa
    g = 142 * np.minimum(r, 1) ** alpha * np.maximum(r, 1) ** -1.200 * 0.9938 ** age
    return g * np.where(male == 1, 1.0, 1.012)


def features(df: pd.DataFrame) -> pd.DataFrame:
    X = df.drop(columns=[c for c in ["row_id", *LABELS] if c in df.columns]).copy()
    X["sex"] = (X["sex"] == "M").astype(float)
    X = X.astype(float)
    X["fasting_missing"] = X["glucose_fasting_mg_dl"].isna().astype(float)
    eps = 1e-3
    X["non_hdl"] = X["total_chol_mg_dl"] - X["hdl_mg_dl"]
    X["tg_hdl"] = X["triglycerides_mg_dl"] / (X["hdl_mg_dl"] + eps)
    X["ldl_hdl"] = X["ldl_nih_mg_dl"] / (X["hdl_mg_dl"] + eps)
    X["tc_hdl"] = X["total_chol_mg_dl"] / (X["hdl_mg_dl"] + eps)
    X["ast_alt"] = X["ast_u_l"] / (X["alt_u_l"] + eps)
    X["egfr"] = egfr_ckdepi_2021(X["creatinine_mg_dl"], X["age"], X["sex"])
    X["bun_creat"] = X["bun_mg_dl"] / (X["creatinine_mg_dl"] + eps)
    X["alb_glob"] = X["albumin_g_dl"] / (X["globulin_g_dl"] + eps)
    X["homa_ir"] = X["glucose_fasting_mg_dl"] * X["insulin_uu_ml"] / 405.0
    X["nlr"] = X["neutrophils_pct"] / (X["lymphocytes_pct"] + eps)
    X["age_bin"] = np.floor(X["age"] / 10.0)
    X["age_ge_40"] = (X["age"] >= 40).astype(float)
    X["age_ge_65"] = (X["age"] >= 65).astype(float)
    for c in SKEWED + ["homa_ir", "tg_hdl"]:
        X["log_" + c] = np.log1p(X[c].clip(lower=0))
    return X


def fit_predict(Xtr, y, Xte, seed):
    hgb = np.mean([
        HistGradientBoostingClassifier(
            learning_rate=0.03, max_iter=500, max_leaf_nodes=15, min_samples_leaf=40,
            l2_regularization=2.0, early_stopping=False, random_state=seed + k,
        ).fit(Xtr, y).predict_proba(Xte)[:, 1]
        for k in range(3)
    ], axis=0)
    logit = make_pipeline(
        SimpleImputer(strategy="median"), StandardScaler(),
        LogisticRegression(max_iter=3000, C=1.0, random_state=seed),
    ).fit(Xtr, y)
    return 0.5 * hgb + 0.5 * logit.predict_proba(Xte)[:, 1]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", required=True)
    ap.add_argument("--test", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    np.random.seed(args.seed)

    train = pd.read_csv(args.train)
    test = pd.read_csv(args.test)
    Xtr, Xte = features(train), features(test)

    out = pd.DataFrame({"row_id": test["row_id"]})
    for label in LABELS:
        mask = train[label].notna()
        y = train.loc[mask, label].astype(int)
        out[label] = fit_predict(Xtr[mask], y, Xte, args.seed)
    out.to_csv(args.out, index=False)


if __name__ == "__main__":
    main()
