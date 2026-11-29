#!/usr/bin/env python3
"""Idea 004: per label, average the probabilities of the HGB model (run 003)
and the logistic baseline (run 001). Each won on different labels, so a
plain mean is the cheapest way to take both.

Usage (this is exactly how the evaluator runs it):
    python predict.py --train TRAIN.csv --test TEST.csv --out predictions.csv --seed 0
"""
import argparse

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


def features(df: pd.DataFrame) -> pd.DataFrame:
    X = df.drop(columns=[c for c in ["row_id", *LABELS] if c in df.columns]).copy()
    X["sex"] = (X["sex"] == "M").astype(float)
    return X.astype(float)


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
        hgb = HistGradientBoostingClassifier(
            learning_rate=0.04, max_iter=300, max_leaf_nodes=15, min_samples_leaf=40,
            l2_regularization=1.0, early_stopping=False, random_state=args.seed,
        ).fit(Xtr[mask], y)
        logit = make_pipeline(
            SimpleImputer(strategy="median"), StandardScaler(),
            LogisticRegression(max_iter=3000, C=1.0, random_state=args.seed),
        ).fit(Xtr[mask], y)
        out[label] = 0.5 * hgb.predict_proba(Xte)[:, 1] + 0.5 * logit.predict_proba(Xte)[:, 1]
    out.to_csv(args.out, index=False)


if __name__ == "__main__":
    main()
