#!/usr/bin/env python3
import sys
import yaml
import numpy as np
from scipy.constants import hbar, k, Avogadro, N_A

qmesh = sys.argv[1]

T = float(sys.argv[2])

def calc_svib(freqs_THz, T):

    freqs = np.array(freqs_THz)
    freqs = freqs[freqs > 1e-5]  

    omega = freqs * 1e12 * 2 * np.pi  
    x = hbar * omega / (k * T)        

    n = 1 / (np.exp(x) - 1)           
    term1 = (n + 1) * np.log(n + 1)
    term2 = n * np.log(n)
    svib = np.sum(term1 - term2)

    return Avogadro * k * svib  


with open(qmesh, 'r') as f:
    data = yaml.safe_load(f)
    natom = data.get('natom', None)

# T = 1000
total_weight = 0
total_entropy = 0

for qpoint in data['phonon']:
    weight = qpoint['weight']
    freqs = [band['frequency'] for band in qpoint['band']]
    Svib_q = calc_svib(freqs, T)
    total_entropy += weight * Svib_q
    total_weight += weight

Svib_avg = total_entropy / total_weight / natom

Svib = Svib_avg * 1.0364269656E-5 * 1000

print(f"{natom} atoms per unitcell, Svib at T = {T} K: {Svib_avg:.4f} J/mol/K {Svib:.4f} meV/atom/K")

