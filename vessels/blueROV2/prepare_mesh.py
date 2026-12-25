"""Rebuild the BlueROV2 panel STL from the catalogue's source assembly."""

import argparse
from pathlib import Path
import struct

import capytaine as cpt
import igl
import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from src.stl_geometry import read_stl

CASE_DIR = Path(__file__).resolve().parent
PITCH_M = 0.003
ISO_LEVEL = 0.48
TARGET_FACES = 2200
MAX_EDGE_M = 0.09


def assembly_field(vertices, faces):
    """Rasterize the assembly and smooth a symmetric solid-occupancy field."""
    bounds = np.ceil(np.max(np.abs(vertices), axis=0) / PITCH_M).astype(int) + 4
    shape = 2 * bounds + 1
    triangles = (vertices / PITCH_M + bounds)[faces]
    edge_lengths = np.linalg.norm(triangles - triangles[:, [1, 2, 0]], axis=2)
    subdivisions = np.maximum(1, np.ceil(edge_lengths.max(axis=1) / 0.43).astype(int))
    surface = np.zeros(shape, dtype=bool)
    for count in np.unique(subdivisions):
        group = triangles[subdivisions == count]
        rows, columns = np.tril_indices(count + 1)
        weights = np.column_stack((count - rows, rows - columns, columns)) / count
        batch_size = max(1, 500_000 // len(weights))
        for start in range(0, len(group), batch_size):
            points = weights @ group[start:start + batch_size]
            indices = np.rint(points).astype(int).reshape(-1, 3)
            surface[tuple(indices.T)] = True

    labels, _ = ndimage.label(ndimage.binary_fill_holes(surface))
    counts = np.bincount(labels.ravel())
    counts[0] = 0
    solid = labels == counts.argmax()
    density = ndimage.gaussian_filter(solid.astype(np.float32), sigma=0.85)
    density = 0.5 * (density + density[:, ::-1, :])

    # Coarsen only after smoothing. The centerplane stays on the grid.
    indices = tuple(slice(int(bound % 3), None, 3) for bound in bounds)
    density = ndimage.gaussian_filter(density.astype(float), sigma=1.4)[indices]
    axes = [(np.arange(n) - bound)[index] * PITCH_M
            for n, bound, index in zip(shape, bounds, indices)]
    inside = density > ISO_LEVEL
    density[ndimage.binary_fill_holes(inside) & ~inside] = 1.0
    grid = np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, 3, order="F")
    return density, grid


def exterior_mesh(density, grid, *, iso_level=ISO_LEVEL, target_faces=TARGET_FACES):
    """Keep the main exterior and simplify it with intersection blocking."""
    vertices, faces, _ = igl.marching_cubes(
        density.ravel(order="F"), grid, *density.shape, iso_level + 0.00001,
    )
    edges = faces[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2)
    graph = coo_matrix((np.ones(len(edges)), edges.T), shape=(len(vertices),) * 2)
    _, labels = connected_components(graph, directed=False)
    components = labels[faces[:, 0]]
    faces = faces[components == np.bincount(components).argmax()]
    used, ids = np.unique(faces, return_inverse=True)
    vertices, faces = vertices[used], ids.reshape(faces.shape)
    if signed_volume(vertices, faces) < 0:
        faces = faces[:, ::-1].copy()
    vertices, faces, _, _ = igl.qslim(
        vertices, faces.astype(np.int32), target_faces, block_intersections=True,
    )
    return vertices, faces


def reflect_half(vertices, faces):
    """Make the complete panel mesh exactly symmetric about y = 0."""
    mesh = cpt.Mesh(vertices, np.column_stack((faces, faces[:, -1])), auto_check=False)
    half = mesh.clipped(origin=(0, 0, 0), normal=(0, -1, 0))
    vertices, faces = half.vertices.copy(), half.faces
    vertices[np.abs(vertices[:, 1]) < 1e-9, 1] = 0.0
    quads = faces[faces[:, 2] != faces[:, 3]]
    faces = np.vstack((faces[:, :3], quads[:, [0, 2, 3]]))
    mirrored = vertices * [1, -1, 1]
    vertices, ids = np.unique(
        np.vstack((vertices, mirrored)).round(9), axis=0, return_inverse=True,
    )
    faces = ids[np.vstack((faces, faces[:, ::-1] + len(mirrored)))]
    faces = faces[np.all(faces != faces[:, [1, 2, 0]], axis=1)]
    used, ids = np.unique(faces, return_inverse=True)
    return vertices[used], ids.reshape(faces.shape)


