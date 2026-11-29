import json, sys
r=json.load(open(sys.argv[1]))
LABELS=["told_control_weight","told_increase_exercise","told_reduce_salt","told_reduce_fat_calories","told_take_chol_meds","told_prediabetes","rx_statin","rx_metformin"]
cfgs={f:[json.loads(c) for c in cs] for f,cs in r["configs"].items()}
CONFIG={}; MONO={}; WEIGHTS={}
for l in LABELS:
    CONFIG[l]={}
    for f in cfgs:
        s=r["scores"][f].get(l,{})
        bi=max(s,key=s.get); c=dict(cfgs[f][int(bi)])
        if r["extras"].get(f"{f}_bal:{l}",-1)>s[bi]: c["class_weight"]="balanced"
        CONFIG[l][f]=c
    hb=r["scores"]["hgb"][l]; hbi=max(hb,key=hb.get)
    if r["extras"].get(f"hgb_mono:{l}",-1)>hb[hbi]:
        MONO[l]={"told_prediabetes":["hba1c_pct","glucose_fasting_mg_dl"],"rx_metformin":["hba1c_pct","glucose_fasting_mg_dl"],"told_take_chol_meds":["total_chol_mg_dl","ldl_nih_mg_dl"],"rx_statin":["total_chol_mg_dl","ldl_nih_mg_dl"]}[l]
    WEIGHTS[l]=r["blend"][l]["weights"] if l in r.get("blend",{}) else {"hgb":.25,"logit":.25,"et":.25,"spl":.25}
out="CONFIG = "+json.dumps(CONFIG,indent=1)+"\nMONO = "+json.dumps(MONO,indent=1)+"\nWEIGHTS = "+json.dumps(WEIGHTS,indent=1)+"\n"
t=open(sys.argv[2]).read().replace("__CONFIG__",out); open(sys.argv[3],"w").write(t)
for l in LABELS: print(l, {f:CONFIG[l][f] for f in CONFIG[l]}, WEIGHTS[l], MONO.get(l))
