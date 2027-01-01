"""Exercise the installed wheel outside the checkout, including all case inputs."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import msscapytaine as mss

ROOT = Path(__file__).resolve().parents[1]


def check_package():
    with TemporaryDirectory() as tmp:
        base = Path(tmp)

        def command(*args):
            return subprocess.check_output(args, cwd=base, text=True).strip()

        cli = "msscapytaine"
        assert command(cli, "--version") == f"MSS-Capytaine {mss.__version__}"
        cases = command(cli, "--list")
        assert cases == command(sys.executable, ROOT / "main.py", "--list")
        assert cases == command(sys.executable, "-m", cli, "--list")
        for case in cases.splitlines():
            command(cli, "--init", case)
            folder = base / case
            source = ROOT / "vessels" / case
            config = json.loads((folder / "config.json").read_text())
            assert config == json.loads((source / "config.json").read_text())
            geometry = config["geometry_file"]
            assert (folder / geometry).read_bytes() == (source / geometry).read_bytes()
            assert len(list(folder.iterdir())) == 2

        command(cli, "--init", "myVessel")
        path = base / "myVessel/config.json"
        config = json.loads(path.read_text())
        assert config["body_name"] == "myVessel"
        assert config["output_filename"] == "myVessel.mat"
        path.write_text("user edits")
        result = subprocess.run([cli, "--init", "myVessel"], cwd=base, capture_output=True)
        assert result.returncode and path.read_text() == "user edits"


if __name__ == "__main__":
    check_package()
