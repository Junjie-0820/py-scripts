#!/usr/bin/env python3
import dpdata
import sys

if len(sys.argv) < 4:
    print("Usage: python lmp2pos.py input.lmp output.vasp element ...")
    sys.exit(1)

in_file = sys.argv[1]
out_file = sys.argv[2]
elements = sys.argv[3:]

try:
    system = dpdata.System(in_file, fmt='lammps/lmp', type_map=elements)
    system.to('vasp/poscar', out_file)
    print(f"Converted {in_file} to {out_file} with element mapping: {elements}")
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)

# system = dpdata.System(in_file, fmt='lammps/lmp')

# system.to('vasp/poscar', out_file)

