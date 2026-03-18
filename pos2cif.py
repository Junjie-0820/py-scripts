#!/usr/bin/env python3
from pymatgen.io.vasp import Poscar
from pymatgen.io.cif import CifWriter
# from pymatgen.core import Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
import sys

if len(sys.argv) != 3:
    print("Usage: python pos2cif.py *.vasp *.cif")
    sys.exit(1)

pos=sys.argv[1]
cif=sys.argv[2]

stru = Poscar.from_file(pos).structure

symm_stru = SpacegroupAnalyzer(stru).get_symmetrized_structure()

CifWriter(symm_stru, symprec=1e-5, write_magmoms=False).write_file(cif)

# space_group_symbol = SpacegroupAnalyzer(stru).get_space_group_symbol()
