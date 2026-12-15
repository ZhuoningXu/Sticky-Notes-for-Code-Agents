#!/usr/bin/env python3
"""Build a ZIP of the portable installation skill."""
import argparse
import json
from pathlib import Path
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILL_NAME = "install-sticky-notes"
SKILL = ROOT / "skills" / SKILL_NAME
FILES = ("SKILL.md", "agents/openai.yaml")


def package(output):
    output = Path(output).resolve()
    if output.suffix != ".zip":
        raise ValueError("Choose a .zip output file")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        temporary = Path(directory) / output.name
        with zipfile.ZipFile(temporary, "w") as archive:
            for name in FILES:
                path = SKILL / name
                if path.resolve() != SKILL.resolve() / name or not path.is_file():
                    raise ValueError(f"Expected a regular skill source file: {name}")
                info = zipfile.ZipInfo(f"{SKILL_NAME}/{name}", date_time=(2026, 1, 1, 0, 0, 0))
                info.external_attr = 0o100644 << 16
                archive.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
        temporary.replace(output)
    return {"path": str(output), "skill": SKILL_NAME,
            "files": [f"{SKILL_NAME}/{name}" for name in FILES],
            "bytes": output.stat().st_size,
            "note": "The ZIP contains the setup instructions and skill metadata."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "development/.runs/install-sticky-notes-skill.zip")
    args = parser.parse_args()
    print(json.dumps(package(args.output), indent=2))
