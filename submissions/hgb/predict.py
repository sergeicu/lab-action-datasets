#!/usr/bin/env python3
"""Idea 003: one HistGradientBoostingClassifier per label on the raw columns.

Trees handle the fasting-only NaNs natively (no imputer), so missingness
is available to the model as its own branch. Conservative depth/leaf settings
because there are only ~5.7k rows.

Usage (this is exactly how the evaluator runs it):
    python predict.py --train TRAIN.csv --test TEST.csv --out predictions.csv --seed 0
"""
import argparse

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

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
        model = HistGradientBoostingClassifier(
            learning_rate=0.04,
            max_iter=300,
            max_leaf_nodes=15,
            min_samples_leaf=40,
            l2_regularization=1.0,
            early_stopping=False,
            random_state=args.seed,
        )
        model.fit(Xtr[mask], train.loc[mask, label].astype(int))
        out[label] = model.predict_proba(Xte)[:, 1]
    out.to_csv(args.out, index=False)


if __name__ == "__main__":
    main()
