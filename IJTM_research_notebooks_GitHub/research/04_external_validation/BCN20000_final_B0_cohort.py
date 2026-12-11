"""Reconstruct the final lesion-excluded BCN20000 evaluation from saved predictions."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import (roc_auc_score,average_precision_score,confusion_matrix,accuracy_score,balanced_accuracy_score,precision_score,recall_score,f1_score,brier_score_loss)
BASE=Path(__file__).resolve().parent
pred=pd.read_csv(BASE/'BCN_EfficientNetB0_external_predictions (1).csv')
audit=pd.read_csv(BASE/'BCN_overlap_audit (3).csv')
flagged=set(audit.loc[audit.phash_flag.astype(str).str.lower().eq('true'),'lesion_id'].astype(str))
assert len(flagged)==40, len(flagged)
final=pred.loc[~pred.lesion_id.astype(str).isin(flagged)].copy()
assert len(final)==11819 and int(final.target.sum())==6378
p=final.predicted_probability.to_numpy(float); y=final.target.to_numpy(int)
hat=(p>=.448558).astype(int)
tn,fp,fn,tp=confusion_matrix(y,hat,labels=[0,1]).ravel()
assert (tn,fp,fn,tp)==(2866,2575,1144,5234)
brier=brier_score_loss(y,p)
bins=np.minimum((p*10).astype(int),9)
ece=sum((bins==i).mean()*abs(y[bins==i].mean()-p[bins==i].mean()) for i in range(10) if (bins==i).any())
metrics={'n':len(final),'positive':int(y.sum()),'negative':int((1-y).sum()),'lesion_ids':final.lesion_id.nunique(),'TP':int(tp),'FN':int(fn),'TN':int(tn),'FP':int(fp),'ROC_AUC':roc_auc_score(y,p),'PR_AUC_AP':average_precision_score(y,p),'accuracy':accuracy_score(y,hat),'balanced_accuracy':balanced_accuracy_score(y,hat),'precision':precision_score(y,hat),'sensitivity':recall_score(y,hat),'specificity':tn/(tn+fp),'F1':f1_score(y,hat),'Brier':brier,'ECE_10_equal_width':ece}
print(pd.Series(metrics).to_string())
pd.DataFrame([metrics]).to_csv(BASE/'IJTM_BCN_final_11819_metrics.csv',index=False)
sub=[]
for diag in ['MEL','BCC','AK']:
 mask=final.diagnosis.eq(diag).to_numpy(); n=int(mask.sum()); hits=int(hat[mask].sum())
 sub.append({'diagnosis':diag,'n':n,'true_positives':hits,'false_negatives':n-hits,'sensitivity':hits/n})
print(pd.DataFrame(sub).to_string(index=False))
pd.DataFrame(sub).to_csv(BASE/'IJTM_BCN_final_11819_diagnosis_sensitivity.csv',index=False)
