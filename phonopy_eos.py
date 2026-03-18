#!/usr/bin/env python3

import numpy as np
from scipy.optimize import fsolve
import argparse

# ================== arguments ==================
parser = argparse.ArgumentParser()
parser.add_argument("-i","--input", required=True,
                    help="input file of helmholtz-volume from Phonopy")
parser.add_argument("-t","--temperatures", nargs='*', required=True,
                    help="temperatures to be output")
parser.add_argument("-p","--press", nargs='*', required=True,
                    help="pmin pmax [dp]")
parser.add_argument("-nat","--natom", type=int,
                    help="total number of atoms")   # NEW
parser.add_argument("-c","--cell", action="store_true",
                    help="output per-cell quantities")  # NEW
args = parser.parse_args()

# ================== EOS ==================
def eos_birch_murnaghan(params, vol):
    E0, B0, Bp, V0 = params 
    eta = (V0/vol)**(1.0/3.0)
    return E0 + 9.0*B0*V0/16.0 * (eta**2-1.0)**2 * (6.0 + Bp*(eta**2-1.0) - 4.0*eta**2)

def pv_BM(params, vol):
    E0, B0, Bp, V0 = params 
    eta = (V0/vol)**(1.0/3.0)
    return 3*B0/2*(eta**7-eta**5)*(1+3/4*(Bp-4)*(eta**2-1))*160.21765

# ================== NEW: dump V-F fit ==================
def dump_VF_fit(eos, vol, helm, T):
    nat = args.natom if args.natom else 1
    fname = f"VFfit_{T}K.dat"
    with open(fname, "w") as f:
        print("# V(A3/atom) F(eV/atom) fit_F(eV/atom) fit_P(GPa) fit_err(eV/atom)", file=f)
        for V, F in zip(vol, helm):
            P = pv_BM(eos, V)
            F_fit = eos_birch_murnaghan(eos, V)
            print(f"{V/nat:.6f} {F/nat:.10f} {F_fit/nat:.10f} {P:.6f} {(F_fit-F)/nat:.10e}",
                  file=f)

# ================== original PG output ==================
def get_BM(eos, name, temp, vmin):
    Pmin=float(args.press[0]); Pmax=float(args.press[1])
    dP=float(args.press[2]) if len(args.press)==3 else 0.5
    Pn=int((Pmax-Pmin)/dP+0.5)+1
    pfit = np.linspace(Pmin,Pmax,Pn)

    vfit=[]
    for Pi in pfit:
        func = lambda V : pv_BM(eos,V)-Pi
        vfit.append(fsolve(func,x0=vmin)[0])
    vfit=np.array(vfit)

    G = eos_birch_murnaghan(eos,vfit) + pv_BM(eos,vfit)*vfit/160.21765

    nat = args.natom if (args.natom and not args.cell) else 1

    with open(name,"w") as fout:
        unit = "cell" if args.cell else "atom"
        print(f"#P(GPa) G(eV/{unit}) V(A3/{unit})  #T={temp}K", file=fout)
        for P,V,Gv in zip(pfit,vfit,G):
            print(f"{P:.6f} {Gv/nat:.10f} {V/nat:.6f}", file=fout)

# ================== main ==================
fin=open(args.input,"r")
for line in fin:
    if("Temperature" in line):
        tt=line.split()[2].split(".")[0]
        if(tt in args.temperatures):
            eos=list(map(float,fin.readline().split()[2:6]))

            vol=[]; helm=[]
            for line2 in fin:
                l=line2.split()
                if(len(l)!=2): break
                vol.append(float(l[0]))
                helm.append(float(l[1]))

            vol=np.array(vol)
            helm=np.array(helm)

            dump_VF_fit(eos, vol, helm, tt)           # NEW
            get_BM(eos, f"PG_{tt}K.dat", tt, vol.min())

