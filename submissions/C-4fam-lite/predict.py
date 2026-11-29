#!/usr/bin/env python3
"""Idea 032 (direction C): four-family blend, weights tilted toward the two
families that won 5-fold CV on train (ExtraTrees and spline-logit), 2 threads.
HGB + logistic (the 004 blend) plus ExtraTrees (500 trees, min_samples_leaf 8)
and a logistic regression on cubic-spline-transformed features. Skewed labs
are log1p-transformed first. Equal weights; 5-fold CV on train showed ET and
spline-logit each beat HGB and logit alone on the 'told_*' labels.

    python predict.py --train TRAIN.csv --test TEST.csv --out predictions.csv --seed 0
"""
import argparse
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier, HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer, StandardScaler

LABELS = [
    "told_control_weight", "told_increase_exercise", "told_reduce_salt", "told_reduce_fat_calories",
    "told_take_chol_meds", "told_prediabetes", "rx_statin", "rx_metformin",
]
SKEW = [
    "triglycerides_mg_dl", "hscrp_mg_l", "ferritin_ng_ml", "insulin_uu_ml", "alt_u_l", "ggt_u_l",
    "ast_u_l", "alk_phos_u_l", "urine_alb_creat_mg_g", "ck_u_l", "glucose_serum_mg_dl",
    "glucose_fasting_mg_dl", "ldh_u_l", "bilirubin_total_mg_dl",
]
WEIGHTS = {"hgb": 0.15, "logit": 0.10, "et": 0.35, "spl": 0.40}


def features(df: pd.DataFrame) -> pd.DataFrame:
    X = df.drop(columns=[c for c in ["row_id", *LABELS] if c in df.columns]).copy()
    X["sex"] = (X["sex"] == "M").astype(float)
    X = X.astype(float)
    for c in SKEW:
        X[c] = np.log1p(X[c].clip(lower=0))
    return X


def families(seed: int) -> dict:
    return {
        "hgb": HistGradientBoostingClassifier(
            learning_rate=0.04, max_iter=300, max_leaf_nodes=15, min_samples_leaf=40,
            l2_regularization=1.0, early_stopping=False, random_state=seed),
        "logit": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                               LogisticRegression(max_iter=3000, C=1.0)),
        "et": make_pipeline(SimpleImputer(strategy="median"),
                            ExtraTreesClassifier(n_estimators=300, min_samples_leaf=8, max_features=0.5,
                                                 n_jobs=2, random_state=seed)),
        "spl": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                             SplineTransformer(n_knots=5, degree=3),
                             LogisticRegression(max_iter=5000, C=0.1)),
    }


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
        p = np.zeros(len(test))
        for name, model in families(args.seed).items():
            p += WEIGHTS[name] * model.fit(Xtr[mask], y).predict_proba(Xte)[:, 1]
        out[label] = np.clip(p, 0, 1)
    out.to_csv(args.out, index=False)


if __name__ == "__main__":
    main()
