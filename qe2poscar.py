#!/usr/bin/env python3

'''
https://wiki.fysik.dtu.dk/ase/ase/io/io.html
'''

import sys
from ase.io import read  as io_read
from ase.io import write as io_write

fil=sys.argv[1]
stru=io_read(fil,format='espresso-in')
io_write("POSCAR",stru,direct=True,format='vasp')
