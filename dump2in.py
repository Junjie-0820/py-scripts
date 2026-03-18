#!/usr/bin/env python3

import sys
from ovito.io import import_file, export_file

def main():
    if len(sys.argv) != 4:
        print("Usage: python3 dump2in.py out.atom conf.lmp frame_index")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]
    frame_index = int(sys.argv[3])

    pipeline = import_file(input_file, multiple_frames=True)

    total_frames = pipeline.source.num_frames
    if frame_index >= total_frames or frame_index < 0:
        print(f"Error: Frame index {frame_index} out of range. Total frames: {total_frames}")
        sys.exit(1)

#    data = pipeline.compute(frame_index)

#    export_file(data, output_file, format='xyz',
#                columns=["Particle Type", "Position.X", "Position.Y", "Position.Z"])

    export_file(pipeline, output_file, "lammps/data", frame=frame_index, atom_style="atomic")

    print(f"Exported frame {frame_index} to {output_file}.")

if __name__ == "__main__":
    main()