def refine_edges(vertices, faces):
    """Bisect long edges in both incident triangles to keep a closed surface."""
    while True:
        edges = np.sort(faces[:, [[0, 1], [1, 2], [2, 0]]], axis=-1)
        lengths = np.linalg.norm(vertices[edges[..., 0]] - vertices[edges[..., 1]], axis=2)
        row, column = np.unravel_index(np.argmax(lengths), lengths.shape)
        if lengths[row, column] <= MAX_EDGE_M:
            return vertices, faces
        edge = edges[row, column]
        incident, local_edge = np.where(np.all(edges == edge, axis=2))
        midpoint = np.full(len(incident), len(vertices))
        vertices = np.vstack((vertices, vertices[edge].mean(axis=0)))
        a, b, c = faces[incident[:, None], (local_edge[:, None] + np.arange(3)) % 3].T
        faces = np.vstack((
            np.delete(faces, incident, axis=0),
            np.column_stack((a, midpoint, c)),
            np.column_stack((midpoint, b, c)),
        ))


def signed_volume(vertices, faces):
    a, b, c = np.moveaxis(vertices[faces], 1, 0)
    return np.einsum("ij,ij->", a, np.cross(b, c)) / 6.0


def validate_mesh(vertices, faces):
    edges = faces[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2)
    _, ids, counts = np.unique(
        np.sort(edges, axis=1), axis=0, return_inverse=True, return_counts=True,
    )
    winding = np.bincount(ids, weights=np.where(edges[:, 0] < edges[:, 1], 1, -1))
    if np.any(counts != 2) or np.any(winding != 0) or signed_volume(vertices, faces) <= 0:
        raise ValueError("The panel mesh must be watertight with outward winding")
    _, ids = np.unique(
        np.vstack((vertices, vertices * [1, -1, 1])), axis=0, return_inverse=True,
    )
    left = np.sort(ids[:len(vertices)][faces], axis=1)
    right = np.sort(ids[len(vertices):][faces], axis=1)
    if not np.array_equal(left[np.lexsort(left.T)], right[np.lexsort(right.T)]):
        raise ValueError("The panel mesh must be port–starboard symmetric")


def write_stl(path, vertices, faces, *,
              header=b"BlueROV2 BEM FSD m; patrickelectric/bluerov_ros_playground; see README.md"):
    triangles = vertices[faces].astype(np.float32)
    normals = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    lengths = np.linalg.norm(normals, axis=1)
    if np.any(lengths == 0):
        raise ValueError("The panel mesh has degenerate triangles")
    records = np.zeros(len(faces), dtype=[
        ("normal", "<f4", 3), ("vertices", "<f4", (3, 3)), ("attribute", "<u2"),
    ])
    records["normal"] = normals / lengths[:, None]
    records["vertices"] = triangles
    path.write_bytes(header.ljust(80, b"\0") + struct.pack("<I", len(faces)) + records.tobytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=CASE_DIR / "blueROV2_mesh.stl")
    args = parser.parse_args()

    vertices, faces = read_stl(CASE_DIR / "BlueRov2.stl")
    # Positive source y points towards the camera dome. Averaging the lateral
    # sections and mirroring the panels enforce port-starboard symmetry.
    vertices = 0.1 * (vertices[:, [1, 0, 2]] - [-0.07207012, -0.09497243, 0.12724012])
    density, grid = assembly_field(vertices, faces[:, :3])
    vertices, faces = exterior_mesh(density, grid)
    vertices, faces = reflect_half(vertices, faces)
    vertices, faces = refine_edges(vertices, faces)
    validate_mesh(vertices, faces)
    write_stl(args.output, vertices, faces)
    print(f"Wrote {len(faces)} panels to {args.output}")


if __name__ == "__main__":
    main()
