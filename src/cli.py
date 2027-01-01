"""Compute zero-speed hydrodynamics from CSV, MGF, GDF or STL geometry."""

import argparse
import json
import logging
from pathlib import Path

from . import __version__, run, update_damping


# In a wheel the examples are inside the package. In a checkout they
# remain beside src/ for the MATLAB viewers and legacy scripts.
MODULE = Path(__file__).resolve().parent
EXAMPLES = MODULE / "vessels"
if not EXAMPLES.is_dir():
    EXAMPLES = MODULE.parent / "vessels"


def _arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "case",
        nargs="?",
        default="testShip",
        help=(
            "catalogue folder, unique vessel name, or path to a JSON configuration "
            "(default: testShip)"
        ),
    )
    parser.add_argument("--version", action="version", version=f"MSS-Capytaine {__version__}")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--init", action="store_true",
                         help="copy an example or create a named testShip template here")
    actions.add_argument(
        "--update-damping",
        action="store_true",
        help="update damping settings in an existing MAT file from JSON without a BEM solve",
    )
    actions.add_argument(
        "--list",
        action="store_true",
        help="list available vessel cases and exit",
    )
    return parser.parse_args()


def _config_path(case: str, catalogue: Path = EXAMPLES) -> Path:
    path = Path(case)
    if path.suffix.lower() == ".json":
        return path
    direct = catalogue / path / "config.json"
    if direct.is_file():
        return direct
    matches = [p for p in catalogue.glob("*/config.json")
               if json.loads(p.read_text()).get("body_name") == case] if len(path.parts) == 1 else []
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        raise ValueError(f"Ambiguous vessel {case!r}; use its catalogue folder from --list")
    if len(path.parts) == 1:
        short_name, _, extension = case.rpartition("_")
        legacy = catalogue / short_name / "config.json"
        if extension in {"csv", "gdf", "mgf", "stl"} and legacy.is_file():
            config = json.loads(legacy.read_text())
            geometry = Path(config.get("geometry_file") or "")
            if geometry.suffix.lower() == f".{extension}":
                return legacy
    raise FileNotFoundError(f"Unknown catalogue case {case!r}; use --list or a JSON path")


def _initialize(name: str, parent: Path = Path(".")) -> Path:
    """Create an editable case without replacing existing files."""
    if Path(name).name != name or name in {"", ".", ".."} or name.lower().endswith(".json"):
        raise ValueError("Use a single folder name with --init")
    template = EXAMPLES / name / "config.json"
    if not template.is_file():
        template = EXAMPLES / "testShip" / "config.json"
    config = json.loads(template.read_text(encoding="utf-8"))
    if template.parent.name != name:
        config.update(body_name=name, output_filename=f"{name}.mat")
    geometry = template.parent / config["geometry_file"]
    data = geometry.read_bytes()
    folder = parent / name
    folder.mkdir()
    (folder / geometry.name).write_bytes(data)
    target = folder / "config.json"
    target.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    return target


def _local_config(case: str, *, create: bool) -> Path:
    path = Path(case)
    if path.suffix.lower() == ".json":
        return path
    if (path / "config.json").is_file():
        return path / "config.json"
    if (Path("vessels") / path / "config.json").is_file():
        return Path("vessels") / path / "config.json"
    if path.name != case or case in {".", ".."}:
        raise FileNotFoundError(f"No config.json in {path}")
    name = _config_path(case).parent.name
    local = Path(name) / "config.json"
    if local.is_file():
        return local
    if not create:
        raise FileNotFoundError(f"No local {local}. Run the BEM case first.")
    return _initialize(name)


def main(*, catalogue: Path | None = None) -> None:
    """Use the checkout catalogue for main.py and writable cases for the CLI."""
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")
    args = _arguments()
    try:
        if args.list:
            print("\n".join(sorted(p.parent.name for p in EXAMPLES.glob("*/config.json"))))
        elif args.init:
            print(f"Created {_initialize(args.case, catalogue or Path.cwd())}")
        else:
            if catalogue is not None:
                config = _config_path(args.case, catalogue)
            else:
                config = _local_config(args.case, create=not args.update_damping)
            if args.update_damping:
                print(f"Updated damping settings in {update_damping(config)}")
            else:
                print(f"Wrote vessel to {run(config)}")
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
