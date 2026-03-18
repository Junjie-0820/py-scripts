#!/usr/bin/env python3

import os
import sys
from ase import io

if len(sys.argv) != 2:
    prog = os.path.basename(sys.argv[0])
    print(f'Usage: {prog} file')
    sys.exit(1)

cif_file = sys.argv[1]

if not os.path.isfile(cif_file):
    print(f"file {cif_file} not exists !")
    sys.exit(1)

atoms = io.read(cif_file)

lattice = atoms.get_cell()
elements = atoms.get_chemical_symbols()
unique_elements = sorted(set(elements))

# atoms.set_scaled_positions(atoms.get_positions(wrap=True))
current_dir = os.getcwd()
poscar_file = os.path.join(current_dir, os.path.splitext(os.path.basename(cif_file))[0])

# Write to the POSCAR file
with open(poscar_file, 'w') as f:
    # First line: comment (you can adjust this to your needs)
    f.write("Generated POSCAR in VASP5 format\n")
    
    # Second line: scaling factor (set to 1.0)
    f.write("1.0\n")
    
    # Third to Fifth lines: lattice vectors (3 rows)
    for i in range(3):
        f.write(f"{lattice[i][0]:15.9f} {lattice[i][1]:15.9f} {lattice[i][2]:15.9f}\n")
    
    # Sixth line: element symbols
    f.write(" ".join(unique_elements) + "\n")
    
    # Seventh line: number of atoms for each element
    for elem in unique_elements:
        f.write(str(elements.count(elem)) + " ")
    f.write("\n")
    
    # Eighth line: "Direct" for Direct coordinates
    f.write("Direct\n")
    
    # Write the Direct coordinates (scaled positions)
    positions = atoms.get_scaled_positions()  # Already in scaled (Direct) coordinates
    for pos in positions:
        f.write(f"{pos[0]:15.9f} {pos[1]:15.9f} {pos[2]:15.9f}\n")

print(f"{cif_file} converted to {poscar_file}")




