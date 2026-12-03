"""Prepare the BlueROV2 Heavy SolidWorks assembly for Capytaine."""

import argparse
import gzip
from pathlib import Path
import shutil
import tempfile

import numpy as np

from src.stl_geometry import read_stl
from vessels_capytaine.blueROV2_stl.prepare_mesh import (
    assembly_field,
    exterior_mesh,
    reflect_half,
    refine_edges,
    validate_mesh,
    write_stl,
)


CASE_DIR = Path(__file__).resolve().parent
SOURCE_STL = CASE_DIR / "_local" / "BlueROV2Heavy.stl.gz"


def read_assembly(path):
    if path.suffix.lower() != ".gz":
        return read_stl(path)
    with tempfile.TemporaryDirectory() as directory:
        stl_path = Path(directory) / path.stem
        with gzip.open(path, "rb") as source, stl_path.open("wb") as stl:
            shutil.copyfileobj(source, stl)
        return read_stl(stl_path)


def hydrostatic_estimates(vertices, panels):
    """Integrate the enclosed volume and locate CB and nominal CG in FSD."""
    a, b, c = np.moveaxis(vertices[panels], 1, 0)
    volumes = np.einsum("ij,ij->i", a, np.cross(b, c)) / 6
    volume = volumes.sum()
    cb = volumes @ (a + b + c) / (4 * volume)
    cg = np.array([cb[0], 0.0, cb[2] + 0.020])

    return volume, cb, cg


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?", default=SOURCE_STL,
                        help="SolidWorks STL in mm, optionally gzip-compressed")
    parser.add_argument("--output", type=Path, default=CASE_DIR / "blueROV2Heavy_mesh.stl")
    args = parser.parse_args()

    if not args.source.is_file():
        parser.error(
            f"Source STL not found at {args.source}. "
            f"Place it at {SOURCE_STL} or pass its path as the source argument."
        )

    vertices, faces = read_assembly(args.source)
    # The camera dome faces +CAD Z and +CAD Y points up.
    vertices = vertices[:, [2, 0, 1]] * [0.001, -0.001, -0.001]
    vertices -= (vertices.min(axis=0) + vertices.max(axis=0)) / 2

    density, grid = assembly_field(vertices, faces[:, :3])
    vertices, panels = exterior_mesh(density, grid, iso_level=0.56, target_faces=2900)
    # Clip in millimetres to tighten the physical tolerance at the centerplane.
    vertices, panels = reflect_half(1000 * vertices, panels)
    vertices, panels = refine_edges(vertices / 1000, panels)
    validate_mesh(vertices, panels)
    write_stl(args.output, vertices, panels, header=b"BlueROV2 Heavy BEM FSD m; see README.md")

    volume, cb, cg = hydrostatic_estimates(vertices, panels)
    print(f"Wrote {len(panels)} panels to {args.output}")
    print(f"Volume: {volume:.9f} m^3")
    print(f"CB: {cb.tolist()} m")
    print(f"Nominal center_of_mass_m: {cg.tolist()}")


if __name__ == "__main__":
    main()
