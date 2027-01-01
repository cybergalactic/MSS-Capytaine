"""Geometry import, meshing, hydrodynamics and MSS FSD export for catalogue cases."""

from pathlib import Path

__version__ = "1.3.0"


def run(config_path: str | Path) -> Path:
    """Solve a vessel JSON configuration and return the exported MAT-file path."""
    from .hydrodynamics import run as solve

    return solve(Path(config_path))


def update_damping(config_path: str | Path) -> Path:
    """Refresh damping in an existing MAT-file without repeating the BEM solve."""
    from .damping import refresh_damping

    return refresh_damping(Path(config_path))
