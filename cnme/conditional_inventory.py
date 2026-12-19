"""Conditional reduced GaN inventory, not experimental reproduction."""
import csv
import math
import sys
import numpy as np
from chain_solver import solve_parallel

def main(rate_path, output_path):
    density=6.15*6.02214076e23/83.730
    fractions=np.array([0.60108,0.39892])
    initial=np.column_stack((fractions,np.zeros((2,2))))
    decay=np.log(2)/np.array([21.14*60,14.095*3600])
    with open("cnme/BARBER_TABLE_1.csv") as f:
        durations={r["experiment"]:float(r["irradiation_h"])*3600 for r in csv.DictReader(f)}
    grouped={}
    with open(rate_path) as f:
        for r in csv.DictReader(f):
            grouped.setdefault((r["experiment"],r["scenario"]),{})[r["isotope"]]=float(r["capture_rate_s"])
    assert len(grouped)==16
    rows=[]
    for (experiment,scenario),rates in sorted(grouped.items()):
        k=np.array([rates["Ga69"],rates["Ga71"]])
        t=durations[experiment]
        end,_=solve_parallel(initial,k,decay,t,method="BDF")
        cross,_=solve_parallel(initial,k,decay,t,method="Radau")
        a=fractions*np.exp(-k*t)
        b=fractions*k*np.exp(-k*t)*(-np.expm1(-(decay-k)*t))/(decay-k)
        c=fractions*(-np.expm1(-k*t))-b
        ref=np.column_stack((a,b,c))
        for actual in (end,cross):
            assert np.all(np.abs(actual-ref)<np.where(np.abs(ref)>1e-12,1e-3*np.abs(ref),1e-12))
            assert np.all(np.abs(actual.sum(axis=1)-fractions)/fractions<1e-8)
        for stage,products,remaining in [("EOI",c,b),("complete_decay",c+b,np.zeros(2))]:
            ge70=products[0]*.9959
            zn70=products[0]*.0041
            ge72=products[1]
            assert abs(a.sum()+remaining.sum()+ge70+zn70+ge72-1)<1e-8
            rows.append(dict(experiment=experiment,scenario=scenario,stage=stage,ge70_cm3=ge70*density,ge72_cm3=ge72*density,zn70_cm3=zn70*density,ga70_cm3=remaining[0]*density,ga72_cm3=remaining[1]*density,total_ge_cm3=(ge70+ge72)*density))
    with open(output_path,"w") as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    for row in rows: print(row)
if __name__=="__main__":
    main(*sys.argv[1:])
