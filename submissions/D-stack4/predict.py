#!/usr/bin/env python3
"""Idea D (041): B-stack + C-4fam combined.

Stage 1: per target (8 labels + "any advice" auxiliary), four families
(HGB, logistic, ExtraTrees, spline-logistic) on clinical-engineered features,
5-fold out-of-fold predictions on train; test predictions = mean of fold models.
Stage 2: per label, logistic regression on logit-transformed base predictions
(36 columns) + age + sex.  Final = STACK_W * stacked + (1 - STACK_W) * plain
four-family average.  Optionally bagged over fold-split seeds.

    python predict.py --train TRAIN.csv --test TEST.csv --out predictions.csv --seed 0
"""
import argparse
import os
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "3"

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier, HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer, StandardScaler

LABELS = [
    "told_control_weight", "told_increase_exercise", "told_reduce_salt", "told_reduce_fat_calories",
    "told_take_chol_meds", "told_prediabetes", "rx_statin", "rx_metformin",
]
ADVICE = LABELS[:4]
TARGETS = LABELS + ["any_advice"]
FAMS = ["hgb", "logit", "et", "spl"]
SKEW = [
    "triglycerides_mg_dl", "hscrp_mg_l", "ferritin_ng_ml", "insulin_uu_ml", "alt_u_l", "ggt_u_l",
    "ast_u_l", "alk_phos_u_l", "urine_alb_creat_mg_g", "ck_u_l", "glucose_serum_mg_dl",
    "glucose_fasting_mg_dl", "ldh_u_l", "bilirubin_total_mg_dl", "homa_ir", "tg_hdl",
]
N_FOLDS = 5
BAG_SEEDS = 2
STACK_W = 0.5
META_C = 0.1
N_JOBS = 3


def egfr_ckdepi_2021(scr, age, male):
    kappa = np.where(male == 1, 0.9, 0.7)
    alpha = np.where(male == 1, -0.302, -0.241)
    r = scr / kappa
    g = 142 * np.minimum(r, 1) ** alpha * np.maximum(r, 1) ** -1.200 * 0.9938 ** age
    return g * np.where(male == 1, 1.0, 1.012)


def features(df):
    X = df.drop(columns=[c for c in ["row_id", *LABELS, "any_advice"] if c in df.columns]).copy()
    X["sex"] = (X["sex"] == "M").astype(float)
    X = X.astype(float)
    eps = 1e-3
    X["fasting_missing"] = X["glucose_fasting_mg_dl"].isna().astype(float)
    X["non_hdl"] = X["total_chol_mg_dl"] - X["hdl_mg_dl"]
    X["tg_hdl"] = X["triglycerides_mg_dl"] / (X["hdl_mg_dl"] + eps)
    X["ldl_hdl"] = X["ldl_nih_mg_dl"] / (X["hdl_mg_dl"] + eps)
    X["ast_alt"] = X["ast_u_l"] / (X["alt_u_l"] + eps)
    X["egfr"] = egfr_ckdepi_2021(X["creatinine_mg_dl"], X["age"], X["sex"])
    X["bun_creat"] = X["bun_mg_dl"] / (X["creatinine_mg_dl"] + eps)
    X["alb_glob"] = X["albumin_g_dl"] / (X["globulin_g_dl"] + eps)
    X["homa_ir"] = X["glucose_fasting_mg_dl"] * X["insulin_uu_ml"] / 405.0
    for c in SKEW:
        X[c] = np.log1p(X[c].clip(lower=0))
    return X


def families(seed):
    return {
        "hgb": HistGradientBoostingClassifier(
            learning_rate=0.08, max_iter=150, max_leaf_nodes=15, min_samples_leaf=40,
            l2_regularization=1.0, early_stopping=False, random_state=seed),
        "logit": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                               LogisticRegression(max_iter=3000, C=1.0)),
        "et": make_pipeline(SimpleImputer(strategy="median"),
                            ExtraTreesClassifier(n_estimators=250, min_samples_leaf=8, max_features=0.5,
                                                 n_jobs=N_JOBS, random_state=seed)),
        "spl": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                             SplineTransformer(n_knots=5, degree=3),
                             LogisticRegression(max_iter=2000, C=0.1)),
    }


def logit(p):
    p = np.clip(p, 1e-5, 1 - 1e-5)
    return np.log(p / (1 - p))


def stage1(train, Xtr, Xte, seed, fams=FAMS, verbose=False):
    """Returns oof[t][f] (n_train,) and tst[t][f] (n_test,)."""
    n, m = len(Xtr), len(Xte)
    oof, tst = {}, {}
    for t in TARGETS:
        mask = train[t].notna().values
        y = train.loc[mask, t].astype(int).values
        idx = np.where(mask)[0]
        Xm = Xtr.iloc[idx]
        Xrest = pd.concat([Xte, Xtr[~mask]])
        oof[t] = {f: np.full(n, np.nan) for f in fams}
        rest = {f: np.zeros(len(Xrest)) for f in fams}
        skf = StratifiedKFold(N_FOLDS, shuffle=True, random_state=seed)
        t0 = time.time()
        for tr_i, va_i in skf.split(Xm, y):
            for f, model in families(seed).items():
                if f not in fams:
                    continue
                model.fit(Xm.iloc[tr_i], y[tr_i])
                oof[t][f][idx[va_i]] = model.predict_proba(Xm.iloc[va_i])[:, 1]
                rest[f] += model.predict_proba(Xrest)[:, 1] / N_FOLDS
        for f in fams:
            oof[t][f][~mask] = rest[f][m:]
        tst[t] = {f: rest[f][:m] for f in fams}
        if verbose:
            print(f"  {t}: {time.time() - t0:.1f}s", flush=True)
    return oof, tst


def stack_feats(d, X, fams=FAMS):
    cols = [logit(d[t][f]) for t in TARGETS for f in fams]
    cols += [X["age"].values, X["sex"].values]
    return np.column_stack(cols)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", required=True)
    ap.add_argument("--test", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()
    seed = args.seed
    np.random.seed(seed)

    train = pd.read_csv(args.train)
    test = pd.read_csv(args.test)
    adv = train[ADVICE]
    train["any_advice"] = np.where(adv.notna().any(axis=1), (adv == 1).any(axis=1).astype(float), np.nan)
    Xtr, Xte = features(train), features(test)

    out = pd.DataFrame({"row_id": test["row_id"]})
    acc = {t: np.zeros(len(test)) for t in LABELS}
    for b in range(BAG_SEEDS):
        s = seed + 1000 * b
        oof, tst = stage1(train, Xtr, Xte, s, verbose=args.verbose)
        Str, Ste = stack_feats(oof, Xtr), stack_feats(tst, Xte)
        for t in LABELS:
            mask = train[t].notna().values
            y = train.loc[mask, t].astype(int).values
            meta = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, C=META_C))
            meta.fit(Str[mask], y)
            p_stack = meta.predict_proba(Ste)[:, 1]
            p_blend = np.mean([tst[t][f] for f in FAMS], axis=0)
            acc[t] += (STACK_W * p_stack + (1 - STACK_W) * p_blend) / BAG_SEEDS
    for t in LABELS:
        out[t] = np.clip(acc[t], 0, 1)
    out.to_csv(args.out, index=False)


if __name__ == "__main__":
    main()
