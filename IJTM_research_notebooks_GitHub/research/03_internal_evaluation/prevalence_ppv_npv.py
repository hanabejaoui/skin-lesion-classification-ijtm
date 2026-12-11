"""Reproduce hypothetical PPV/NPV values from the locked HAM10000 test confusion matrix.

These are prevalence-standardized mathematical scenarios, NOT independently
observed clinical performance or externally validated predictive values.
"""
import csv
from pathlib import Path

TP, FN, TN, FP = 226, 39, 821, 338
sensitivity = TP / (TP + FN)
specificity = TN / (TN + FP)
prevalences = [0.01, 0.05, 0.10, 0.20, 0.30, 0.50]

rows = []
for prevalence in prevalences:
    ppv = sensitivity * prevalence / (sensitivity * prevalence + (1 - specificity) * (1 - prevalence))
    npv = specificity * (1 - prevalence) / ((1 - sensitivity) * prevalence + specificity * (1 - prevalence))
    rows.append({"assumed_prevalence": prevalence, "sensitivity": sensitivity,
                 "specificity": specificity, "ppv": ppv, "npv": npv,
                 "ppv_percent": round(ppv * 100, 2),
                 "npv_percent": round(npv * 100, 2)})

output = Path(__file__).with_name('IJTM_prevalence_PPV_NPV_verified.csv')
with output.open('w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f'Threshold: 0.448558; TP={TP}, FN={FN}, TN={TN}, FP={FP}')
print(f'Sensitivity: {sensitivity:.10f}; Specificity: {specificity:.10f}')
print('Prevalence | PPV (%) | NPV (%)')
for r in rows:
    print(f'{r["assumed_prevalence"]*100:>9.0f}% | {r["ppv_percent"]:>7.2f} | {r["npv_percent"]:>7.2f}')
print(f'Saved: {output}')
