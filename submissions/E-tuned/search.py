"""Offline per-label random search, 3-fold OOF AUROC on train. Writes results to search_out.json."""
import os, sys, json, time
os.environ["OMP_NUM_THREADS"]="3"; os.environ["OPENBLAS_NUM_THREADS"]="3"; os.environ["MKL_NUM_THREADS"]="3"
import numpy as np, pandas as pd
from sklearn.ensemble import ExtraTreesClassifier, HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer, StandardScaler
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score
sys.path.insert(0, os.path.dirname(__file__))
LABELS = ["told_control_weight","told_increase_exercise","told_reduce_salt","told_reduce_fat_calories","told_take_chol_meds","told_prediabetes","rx_statin","rx_metformin"]
SKEW = ["triglycerides_mg_dl","hscrp_mg_l","ferritin_ng_ml","insulin_uu_ml","alt_u_l","ggt_u_l","ast_u_l","alk_phos_u_l","urine_alb_creat_mg_g","ck_u_l","glucose_serum_mg_dl","glucose_fasting_mg_dl","ldh_u_l","bilirubin_total_mg_dl"]
def features(df):
    X = df.drop(columns=[c for c in ["row_id",*LABELS] if c in df.columns]).copy()
    X["sex"]=(X["sex"]=="M").astype(float); X=X.astype(float)
    for c in SKEW: X[c]=np.log1p(X[c].clip(lower=0))
    return X
train=pd.read_csv(sys.argv[1]); X=features(train); cols=list(X.columns)
rng=np.random.RandomState(0)
BUDGET=float(sys.argv[2]) if len(sys.argv)>2 else 300
t0=time.time()
def mk(fam,cfg,mono=None,cw=None):
    if fam=="hgb":
        return HistGradientBoostingClassifier(early_stopping=False,random_state=0,monotonic_cst=mono,class_weight=cw,**cfg)
    if fam=="et":
        return make_pipeline(SimpleImputer(strategy="median"),ExtraTreesClassifier(n_jobs=3,random_state=0,class_weight=cw,**cfg))
    if fam=="logit":
        return make_pipeline(SimpleImputer(strategy="median"),StandardScaler(),LogisticRegression(max_iter=3000,class_weight=cw,**cfg))
    if fam=="spl":
        c=dict(cfg); k=c.pop("n_knots")
        return make_pipeline(SimpleImputer(strategy="median"),StandardScaler(),SplineTransformer(n_knots=k,degree=3),LogisticRegression(max_iter=5000,class_weight=cw,**c))
def oof(fam,cfg,label,mono=None,cw=None):
    m=train[label].notna().values; Xl=X[m].values; y=train.loc[m,label].astype(int).values
    p=np.zeros(len(y))
    for tr,va in StratifiedKFold(3,shuffle=True,random_state=0).split(Xl,y):
        p[va]=mk(fam,cfg,mono,cw).fit(Xl[tr],y[tr]).predict_proba(Xl[va])[:,1]
    return roc_auc_score(y,p),p
# config grids
hgb_cfgs=[dict(learning_rate=0.04,max_iter=300,max_leaf_nodes=15,min_samples_leaf=40,l2_regularization=1.0)]
for _ in range(11):
    hgb_cfgs.append(dict(learning_rate=float(np.round(rng.uniform(0.02,0.1),3)),max_iter=int(rng.choice([150,200,300,400,500])),max_leaf_nodes=int(rng.choice([7,11,15,23,31])),min_samples_leaf=int(rng.choice([15,25,40,60,80])),l2_regularization=float(np.round(rng.uniform(0,5),2))))
et_cfgs=[dict(n_estimators=500,min_samples_leaf=8,max_features=0.5)]
for _ in range(7):
    et_cfgs.append(dict(n_estimators=int(rng.choice([300,500,800])),min_samples_leaf=int(rng.choice([3,5,8,12,15])),max_features=float(rng.choice([0.3,0.4,0.5,0.6,0.8]))))
