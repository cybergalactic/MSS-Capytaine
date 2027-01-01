"""Run MSS-Capytaine directly from a checkout without installing the package."""

from src.cli import EXAMPLES, _config_path as _config_path, main

if __name__ == "__main__":
    main(catalogue=EXAMPLES)
