#!/usr/bin/env python3
"""Idea 05x (direction E): per-label tuned four-family blend.
Same four families as C-4fam (HGB, logit, ExtraTrees, spline-logit on log1p-skewed
labs), but hyperparameters chosen per label by an offline random search scored with
3-fold OOF AUROC on train (search.py, results in search_out.json), plus per-label
blend weights found by coordinate ascent on the OOF predictions. Configs are frozen
below as constants so this file is self-contained and fast.

    python predict.py --train TRAIN.csv --test TEST.csv --out predictions.csv --seed 0
"""
import os
os.environ["OMP_NUM_THREADS"] = "3"
os.environ["OPENBLAS_NUM_THREADS"] = "3"
os.environ["MKL_NUM_THREADS"] = "3"
import argparse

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

# ---- chosen per label by search.py (3-fold OOF AUROC on train) ----
CONFIG = {
 "told_control_weight": {
  "hgb": {
   "learning_rate": 0.027,
   "max_iter": 400,
   "max_leaf_nodes": 7,
   "min_samples_leaf": 60,
   "l2_regularization": 4.79
  },
  "et": {
   "n_estimators": 500,
   "min_samples_leaf": 8,
   "max_features": 0.5
  },
  "logit": {
   "C": 0.01
  },
  "spl": {
   "n_knots": 6,
   "C": 0.1
  }
 },
 "told_increase_exercise": {
  "hgb": {
   "learning_rate": 0.027,
   "max_iter": 400,
   "max_leaf_nodes": 7,
   "min_samples_leaf": 60,
   "l2_regularization": 4.79
  },
  "et": {
   "n_estimators": 500,
   "min_samples_leaf": 8,
   "max_features": 0.5
  },
  "logit": {
   "C": 0.01
  },
  "spl": {
   "n_knots": 4,
   "C": 0.1
  }
 },
 "told_reduce_salt": {
  "hgb": {
   "learning_rate": 0.027,
   "max_iter": 400,
   "max_leaf_nodes": 7,
   "min_samples_leaf": 60,
   "l2_regularization": 4.79
  },
  "et": {
   "n_estimators": 500,
   "min_samples_leaf": 8,
   "max_features": 0.5
  },
  "logit": {
   "C": 3.0
  },
  "spl": {
   "n_knots": 6,
   "C": 0.03
  }
 },
 "told_reduce_fat_calories": {
  "hgb": {
   "learning_rate": 0.027,
   "max_iter": 400,
   "max_leaf_nodes": 7,
   "min_samples_leaf": 60,
   "l2_regularization": 4.79
  },
  "et": {
   "n_estimators": 800,
   "min_samples_leaf": 3,
   "max_features": 0.4
  },
  "logit": {
   "C": 3.0
  },
  "spl": {
   "n_knots": 8,
   "C": 0.1
  }
 },
 "told_take_chol_meds": {
  "hgb": {
   "learning_rate": 0.031,
   "max_iter": 150,
   "max_leaf_nodes": 15,
   "min_samples_leaf": 60,
   "l2_regularization": 4.0
  },
  "et": {
   "n_estimators": 800,
   "min_samples_leaf": 3,
   "max_features": 0.4
  },
  "logit": {
   "C": 0.03
  },
  "spl": {
   "n_knots": 4,
   "C": 0.3
  }
 },
 "told_prediabetes": {
  "hgb": {
   "learning_rate": 0.031,
   "max_iter": 150,
   "max_leaf_nodes": 15,
   "min_samples_leaf": 60,
   "l2_regularization": 4.0
  },
  "et": {
   "n_estimators": 300,
   "min_samples_leaf": 15,
   "max_features": 0.6
  },
  "logit": {
   "C": 0.01,
   "class_weight": "balanced"
  },
  "spl": {
   "n_knots": 4,
   "C": 0.3
  }
 },
 "rx_statin": {
  "hgb": {
   "learning_rate": 0.027,
   "max_iter": 400,
   "max_leaf_nodes": 7,
   "min_samples_leaf": 60,
   "l2_regularization": 4.79
  },
  "et": {
   "n_estimators": 800,
   "min_samples_leaf": 3,
   "max_features": 0.4
  },
  "logit": {
   "C": 0.1
  },
  "spl": {
   "n_knots": 5,
   "C": 0.3
  }
 },
 "rx_metformin": {
  "hgb": {
   "learning_rate": 0.031,
   "max_iter": 150,
   "max_leaf_nodes": 15,
   "min_samples_leaf": 60,
   "l2_regularization": 4.0
  },
  "et": {
   "n_estimators": 500,
   "min_samples_leaf": 8,
   "max_features": 0.8
  },
  "logit": {
   "C": 0.01,
   "class_weight": "balanced"
  },
  "spl": {
   "n_knots": 8,
   "C": 0.1
  }
 }
}
MONO = {
 "told_prediabetes": [
  "hba1c_pct",
  "glucose_fasting_mg_dl"
 ],
 "rx_metformin": [
  "hba1c_pct",
  "glucose_fasting_mg_dl"
 ]
}
WEIGHTS = {
 "told_control_weight": {
  "hgb": 0.207,
  "et": 0.419,
  "logit": 0.0,
  "spl": 0.374
 },
 "told_increase_exercise": {
  "hgb": 0.0,
  "et": 0.519,
  "logit": 0.1,
  "spl": 0.38
 },
 "told_reduce_salt": {
  "hgb": 0.201,
  "et": 0.241,
  "logit": 0.201,
  "spl": 0.358
 },
 "told_reduce_fat_calories": {
  "hgb": 0.0,
  "et": 0.423,
  "logit": 0.192,
  "spl": 0.385
 },
 "told_take_chol_meds": {
  "hgb": 0.192,
  "et": 0.371,
  "logit": 0.0,
  "spl": 0.436
 },
 "told_prediabetes": {
  "hgb": 0.0,
  "et": 0.68,
  "logit": 0.109,
  "spl": 0.211
 },
 "rx_statin": {
  "hgb": 0.214,
  "et": 0.359,
  "logit": 0.214,
  "spl": 0.214
 },
 "rx_metformin": {
  "hgb": 0.455,
  "et": 0.473,
  "logit": 0.036,
  "spl": 0.036
 }
}



