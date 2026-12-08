#!/usr/bin/env python3
"""Package only the portable installation skill. Does not install anything."""
import argparse
import hashlib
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
    # Resolve the complete allowlist before writing, and never follow source links.
    sources = {}
    for name in FILES:
        path = SKILL / name
        if path.is_symlink() or not path.is_file() or path.resolve() != SKILL.resolve() / name:
            raise ValueError(f"Expected a regular skill source file: {name}")
        sources[name] = path.read_bytes()
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent, prefix=".install-skill-", suffix=".zip", delete=False) as stream:
            temporary = Path(stream.name)
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, data in sources.items():
                info = zipfile.ZipInfo(f"{SKILL_NAME}/{name}", date_time=(2026, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data)
        temporary.replace(output)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
    return {"path": str(output), "skill": SKILL_NAME,
            "files": [f"{SKILL_NAME}/{name}" for name in FILES],
            "bytes": output.stat().st_size,
            "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
            "note": "Instruction bundle only. No app, plugin code, notes, credentials, or host configuration."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "development/.runs/install-sticky-notes-skill.zip")
    args = parser.parse_args()
    print(json.dumps(package(args.output), indent=2))
