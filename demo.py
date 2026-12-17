import json
import subprocess
import sys
import tempfile
from pathlib import Path


def build(root):
    (root / "Notes").mkdir()
    (root / "Notes" / "Sea Grass.md").write_text("# Sea Grass\n")
    (root / "Readme.md").write_text(
        "[Dive](notes/Sea%20Grass.md)\n[[sea grass|topic]]\n[[Sea Grass]]\n"
    )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        build(root)
        cli = (
            ["casepath"]
            if "--installed" in sys.argv
            else [
                sys.executable,
                str(Path(__file__).with_name("casepath.py").resolve()),
            ]
        )
        args = ["."]
        print("Example: casepath " + " ".join(args), file=sys.stderr, flush=True)
        result = subprocess.run(
            cli + args, check=False, cwd=root, stdout=subprocess.PIPE, text=True
        )
        if result.returncode != 1:
            raise SystemExit("Unexpected demo exit code: " + str(result.returncode))
        json.loads(result.stdout)
        print(result.stdout, end="")
