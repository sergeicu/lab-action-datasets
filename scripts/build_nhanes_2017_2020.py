#!/usr/bin/env python3
"""Build a one-row-per-adult NHANES 2017-March 2020 (pre-pandemic) table.

Each row holds a broad wellness-style lab panel, the self-reported
"did a doctor tell you to..." advice flags, diagnosis/treatment answers,
and the person's prescriptions. A summary of case counts and lab-to-action
pairs is printed at the end.

Source: CSV copies of the CDC public XPT files, from
https://github.com/deepayan/nhanes-snapshot (data/<TABLE>.csv.xz).
Files are cached in data/raw/ so they download once.

Usage:
    pip install pandas
    python scripts/build_nhanes_2017_2020.py            # writes data/nhanes_2017_2020_adults.csv
    python scripts/build_nhanes_2017_2020.py --out x.csv

Notes:
  * Counts are unweighted. Use WTMECPRP (exam) or WTSAFPRP (fasting
    subsample) for population estimates.
  * Advice answers (MCQ366A-D) are self-reported for the past 12 months and
    are not tied to a specific lab result.
"""
from __future__ import annotations

import argparse
import pathlib
import urllib.request

import pandas as pd

BASE = "https://raw.githubusercontent.com/deepayan/nhanes-snapshot/main/data/{}.csv.xz"
ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"

# table -> {nhanes_var: friendly_name}
LABS = {
    "P_CBC": {
        "LBXWBCSI": "wbc_k_ul", "LBXRBCSI": "rbc_m_ul", "LBXHGB": "hemoglobin_g_dl",
        "LBXHCT": "hematocrit_pct", "LBXMCVSI": "mcv_fl", "LBXMCHSI": "mch_pg",
        "LBXMC": "mchc_g_dl", "LBXRDW": "rdw_pct", "LBXPLTSI": "platelets_k_ul",
        "LBXMPSI": "mpv_fl", "LBXNEPCT": "neutrophils_pct", "LBXLYPCT": "lymphocytes_pct",
        "LBXMOPCT": "monocytes_pct", "LBXEOPCT": "eosinophils_pct", "LBXBAPCT": "basophils_pct",
    },
    "P_BIOPRO": {
        "LBXSAL": "albumin_g_dl", "LBXSAPSI": "alk_phos_u_l", "LBXSATSI": "alt_u_l",
        "LBXSASSI": "ast_u_l", "LBXSBU": "bun_mg_dl", "LBXSC3SI": "bicarbonate_mmol_l",
        "LBXSCA": "calcium_mg_dl", "LBXSCLSI": "chloride_mmol_l", "LBXSCK": "ck_u_l",
        "LBXSCR": "creatinine_mg_dl", "LBXSGB": "globulin_g_dl", "LBXSGL": "glucose_serum_mg_dl",
        "LBXSGTSI": "ggt_u_l", "LBXSIR": "iron_ug_dl", "LBXSLDSI": "ldh_u_l",
        "LBXSPH": "phosphorus_mg_dl", "LBXSKSI": "potassium_mmol_l", "LBXSNASI": "sodium_mmol_l",
        "LBXSTB": "bilirubin_total_mg_dl", "LBXSTP": "total_protein_g_dl", "LBXSUA": "uric_acid_mg_dl",
    },
    "P_TCHOL": {"LBXTC": "total_chol_mg_dl"},
    "P_HDL": {"LBDHDD": "hdl_mg_dl"},
    "P_TRIGLY": {"LBXTR": "triglycerides_mg_dl", "LBDLDL": "ldl_friedewald_mg_dl",
                 "LBDLDLN": "ldl_nih_mg_dl", "WTSAFPRP": "wt_fasting"},
    "P_GLU": {"LBXGLU": "glucose_fasting_mg_dl"},
    "P_INS": {"LBXIN": "insulin_uu_ml"},
    "P_GHB": {"LBXGH": "hba1c_pct"},
    "P_HSCRP": {"LBXHSCRP": "hscrp_mg_l"},
    "P_FERTIN": {"LBXFER": "ferritin_ng_ml"},
    "P_ALB_CR": {"URDACT": "urine_alb_creat_mg_g"},
}

QUESTIONS = {
    "P_MCQ": {
        "MCQ366A": "told_control_weight", "MCQ366B": "told_increase_exercise",
        "MCQ366C": "told_reduce_salt", "MCQ366D": "told_reduce_fat_calories",
        "MCQ371A": "doing_control_weight", "MCQ371B": "doing_increase_exercise",
        "MCQ371C": "doing_reduce_salt", "MCQ371D": "doing_reduce_fat_calories",
    },
    "P_BPQ": {
        "BPQ020": "told_high_bp", "BPQ040A": "told_take_bp_meds", "BPQ050A": "taking_bp_meds",
        "BPQ080": "told_high_chol", "BPQ090D": "told_take_chol_meds", "BPQ100D": "taking_chol_meds",
    },
    "P_DIQ": {
        "DIQ010": "told_diabetes", "DIQ160": "told_prediabetes",
        "DIQ050": "taking_insulin", "DIQ070": "taking_diabetes_pills",
    },
}