logit_cfgs=[dict(C=c) for c in [0.01,0.03,0.1,0.3,1.0,3.0]]
spl_cfgs=[dict(n_knots=k,C=c) for k in [4,5,6,8] for c in [0.01,0.03,0.1,0.3]]
FAM={"hgb":hgb_cfgs,"et":et_cfgs,"logit":logit_cfgs,"spl":spl_cfgs}
res={"scores":{f:{} for f in FAM},"configs":{f:[json.dumps(c) for c in cf] for f,cf in FAM.items()}}
oofs={}
def save():
    json.dump(res,open(os.path.join(os.path.dirname(__file__),"search_out.json"),"w"),indent=1)
# Shared search: cheap families first (logit/spl) then hgb then et
for fam in ["logit","spl","hgb","et"]:
    for i,cfg in enumerate(FAM[fam]):
        for label in LABELS:
            a,p=oof(fam,cfg,label); res["scores"][fam].setdefault(label,{})[str(i)]=round(a,5); oofs[(fam,i,label)]=p
        print(fam,i,cfg,{l:res["scores"][fam][l][str(i)] for l in LABELS},f"{time.time()-t0:.0f}s",flush=True); save()
        if time.time()-t0>BUDGET: print("BUDGET HIT in",fam); break
    if time.time()-t0>BUDGET: break
# extras: monotone + balanced
IDX={c:i for i,c in enumerate(cols)}
def monovec(pairs):
    v=[0]*len(cols)
    for c in pairs: v[IDX[c]]=1
    return v
MONO={"told_prediabetes":["hba1c_pct","glucose_fasting_mg_dl"],"rx_metformin":["hba1c_pct","glucose_fasting_mg_dl"],"told_take_chol_meds":["total_chol_mg_dl","ldl_nih_mg_dl"],"rx_statin":["total_chol_mg_dl","ldl_nih_mg_dl"]}
res["extras"]={}
def best_idx(fam,label):
    s=res["scores"][fam].get(label,{}); return max(s,key=s.get) if s else "0"
for label,pairs in MONO.items():
    bi=int(best_idx("hgb",label)); cfg=FAM["hgb"][bi]
    a,p=oof("hgb",cfg,label,mono=monovec(pairs)); res["extras"][f"hgb_mono:{label}"]=round(a,5); oofs[("hgb_mono",0,label)]=p
    print("mono",label,a,"vs",res["scores"]["hgb"][label][str(bi)],flush=True); save()
for label in ["told_prediabetes","rx_metformin"]:
    for fam in ["hgb","logit","spl","et"]:
        bi=int(best_idx(fam,label)); a,p=oof(fam,FAM[fam][bi],label,cw="balanced"); res["extras"][f"{fam}_bal:{label}"]=round(a,5); oofs[(fam+"_bal",0,label)]=p
        print("bal",fam,label,a,"vs",res["scores"][fam][label][str(bi)],flush=True); save()
# blend weights per label by coordinate ascent over best-per-family OOF
res["blend"]={}
for label in LABELS:
    m=train[label].notna().values; y=train.loc[m,label].astype(int).values
    P={}
    for fam in FAM:
        bi=best_idx(fam,label); P[fam]=oofs[(fam,int(bi),label)]
        if f"{fam}_bal:{label}" in res["extras"] and res["extras"][f"{fam}_bal:{label}"]>res["scores"][fam][label][bi]: P[fam]=oofs[(fam+"_bal",0,label)]
    if f"hgb_mono:{label}" in res["extras"] and res["extras"][f"hgb_mono:{label}"]>res["scores"]["hgb"][label][best_idx("hgb",label)]: P["hgb"]=oofs[("hgb_mono",0,label)]
    fams=list(P); w=np.ones(len(fams))/len(fams)
    def sc(w): return roc_auc_score(y,sum(wi*P[f] for wi,f in zip(w,fams)))
    best=sc(w)
    for it in range(4):
        for j in range(len(fams)):
            for v in [0,0.1,0.2,0.3,0.4,0.5,0.6,0.8]:
                w2=w.copy(); w2[j]=v
                if w2.sum()==0: continue
                w2=w2/w2.sum(); s=sc(w2)
                if s>best+1e-5: best,w=s,w2
    res["blend"][label]={"weights":{f:round(float(x),3) for f,x in zip(fams,w)},"auc":round(best,5),"equal_auc":round(sc(np.ones(len(fams))/len(fams)),5)}
    print("blend",label,res["blend"][label],flush=True)
save(); print("DONE",time.time()-t0)