def features(df: pd.DataFrame) -> pd.DataFrame:
    X = df.drop(columns=[c for c in ["row_id", *LABELS] if c in df.columns]).copy()
    X["sex"] = (X["sex"] == "M").astype(float)
    X = X.astype(float)
    for c in SKEW:
        X[c] = np.log1p(X[c].clip(lower=0))
    return X


def build(fam: str, cfg: dict, seed: int, cols: list, label: str):
    cfg = dict(cfg)
    cw = cfg.pop("class_weight", None)
    if fam == "hgb":
        mono = None
        if MONO.get(label):
            mono = [1 if c in MONO[label] else 0 for c in cols]
        return HistGradientBoostingClassifier(early_stopping=False, random_state=seed,
                                              monotonic_cst=mono, class_weight=cw, **cfg)
    if fam == "et":
        return make_pipeline(SimpleImputer(strategy="median"),
                             ExtraTreesClassifier(n_jobs=3, random_state=seed, class_weight=cw, **cfg))
    if fam == "logit":
        return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                             LogisticRegression(max_iter=3000, class_weight=cw, **cfg))
    if fam == "spl":
        k = cfg.pop("n_knots")
        return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                             SplineTransformer(n_knots=k, degree=3),
                             LogisticRegression(max_iter=5000, class_weight=cw, **cfg))
    raise ValueError(fam)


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
    cols = list(Xtr.columns)

    out = pd.DataFrame({"row_id": test["row_id"]})
    for label in LABELS:
        mask = train[label].notna()
        y = train.loc[mask, label].astype(int)
        p = np.zeros(len(test))
        for fam, w in WEIGHTS[label].items():
            if w <= 0:
                continue
            model = build(fam, CONFIG[label][fam], args.seed, cols, label)
            p += w * model.fit(Xtr[mask], y).predict_proba(Xte)[:, 1]
        out[label] = np.clip(p, 0, 1)
    out.to_csv(args.out, index=False)


if __name__ == "__main__":
    main()