CORE = ["wbc_k_ul", "hemoglobin_g_dl", "platelets_k_ul", "creatinine_mg_dl", "alt_u_l",
        "total_chol_mg_dl", "hdl_mg_dl", "hba1c_pct", "hscrp_mg_l"]
FASTING = ["ldl_friedewald_mg_dl", "triglycerides_mg_dl", "glucose_fasting_mg_dl", "insulin_uu_ml"]
ADVICE = ["told_control_weight", "told_increase_exercise", "told_reduce_salt", "told_reduce_fat_calories"]


def load(table: str) -> pd.DataFrame:
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / f"{table}.csv.xz"
    if not path.exists():
        print(f"downloading {table}")
        urllib.request.urlretrieve(BASE.format(table), path)
    return pd.read_csv(path, low_memory=False)


def yes_no(s: pd.Series) -> pd.Series:
    """NHANES 1=Yes, 2=No, 3=borderline (DIQ010), 7/9=refused/don't know -> NA."""
    return s.map({1: 1, 2: 0, 3: 0}).astype("Int8")


def build() -> pd.DataFrame:
    demo = load("P_DEMO")[["SEQN", "RIAGENDR", "RIDAGEYR", "RIDRETH3", "INDFMPIR", "WTMECPRP"]]
    df = demo.rename(columns={"RIAGENDR": "sex", "RIDAGEYR": "age", "RIDRETH3": "race_eth",
                              "INDFMPIR": "income_poverty_ratio", "WTMECPRP": "wt_exam"})
    df["sex"] = df["sex"].map({1: "M", 2: "F"})

    for table, cols in {**LABS, **QUESTIONS}.items():
        t = load(table)[["SEQN", *cols]].rename(columns=cols)
        df = df.merge(t, on="SEQN", how="left")
    for cols in QUESTIONS.values():
        for c in cols.values():
            df[c] = yes_no(df[c])

    rx = load("P_RXQ_RX")
    rx = rx[rx["RXDDRUG"].fillna("").str.strip() != ""]
    drugs = rx.groupby("SEQN")["RXDDRUG"].apply(lambda s: "; ".join(sorted(set(s.str.upper()))))
    reasons = rx.groupby("SEQN")["RXDRSC1"].apply(lambda s: "; ".join(sorted(set(s.dropna().astype(str)))))
    df = df.merge(drugs.rename("rx_drugs"), on="SEQN", how="left")
    df = df.merge(reasons.rename("rx_icd10_reasons"), on="SEQN", how="left")
    d = df["rx_drugs"].fillna("")
    df["rx_count"] = d.apply(lambda x: len(x.split("; ")) if x else 0)
    df["rx_statin"] = d.str.contains("STATIN").astype("Int8")
    df["rx_metformin"] = d.str.contains("METFORMIN").astype("Int8")
    df["rx_insulin"] = d.str.contains("INSULIN").astype("Int8")
    df["rx_levothyroxine"] = d.str.contains("LEVOTHYROXINE").astype("Int8")

    df = df[df["age"] >= 18].copy()
    df["has_core_panel"] = df[CORE].notna().all(axis=1)
    df["has_fasting_panel"] = df[FASTING].notna().all(axis=1)
    df["answered_advice"] = df[ADVICE].notna().all(axis=1)
    df["any_advice"] = (df[ADVICE] == 1).any(axis=1)
    return df


def summary(df: pd.DataFrame) -> None:
    core = df[df.has_core_panel]
    print(f"\nadults: {len(df):,}")
    print(f"adults with core panel ({', '.join(CORE)}): {len(core):,}")
    print(f"  ...answered all 4 advice questions: {core.answered_advice.sum():,}")
    print(f"  ...received at least one piece of advice: {core.any_advice.sum():,}")
    print(f"  ...also have fasting LDL/TG/glucose/insulin: {core.has_fasting_panel.sum():,}")
    print(f"  ...have >=1 named prescription: {(core.rx_count > 0).sum():,}")

    def pair(label, mask, cols):
        sub = core[mask[core.index]]
        parts = ", ".join(f"{c}={int((sub[c] == 1).sum())}" for c in cols)
        print(f"  {label}: n={len(sub):,}; {parts}")

    print("\nlab -> action pairs among core-panel adults (unweighted):")
    pair("total chol >= 240", df.total_chol_mg_dl >= 240,
         ["told_take_chol_meds", "told_reduce_fat_calories", "told_increase_exercise"])
    pair("LDL >= 160", df.ldl_friedewald_mg_dl >= 160, ["told_take_chol_meds", "rx_statin"])
    pair("HbA1c 5.7-6.4, no diabetes dx",
         df.hba1c_pct.between(5.7, 6.4) & (df.told_diabetes != 1),
         ["told_prediabetes", "told_control_weight", "told_increase_exercise"])
    pair("HbA1c >= 6.5", df.hba1c_pct >= 6.5, ["told_diabetes", "taking_diabetes_pills", "taking_insulin"])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(ROOT / "data" / "nhanes_2017_2020_adults.csv"))
    args = ap.parse_args()
    df = build()
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.out, index=False)
    print(f"wrote {args.out} ({len(df):,} rows, {df.shape[1]} columns)")
    summary(df)


if __name__ == "__main__":
    main()
