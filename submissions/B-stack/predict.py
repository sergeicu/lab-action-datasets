#!/usr/bin/env python3
"""Idea B-021: two-stage stacking across labels.

Stage 1: per label, HGB + logistic (as in hgb-logit-blend), with 5-fold
out-of-fold predictions on train.  Stage 2: per label, a logistic regression on
[all 16 base OOF predictions (logit-transformed) + age + sex + any-advice OOF].
Stage-1 models are refit on full train to produce test base predictions.
Final = 0.5 * stacked + 0.5 * plain blend (guard against overfitting stage 2).
"""
import argparse

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

LABELS = [
    "told_control_weight", "told_increase_exercise", "told_reduce_salt", "told_reduce_fat_calories",
    "told_take_chol_meds", "told_prediabetes", "rx_statin", "rx_metformin",
]
ADVICE = LABELS[:4]
STACK_W = 0.5


def features(df):
    X = df.drop(columns=[c for c in ["row_id", *LABELS, "any_advice"] if c in df.columns]).copy()
    X["sex"] = (X["sex"] == "M").astype(float)
    return X.astype(float)


def make_hgb(seed):
    return HistGradientBoostingClassifier(
        learning_rate=0.04, max_iter=300, max_leaf_nodes=15, min_samples_leaf=40,
        l2_regularization=1.0, early_stopping=False, random_state=seed)


def make_logit(seed):
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                         LogisticRegression(max_iter=3000, C=1.0, random_state=seed))


def base_fit_predict(Xa, ya, Xb, seed):
    h = make_hgb(seed).fit(Xa, ya)
    l = make_logit(seed).fit(Xa, ya)
    return h.predict_proba(Xb)[:, 1], l.predict_proba(Xb)[:, 1]


def logit(p):
    p = np.clip(p, 1e-5, 1 - 1e-5)
    return np.log(p / (1 - p))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", required=True)
    ap.add_argument("--test", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    seed = args.seed
    np.random.seed(seed)

    train = pd.read_csv(args.train)
    test = pd.read_csv(args.test)
    adv = train[ADVICE]
    train["any_advice"] = np.where(adv.notna().any(axis=1), (adv == 1).any(axis=1).astype(float), np.nan)
    targets = LABELS + ["any_advice"]
    Xtr, Xte = features(train), features(test)
    n, m = len(Xtr), len(Xte)

    # Stage 1: OOF on train, full fit for test.
    oof = {}
    tst = {}
    for t in targets:
        mask = train[t].notna().values
        y = train.loc[mask, t].astype(int).values
        Xm = Xtr[mask]
        oh = np.full(n, np.nan); ol = np.full(n, np.nan)
        skf = StratifiedKFold(5, shuffle=True, random_state=seed)
        idx = np.where(mask)[0]
        for tr_i, va_i in skf.split(Xm, y):
            ph, pl = base_fit_predict(Xm.iloc[tr_i], y[tr_i], Xm.iloc[va_i], seed)
            oh[idx[va_i]] = ph; ol[idx[va_i]] = pl
        # rows where label is missing: predict with full model (so the feature exists for every row)
        h = make_hgb(seed).fit(Xm, y); l = make_logit(seed).fit(Xm, y)
        miss = ~mask
        if miss.any():
            oh[miss] = h.predict_proba(Xtr[miss])[:, 1]; ol[miss] = l.predict_proba(Xtr[miss])[:, 1]
        oof[t] = (oh, ol)
        tst[t] = (h.predict_proba(Xte)[:, 1], l.predict_proba(Xte)[:, 1])

    def stack_feats(d, X):
        cols = []
        for t in targets:
            cols.append(logit(d[t][0])); cols.append(logit(d[t][1]))
        cols.append(X["age"].values); cols.append(X["sex"].values)
        return np.column_stack(cols)

    Str, Ste = stack_feats(oof, Xtr), stack_feats(tst, Xte)

    out = pd.DataFrame({"row_id": test["row_id"]})
    for t in LABELS:
        mask = train[t].notna().values
        y = train.loc[mask, t].astype(int).values
        meta = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, C=0.3, random_state=seed))
        meta.fit(Str[mask], y)
        p_stack = meta.predict_proba(Ste)[:, 1]
        p_blend = 0.5 * tst[t][0] + 0.5 * tst[t][1]
        out[t] = STACK_W * p_stack + (1 - STACK_W) * p_blend
    out.to_csv(args.out, index=False)


if __name__ == "__main__":
    main()
